"""
윤중사 주식 자동매매 앱 - 종목 스크리너
KOSPI/KOSDAQ 전종목 스캔 및 필터링
"""

import asyncio
from concurrent.futures import ThreadPoolExecutor
from typing import List, Optional
from datetime import datetime
import FinanceDataReader as fdr
from loguru import logger

from ..models.schemas import (
    StockAnalysisResult, TopPickStock, StockSignal, PhaseType, Conclusion,
    TopRankings, RankStock
)
from ..config import get_settings
from .analyzer import get_analyzer


class MarketScreener:
    """
    전체 시장 스크리닝 시스템
    KOSPI/KOSDAQ 전종목을 스캔하여 급등 후보를 필터링
    """
    
    def __init__(self):
        self.settings = get_settings()
        self.analyzer = get_analyzer()
        self._stock_list_cache = None
        self._cache_date = None
    
    def get_all_stocks(self) -> List[dict]:
        """
        전체 종목 리스트 조회 (KOSPI + KOSDAQ)
        """
        today = datetime.now().strftime('%Y%m%d')
        
        # 일일 캐시
        if self._stock_list_cache and self._cache_date == today:
            return self._stock_list_cache
        
        try:
            # KRX 전종목 조회
            krx = fdr.StockListing('KRX')
            
            # 필터링: 보통주만 (우선주, ETF 등 제외)
            stocks = []
            for _, row in krx.iterrows():
                code = row['Code']
                name = row['Name']
                market = row.get('Market', '')
                
                # 우선주 제외 (코드 끝자리 0이 아닌 경우 제외)
                if not code.endswith('0'):
                    continue
                
                # ETF/ETN 제외
                if 'ETF' in name or 'ETN' in name:
                    continue
                
                # 스팩 제외
                if '스팩' in name or 'SPAC' in name:
                    continue
                
                stocks.append({
                    'code': code,
                    'name': name,
                    'market': market
                })
            
            self._stock_list_cache = stocks
            self._cache_date = today
            
            logger.info(f"전종목 조회 완료: {len(stocks)}개")
            return stocks
            
        except Exception as e:
            logger.error(f"종목 리스트 조회 실패: {e}")
            return []
    
    def analyze_single(self, stock: dict) -> Optional[StockAnalysisResult]:
        """단일 종목 분석 (스레드풀에서 실행)"""
        try:
            return self.analyzer.analyze(stock['code'])
        except Exception as e:
            logger.debug(f"[{stock['code']}] 분석 중 오류: {e}")
            return None
    
    async def scan_all_markets(
        self,
        max_workers: int = 10,
        limit: Optional[int] = None
    ) -> List[StockAnalysisResult]:
        """
        전체 시장 스캔 (병렬 처리)
        
        Args:
            max_workers: 동시 처리 스레드 수
            limit: 분석할 종목 수 제한 (테스트용)
        """
        stocks = self.get_all_stocks()
        
        if limit:
            stocks = stocks[:limit]
        
        logger.info(f"스캔 시작: {len(stocks)}개 종목")
        
        results: List[StockAnalysisResult] = []
        
        # 병렬 처리
        loop = asyncio.get_event_loop()
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = [
                loop.run_in_executor(executor, self.analyze_single, stock)
                for stock in stocks
            ]
            
            completed = 0
            for future in asyncio.as_completed(futures):
                result = await future
                completed += 1
                
                if completed % 100 == 0:
                    logger.info(f"진행률: {completed}/{len(stocks)}")
                
                if result:
                    results.append(result)
        
        logger.info(f"스캔 완료: {len(results)}개 종목 분석 성공")
        return results
    
    def filter_candidates(
        self,
        results: List[StockAnalysisResult],
        min_score: Optional[int] = None
    ) -> List[StockAnalysisResult]:
        """
        급등 후보 필터링
        """
        min_score = min_score or self.settings.min_score
        
        # 점수 기준 필터링
        candidates = [r for r in results if r.total_score >= min_score]
        
        # 유효 구간만 (PHASE1 또는 PHASE2)
        candidates = [
            r for r in candidates
            if r.phase != PhaseType.NOT_APPLICABLE
        ]
        
        # 점수 순 정렬
        candidates.sort(key=lambda x: x.total_score, reverse=True)
        
        logger.info(f"급등 후보 필터링: {len(candidates)}개")
        return candidates
    
    def get_top_picks(
        self,
        candidates: List[StockAnalysisResult],
        limit: Optional[int] = None
    ) -> List[TopPickStock]:
        """
        오늘의 TOP 추천 종목
        """
        limit = limit or self.settings.top_picks_limit
        
        top_picks = []
        for rank, result in enumerate(candidates[:limit], 1):
            pick = TopPickStock(
                rank=rank,
                code=result.code,
                name=result.name,
                current_price=result.current_price,
                change_rate=result.change_rate,
                phase=result.phase,
                score=result.total_score,
                conclusion=result.conclusion,
                target_price_1=result.target_price_1,
                stop_loss=result.stop_loss
            )
            top_picks.append(pick)
        
        return top_picks
    
    def get_top_rankings(self, limit: int = 5) -> TopRankings:
        """
        거래상위 및 상위 상승 종목 조회
        """
        try:
            # KRX 전종목 현재가/거래량 정보 조회
            # fdr.StockListing('KRX')는 당일 스냅샷 데이터를 포함함
            df = fdr.StockListing('KRX')
            
            # 유효 종목 필터링 (우선주 등 제외)
            df = df[df['Code'].str.endswith('0')]
            
            # 1. 거래상위 (Volume 기준)
            trading_df = df.sort_values(by='Volume', ascending=False).head(limit)
            top_trading = [
                RankStock(
                    code=row['Code'],
                    name=row['Name'],
                    current_price=float(row['Close']),
                    change_rate=float(row['ChagesRatio']),
                    volume=int(row['Volume'])
                ) for _, row in trading_df.iterrows()
            ]
            
            # 2. 상위 상승 (ChagesRatio 기준)
            gaining_df = df.sort_values(by='ChagesRatio', ascending=False).head(limit)
            top_gaining = [
                RankStock(
                    code=row['Code'],
                    name=row['Name'],
                    current_price=float(row['Close']),
                    change_rate=float(row['ChagesRatio']),
                    volume=int(row['Volume'])
                ) for _, row in gaining_df.iterrows()
            ]
            
            return TopRankings(
                top_trading=top_trading,
                top_gaining=top_gaining
            )
            
        except Exception as e:
            logger.error(f"순위 데이터 조회 실패: {e}")
            return TopRankings(top_trading=[], top_gaining=[])
    
    def generate_signals(
        self,
        candidates: List[StockAnalysisResult]
    ) -> List[StockSignal]:
        """
        실시간 시그널 생성
        """
        signals = []
        
        for result in candidates:
            # 제2구간 진입 시그널 (가장 중요)
            if result.phase == PhaseType.PHASE2_BREAKOUT:
                signals.append(StockSignal(
                    code=result.code,
                    name=result.name,
                    signal_type="BREAKOUT",
                    message=f"🚀 {result.name} 박스권 돌파! 제2구간 진입 (점수: {result.total_score})",
                    score=result.total_score
                ))
            
            # 제1구간 완료 (돌파 임박) 시그널
            elif result.phase == PhaseType.PHASE1_READY:
                signals.append(StockSignal(
                    code=result.code,
                    name=result.name,
                    signal_type="PHASE1_READY",
                    message=f"⚡ {result.name} 돌파 임박! 이평선 초밀집 (점수: {result.total_score})",
                    score=result.total_score
                ))
            
            # 거래량 급증 시그널
            if result.volume_analysis.is_spike:
                signals.append(StockSignal(
                    code=result.code,
                    name=result.name,
                    signal_type="VOLUME_SPIKE",
                    message=f"📊 {result.name} 거래량 {result.volume_analysis.volume_ratio:.1f}배 급증!",
                    score=result.total_score
                ))
        
        # 점수 순 정렬
        signals.sort(key=lambda x: x.score, reverse=True)
        
        return signals


# 싱글톤 인스턴스
_screener_instance: Optional[MarketScreener] = None

def get_screener() -> MarketScreener:
    """스크리너 싱글톤 인스턴스 반환"""
    global _screener_instance
    if _screener_instance is None:
        _screener_instance = MarketScreener()
    return _screener_instance
