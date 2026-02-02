import { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import axios from 'axios';
import Header from './components/Header';
import MarketOverview from './components/MarketOverview';
import TopPicksPanel from './components/TopPicksPanel';
import StockDetailModal from './components/StockDetailModal';
import SignalsPanel from './components/SignalsPanel';
import Sidebar from './components/Sidebar';
import StockChart from './components/StockChart';
import SurgeScanner from './components/SurgeScanner';
import SurgeDashboard from './components/SurgeDashboard';
import * as stockApi from './services/api';
import './App.css';

function App() {
    const [rankings, setRankings] = useState({ top_trading: [], top_gaining: [] });
    const [signals, setSignals] = useState([]);
    const [marketIndex, setMarketIndex] = useState([]);
    const [selectedStock, setSelectedStock] = useState(null);
    const [isScannerOpen, setIsScannerOpen] = useState(false);
    const [isSurgeOpen, setIsSurgeOpen] = useState(false);
    const [chartData, setChartData] = useState([]);
    const [chartInterval, setChartInterval] = useState('D');
    const [isLoadingChart, setIsLoadingChart] = useState(false);
    const [isLoading, setIsLoading] = useState(true);
    const [error, setError] = useState(null);

    // 데이터 새로고침
    const refreshData = async () => {
        setIsLoading(true);
        setError(null);

        try {
            // API 호출 (백엔드가 실행 중일 때) - 서비스 함수 사용
            const [rankingsRes, indexRes, signalsRes] = await Promise.all([
                stockApi.getTopRankings(5).catch(() => ({ top_trading: [], top_gaining: [] })),
                stockApi.getMarketIndex().catch(() => []),
                stockApi.getSignals(10).catch(() => [])
            ]);

            setRankings(rankingsRes);
            setMarketIndex(indexRes);
            setSignals(signalsRes);
        } catch (err) {
            console.error('데이터 로드 실패:', err);
            setError('데이터를 불러오는 중 오류가 발생했습니다.');

            // 데모 데이터
            setRankings({
                top_trading: [
                    { code: '001510', name: 'SK증권', current_price: 948, change_rate: 6.04, volume: 1000000 },
                    { code: '005930', name: '삼성전자', current_price: 160500, change_rate: -0.12, volume: 800000 },
                    { code: '006800', name: '미래에셋증권', current_price: 42750, change_rate: 4.65, volume: 600000 },
                    { code: '001290', name: '상상인증권', current_price: 751, change_rate: -3.72, volume: 500000 },
                    { code: '003280', name: '흥아해운', current_price: 1741, change_rate: 0.46, volume: 400000 }
                ],
                top_gaining: [
                    { code: '353200', name: '대덕전자', current_price: 63300, change_rate: 20.57, volume: 300000 },
                    { code: '004840', name: 'DRB동일', current_price: 6140, change_rate: 16.95, volume: 200000 },
                    { code: '001740', name: 'SK네트웍스', current_price: 5600, change_rate: 15.82, volume: 150000 },
                    { code: '489790', name: '한화인더스트리얼솔루션즈', current_price: 61800, change_rate: 11.55, volume: 100000 },
                    { code: '012030', name: 'DB', current_price: 1832, change_rate: 10.83, volume: 80000 }
                ]
            });

            setMarketIndex([
                { name: 'KOSPI', value: 2650.25, change: 15.32, change_rate: 0.58 },
                { name: 'KOSDAQ', value: 875.42, change: -3.21, change_rate: -0.37 }
            ]);

            setSignals([
                { code: '000660', name: 'SK하이닉스', signal_type: 'BREAKOUT', message: '🚀 SK하이닉스 박스권 돌파! 제2구간 진입', score: 92 },
                { code: '247540', name: '에코프로비엠', signal_type: 'VOLUME_SPIKE', message: '📊 에코프로비엠 거래량 3.2배 급증!', score: 88 },
                { code: '005930', name: '삼성전자', signal_type: 'PHASE1_READY', message: '⚡ 삼성전자 돌파 임박! 이평선 초밀집', score: 85 },
            ]);
        }

        setIsLoading(false);
    };

    useEffect(() => {
        refreshData();

        // 초기화 시 삼성전자 차트 로드
        handleStockClick('005930');

        // 10초마다 자동 새로고침
        const interval = setInterval(refreshData, 10000);
        return () => clearInterval(interval);
    }, []);

    // 종목 선택 및 차트 데이터 로드
    const handleStockClick = async (stock, interval = chartInterval) => {
        // stock이 문자열이면 {name, code} 객체로 변환
        const targetStock = typeof stock === 'string' ? { name: stock, code: stock } : stock;

        // 코드가 숫자가 아니거나 이름과 같으면(문자열 매칭 시도) 검색 시도
        let stockCode = targetStock.code;
        const isLikelyCode = (c) => /^\d{6}/.test(c);

        if (!isLikelyCode(stockCode)) {
            // 현재 불러온 랭킹/시그널에서 이름으로 검색
            const allStocks = [
                ...(rankings?.top_trading || []),
                ...(rankings?.top_gaining || []),
                ...signals
            ];
            const found = allStocks.find(s => s.name === targetStock.name);
            stockCode = found ? found.code : (isLikelyCode(targetStock.name) ? targetStock.name : '005930');

            // targetStock 정보 보강 (코드가 없었을 경우)
            if (found) {
                targetStock.code = found.code;
            }
        }

        setSelectedStock(targetStock);
        setChartInterval(interval);
        setIsLoadingChart(true);

        try {
            // 서비스 함수 사용하여 데이터 요청
            const [ohlcData, analysisData] = await Promise.all([
                stockApi.getOHLC(stockCode, interval, 100),
                stockApi.analyzeStock(stockCode).catch(() => null)
            ]);

            setChartData(ohlcData || []);

            // 분석 데이터가 있으면 상태 업데이트 (모달용)
            if (analysisData) {
                setSelectedStock(prev => ({
                    ...prev,
                    ...analysisData,
                    code: stockCode
                }));
            }
        } catch (error) {
            console.error('Failed to fetch data:', error);
            setChartData([]);
        } finally {
            setIsLoadingChart(false);
        }
    };

    const handleIntervalChange = (newInterval) => {
        if (selectedStock) {
            handleStockClick(selectedStock, newInterval);
        }
    };

    const handleScannerSelect = (stock) => {
        setIsScannerOpen(false);
        handleStockClick(stock, 'D');
    };

    const handleExit = () => {
        if (window.confirm('애플리케이션을 종료하시겠습니까?')) {
            // 초기화 후 메세지
            setIsScannerOpen(false);
            setIsSurgeOpen(false);
            setSelectedStock(null);
            alert('초기 화면으로 돌아갑니다.');
            window.location.reload(); // Re-initialize app
        }
    };

    return (
        <div className="app">
            <Header
                onRefresh={refreshData}
                isLoading={isLoading}
                onScannerOpen={() => setIsScannerOpen(true)}
                onSurgeOpen={() => setIsSurgeOpen(true)}
                onExit={handleExit}
            />

            <main className="main-content">
                <div className="container">
                    {/* 시장 개요 */}
                    <MarketOverview indices={marketIndex} />

                    {/* 메인 그리드 (차트 중심 복원) */}
                    <div className="dashboard-grid" style={{ marginTop: '24px' }}>
                        {/* 차트 및 시그널 영역 */}
                        <div className="center-column" style={{ display: 'flex', flexDirection: 'column', gap: '24px' }}>
                            <motion.section
                                className="panel chart-section"
                                initial={{ opacity: 0, y: 20 }}
                                animate={{ opacity: 1, y: 0 }}
                            >
                                <StockChart
                                    data={chartData}
                                    title={selectedStock?.name || '삼성전자'}
                                    isLoading={isLoadingChart}
                                    onIntervalChange={handleIntervalChange}
                                    activeInterval={chartInterval}
                                />
                            </motion.section>

                            <motion.section
                                className="panel signals-section"
                                initial={{ opacity: 0, y: 20 }}
                                animate={{ opacity: 1, y: 0 }}
                                transition={{ delay: 0.2 }}
                            >
                                <div className="panel-header">
                                    <h2>📡 실시간 시그널</h2>
                                    <span className="panel-badge live">LIVE</span>
                                </div>
                                <SignalsPanel signals={signals} />
                            </motion.section>
                        </div>

                        {/* 추천 종목 영역 */}
                        <motion.section
                            className="panel top-picks-section"
                            initial={{ opacity: 0, y: 20 }}
                            animate={{ opacity: 1, y: 0 }}
                            transition={{ delay: 0.1 }}
                        >
                            <TopPicksPanel
                                rankings={rankings}
                                onStockClick={handleStockClick}
                                isLoading={isLoading}
                            />
                        </motion.section>
                    </div>

                    {/* 원칙 리스트 (하단 배치로 변경하여 공간 확보) */}
                    <div style={{ marginTop: '40px', padding: '24px', background: 'rgba(255,255,255,0.03)', borderRadius: '16px' }}>
                        <h3 style={{ marginBottom: '16px' }}>👑 투자 5대 철칙</h3>
                        <div style={{ display: 'flex', flexWrap: 'wrap', gap: '20px' }}>
                            <div style={{ color: '#FFD700' }}>1. 2일선 5일선 골든크로스 매수포착</div>
                            <div style={{ color: '#FFA500' }}>2. 20일선을 뚫으면 시세 Start</div>
                            <div style={{ color: '#4ADE80' }}>3. 60일선 1차 목표</div>
                            <div style={{ color: '#9CA3AF' }}>4. 120선 2차 목표</div>
                            <div style={{ color: '#EF4444' }}>5. 급등신호를 신뢰하라</div>
                        </div>
                    </div>
                </div>
            </main>

            {/* VIP 스캐너 */}
            <AnimatePresence>
                {isScannerOpen && (
                    <SurgeScanner
                        isOpen={isScannerOpen}
                        onClose={() => setIsScannerOpen(false)}
                        onStockSelect={handleScannerSelect}
                    />
                )}
            </AnimatePresence>

            {/* 급등 대시보드 */}
            <AnimatePresence>
                <SurgeDashboard
                    isOpen={isSurgeOpen}
                    onClose={() => setIsSurgeOpen(false)}
                    onStockSelect={(stock, interval) => handleStockClick(stock, interval)}
                />
            </AnimatePresence>

            {/* 종목 상세 모달 */}
            <AnimatePresence>
                {selectedStock && (
                    <StockDetailModal
                        stock={selectedStock}
                        onClose={() => setSelectedStock(null)}
                    />
                )}
            </AnimatePresence>
        </div>
    );
}

export default App;
