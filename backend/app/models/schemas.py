"""
윤중사 주식 자동매매 앱 - 데이터 모델
"""

from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum


class PhaseType(str, Enum):
    """급등 구간 타입"""
    PHASE1_ACCUMULATING = "제1구간_매집중"
    PHASE1_READY = "제1구간_완료_돌파임박"
    PHASE2_BREAKOUT = "제2구간_진입"
    NOT_APPLICABLE = "해당없음"


class SignalStrength(str, Enum):
    """시그널 강도"""
    STRONG = "강"
    MEDIUM = "중"
    WEAK = "약"


class Conclusion(str, Enum):
    """진입 결론"""
    YES = "Yes"
    NO = "No"
    WAIT = "Wait"


class MAConvergenceResult(BaseModel):
    """이평선 수렴 분석 결과"""
    ma5: float = Field(..., description="5일 이동평균")
    ma20: float = Field(..., description="20일 이동평균")
    ma60: float = Field(..., description="60일 이동평균")
    disparity: float = Field(..., description="이평선 격차 (%)")
    is_converged: bool = Field(..., description="수렴 여부")
    density_score: int = Field(..., description="밀집도 점수 (0-100)")


class VolumeAnalysisResult(BaseModel):
    """거래량 분석 결과"""
    current_volume: int = Field(..., description="당일 거래량")
    avg_volume_5d: float = Field(..., description="5일 평균 거래량")
    avg_volume_20d: float = Field(..., description="20일 평균 거래량")
    volume_ratio: float = Field(..., description="거래량 비율")
    is_spike: bool = Field(..., description="거래량 급증 여부")
    strength: SignalStrength = Field(..., description="거래량 강도")


class BreakoutResult(BaseModel):
    """돌파 분석 결과"""
    resistance_price: float = Field(..., description="저항선 가격")
    current_price: float = Field(..., description="현재가")
    is_breakout: bool = Field(..., description="돌파 여부")
    breakout_strength: float = Field(..., description="돌파 강도 (%)")


class BollingerResult(BaseModel):
    """볼린저밴드 분석 결과"""
    upper: float = Field(..., description="상단밴드")
    middle: float = Field(..., description="중간선")
    lower: float = Field(..., description="하단밴드")
    current_price: float = Field(..., description="현재가")
    position: str = Field(..., description="밴드 내 위치")
    is_above_upper: bool = Field(..., description="상단 돌파 여부")


class StockAnalysisResult(BaseModel):
    """종목 종합 분석 결과"""
    code: str = Field(..., description="종목 코드")
    name: str = Field(..., description="종목명")
    current_price: float = Field(..., description="현재가")
    change_rate: float = Field(..., description="등락률 (%)")
    
    # 구간 분석
    phase: PhaseType = Field(..., description="현재 구간")
    phase_reason: str = Field(..., description="구간 판단 이유")
    
    # 세부 분석
    ma_convergence: MAConvergenceResult = Field(..., description="이평선 수렴 분석")
    volume_analysis: VolumeAnalysisResult = Field(..., description="거래량 분석")
    bollinger: BollingerResult = Field(..., description="볼린저밴드 분석")
    
    # 목표가
    target_price_1: Optional[float] = Field(None, description="1차 목표가 (단기)")
    target_price_2: Optional[float] = Field(None, description="2차 목표가 (중기)")
    stop_loss: Optional[float] = Field(None, description="손절가")
    
    # 종합 점수 및 결론
    total_score: int = Field(..., description="종합 점수 (0-100)")
    conclusion: Conclusion = Field(..., description="진입 결론")
    
    analyzed_at: datetime = Field(default_factory=datetime.now)


class StockSignal(BaseModel):
    """실시간 시그널"""
    code: str
    name: str
    signal_type: str  # "PHASE1_DETECTED", "BREAKOUT", "VOLUME_SPIKE"
    message: str
    score: int
    timestamp: datetime = Field(default_factory=datetime.now)


class TopPickStock(BaseModel):
    """TOP 추천 종목"""
    rank: int
    code: str
    name: str
    current_price: float
    change_rate: float
    phase: PhaseType
    score: int
    conclusion: Conclusion
    target_price_1: Optional[float] = None
    stop_loss: Optional[float] = None


class MarketIndex(BaseModel):
    """시장 지수"""
    name: str  # "KOSPI" or "KOSDAQ"
    value: float
    change: float
    change_rate: float
    updated_at: datetime = Field(default_factory=datetime.now)

class OHLCData(BaseModel):
    """차트용 OHLC 데이터"""
    date: str
    open: float
    high: float
    low: float
    close: float
    volume: int
    ma2: Optional[float] = None
    ma5: Optional[float] = None
    ma20: Optional[float] = None
    ma60: Optional[float] = None
    ma120: Optional[float] = None
    ma120: Optional[float] = None

class RankStock(BaseModel):
    """순위권 종목 (간소화된 정보)"""
    code: str
    name: str
    current_price: float
    change_rate: float
    volume: int

class TopRankings(BaseModel):
    """종합 순위 정보"""
    top_trading: List[RankStock]
    top_gaining: List[RankStock]
    updated_at: datetime = Field(default_factory=datetime.now)
