import { motion } from 'framer-motion';
import './Header.css';

function Header({ onRefresh, isLoading, onScannerOpen, onSurgeOpen, onExit }) {
    const currentTime = new Date().toLocaleString('ko-KR', {
        year: 'numeric',
        month: '2-digit',
        day: '2-digit',
        hour: '2-digit',
        minute: '2-digit',
        second: '2-digit'
    });

    return (
        <header className="header">
            <div className="container header-content">
                {/* 로고 */}
                <div className="header-logo">
                    <img src="/logo.jpg" alt="Surge Mate Logo" className="logo-img" style={{ width: '40px', height: '40px', borderRadius: '8px' }} />
                    <div className="logo-text">
                        <h1>서지 메이트 (Surge Mate)</h1>
                        <span className="logo-subtitle">급등(Surge)을 찾아주는 친구(Mate) 내 주식파트너</span>
                    </div>
                </div>

                {/* 중앙 정보 */}
                <div className="header-center">
                    <div className="time-display">
                        <span className="time-label">현재 시간</span>
                        <span className="time-value">{currentTime}</span>
                    </div>
                </div>

                {/* 우측 액션 */}
                <div className="header-actions">
                    <motion.button
                        className="header-btn vip-btn"
                        onClick={onScannerOpen}
                        style={{
                            background: '#FFD700',
                            color: '#000',
                            padding: '8px 16px',
                            borderRadius: '12px',
                            fontWeight: '700',
                            display: 'flex',
                            alignItems: 'center',
                            gap: '8px',
                            cursor: 'pointer',
                            border: 'none',
                            marginRight: '12px',
                            boxShadow: '0 4px 12px rgba(255, 215, 0, 0.2)'
                        }}
                        whileHover={{ scale: 1.05, boxShadow: '0 6px 16px rgba(255, 215, 0, 0.3)' }}
                        whileTap={{ scale: 0.95 }}
                    >
                        <span style={{ fontSize: '18px' }}>🔍</span>
                        <span>종목 발굴기</span>
                    </motion.button>

                    <motion.button
                        className="header-btn surge-btn"
                        onClick={onSurgeOpen}
                        style={{
                            background: '#ff4d4d',
                            color: '#fff',
                            padding: '8px 16px',
                            borderRadius: '12px',
                            fontWeight: '700',
                            display: 'flex',
                            alignItems: 'center',
                            gap: '8px',
                            cursor: 'pointer',
                            border: 'none',
                            marginRight: '12px',
                            boxShadow: '0 4px 12px rgba(255, 77, 77, 0.2)'
                        }}
                        whileHover={{ scale: 1.05, boxShadow: '0 6px 16px rgba(255, 77, 77, 0.3)' }}
                        whileTap={{ scale: 0.95 }}
                    >
                        <span style={{ fontSize: '18px' }}>🔥</span>
                        <span>급등</span>
                    </motion.button>

                    <motion.button
                        className={`refresh-btn ${isLoading ? 'loading' : ''}`}
                        onClick={onRefresh}
                        disabled={isLoading}
                        whileHover={{ scale: 1.05 }}
                        whileTap={{ scale: 0.95 }}
                    >
                        <span className="refresh-icon">{isLoading ? '⏳' : '🔄'}</span>
                        <span>{isLoading ? '분석 중...' : '새로고침'}</span>
                    </motion.button>

                    <div style={{ width: '1px', height: '24px', background: '#333', margin: '0 12px' }}></div>

                    <motion.button
                        className="header-btn exit-btn"
                        onClick={onExit}
                        style={{
                            background: 'rgba(255,255,255,0.05)',
                            color: '#888',
                            padding: '8px 12px',
                            borderRadius: '12px',
                            fontWeight: '600',
                            display: 'flex',
                            alignItems: 'center',
                            gap: '8px',
                            cursor: 'pointer',
                            border: '1px solid #333'
                        }}
                        whileHover={{ background: 'rgba(255,255,255,0.1)', color: '#fff' }}
                        whileTap={{ scale: 0.95 }}
                    >
                        <span>나가기</span>
                    </motion.button>

                    <div className="status-indicator">
                        <span className="status-dot"></span>
                        <span>시스템 정상</span>
                    </div>
                </div>
            </div>
        </header>
    );
}

export default Header;
