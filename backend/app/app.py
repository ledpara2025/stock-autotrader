"""
윤중사 차트 시스템 - 안티그래비티 시각화 V2
New Design with Logo & Dark Theme
"""

import streamlit as st
import FinanceDataReader as fdr
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import os
import json
from datetime import datetime, timedelta
from pathlib import Path
import base64

# ==========================================
# 0. 설정 및 리소스
# ==========================================
st.set_page_config(
    page_title="서지 메이트 (Surge Mate)", 
    page_icon="🦅", 
    layout="wide",
    initial_sidebar_state="expanded"
)

# 폴더 설정
BASE_DIR = Path(__file__).parent
CHART_DIR = BASE_DIR / 'chart_images'
DATA_DIR = BASE_DIR / 'data'
ASSETS_DIR = BASE_DIR / 'assets'

CHART_DIR.mkdir(exist_ok=True)
DATA_DIR.mkdir(exist_ok=True)
ASSETS_DIR.mkdir(exist_ok=True)

# 저장 파일 경로
WATCHLIST_FILE = DATA_DIR / 'watchlist.json'
THEME_FILE = DATA_DIR / 'themes.json'

# 로고 이미지 로드 함수
def get_image_base64(image_path):
    with open(image_path, "rb") as img_file:
        return base64.b64encode(img_file.read()).decode('utf-8')

# ==========================================
# 1. 디자인 및 스타일 (CSS)
# ==========================================
def apply_custom_style():
    st.markdown("""
<style>
    /* 폰트 및 기본 설정 */
    @import url('https://cdn.jsdelivr.net/gh/orioncactus/pretendard/dist/web/static/pretendard.css');
    
    html, body, [class*="css"] {
        font-family: 'Pretendard', sans-serif;
        background-color: #0E1117;
        color: #FAFAFA;
    }
    
    /* 사이드바 스타일링 */
    [data-testid="stSidebar"] {
        background-color: #161B22;
        border-right: 1px solid #30363D;
    }
    
    /* 헤더 스타일링 */
    .main-header {
        display: flex;
        align-items: center;
        padding: 20px;
        background: linear-gradient(135deg, #1F2937 0%, #111827 100%);
        border-radius: 16px;
        margin-bottom: 25px;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.5);
        border: 1px solid #374151;
    }
    .main-header img {
        width: 180px;
        height: 180px;
        border-radius: 12%;
        margin-right: 25px;
        border: 2px solid rgba(255,255,255,0.1);
        box-shadow: 0 0 15px rgba(50, 150, 255, 0.3);
    }
    .header-text h1 {
        margin: 0;
        font-size: 2.2rem;
        font-weight: 800;
        background: linear-gradient(90deg, #60A5FA, #34D399);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    .header-text p {
        margin: 5px 0 0 0;
        font-size: 1.1rem;
        color: #9CA3AF;
    }

    /* 카드 스타일 (Stock Card) */
    .stock-card {
        background: rgba(30, 41, 59, 0.7);
        border-radius: 12px;
        padding: 16px;
        margin-bottom: 12px;
        border: 1px solid rgba(255,255,255,0.05);
        transition: transform 0.2s, box-shadow 0.2s;
        backdrop-filter: blur(10px);
    }
    .stock-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.5);
        border-color: rgba(255,255,255,0.1);
    }
    
    /* 카테고리별 테두리 및 뱃지 색상 */
    .cat-전조증상 { border-left: 4px solid #FFD700; }
    .cat-1차시세포착 { border-left: 4px solid #FF9900; }
    .cat-2차시세포착 { border-left: 4px solid #33CC66; }
    .cat-급등임박 { border-left: 4px solid #FF3333; }
    
    .badge {
        display: inline-block;
        padding: 4px 12px;
        border-radius: 9999px;
        font-size: 0.85rem;
        font-weight: 600;
        margin-right: 8px;
    }
    .badge-yellow { background: rgba(255, 215, 0, 0.15); color: #FFD700; border: 1px solid rgba(255, 215, 0, 0.3); }
    .badge-orange { background: rgba(255, 153, 0, 0.15); color: #FF9900; border: 1px solid rgba(255, 153, 0, 0.3); }
    .badge-green { background: rgba(51, 204, 102, 0.15); color: #33CC66; border: 1px solid rgba(51, 204, 102, 0.3); }
    .badge-red { background: rgba(255, 51, 51, 0.15); color: #FF3333; border: 1px solid rgba(255, 51, 51, 0.3); box-shadow: 0 0 10px rgba(255, 51, 51, 0.2); }

    /* 추천종목 카드 */
    .recommend-card-container {
        background: #1F2937;
        border-radius: 16px;
        padding: 20px;
        margin-bottom: 20px;
        border: 1px solid #374151;
        box-shadow: 0 4px 6px rgba(0,0,0,0.3);
    }
    
    /* 급등 카드 */
    .surge-card {
        background: linear-gradient(135deg, rgba(239, 68, 68, 0.1) 0%, rgba(185, 28, 28, 0.2) 100%);
        border: 1px solid rgba(239, 68, 68, 0.3);
        border-radius: 12px;
        padding: 16px;
        margin-bottom: 12px;
        color: white;
    }
    
    /* 버튼 스타일 오버라이드 */
    .stButton > button {
        border-radius: 8px;
        font-weight: 600;
        transition: all 0.2s;
    }
    .stButton > button:hover {
        transform: scale(1.02);
    }

    /* 탭 스타일 */
    .stTabs [data-baseweb="tab-list"] {
        gap: 20px;
    }
    .stTabs [data-baseweb="tab"] {
        background-color: transparent;
        border-radius: 4px;
        color: #9CA3AF;
        padding-bottom: 10px;
    }
    .stTabs [aria-selected="true"] {
        color: #60A5FA;
        border-bottom-color: #60A5FA;
    }
    
    /* 알림 박스 */
    .info-box {
        background-color: rgba(59, 130, 246, 0.1);
        border: 1px solid rgba(59, 130, 246, 0.3);
        border-radius: 8px;
        padding: 12px;
        color: #93C5FD;
        font-size: 0.9rem;
    }
</style>
    """, unsafe_allow_html=True)

# ==========================================
# 2. 데이터 처리 함수
# ==========================================
def load_json(file_path, default):
    if Path(file_path).exists():
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    return default

def save_json(file_path, data):
    with open(file_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def load_watchlist():
    return load_json(WATCHLIST_FILE, {
        '전조증상': [], '1차시세포착': [], '2차시세포착': [], '급등임박': []
    })

def save_watchlist(watchlist):
    save_json(WATCHLIST_FILE, watchlist)

def add_to_watchlist(category, stock_info):
    watchlist = load_watchlist()
    if category not in watchlist: watchlist[category] = []
    
    # 중복 체크
    for s in watchlist[category]:
        if s['code'] == stock_info['code']:
            return False
            
    stock_info['added_at'] = datetime.now().strftime('%Y-%m-%d %H:%M')
    watchlist[category].append(stock_info)
    save_watchlist(watchlist)
    return True

def remove_from_watchlist(category, code):
    watchlist = load_watchlist()
    if category in watchlist:
        watchlist[category] = [s for s in watchlist[category] if s['code'] != code]
        save_watchlist(watchlist)

def load_themes():
    return load_json(THEME_FILE, {})

def save_themes(themes):
    save_json(THEME_FILE, themes)

# ==========================================
# 3. 핵심 엔진 (AntigravityEngine)
# ==========================================
class AntigravityEngine:
    SIGNAL_COLORS = {
        '전조증상': '#FFD700', '1차시세포착': '#FF9900',
        '2차시세포착': '#33CC66', '급등임박': '#FF3333',
        '매도(탈출)': '#3366FF', '관망': '#6B7280'
    }
    
    def calculate_secret_indicators(self, df):
        if len(df) < 120: return df
        df['Yellow'] = df['Close'].ewm(span=2).mean()
        df['Purple'] = df['Close'].ewm(span=5).mean()
        df['Orange'] = df['Close'].ewm(span=20).mean()
        df['Blue'] = df['Close'].ewm(span=45).mean()
        df['Green'] = df['Close'].ewm(span=60).mean()
        df['Black'] = df['Close'].ewm(span=120).mean()
        return df

    def resample_data(self, df, period='D'):
        if period == 'D': return df
        rule = {'W': 'W', 'M': 'M'}.get(period, 'D')
        return df.resample(rule).agg({
            'Open': 'first', 'High': 'max', 'Low': 'min', 'Close': 'last', 'Volume': 'sum'
        }).dropna()

    def analyze_signal_4stage(self, df):
        if len(df) < 5 or 'Yellow' not in df.columns:
            return '관망', self.SIGNAL_COLORS['관망'], '데이터 부족'
        
        curr, prev = df.iloc[-1], df.iloc[-2]
        vol_spike = curr['Volume'] > prev['Volume'] * 2 if prev['Volume'] > 0 else False
        price_up = (curr['Close'] > curr['Open']) and ((curr['Close'] - prev['Close']) / prev['Close'] > 0.03)
        full_align = curr['Yellow'] > curr['Purple'] > curr['Orange'] > curr['Blue'] > curr['Green'] > curr['Black']
        
        if (prev['Yellow'] >= prev['Purple']) and (curr['Yellow'] < curr['Purple']):
            return '매도(탈출)', self.SIGNAL_COLORS['매도(탈출)'], '🚨 데드크로스 발생!'
        if full_align and vol_spike and price_up:
            return '급등임박', self.SIGNAL_COLORS['급등임박'], '🔥 거래량 폭발 + 완전 정배열 완성!'
        if curr['Yellow'] > curr['Blue'] and curr['Purple'] > curr['Blue'] and curr['Orange'] > curr['Blue']:
            if curr['Yellow'] > curr['Purple'] > curr['Orange']:
                return '2차시세포착', self.SIGNAL_COLORS['2차시세포착'], '🟢 2차 시세 랠리 시작'
        if (prev['Yellow'] <= prev['Orange']) and (curr['Yellow'] > curr['Orange']):
            return '1차시세포착', self.SIGNAL_COLORS['1차시세포착'], '🟠 세력선(20일) 돌파! 1차 시세 포착'
        if curr['Yellow'] > curr['Orange'] and curr['Yellow'] > curr['Purple']:
            return '1차시세포착', self.SIGNAL_COLORS['1차시세포착'], '🟠 1차 시세 진행 중'
        if (prev['Yellow'] <= prev['Purple']) and (curr['Yellow'] > curr['Purple']):
            return '전조증상', self.SIGNAL_COLORS['전조증상'], '🟡 급등선(2일) > 생명선(5일) 골든크로스'
        if curr['Yellow'] > curr['Purple']:
            return '전조증상', self.SIGNAL_COLORS['전조증상'], '🟡 전조증상 유지 중'
        return '관망', self.SIGNAL_COLORS['관망'], '특이사항 없음'

    def create_mini_chart(self, df, width=150, height=80):
        if len(df) == 0: return go.Figure()
        fig = go.Figure()
        increasing = df['Close'] >= df['Open']
        colors = ['#EF4444' if x else '#3B82F6' for x in increasing]
        
        fig.add_trace(go.Candlestick(
            x=list(range(len(df))), open=df['Open'], high=df['High'], 
            low=df['Low'], close=df['Close'], 
            increasing_line_color='#EF4444', decreasing_line_color='#3B82F6',
            increasing_fillcolor='#EF4444', decreasing_fillcolor='#3B82F6'
        ))
        fig.update_layout(
            width=width, height=height, margin=dict(l=0,r=0,t=0,b=0),
            paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
            xaxis=dict(visible=False), yaxis=dict(visible=False),
            showlegend=False, xaxis_rangeslider_visible=False
        )
        return fig

    def create_interactive_chart(self, df, name, code, show_indicators=True, show_volume=True):
        row_heights = [0.85, 0.15] if show_volume else [1.0]
        rows = 2 if show_volume else 1
        
        fig = make_subplots(rows=rows, cols=1, shared_xaxes=True, 
                           vertical_spacing=0.03, row_heights=row_heights)
        
        # 캔들
        fig.add_trace(go.Candlestick(
            x=df.index, open=df['Open'], high=df['High'], low=df['Low'], close=df['Close'],
            name='<span style="color:white">캔들</span>', increasing_line_color='#FF3333', decreasing_line_color='#3366FF',
            increasing_fillcolor='rgba(255, 51, 51, 0.3)', decreasing_fillcolor='rgba(51, 102, 255, 0.3)'
        ), row=1, col=1)
        
        if show_indicators:
            colors = {'Yellow': ('#FFD700', '<span style="color:#FFD700">2일선</span>', 2),
                     'Purple': ('#C084FC', '<span style="color:#C084FC">5일선</span>', 2),
                     'Orange': ('#FFA500', '<span style="color:#FFA500">20일선</span>', 3),
                     'Blue': ('#3B82F6', '<span style="color:#3B82F6">45일선</span>', 1.5),
                     'Green': ('#4ADE80', '<span style="color:#4ADE80">60일선</span>', 1.5),
                     'Black': ('#9CA3AF', '<span style="color:#9CA3AF">120일선</span>', 1.5)}
            for col, (color, label, width) in colors.items():
                if col in df.columns:
                    fig.add_trace(go.Scatter(x=df.index, y=df[col], mode='lines', name=label,
                                            line=dict(color=color, width=width)), row=1, col=1)
        
        if show_volume:
            # 거래량 (매수/매도 분리)
            vol_up = df[df['Close'] >= df['Open']]
            vol_down = df[df['Close'] < df['Open']]
            
            fig.add_trace(go.Bar(x=vol_up.index, y=vol_up['Volume'], 
                                name='<span style="color:#FF3333">매수거래량</span>', 
                                marker_color='#FF3333', opacity=0.8), row=2, col=1)
            
            fig.add_trace(go.Bar(x=vol_down.index, y=vol_down['Volume'], 
                                name='<span style="color:#3366FF">매도거래량</span>', 
                                marker_color='#3366FF', opacity=0.8), row=2, col=1)
        
        fig.update_layout(
            title=dict(text=f"📊 {name} ({code})", font=dict(size=24, color='white', family="Pretendard")),
            template='plotly_dark', paper_bgcolor='#161B22', plot_bgcolor='#0D1117',
            height=700, margin=dict(l=60,r=60,t=80,b=60),
            legend=dict(orientation="h", y=1.02, x=0.5, xanchor="center", font=dict(size=14)),
            xaxis_rangeslider_visible=False, hovermode='x unified',
            dragmode='pan'
        )
        fig.update_xaxes(showgrid=True, gridcolor='rgba(255,255,255,0.05)', row=1)
        fig.update_yaxes(showgrid=True, gridcolor='rgba(255,255,255,0.05)', tickformat=',', row=1)
        if show_volume:
            fig.update_yaxes(showgrid=False, tickformat='.2s', row=2)
            
        return fig

    def get_surge_stocks(self, min_change=10):
        # ... (이전과 동일, 에러 처리 강화)
        results = []
        try:
            # 빠른 응답을 위해 상위 100개씩만 (데모용)
            kosdaq = fdr.StockListing("KOSDAQ").head(100) 
            kospi = fdr.StockListing("KOSPI").head(100)
            stocks = pd.concat([kosdaq, kospi], ignore_index=True)
            
            for _, row in stocks.iterrows():
                try:
                    df = fdr.DataReader(row['Code'], start=(datetime.now() - timedelta(days=5)).strftime('%Y-%m-%d'))
                    if len(df) < 2: continue
                    curr, prev = df.iloc[-1], df.iloc[-2]
                    change = ((curr['Close'] - prev['Close']) / prev['Close']) * 100
                    if change >= min_change:
                        results.append({
                            'code': row['Code'], 'name': row['Name'],
                            'price': int(curr['Close']), 'change': round(change, 2),
                            'volume': int(curr['Volume'])
                        })
                except: continue
            results.sort(key=lambda x: x['change'], reverse=True)
        except: pass
        return results[:20]

    def get_recommended_stocks(self, limit=10):
        # ... (이전과 동일)
        results = []
        try:
            kosdaq = fdr.StockListing("KOSDAQ").head(200) # 200개로 제한
            for _, row in kosdaq.iterrows():
                try:
                    df = fdr.DataReader(row['Code'], start='2024-06-01')
                    if len(df) < 120: continue
                    df = self.calculate_secret_indicators(df)
                    status, color, msg = self.analyze_signal_4stage(df)
                    
                    if status in ['1차시세포착', '2차시세포착', '급등임박']:
                        curr = df.iloc[-1]
                        target = int(curr['Purple']) if 'Purple' in df.columns else int(curr['Close'] * 0.97)
                        results.append({
                            'code': row['Code'], 'name': row['Name'],
                            'price': int(curr['Close']), 'target': target,
                            'signal': status, 'msg': msg, 'color': color,
                            'detected': datetime.now().strftime('%m/%d'),
                            'upside': round(((curr['Close'] / target) - 1) * 100, 1)
                        })
                        if len(results) >= limit: break
                except: continue
        except: pass
        return results

# ==========================================
# 4. UI 렌더링
# ==========================================
apply_custom_style()
engine = AntigravityEngine()

# --- 사이드바 ---
with st.sidebar:
    # 로고 표시
    logo_path = ASSETS_DIR / 'logo.jpg'
    if logo_path.exists():
        st.image(str(logo_path), use_container_width=True)
    else:
        st.title("🦅 안티그래비티")

    st.markdown("### 👑 VIP 전용 시스템")
    
    # 메뉴 선택
    menu_options = {
        "🔍 차트 정밀 분석": "detailed_analysis",
        "📡 전 종목 스캐너": "scanner",
        "⭐ 관심종목 보관함": "watchlist",
        "🔥 급등/추천": "surge",
        "📋 추천테마 위키": "themes"
    }
    
    # 세션 기반 메뉴 전환
    if 'selected_stock' in st.session_state and st.session_state.selected_stock:
        default_index = 0
    else:
        default_index = 0
        
    selected_label = st.radio("메뉴 선택", list(menu_options.keys()), index=default_index, key="main_menu_radio")
    
    # 세션 상태로 메뉴 오버라이드 (차트 이동 시)
    if 'selected_stock' in st.session_state and st.session_state.selected_stock:
        menu = "detailed_analysis"
    else:
        menu = menu_options[selected_label]

    st.markdown("---")
    st.info("""
    **투자 5대 철칙**
    1. <span style='color:#FFD700'>2일선</span> <span style='color:#C084FC'>5일선</span> 골든크로스 매수포착
    2. <span style='color:#FFA500'>20일선</span>을 뚫으면 시세 Start
    3. <span style='color:#4ADE80'>60일선</span> 1차 목표
    4. <span style='color:#9CA3AF'>120선</span> 2차 목표
    5. <span style='color:#EF4444'>급등신호</span>를 신뢰하라
    """)

# --- 메인 헤더 ---
col_logo, col_title, col_actions = st.columns([1.5, 6, 2.5])
with col_title:
    # 로고 파일을 읽어서 base64로 변환하여 HTML에 임베딩
    logo_path = ASSETS_DIR / 'logo.jpg'
    if logo_path.exists():
        img_b64 = get_image_base64(logo_path)
        img_html = f'<img src="data:image/jpeg;base64,{img_b64}">'
    else:
        img_html = '<div style="width:100px;height:100px;background:#333;border-radius:12px;"></div>'

    st.markdown(f"""
    <div class="main-header">
        {img_html}
        <div class="header-text">
            <h1>서지 메이트 (Surge Mate)</h1>
            <p style="font-size: 0.9rem; color: #AAA;">급등(Surge)을 찾아주는 친구(Mate) 내 주식파트너</p>
        </div>
    </div>
    """, unsafe_allow_html=True)

with col_actions:
    st.markdown("<br>", unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    with c1:
        if st.button("🔄 시스템 재부팅", use_container_width=True):
            st.cache_data.clear()
            st.rerun()
    with c2:
        if st.button("🚪 로그아웃", use_container_width=True):
            st.markdown("<script>window.close();</script>", unsafe_allow_html=True)
            st.info("탭을 닫아주세요.")


# --- 메인 콘텐츠 ---

if menu == "detailed_analysis":
    st.markdown("## 🔍 차트 정밀 분석")
    
    # 세션에서 종목 정보 가져오기
    stock_data = st.session_state.get('selected_stock', {'code': '005930', 'name': '삼성전자'})
    
    # 입력 폼
    with st.container():
        c1, c2, c3, c4 = st.columns([2, 3, 2, 2])
        with c1:
            code = st.text_input("Code", stock_data['code'])
        with c2:
            name = st.text_input("Name", stock_data['name'])
        with c3:
            period = st.selectbox("Type", ["일봉", "주봉", "월봉"])
        with c4:
            days = st.selectbox("Period", ["6개월", "1년", "2년", "3개월"])
        
    start_date = (datetime.now() - timedelta(days={'3개월':90,'6개월':180,'1년':365,'2년':730}[days])).strftime('%Y-%m-%d')
    p_map = {'일봉':'D', '주봉':'W', '월봉':'M'}
    
    # 실행
    df = fdr.DataReader(code, start=start_date)
    if df is not None and len(df) > 10:
        df = engine.resample_data(df, p_map[period])
        df = engine.calculate_secret_indicators(df)
        status, color, msg = engine.analyze_signal_4stage(df)
        
        # 신호 카드
        st.markdown(f"""
        <div style="background: linear-gradient(90deg, {color}22, transparent); border-left: 6px solid {color}; padding: 20px; border-radius: 8px; margin: 20px 0;">
            <h2 style="color:{color}; margin:0; display:flex; align-items:center; gap:10px;">
                {status} <span style="font-size:1rem; color:#aaa; font-weight:normal;">({msg})</span>
            </h2>
        </div>
        """, unsafe_allow_html=True)
        
        # 액션 버튼
        c1, c2, c3 = st.columns([1, 1, 4])
        with c1:
            if st.button("⭐ 관심종목 추가", type="primary", use_container_width=True):
                if add_to_watchlist(status, {'code': code, 'name': name, 'price': int(df.iloc[-1]['Close'])}):
                    st.toast(f"✅ {name} 추가 완료!")
                else:
                    st.toast("⚠️ 이미 존재합니다.")
        with c2:
            if st.button("🔄 새로고침", use_container_width=True):
                st.rerun()
                
        # 차트
        fig = engine.create_interactive_chart(df, name, code, True, True)
        st.plotly_chart(fig, use_container_width=True, config={'scrollZoom': True})
        
        # 하단 정보
        curr = df.iloc[-1]
        prev = df.iloc[-2]
        chg = curr['Close'] - prev['Close']
        pct = (chg / prev['Close']) * 100
        color_txt = "#EF4444" if chg > 0 else "#3B82F6" if chg < 0 else "#9CA3AF"
        
        st.markdown(f"""
        <div style="display:flex; justify-content:space-around; background:#1F2937; padding:20px; border-radius:12px; margin-top:20px;">
            <div style="text-align:center;">
                <div style="color:#9CA3AF; font-size:0.9rem;">현재가</div>
                <div style="font-size:1.8rem; font-weight:bold; color:{color_txt};">{int(curr['Close']):,}원</div>
            </div>
            <div style="text-align:center;">
                <div style="color:#9CA3AF; font-size:0.9rem;">등락률</div>
                <div style="font-size:1.8rem; font-weight:bold; color:{color_txt};">{chg:+,} ({pct:+.2f}%)</div>
            </div>
            <div style="text-align:center;">
                <div style="color:#9CA3AF; font-size:0.9rem;">거래량</div>
                <div style="font-size:1.8rem; font-weight:bold; color:#FAFAFA;">{int(curr['Volume']):,}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        # 차트 로드 후 세션 상태의 임시 종목 정보는 초기화 (계속 유지되면 메뉴 이동 안됨)
        if 'selected_stock' in st.session_state and st.session_state.selected_stock:
             if st.session_state.selected_stock['code'] == code:
                 st.session_state.selected_stock = None


elif menu == "scanner":
    st.markdown("## 📡 전 종목 실시간 스캐너")
    
    col1, col2, col3, col4 = st.columns([2, 2, 4, 2])
    with col1:
        market = st.selectbox("시장", ["ALL (전체)", "KOSDAQ", "KOSPI"])
    with col2:
        limit_cnt = st.selectbox("검색 수", [50, 100, 200, 500])
    with col3:
        filters = st.multiselect("신호 필터", ['전조증상', '1차시세포착', '2차시세포착', '급등임박'],
                               default=['1차시세포착', '2차시세포착','급등임박'])
    with col4:
        start_scan = st.button("🚀 스캔 시작", type="primary", use_container_width=True)
        
    if start_scan:
        with st.status("🔍 시장 전수 조사 중...", expanded=True) as status:
            if market == "ALL (전체)":
                stocks = pd.concat([fdr.StockListing("KOSDAQ"), fdr.StockListing("KOSPI")]).head(limit_cnt)
            else:
                stocks = fdr.StockListing(market).head(limit_cnt)
            
            results = {k: [] for k in filters}
            bar = st.progress(0)
            
            for i, (_, row) in enumerate(stocks.iterrows()):
                bar.progress((i+1)/len(stocks))
                try:
                    df = fdr.DataReader(row['Code'], start='2024-06-01')
                    if len(df) < 120: continue
                    df = engine.calculate_secret_indicators(df)
                    sig, _, msg = engine.analyze_signal_4stage(df)
                    if sig in filters:
                        results[sig].append({
                            'code': row['Code'], 'name': row['Name'], 
                            'price': int(df.iloc[-1]['Close']), 'msg': msg
                        })
                except: continue
            
            st.session_state.scan_results = results
            status.update(label="✅ 스캔 완료!", state="complete", expanded=False)
            
    # 결과 표시
    if 'scan_results' in st.session_state:
        results = st.session_state.scan_results
        
        st.markdown("### 📊 검색 결과")
        cols = st.columns(len(results))
        
        for i, (cat, items) in enumerate(results.items()):
            if items:
                st.subheader(f"{cat} ({len(items)})")
                for j, s in enumerate(items):
                    with st.container():
                        c1, c2 = st.columns([4, 1])
                        with c1:
                            st.markdown(f"""
                            <div class="stock-card cat-{cat}">
                                <div style="font-weight:bold; font-size:1.1rem;">{s['name']} <span style="font-size:0.8rem; color:#aaa;">{s['code']}</span></div>
                                <div style="display:flex; justify-content:space-between; margin-top:5px;">
                                    <span style="color:#ddd;">{s['price']:,}원</span>
                                    <span style="font-size:0.8rem; color:#aaa;">{s['msg']}</span>
                                </div>
                            </div>
                            """, unsafe_allow_html=True)
                        with c2:
                            if st.button("📊", key=f"s_{cat}_{s['code']}_{j}"):
                                st.session_state.selected_stock = {'code': s['code'], 'name': s['name']}
                                st.rerun()


elif menu == "watchlist":
    st.markdown("## ⭐ 관심종목 보관함")
    watchlist = load_watchlist()
    
    tabs = st.tabs([f"🟡 전조증상 ({len(watchlist['전조증상'])})", 
                    f"🟠 1차시세 ({len(watchlist['1차시세포착'])})", 
                    f"🟢 2차시세 ({len(watchlist['2차시세포착'])})", 
                    f"🔴 급등임박 ({len(watchlist['급등임박'])})"])
    
    cats = ['전조증상', '1차시세포착', '2차시세포착', '급등임박']
    
    for tab, cat in zip(tabs, cats):
        with tab:
            stocks = watchlist.get(cat, [])
            if not stocks:
                st.info("보관된 종목이 없습니다.")
            else:
                for i, s in enumerate(stocks):
                    c1, c2, c3 = st.columns([6, 1, 1])
                    with c1:
                        st.markdown(f"""
                        <div class="stock-card cat-{cat}">
                            <div style="font-size:1.2rem; font-weight:bold;">{s['name']} <span style="color:#888; font-size:0.9rem;">{s['code']}</span></div>
                            <div style="color:#aaa; font-size:0.9rem;">저장가격: {s.get('price', 0):,}원 | {s.get('added_at','')}</div>
                        </div>
                        """, unsafe_allow_html=True)
                    with c2:
                        if st.button("📊", key=f"w_v_{cat}_{i}", help="차트 보기"):
                            st.session_state.selected_stock = {'code': s['code'], 'name': s['name']}
                            st.rerun()
                    with c3:
                        if st.button("🗑️", key=f"w_d_{cat}_{i}", help="삭제"):
                            remove_from_watchlist(cat, s['code'])
                            st.rerun()


elif menu == "surge":
    tab1, tab2 = st.tabs(["📈 오늘의 추천종목", "🚀 실시간 급등주"])
    
    with tab1:
        st.markdown("""
        <div class="info-box">
             💡 <b>오늘의 추천종목</b>은 장 시작 전 분석된 <b>세력 포착 종목</b> 10선을 엄선하여 제공합니다.
             모든 투자의 책임은 본인에게 있습니다.
        </div>
        <br>
        """, unsafe_allow_html=True)
        
        if st.button("🎲 추천 종목 생성 (AI 분석)", type="primary"):
            with st.spinner("AI 엔진이 시장을 정밀 분석 중입니다..."):
                recs = engine.get_recommended_stocks(10)
                st.session_state.recs = recs
        
        if 'recs' in st.session_state:
            for i, stock in enumerate(st.session_state.recs):
                # 카드 컨테이너
                with st.container():
                    col1, col2 = st.columns([1.5, 3.5])
                    with col1:
                        try:
                            df = fdr.DataReader(stock['code'], start=(datetime.now()-timedelta(days=40)).strftime('%Y-%m-%d'))
                            fig = engine.create_mini_chart(df.tail(20), width=250, height=120)
                            st.plotly_chart(fig, use_container_width=True, config={'displayModeBar': False})
                        except:
                            st.markdown("📉 No Data")
                    
                    with col2:
                        badge_cls = {'전조증상':'badge-yellow','1차시세포착':'badge-orange','2차시세포착':'badge-green','급등임박':'badge-red'}.get(stock['signal'],'')
                        
                        st.markdown(f"""
                        <div style="background:#1F2937; padding:15px; border-radius:12px; height:100%;">
                            <div style="display:flex; justify-content:space-between; align-items:start;">
                                <div>
                                    <span class="badge {badge_cls}">{stock['signal']}</span>
                                    <h3 style="margin:5px 0; color:white;">{stock['name']} <span style="font-size:0.8rem; color:#aaa;">{stock['code']}</span></h3>
                                </div>
                                <div style="text-align:right;">
                                    <div style="color:#EF4444; font-weight:bold; font-size:1.1rem;">목표 {stock['target']:,}원</div>
                                    <div style="color:#aaa; font-size:0.8rem;">현재 {stock['price']:,}원</div>
                                </div>
                            </div>
                            <div style="margin-top:10px; color:#bbb; font-size:0.9rem;">{stock['msg']}</div>
                        </div>
                        """, unsafe_allow_html=True)
                        
                        b1, b2 = st.columns([1, 1])
                        with b1:
                            if st.button("📊 차트분석", key=f"r_v_{i}", use_container_width=True):
                                st.session_state.selected_stock = {'code': stock['code'], 'name': stock['name']}
                                st.rerun()
                        with b2:
                            if st.button("⭐ 보관함 저장", key=f"r_s_{i}", use_container_width=True):
                                add_to_watchlist(stock['signal'], stock)
                                st.toast("저장 완료!")
                st.markdown("---")

    with tab2:
        st.markdown("### 🚀 실시간 급등 (10% 이상)")
        if st.button("⚡ 상한가/급등주 검색"):
            surges = engine.get_surge_stocks()
            st.session_state.surges = surges
            
        if 'surges' in st.session_state:
            cols = st.columns(3)
            for i, s in enumerate(st.session_state.surges):
                with cols[i % 3]:
                    st.markdown(f"""
                    <div class="surge-card">
                        <div style="font-size:1.1rem; font-weight:bold;">{s['name']}</div>
                        <div style="font-size:2rem; font-weight:800;">+{s['change']}%</div>
                        <div>현재가: {s['price']:,}원</div>
                        <div style="font-size:0.8rem; opacity:0.8;">거래량: {s['volume']:,}</div>
                    </div>
                    """, unsafe_allow_html=True)
                    if st.button("분석", key=f"s_v_{i}", use_container_width=True):
                        st.session_state.selected_stock = {'code': s['code'], 'name': s['name']}
                        st.rerun()

elif menu == "themes":
    st.markdown("## 📋 추천테마 위키")
    
    with st.expander("📤 테마 파일 업로드 (Excel/CSV)", expanded=True):
        up = st.file_uploader("파일을 드래그하여 업로드하세요", type=['xlsx', 'csv'])
        if up:
            try:
                df = pd.read_csv(up) if up.name.endswith('.csv') else pd.read_excel(up)
                st.dataframe(df)
            except: st.error("파일 로드 실패")
    
    st.info("구현 예정 기능입니다.")