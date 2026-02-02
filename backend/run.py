#!/usr/bin/env python
"""
윤중사 주식 자동매매 앱 - 서버 실행 스크립트
"""

import uvicorn
from app.config import get_settings


def main():
    """서버 실행"""
    settings = get_settings()
    
    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
        log_level="info" if not settings.debug else "debug"
    )


if __name__ == "__main__":
    main()
