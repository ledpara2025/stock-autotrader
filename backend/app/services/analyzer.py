"""
윤중사 주식 자동매매 앱 - 핵심 분석 엔진
급등주 파동 이론 기반 분석
"""

import FinanceDataReader as fdr
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Optional, Tuple
from loguru import logger

from ..models.schemas import (
    PhaseType, SignalStrength, Conclusion,
    MAConvergenceResult, VolumeAnalysisResult, BreakoutResult,
    BollingerResult, StockAnalysisResult
)
from ..config import get_settings


class StockAnalyzer:
    """
    급등주 파동 이론 기반 분석 엔진
    
    제1구간(에너지 응축): 이평선 수렴, 박스권 형성, 매집 흔적
    제2구간(에너지 폭발): 박스권 돌파, 거래량 급증, 이평선 발산
    """
    
    def __init__(self):
        self.settings = get_settings()
        self._cache = {}
        
    def get_stock_data(self, code: str, days: int = 120) -> Optional[pd.DataFrame]:
        """주식 데이터 조회 (캐시 적용)"""
        cache_key = f"{code}_{datetime.now().strftime('%Y%m%d')}"
        
        if cache_key in self._cache:
            return self._cache[cache_key]
        
        try:
            start_date = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d')
            df = fdr.DataReader(code, start_date)
            
            if df is None or len(df) < 60:
                logger.warning(f"[{code}] 데이터 부족 (rows: {len(df) if df is not None else 0})")
                return None
            
            self._cache[cache_key] = df
            return df
            
        except Exception as e:
            logger.error(f"[{code}] 데이터 조회 실패: {e}")
            return None
    
    def get_stock_name(self, code: str) -> str:
        """종목명 조회"""
        try:
            krx = fdr.StockListing('KRX')
            match = krx[krx['Code'] == code]
            if not match.empty:
                return match.iloc[0]['Name']
        except:
            pass
        return code
    
    def calculate_moving_averages(self, df: pd.DataFrame) -> pd.DataFrame:
        """이동평균선 계산 (2, 5, 20, 60, 120일)"""
        df = df.copy()
        df['MA2'] = df['Close'].rolling(window=2).mean()
        df['MA5'] = df['Close'].rolling(window=5).mean()
        df['MA20'] = df['Close'].rolling(window=20).mean()
        df['MA60'] = df['Close'].rolling(window=60).mean()
        df['MA120'] = df['Close'].rolling(window=120).mean()
        return df
    
    def calculate_bollinger_bands(self, df: pd.DataFrame) -> pd.DataFrame:
        """볼린저밴드 계산"""
        df = df.copy()
        period = self.settings.bollinger_period
        std_dev = self.settings.bollinger_std
        
        df['BB_Middle'] = df['Close'].rolling(window=period).mean()
        df['BB_Std'] = df['Close'].rolling(window=period).std()
        df['BB_Upper'] = df['BB_Middle'] + (df['BB_Std'] * std_dev)
        df['BB_Lower'] = df['BB_Middle'] - (df['BB_Std'] * std_dev)
        
        return df
    
    def analyze_ma_convergence(self, code: str) -> Optional[MAConvergenceResult]:
        """
        제1구간 분석: 이평선 수렴도(밀집도) 분석
        5/20/60일 이평선이 얼마나 모여있는지 계산
        """
        df = self.get_stock_data(code)
        if df is None:
            return None
        
        df = self.calculate_moving_averages(df)
        current = df.iloc[-1]
        
        # 이평선 값 추출
        ma5 = current['MA5']
        ma20 = current['MA20']
        ma60 = current['MA60']
        
        if pd.isna(ma5) or pd.isna(ma20) or pd.isna(ma60):
            return None
        
        ma_values = [ma5, ma20, ma60]
        max_ma = max(ma_values)
        min_ma = min(ma_values)
        
        # 수렴도 계산 (격차 퍼센트)
        disparity = (max_ma - min_ma) / min_ma * 100
        
        # 수렴 여부 판정
        is_converged = disparity <= self.settings.ma_convergence_threshold
        
        # 밀집도 점수 (0-100)
        # 격차가 작을수록 점수 높음
        if disparity <= 2.0:
            density_score = 100
        elif disparity <= 5.0:
            density_score = 80
        elif disparity <= 8.0:
            density_score = 60
        elif disparity <= 12.0:
            density_score = 40
        else:
            density_score = max(0, int(100 - disparity * 5))
        
        return MAConvergenceResult(
            ma5=round(ma5, 2),
            ma20=round(ma20, 2),
            ma60=round(ma60, 2),
            disparity=round(disparity, 2),
            is_converged=is_converged,
            density_score=density_score
        )
    
    def analyze_volume(self, code: str) -> Optional[VolumeAnalysisResult]:
        """거래량 분석"""
        df = self.get_stock_data(code)
        if df is None:
            return None
        
        current = df.iloc[-1]
        current_volume = int(current['Volume'])
        
        # 평균 거래량 계산
        avg_volume_5d = df['Volume'].tail(5).mean()
        avg_volume_20d = df['Volume'].tail(20).mean()
        
        # 거래량 비율
        volume_ratio = current_volume / avg_volume_20d if avg_volume_20d > 0 else 0
        
        # 거래량 급증 여부
        is_spike = volume_ratio >= self.settings.volume_spike_multiplier
        
        # 거래량 강도 판정
        if volume_ratio >= 3.0:
            strength = SignalStrength.STRONG
        elif volume_ratio >= 2.0:
            strength = SignalStrength.MEDIUM
        else:
            strength = SignalStrength.WEAK
        
        return VolumeAnalysisResult(
            current_volume=current_volume,
            avg_volume_5d=round(avg_volume_5d, 0),
            avg_volume_20d=round(avg_volume_20d, 0),
            volume_ratio=round(volume_ratio, 2),
            is_spike=is_spike,
            strength=strength
        )
    
    def analyze_breakout(self, code: str) -> Optional[BreakoutResult]:
        """돌파 분석: 박스권 상단 돌파 여부"""
        df = self.get_stock_data(code)
        if df is None:
            return None
        
        current = df.iloc[-1]
        current_price = current['Close']
        
        # 최근 20일간의 고점을 저항선으로 설정
        recent_20d = df.tail(21).head(20)  # 오늘 제외 최근 20일
        resistance_price = recent_20d['High'].max()
        
        # 돌파 여부 및 강도
        is_breakout = current_price > resistance_price
        breakout_strength = ((current_price - resistance_price) / resistance_price * 100) if resistance_price > 0 else 0
        
        return BreakoutResult(
            resistance_price=round(resistance_price, 2),
            current_price=round(current_price, 2),
            is_breakout=is_breakout,
            breakout_strength=round(breakout_strength, 2)
        )
    
    def analyze_bollinger(self, code: str) -> Optional[BollingerResult]:
        """볼린저밴드 분석"""
        df = self.get_stock_data(code)
        if df is None:
            return None
        
        df = self.calculate_bollinger_bands(df)
        current = df.iloc[-1]
        
        current_price = current['Close']
        upper = current['BB_Upper']
        middle = current['BB_Middle']
        lower = current['BB_Lower']
        
        if pd.isna(upper) or pd.isna(middle) or pd.isna(lower):
            return None
        
        # 밴드 내 위치 판정
        if current_price > upper:
            position = "상단 돌파"
        elif current_price > middle:
            position = "상단 영역"
        elif current_price > lower:
            position = "하단 영역"
        else:
            position = "하단 이탈"
        
        return BollingerResult(
            upper=round(upper, 2),
            middle=round(middle, 2),
            lower=round(lower, 2),
            current_price=round(current_price, 2),
            position=position,
            is_above_upper=current_price > upper
        )
    
    def determine_phase(
        self,
        ma_result: MAConvergenceResult,
        volume_result: VolumeAnalysisResult,
        breakout_result: BreakoutResult
    ) -> Tuple[PhaseType, str]:
        """
        현재 구간 판정
        """
        # 제2구간: 돌파 + 거래량 급증
        if breakout_result.is_breakout and volume_result.is_spike:
            return PhaseType.PHASE2_BREAKOUT, "전조를 지나 1차시세가 분출되는 지점"
        
        # 제1구간 완료 (돌파 임박)
        if ma_result.is_converged and ma_result.density_score >= 80:
            if volume_result.volume_ratio >= 1.5:
                return PhaseType.PHASE1_READY, "이평선 밀집 및 거래량 증가, 1차시세 전조 신호"
            return PhaseType.PHASE1_ACCUMULATING, "에너지 응축 중인 전조 구간"
        
        # 제1구간 진행 중
        if ma_result.is_converged:
            return PhaseType.PHASE1_ACCUMULATING, "전조 단계: 이평선 수렴 및 에너지 응축"
        
        return PhaseType.NOT_APPLICABLE, "급등 패턴 미충족"
    
    def calculate_targets(
        self,
        current_price: float,
        breakout_result: BreakoutResult,
        phase: PhaseType
    ) -> Tuple[Optional[float], Optional[float], Optional[float]]:
        """
        목표가 및 손절가 계산
        """
        if phase == PhaseType.NOT_APPLICABLE:
            return None, None, None
        
        # 1차 목표가 (단기): 현재가 대비 10-15%
        target1 = round(current_price * 1.12, 0)
        
        # 2차 목표가 (중기): 현재가 대비 25-30%
        target2 = round(current_price * 1.27, 0)
        
        # 손절가: 저항선(박스권 상단) 하회 시
        stop_loss = round(breakout_result.resistance_price * 0.97, 0)
        
        return target1, target2, stop_loss
    
    def calculate_total_score(
        self,
        ma_result: MAConvergenceResult,
        volume_result: VolumeAnalysisResult,
        breakout_result: BreakoutResult,
        bollinger_result: BollingerResult,
        phase: PhaseType
    ) -> int:
        """
        종합 점수 계산 (0-100)
        """
        score = 0
        
        # 1. 이평선 밀집도 (30점 만점)
        score += int(ma_result.density_score * 0.3)
        
        # 2. 거래량 강도 (25점 만점)
        if volume_result.strength == SignalStrength.STRONG:
            score += 25
        elif volume_result.strength == SignalStrength.MEDIUM:
            score += 18
        else:
            score += 8
        
        # 3. 돌파 여부 (25점 만점)
        if breakout_result.is_breakout:
            score += 25
        elif breakout_result.breakout_strength > -3:  # 저항선 근접
            score += 12
        
        # 4. 볼린저밴드 위치 (10점 만점)
        if bollinger_result.is_above_upper:
            score += 10
        elif bollinger_result.position == "상단 영역":
            score += 7
        elif bollinger_result.position == "하단 영역":
            score += 3
        
        # 5. 구간 보너스 (10점 만점)
        if phase == PhaseType.PHASE2_BREAKOUT:
            score += 10
        elif phase == PhaseType.PHASE1_READY:
            score += 7
        elif phase == PhaseType.PHASE1_ACCUMULATING:
            score += 4
        
        return min(100, score)
    
    def determine_conclusion(self, score: int, phase: PhaseType) -> Conclusion:
        """진입 결론 도출"""
        if phase == PhaseType.NOT_APPLICABLE:
            return Conclusion.NO
        
        if score >= 80 and phase in [PhaseType.PHASE2_BREAKOUT, PhaseType.PHASE1_READY]:
            return Conclusion.YES
        elif score >= 60:
            return Conclusion.WAIT
        else:
            return Conclusion.NO
    
    def analyze(self, code: str) -> Optional[StockAnalysisResult]:
        """
        종합 분석 실행
        """
        logger.info(f"[{code}] 분석 시작")
        
        # 기본 데이터 조회
        df = self.get_stock_data(code)
        if df is None:
            return None
        
        current = df.iloc[-1]
        current_price = float(current['Close'])
        
        # 등락률 계산
        prev_close = float(df.iloc[-2]['Close']) if len(df) > 1 else current_price
        change_rate = ((current_price - prev_close) / prev_close * 100)
        
        # 각 지표 분석
        ma_result = self.analyze_ma_convergence(code)
        volume_result = self.analyze_volume(code)
        breakout_result = self.analyze_breakout(code)
        bollinger_result = self.analyze_bollinger(code)
        
        if not all([ma_result, volume_result, breakout_result, bollinger_result]):
            logger.warning(f"[{code}] 일부 분석 실패")
            return None
        
        # 구간 판정
        phase, phase_reason = self.determine_phase(ma_result, volume_result, breakout_result)
        
        # 목표가 계산
        target1, target2, stop_loss = self.calculate_targets(current_price, breakout_result, phase)
        
        # 종합 점수
        total_score = self.calculate_total_score(
            ma_result, volume_result, breakout_result, bollinger_result, phase
        )
        
        # 결론
        conclusion = self.determine_conclusion(total_score, phase)
        
        # 종목명 조회
        name = self.get_stock_name(code)
        
        result = StockAnalysisResult(
            code=code,
            name=name,
            current_price=round(current_price, 2),
            change_rate=round(change_rate, 2),
            phase=phase,
            phase_reason=phase_reason,
            ma_convergence=ma_result,
            volume_analysis=volume_result,
            bollinger=bollinger_result,
            target_price_1=target1,
            target_price_2=target2,
            stop_loss=stop_loss,
            total_score=total_score,
            conclusion=conclusion
        )
        
        logger.info(f"[{code}] {name} | 점수: {total_score} | 구간: {phase.value} | 결론: {conclusion.value}")
        
        return result


# 싱글톤 인스턴스
_analyzer_instance: Optional[StockAnalyzer] = None

def get_analyzer() -> StockAnalyzer:
    """분석기 싱글톤 인스턴스 반환"""
    global _analyzer_instance
    if _analyzer_instance is None:
        _analyzer_instance = StockAnalyzer()
    return _analyzer_instance
