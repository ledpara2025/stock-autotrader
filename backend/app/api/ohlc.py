from fastapi import APIRouter, HTTPException, Query
from typing import List, Optional
from datetime import datetime, timedelta
import FinanceDataReader as fdr
import pandas as pd
from ..models.schemas import OHLCData
from ..services.analyzer import get_analyzer

router = APIRouter(prefix="/api/ohlc", tags=["Chart Data"])

@router.get("/{code}", response_model=List[OHLCData])
async def get_ohlc_data(
    code: str,
    days: int = Query(120, description="조회 기간 (일)"),
    interval: str = Query("D", description="간격: D(일), W(주), M(분)")
):
    """
    종목의 OHLC 및 이평선 데이터 조회
    """
    analyzer = get_analyzer()
    
    # interval 처리
    # fdr.DataReader에서 interval 파라미터 지원 (D, W, M 등)
    # 분봉의 경우 실시간 데이터 수급 이슈가 있을 수 있어 기본 일/주 위주 처리
    
    try:
        start_date = (datetime.now() - timedelta(days=days + 150)).strftime('%Y-%m-%d')
        
        if interval == "M":
            # 분봉 데이터 (FDR은 보통 일봉 위주, 분봉은 별도 처리나 샘플 데이터 필요할 수 있음)
            # 여기서는 일봉 데이터를 시뮬레이션하거나 가능한 경우 FDR의 분봉(지원시) 사용
            # FDR v0.9.31+ 에서 fdr.DataReader(code, interval='1') 등으로 분봉 지원 가능성 확인
            df = fdr.DataReader(code, start_date, interval='1') # 1분봉 시도
        elif interval == "W":
            df = fdr.DataReader(code, start_date, interval='W')
        else:
            df = fdr.DataReader(code, start_date, interval='D')

        if df is None or df.empty:
            raise HTTPException(status_code=404, detail=f"종목 {code}의 데이터를 찾을 수 없습니다.")
        
        # 이평선 계산
        df = analyzer.calculate_moving_averages(df)
        
        # 요청한 기간만큼만 슬라이싱
        df = df.tail(days)
        
        results = []
        for index, row in df.iterrows():
            # 날짜 포맷 (분봉일 경우 시 분 포함)
            date_str = index.strftime('%Y-%m-%d %H:%M') if interval == "M" else index.strftime('%Y-%m-%d')
            
            results.append(OHLCData(
                date=date_str,
                open=float(row['Open']),
                high=float(row['High']),
                low=float(row['Low']),
                close=float(row['Close']),
                volume=int(row['Volume']),
                ma2=float(row['MA2']) if 'MA2' in row and not pd.isna(row['MA2']) else None,
                ma5=float(row['MA5']) if 'MA5' in row and not pd.isna(row['MA5']) else None,
                ma20=float(row['MA20']) if 'MA20' in row and not pd.isna(row['MA20']) else None,
                ma60=float(row['MA60']) if 'MA60' in row and not pd.isna(row['MA60']) else None,
                ma120=float(row['MA120']) if 'MA120' in row and not pd.isna(row['MA120']) else None
            ))
        
        return results
    except Exception as e:
        logger.error(f"OHLC 로드 중 오류: {e}")
        # 오류 시 빈 리스트 혹은 기본 데이터 반환
        return []
