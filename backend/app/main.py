"""
서지 메이트 (Surge Mate) - FastAPI 메인 엔트리포인트
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from loguru import logger
import sys

from .config import get_settings
from .api.routes import router as api_router
from .api.ohlc import router as ohlc_router


def create_app() -> FastAPI:
    """FastAPI 앱 팩토리"""
    
    settings = get_settings()
    
    # 로깅 설정
    logger.remove()
    logger.add(
        sys.stdout,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
        level="INFO" if not settings.debug else "DEBUG"
    )
    logger.add(
        "logs/app_{time:YYYY-MM-DD}.log",
        rotation="00:00",
        retention="30 days",
        level="DEBUG"
    )
    
    # FastAPI 앱 생성
    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        description="""
## 🚀 서지 메이트 (Surge Mate) API

**급등(Surge)을 찾아주는 친구(Mate)** - 급등주 파동 이론 기반의 주식 분석 시스템

### 주요 기능
- 📊 **제1구간 분석**: 이평선 수렴, 매집 구간 탐지
- 🚀 **제2구간 분석**: 거래량 폭발, 박스권 돌파 감지
- 🎯 **목표가 계산**: 단기/중기 목표가 및 손절가 제시
- 📡 **실시간 시그널**: 돌파, 거래량 급증 알림

### 분석 로직
1. 이평선(5/20/60일) 밀집도 분석
2. 거래량 급증(200%+) 감지
3. 볼린저밴드 상단 돌파 체크
4. 종합 점수(0-100) 산출
5. 진입 결론(Yes/No/Wait) 도출
        """,
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_tags=[
            {"name": "Stock Analysis", "description": "주식 분석 API"}
        ]
    )
    
    # CORS 설정
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # 프로덕션에서는 특정 도메인만 허용
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    # 라우터 등록
    app.include_router(api_router)
    app.include_router(ohlc_router)
    
    @app.on_event("startup")
    async def startup_event():
        logger.info(f"🚀 {settings.app_name} v{settings.app_version} 시작")
        logger.info(f"📊 분석 파라미터: 이평선 수렴 {settings.ma_convergence_threshold}%, 거래량 급증 {settings.volume_spike_multiplier}배")
    
    @app.on_event("shutdown")
    async def shutdown_event():
        logger.info("👋 서버 종료")
    
    return app


# 앱 인스턴스 생성
app = create_app()
