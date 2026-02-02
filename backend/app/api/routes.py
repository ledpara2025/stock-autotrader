"""
윤중사 주식 자동매매 앱 - API 라우터
"""

from fastapi import APIRouter, HTTPException, Query
from typing import List, Optional
from loguru import logger

from ..models.schemas import (
    StockAnalysisResult, TopPickStock, StockSignal, MarketIndex, TopRankings
)
from ..services.analyzer import get_analyzer
from ..services.screener import get_screener
from ..config import get_settings

router = APIRouter(prefix="/api", tags=["Stock Analysis"])


@router.get("/health")
async def health_check():
    """헬스체크"""
    return {"status": "healthy", "service": "윤중사 주식 자동매매"}


@router.get("/analyze/{code}", response_model=StockAnalysisResult)
async def analyze_stock(code: str):
    """
    개별 종목 상세 분석
    
    - **code**: 종목 코드 (예: 005930)
    """
    analyzer = get_analyzer()
    result = analyzer.analyze(code)
    
    if result is None:
        raise HTTPException(status_code=404, detail=f"종목 {code} 분석 실패")
    
    return result


@router.get("/scan", response_model=List[StockAnalysisResult])
async def scan_market(
    limit: Optional[int] = Query(None, description="분석할 종목 수 제한"),
    min_score: Optional[int] = Query(70, description="최소 점수")
):
    """
    전체 시장 스캔
    
    KOSPI/KOSDAQ 전종목을 분석하여 급등 후보를 반환합니다.
    (주의: 전종목 스캔은 시간이 오래 걸릴 수 있습니다)
    """
    screener = get_screener()
    
    logger.info(f"시장 스캔 요청 - limit: {limit}, min_score: {min_score}")
    
    # 전종목 스캔
    results = await screener.scan_all_markets(limit=limit)
    
    # 필터링
    candidates = screener.filter_candidates(results, min_score=min_score)
    
    return candidates


@router.get("/top-picks", response_model=List[TopPickStock])
async def get_top_picks(
    limit: Optional[int] = Query(10, description="TOP N 개수"),
    quick: bool = Query(True, description="빠른 모드 (캐시된 결과 사용)")
):
    """
    오늘의 TOP 추천 종목
    
    분석 점수가 높은 상위 N개 종목을 반환합니다.
    """
    screener = get_screener()
    settings = get_settings()
    
    # 빠른 테스트: 주요 대형주만 분석
    if quick:
        # 주요 종목 코드 (테스트용)
        test_codes = [
            "005930",  # 삼성전자
            "000660",  # SK하이닉스
            "035720",  # 카카오
            "035420",  # NAVER
            "051910",  # LG화학
            "006400",  # 삼성SDI
            "003670",  # 포스코퓨처엠
            "247540",  # 에코프로비엠
            "373220",  # LG에너지솔루션
            "207940",  # 삼성바이오로직스
            "068270",  # 셀트리온
            "028260",  # 삼성물산
            "105560",  # KB금융
            "055550",  # 신한지주
            "096770",  # SK이노베이션
            "034730",  # SK
            "066570",  # LG전자
            "003550",  # LG
            "012330",  # 현대모비스
            "005380",  # 현대차
        ]
        
        analyzer = get_analyzer()
        results = []
        for code in test_codes:
            result = analyzer.analyze(code)
            if result:
                results.append(result)
        
        # 필터링 및 TOP 추출
        candidates = screener.filter_candidates(results, min_score=0)
        top_picks = screener.get_top_picks(candidates, limit=limit)
        
        return top_picks
    
    # 전체 스캔 모드
    results = await screener.scan_all_markets()
    candidates = screener.filter_candidates(results)
    top_picks = screener.get_top_picks(candidates, limit=limit)
    
    return top_picks


@router.get("/signals", response_model=List[StockSignal])
async def get_signals(
    limit: Optional[int] = Query(20, description="시그널 수 제한")
):
    """
    실시간 시그널 조회
    
    돌파, 거래량 급증 등의 시그널을 반환합니다.
    """
    screener = get_screener()
    
    # 1. 고정 관심 종목 (대형주 위주)
    watch_list = ["005930", "000660", "035720", "035420", "247540", "005380", "105560"]
    
    # 2. 실시간 랭킹 종목 추가 (거래상위 + 가격급등)
    rankings = screener.get_top_rankings(limit=10)
    
    active_codes = set(watch_list)
    for stock in rankings.top_trading:
        active_codes.add(stock.code)
    for stock in rankings.top_gaining:
        active_codes.add(stock.code)
        
    analyzer = get_analyzer()
    results = []
    
    # 통합 분석
    for code in active_codes:
        result = analyzer.analyze(code)
        if result:
            results.append(result)
    
    signals = screener.generate_signals(results)
    
    return signals[:limit]


@router.get("/market-index", response_model=List[MarketIndex])
async def get_market_index():
    """
    시장 지수 조회 (KOSPI, KOSDAQ)
    """
    import FinanceDataReader as fdr
    from datetime import datetime
    
    indices = []
    
    try:
        # KOSPI
        kospi = fdr.DataReader('KS11', '2026-01-01')
        if kospi is not None and len(kospi) > 0:
            latest = kospi.iloc[-1]
            prev = kospi.iloc[-2] if len(kospi) > 1 else latest
            indices.append(MarketIndex(
                name="KOSPI",
                value=round(latest['Close'], 2),
                change=round(latest['Close'] - prev['Close'], 2),
                change_rate=round((latest['Close'] - prev['Close']) / prev['Close'] * 100, 2)
            ))
        
        # KOSDAQ
        kosdaq = fdr.DataReader('KQ11', '2026-01-01')
        if kosdaq is not None and len(kosdaq) > 0:
            latest = kosdaq.iloc[-1]
            prev = kosdaq.iloc[-2] if len(kosdaq) > 1 else latest
            indices.append(MarketIndex(
                name="KOSDAQ",
                value=round(latest['Close'], 2),
                change=round(latest['Close'] - prev['Close'], 2),
                change_rate=round((latest['Close'] - prev['Close']) / prev['Close'] * 100, 2)
            ))
            
    except Exception as e:
        logger.error(f"시장 지수 조회 실패: {e}")
    
    return indices


@router.get("/scanner/run")
async def run_surge_scanner(
    market: str = Query("ALL", description="시장 선택: KOSPI, KOSDAQ, ALL"),
    limit: Optional[int] = Query(100, description="스캔할 종목 수 제한"),
    ma_rate: float = Query(5.0, description="이평선 수렴 임계값 (%)"),
    vol_mult: float = Query(2.0, description="거래량 급증 배율"),
    min_change: float = Query(0.03, description="최소 상승률"),
    include_partial: bool = Query(False, description="부분 매칭 포함")
):
    """
    🚀 급등주 스캐너 실행
    
    모찌즈님의 검색식 기준으로 급등 신호가 포착된 종목을 반환합니다.
    
    **분석 기준:**
    - 제1구간: 이평선(5/20/60일) 수렴 (에너지 응축)
    - 제2구간: 거래량 급증 + 가격 상승 (에너지 분출)
    """
    import FinanceDataReader as fdr
    import pandas as pd
    from datetime import datetime, timedelta
    
    START_DATE = (datetime.now() - timedelta(days=365)).strftime('%Y-%m-%d')
    
    config = {
        'ma_converge_rate': ma_rate,
        'vol_multiplier': vol_mult,
        'price_change_min': min_change
    }
    
    logger.info(f"급등주 스캐너 실행 - market: {market}, limit: {limit}")
    
    # 종목 리스트 가져오기
    stocks_list = []
    
    if market in ['KOSPI', 'ALL']:
        try:
            kospi = fdr.StockListing('KOSPI')
            kospi['Market'] = 'KOSPI'
            stocks_list.append(kospi)
        except Exception as e:
            logger.error(f"KOSPI 로드 실패: {e}")
    
    if market in ['KOSDAQ', 'ALL']:
        try:
            kosdaq = fdr.StockListing('KOSDAQ')
            kosdaq['Market'] = 'KOSDAQ'
            stocks_list.append(kosdaq)
        except Exception as e:
            logger.error(f"KOSDAQ 로드 실패: {e}")
    
    if not stocks_list:
        raise HTTPException(status_code=500, detail="종목 리스트를 불러올 수 없습니다.")
    
    stocks = pd.concat(stocks_list, ignore_index=True)
    
    # 필터링
    stocks = stocks[stocks['Code'].str.endswith('0')]
    stocks = stocks[~stocks['Name'].str.contains('ETF|ETN|스팩|SPAC', na=False)]
    
    if limit:
        stocks = stocks.head(limit)
    
    results = []
    
    for idx, row in stocks.iterrows():
        code = row['Code']
        name = row['Name']
        market_type = row.get('Market', '')
        
        try:
            df = fdr.DataReader(code, start=START_DATE)
            
            if df is None or len(df) < 60:
                continue
            
            df['MA5'] = df['Close'].rolling(window=5).mean()
            df['MA20'] = df['Close'].rolling(window=20).mean()
            df['MA60'] = df['Close'].rolling(window=60).mean()
            
            current = df.iloc[-1]
            prev = df.iloc[-2]
            
            mas = [prev['MA5'], prev['MA20'], prev['MA60']]
            if any(pd.isna(ma) for ma in mas):
                continue
                
            ma_max = max(mas)
            ma_min = min(mas)
            disparity = (ma_max - ma_min) / ma_min * 100
            
            is_converged = disparity <= config['ma_converge_rate']
            is_vol_spike = (current['Volume'] >= prev['Volume'] * config['vol_multiplier']) and (prev['Volume'] > 0)
            
            change_rate = (current['Close'] - prev['Close']) / prev['Close'] if prev['Close'] > 0 else 0
            is_price_up = (current['Close'] > current['Open']) and (change_rate >= config['price_change_min'])
            
            score = 0
            if is_converged: score += 40
            if is_vol_spike: score += 35
            if is_price_up: score += 25
            
            if is_converged and is_vol_spike and is_price_up:
                status = '🚀 1차시세 포착!'
            elif score >= 60:
                status = '⚡ 돌파 고점'
            elif is_converged:
                status = '📊 전조 신호'
            else:
                if not include_partial:
                    continue
                status = '관찰 대상'
            
            volume_increase = float((current['Volume'] / prev['Volume']) * 100 if prev['Volume'] > 0 else 0)
            
            results.append({
                'market': str(market_type),
                'code': str(code),
                'name': str(name),
                'current_price': int(current['Close']),
                'change_rate': round(float(change_rate) * 100, 2),
                'volume_increase': round(volume_increase, 2),
                'ma_disparity': round(float(disparity), 2),
                'score': int(score),
                'status': str(status),
                'is_converged': bool(is_converged),
                'is_vol_spike': bool(is_vol_spike),
                'is_price_up': bool(is_price_up)
            })

            
        except Exception as e:
            continue
    
    # 점수순 정렬
    results.sort(key=lambda x: x['score'], reverse=True)
    
    return {
        'total_scanned': len(stocks),
        'found': len(results),
        'config': config,
        'results': results
    }


@router.get("/scanner/excel")
async def export_scanner_to_excel(
    market: str = Query("KOSDAQ", description="시장 선택"),
    limit: Optional[int] = Query(100, description="스캔할 종목 수")
):
    """
    급등주 스캔 결과를 엑셀 파일로 저장하고 경로를 반환합니다.
    """
    from datetime import datetime
    from pathlib import Path
    import pandas as pd
    
    # 스캐너 실행
    scan_result = await run_surge_scanner(market=market, limit=limit)
    
    if not scan_result['results']:
        raise HTTPException(status_code=404, detail="검색 결과가 없습니다.")
    
    # 엑셀 저장
    output_dir = Path("./data")
    output_dir.mkdir(exist_ok=True)
    
    file_name = output_dir / f"급등주_포착_{datetime.now().strftime('%Y%m%d_%H%M')}.xlsx"
    
    df = pd.DataFrame(scan_result['results'])
    df.to_excel(file_name, index=False)
    
    return {
        'message': "엑셀 파일이 저장되었습니다.",
        'file_path': str(file_name),
        'total_found': len(scan_result['results'])
    }
@router.get("/top-rankings", response_model=TopRankings)
async def get_top_rankings(
    limit: Optional[int] = Query(5, description="순위별 종목 수")
):
    """
    거래상위 및 상위 상승 종목 조회
    """
    return screener.get_top_rankings(limit=limit)


@router.get("/ohlc/{code}")
async def get_ohlc(
    code: str,
    interval: str = Query("D", description="기간 (D:일봉, W:주봉, M:월봉, m:분봉)"),
    days: int = Query(120, description="조회 기간")
):
    """
    OHLC 차트 데이터 조회 (이평선 포함)
    """
    import FinanceDataReader as fdr
    import pandas as pd
    from datetime import datetime, timedelta
    
    # 날짜 계산
    end_date = datetime.now()
    # 이평선(최대 120일) 계산을 위해 충분한 데이터 확보 필요 (요청기간 + 200일 여유)
    start_date = end_date - timedelta(days=days + 300) 
    
    try:
        # 데이터 가져오기
        df = fdr.DataReader(code, start=start_date, end=end_date)
        
        if df is None or len(df) == 0:
            return []
            
        # 이평선 계산
        df['MA2'] = df['Close'].rolling(window=2).mean()
        df['MA5'] = df['Close'].rolling(window=5).mean()
        df['MA20'] = df['Close'].rolling(window=20).mean()
        df['MA60'] = df['Close'].rolling(window=60).mean()
        df['MA120'] = df['Close'].rolling(window=120).mean()
        
        # 최근 days일만 반환
        df = df.iloc[-days:]
        
        data = []
        for date, row in df.iterrows():
            data.append({
                'date': date.strftime('%Y-%m-%d'),
                'open': int(row['Open']),
                'high': int(row['High']),
                'low': int(row['Low']),
                'close': int(row['Close']),
                'volume': int(row['Volume']),
                'ma2': float(row['MA2']) if not pd.isna(row['MA2']) else None,
                'ma5': float(row['MA5']) if not pd.isna(row['MA5']) else None,
                'ma20': float(row['MA20']) if not pd.isna(row['MA20']) else None,
                'ma60': float(row['MA60']) if not pd.isna(row['MA60']) else None,
                'ma120': float(row['MA120']) if not pd.isna(row['MA120']) else None,
            })
            
        return data
        
    except Exception as e:
        logger.error(f"OHLC 조회 실패 ({code}): {e}")
        return []
