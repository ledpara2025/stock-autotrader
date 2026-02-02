#!/usr/bin/env python
"""
윤중사 급등주 스캐너 - CLI 버전
KOSPI/KOSDAQ 전종목을 스캔하여 급등 신호를 탐지하고 엑셀로 저장
"""

import FinanceDataReader as fdr
import pandas as pd
import numpy as np
import time
import argparse
from datetime import datetime, timedelta
from pathlib import Path
from rich.console import Console
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn
from rich.panel import Panel
from rich import print as rprint

console = Console()

# ==========================================
# 1. 설정 및 초기화 (모찌즈님의 검색식 기준값)
# ==========================================
TODAY = datetime.now().strftime('%Y-%m-%d')
START_DATE = (datetime.now() - timedelta(days=365)).strftime('%Y-%m-%d')

# [조건 설정 - 기본값]
DEFAULT_MA_CONVERGE_RATE = 5.0   # 이평선 수렴 오차범위 (5% 이내면 밀집으로 간주)
DEFAULT_VOL_MULTIPLIER = 2.0     # 평소 거래량 대비 몇 배 터졌는지 (2.0 = 200%)
DEFAULT_PRICE_CHANGE_MIN = 0.03  # 최소 상승률 (3% 이상 상승한 종목만)


def analyze_stock(code: str, name: str, config: dict) -> dict | None:
    """
    개별 종목을 분석하여 급등 조건에 맞는지 확인하는 함수
    
    제1구간: 이평선 수렴 (에너지 응축)
    제2구간: 거래량 폭발 & 상승 돌파 (에너지 분출)
    """
    try:
        # 데이터 가져오기 (fdr 사용)
        df = fdr.DataReader(code, start=START_DATE)
        
        if df is None or len(df) < 60:
            return None  # 상장한지 얼마 안 된 종목 제외

        # ---------------------------------------------------------
        # [Step 1] 이동평균선 계산 (5, 20, 60일선)
        # ---------------------------------------------------------
        df['MA5'] = df['Close'].rolling(window=5).mean()
        df['MA20'] = df['Close'].rolling(window=20).mean()
        df['MA60'] = df['Close'].rolling(window=60).mean()
        
        current = df.iloc[-1]   # 오늘 데이터
        prev = df.iloc[-2]      # 어제 데이터

        # ---------------------------------------------------------
        # [Step 2] 제1구간: 이평선 수렴 (에너지 응축) 확인
        # 어제 기준으로 이평선들이 모여있었는지 확인 (슈팅 직전 상태 체크)
        # ---------------------------------------------------------
        mas = [prev['MA5'], prev['MA20'], prev['MA60']]
        
        # NaN 체크
        if any(pd.isna(ma) for ma in mas):
            return None
            
        ma_max = max(mas)
        ma_min = min(mas)
        
        # 이평선 간의 괴리율 계산
        disparity = (ma_max - ma_min) / ma_min * 100
        
        is_converged = disparity <= config['ma_converge_rate']
        
        # ---------------------------------------------------------
        # [Step 3] 제2구간: 거래량 폭발 & 상승 돌파 (에너지 분출)
        # 오늘 거래량이 전일 대비 급증하고, 주가가 상승했는가?
        # ---------------------------------------------------------
        # 거래량 조건: 전일 거래량 대비 200% 이상 & 거래량 0이 아닐 것
        is_vol_spike = (current['Volume'] >= prev['Volume'] * config['vol_multiplier']) and (prev['Volume'] > 0)
        
        # 가격 조건: 양봉(종가>시가) & 최소 상승률 만족
        change_rate = (current['Close'] - prev['Close']) / prev['Close'] if prev['Close'] > 0 else 0
        is_price_up = (current['Close'] > current['Open']) and (change_rate >= config['price_change_min'])
        
        # ---------------------------------------------------------
        # [Step 4] 점수 계산 (부분 매칭도 저장)
        # ---------------------------------------------------------
        score = 0
        if is_converged:
            score += 40
        if is_vol_spike:
            score += 35
        if is_price_up:
            score += 25
            
        # 볼린저밴드 추가 분석
        period = 20
        df['BB_Middle'] = df['Close'].rolling(window=period).mean()
        df['BB_Std'] = df['Close'].rolling(window=period).std()
        df['BB_Upper'] = df['BB_Middle'] + (df['BB_Std'] * 2)
        
        is_above_bb = current['Close'] > current['BB_Upper'] if not pd.isna(current.get('BB_Upper', np.nan)) else False
        if is_above_bb:
            score += 10
        
        # ---------------------------------------------------------
        # [Step 5] 최종 판단
        # ---------------------------------------------------------
        if is_converged and is_vol_spike and is_price_up:
            status = '🚀 급등신호 포착!'
        elif score >= 60:
            status = '⚡ 돌파 임박'
        elif is_converged:
            status = '📊 매집 구간'
        else:
            return None  # 조건 미충족
            
        volume_increase = (current['Volume'] / prev['Volume']) * 100 if prev['Volume'] > 0 else 0
        
        return {
            '종목코드': code,
            '종목명': name,
            '현재가': int(current['Close']),
            '등락률(%)': round(change_rate * 100, 2),
            '거래량증가율(%)': round(volume_increase, 2),
            '이평선밀집도(%)': round(disparity, 2),
            '종합점수': score,
            '상태': status,
            '이평선수렴': '✓' if is_converged else '✗',
            '거래량급증': '✓' if is_vol_spike else '✗',
            '가격상승': '✓' if is_price_up else '✗',
            'BB돌파': '✓' if is_above_bb else '✗'
        }

    except Exception as e:
        return None


def run_scanner(
    market: str = 'ALL',
    limit: int | None = None,
    ma_converge_rate: float = DEFAULT_MA_CONVERGE_RATE,
    vol_multiplier: float = DEFAULT_VOL_MULTIPLIER,
    price_change_min: float = DEFAULT_PRICE_CHANGE_MIN,
    output_dir: str = '.',
    include_partial: bool = False
) -> list[dict]:
    """
    급등주 스캐너 메인 함수
    
    Args:
        market: 'KOSPI', 'KOSDAQ', 'ALL'
        limit: 스캔할 종목 수 제한 (테스트용)
        ma_converge_rate: 이평선 수렴 임계값 (%)
        vol_multiplier: 거래량 급증 배율
        price_change_min: 최소 상승률
        output_dir: 결과 저장 디렉토리
        include_partial: 부분 매칭 종목도 포함할지 여부
    """
    config = {
        'ma_converge_rate': ma_converge_rate,
        'vol_multiplier': vol_multiplier,
        'price_change_min': price_change_min
    }
    
    console.print(Panel.fit(
        f"[bold cyan]윤중사 급등주 스캐너[/bold cyan]\n"
        f"[dim]{TODAY} 실행[/dim]",
        border_style="cyan"
    ))
    
    console.print(f"\n[yellow]검색 조건:[/yellow]")
    console.print(f"  • 이평선 밀집도: [green]{ma_converge_rate}%[/green] 이내")
    console.print(f"  • 거래량 급증: [green]{vol_multiplier*100}%[/green] 이상")
    console.print(f"  • 최소 상승률: [green]{price_change_min*100}%[/green] 이상\n")
    
    # 종목 리스트 가져오기
    stocks_list = []
    
    if market in ['KOSPI', 'ALL']:
        try:
            kospi = fdr.StockListing('KOSPI')
            kospi['Market'] = 'KOSPI'
            stocks_list.append(kospi)
            console.print(f"[dim]KOSPI: {len(kospi)}개 종목 로드[/dim]")
        except Exception as e:
            console.print(f"[red]KOSPI 로드 실패: {e}[/red]")
    
    if market in ['KOSDAQ', 'ALL']:
        try:
            kosdaq = fdr.StockListing('KOSDAQ')
            kosdaq['Market'] = 'KOSDAQ'
            stocks_list.append(kosdaq)
            console.print(f"[dim]KOSDAQ: {len(kosdaq)}개 종목 로드[/dim]")
        except Exception as e:
            console.print(f"[red]KOSDAQ 로드 실패: {e}[/red]")
    
    if not stocks_list:
        console.print("[red]종목 리스트를 불러올 수 없습니다.[/red]")
        return []
    
    stocks = pd.concat(stocks_list, ignore_index=True)
    
    # 필터링: 우선주, ETF 등 제외
    stocks = stocks[stocks['Code'].str.endswith('0')]
    stocks = stocks[~stocks['Name'].str.contains('ETF|ETN|스팩|SPAC', na=False)]
    
    # 제한 적용
    if limit:
        stocks = stocks.head(limit)
    
    target_count = len(stocks)
    console.print(f"\n[bold]총 {target_count}개 종목 분석 시작...[/bold]\n")
    
    results = []
    found_count = 0
    
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(),
        TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
        console=console
    ) as progress:
        task = progress.add_task("분석 중...", total=target_count)
        
        for idx, row in stocks.iterrows():
            code = row['Code']
            name = row['Name']
            market_type = row.get('Market', '')
            
            progress.update(task, description=f"[cyan]{name}[/cyan] 분석 중...")
            
            # 분석 실행
            result = analyze_stock(code, name, config)
            
            if result:
                result['시장'] = market_type
                
                # 급등신호 포착된 경우만 출력 (또는 부분 매칭 포함 시 모두 출력)
                if '급등신호' in result['상태'] or include_partial:
                    found_count += 1
                    emoji = '🔥' if '급등' in result['상태'] else '⚡' if '임박' in result['상태'] else '📊'
                    console.print(
                        f"  {emoji} [bold green]{name}[/bold green] ({code}) | "
                        f"[yellow]{result['등락률(%)']}%[/yellow] | "
                        f"거래량 [cyan]{result['거래량증가율(%)']}%[/cyan] | "
                        f"{result['상태']}"
                    )
                    results.append(result)
            
            progress.advance(task)
    
    # ==========================================
    # 결과 저장
    # ==========================================
    console.print()
    
    if results:
        # 점수순 정렬
        results.sort(key=lambda x: x['종합점수'], reverse=True)
        
        # 결과 테이블 출력
        table = Table(title="🏆 급등 유망 종목 TOP 10")
        table.add_column("순위", style="cyan", justify="center")
        table.add_column("종목명", style="green")
        table.add_column("코드", style="dim")
        table.add_column("현재가", justify="right")
        table.add_column("등락률", justify="right")
        table.add_column("거래량↑", justify="right")
        table.add_column("점수", justify="center")
        table.add_column("상태", style="yellow")
        
        for i, r in enumerate(results[:10], 1):
            change_style = "green" if r['등락률(%)'] > 0 else "red"
            table.add_row(
                str(i),
                r['종목명'],
                r['종목코드'],
                f"{r['현재가']:,}원",
                f"[{change_style}]{r['등락률(%)']}%[/{change_style}]",
                f"{r['거래량증가율(%)']}%",
                str(r['종합점수']),
                r['상태']
            )
        
        console.print(table)
        
        # 엑셀 저장
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        file_name = output_path / f"급등주_포착_{datetime.now().strftime('%Y%m%d_%H%M')}.xlsx"
        df_result = pd.DataFrame(results)
        
        # 컬럼 순서 정리
        columns_order = ['시장', '종목코드', '종목명', '현재가', '등락률(%)', 
                        '거래량증가율(%)', '이평선밀집도(%)', '종합점수', '상태',
                        '이평선수렴', '거래량급증', '가격상승', 'BB돌파']
        df_result = df_result[[c for c in columns_order if c in df_result.columns]]
        
        df_result.to_excel(file_name, index=False)
        
        console.print(f"\n[bold green]✅ 완료![/bold green] 총 [cyan]{len(results)}[/cyan]개 유망 종목 발견")
        console.print(f"[dim]결과 저장: {file_name}[/dim]")
    else:
        console.print("[yellow]검색 조건에 맞는 종목이 없습니다. 조건을 조금 완화해보세요.[/yellow]")
    
    return results


def main():
    parser = argparse.ArgumentParser(
        description='윤중사 급등주 스캐너 - KOSPI/KOSDAQ 전종목 급등 신호 탐지',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
예시:
  python scanner.py                    # 전체 시장 스캔
  python scanner.py --market KOSDAQ    # KOSDAQ만 스캔
  python scanner.py --limit 100        # 테스트: 100개 종목만
  python scanner.py --partial          # 부분 매칭 포함
        """
    )
    
    parser.add_argument('--market', choices=['KOSPI', 'KOSDAQ', 'ALL'], 
                        default='ALL', help='스캔할 시장 (기본: ALL)')
    parser.add_argument('--limit', type=int, default=None,
                        help='스캔할 종목 수 제한 (테스트용)')
    parser.add_argument('--ma-rate', type=float, default=DEFAULT_MA_CONVERGE_RATE,
                        help=f'이평선 수렴 임계값 %% (기본: {DEFAULT_MA_CONVERGE_RATE})')
    parser.add_argument('--vol-mult', type=float, default=DEFAULT_VOL_MULTIPLIER,
                        help=f'거래량 급증 배율 (기본: {DEFAULT_VOL_MULTIPLIER})')
    parser.add_argument('--min-change', type=float, default=DEFAULT_PRICE_CHANGE_MIN,
                        help=f'최소 상승률 (기본: {DEFAULT_PRICE_CHANGE_MIN})')
    parser.add_argument('--output', type=str, default='./data',
                        help='결과 저장 디렉토리 (기본: ./data)')
    parser.add_argument('--partial', action='store_true',
                        help='부분 매칭(매집 구간 등)도 결과에 포함')
    
    args = parser.parse_args()
    
    run_scanner(
        market=args.market,
        limit=args.limit,
        ma_converge_rate=args.ma_rate,
        vol_multiplier=args.vol_mult,
        price_change_min=args.min_change,
        output_dir=args.output,
        include_partial=args.partial
    )


if __name__ == "__main__":
    main()
