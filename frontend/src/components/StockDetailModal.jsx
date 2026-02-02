import { motion } from 'framer-motion';
import './StockDetailModal.css';

function StockDetailModal({ stock, onClose }) {
    const getPhaseDescription = (phase) => {
        const descriptions = {
            '제1구간_매집중': '세력이 조용히 물량을 매집하는 구간입니다. 이평선이 수렴하며 거래량이 관리되고 있습니다.',
            '제1구간_완료_돌파임박': '매집이 완료되고 시세 분출을 준비하는 단계입니다. 박스권 상단 돌파를 주시하세요!',
            '제2구간_진입': '에너지가 폭발하며 급등이 시작된 구간입니다. 거래량과 함께 강한 상승세가 나타나고 있습니다.',
            '해당없음': '현재 급등 패턴과 일치하지 않습니다.'
        };
        return descriptions[phase] || phase;
    };

    return (
        <motion.div
            className="modal-overlay"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            onClick={onClose}
        >
            <motion.div
                className="modal-content glass"
                initial={{ scale: 0.9, opacity: 0, y: 20 }}
                animate={{ scale: 1, opacity: 1, y: 0 }}
                exit={{ scale: 0.9, opacity: 0, y: 20 }}
                onClick={e => e.stopPropagation()}
            >
                {/* 헤더 */}
                <div className="modal-header">
                    <div className="modal-title">
                        <h2>{stock.name}</h2>
                        <span className="modal-code">{stock.code}</span>
                    </div>
                    <button className="modal-close" onClick={onClose}>✕</button>
                </div>

                {/* 가격 정보 */}
                <div className="modal-price-section">
                    <div className="price-main">
                        <span className="price-value">{stock.current_price ? `${stock.current_price.toLocaleString()}원` : '정보 없음'}</span>
                        <span className={`price-change ${stock.change_rate >= 0 ? 'positive' : 'negative'}`}>
                            {stock.change_rate !== undefined ? `${stock.change_rate >= 0 ? '+' : ''}${stock.change_rate.toFixed(2)}%` : '-'}
                        </span>
                    </div>
                </div>

                {/* 분석 결과 */}
                <div className="modal-analysis">
                    <h3>📊 분석 결과</h3>

                    <div className="analysis-grid">
                        {/* 현재 구간 */}
                        <div className="analysis-card">
                            <span className="analysis-label">현재 구간</span>
                            <span className="analysis-value phase-value">
                                {stock.phase === '제2구간_진입' ? '🚀 ' : ''}
                                {stock.phase?.replace(/_/g, ' ')}
                            </span>
                            <p className="analysis-desc">{getPhaseDescription(stock.phase)}</p>
                        </div>

                        {/* 종합 점수 */}
                        <div className="analysis-card score-card">
                            <span className="analysis-label">종합 점수</span>
                            <div className="score-display">
                                <span className="score-big">{stock.score}</span>
                                <span className="score-max">/ 100</span>
                            </div>
                        </div>

                        {/* 진입 결론 */}
                        <div className="analysis-card">
                            <span className="analysis-label">진입 결론</span>
                            <span className={`conclusion-big conclusion-${stock.conclusion?.toLowerCase()}`}>
                                {stock.conclusion === 'Yes' ? '✅ 진입 추천' :
                                    stock.conclusion === 'Wait' ? '⏳ 관망' : '❌ 대기'}
                            </span>
                        </div>
                    </div>
                </div>

                {/* 목표가 */}
                <div className="modal-targets">
                    <h3>🎯 목표가</h3>
                    <div className="targets-grid">
                        <div className="target-item">
                            <span className="target-label">1차 목표 (단기)</span>
                            <span className="target-price positive">
                                {stock.target_price_1?.toLocaleString()}원
                            </span>
                            <span className="target-percent">
                                +{((stock.target_price_1 / stock.current_price - 1) * 100).toFixed(1)}%
                            </span>
                        </div>
                        <div className="target-item">
                            <span className="target-label">손절가</span>
                            <span className="target-price negative">
                                {stock.stop_loss?.toLocaleString()}원
                            </span>
                            <span className="target-percent">
                                {((stock.stop_loss / stock.current_price - 1) * 100).toFixed(1)}%
                            </span>
                        </div>
                    </div>
                </div>

                {/* 경고 */}
                <div className="modal-warning">
                    ⚠️ 본 분석은 참고용이며, 투자 판단의 책임은 투자자 본인에게 있습니다.
                </div>
            </motion.div>
        </motion.div>
    );
}

export default StockDetailModal;
