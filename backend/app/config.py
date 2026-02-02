"""
윤중사 주식 자동매매 앱 - 설정 관리
"""

from pydantic_settings import BaseSettings
from typing import Optional
from functools import lru_cache


class Settings(BaseSettings):
    """애플리케이션 설정"""
    
    # 앱 기본 설정
    app_name: str = "서지 메이트 (Surge Mate)"
    app_version: str = "1.0.0"
    debug: bool = True
    
    # API 서버 설정
    host: str = "0.0.0.0"
    port: int = 8000
    
    # 분석 파라미터
    ma_convergence_threshold: float = 5.0  # 이평선 수렴 임계값 (%)
    volume_spike_multiplier: float = 2.0   # 거래량 급증 배율
    min_price_change: float = 3.0          # 최소 가격 변동률 (%)
    bollinger_period: int = 20             # 볼린저밴드 기간
    bollinger_std: float = 2.0             # 볼린저밴드 표준편차
    
    # 스크리닝 설정
    min_score: int = 70                    # 최소 추천 점수
    top_picks_limit: int = 10              # TOP 추천 종목 수
    scan_interval_minutes: int = 30        # 스캔 주기 (분)
    
    # 텔레그램 알림 (선택)
    telegram_bot_token: Optional[str] = None
    telegram_chat_id: Optional[str] = None
    
    # 데이터베이스
    database_url: str = "sqlite+aiosqlite:///./data/stocks.db"
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache()
def get_settings() -> Settings:
    """설정 싱글톤 인스턴스 반환"""
    return Settings()
