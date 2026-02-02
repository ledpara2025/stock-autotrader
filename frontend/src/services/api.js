import axios from 'axios';

const API_BASE = '/api';

const api = axios.create({
    baseURL: API_BASE,
    timeout: 60000, // 스캔에 시간이 걸릴 수 있음
});

/**
 * 개별 종목 분석
 */
export async function analyzeStock(code) {
    const response = await api.get(`/analyze/${code}`);
    return response.data;
}

/**
 * TOP 추천 종목 조회
 */
export async function getTopPicks(limit = 10, quick = true) {
    const response = await api.get('/top-picks', {
        params: { limit, quick }
    });
    return response.data;
}

/**
 * 시장 지수 조회
 */
export async function getMarketIndex() {
    const response = await api.get('/market-index');
    return response.data;
}

/**
 * 실시간 시그널 조회
 */
export async function getSignals(limit = 20) {
    const response = await api.get('/signals', {
        params: { limit }
    });
    return response.data;
}

/**
 * 전체 시장 스캔
 */
export async function scanMarket(limit = null, minScore = 70) {
    const response = await api.get('/scan', {
        params: { limit, min_score: minScore }
    });
    return response.data;
}

/**
 * 헬스체크
 */
export async function healthCheck() {
    const response = await api.get('/health');
    return response.data;
}

/**
 * 거래상위 및 상위 상승 종목 조회
 */
export async function getTopRankings(limit = 5) {
    const response = await api.get('/top-rankings', {
        params: { limit }
    });
    return response.data;
}

/**
 * OHLC 차트 데이터 조회
 */
export async function getOHLC(code, interval = 'D', days = 120) {
    const response = await api.get(`/ohlc/${code}`, {
        params: { interval, days }
    });
    return response.data;
}

export default api;
