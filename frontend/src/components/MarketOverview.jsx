import { motion } from 'framer-motion';
import './MarketOverview.css';

function MarketOverview({ indices }) {
    return (
        <div className="market-overview">
            {indices.map((index, i) => (
                <motion.div
                    key={index.name}
                    className="index-card glass"
                    initial={{ opacity: 0, x: -20 }}
                    animate={{ opacity: 1, x: 0 }}
                    transition={{ delay: i * 0.1 }}
                >
                    <div className="index-info">
                        <span className="index-name">{index.name}</span>
                        <span className="index-value">
                            {index.value?.toLocaleString('ko-KR', { minimumFractionDigits: 2 })}
                        </span>
                    </div>
                    <div className={`index-change ${index.change >= 0 ? 'positive' : 'negative'}`}>
                        <span className="change-arrow">
                            {index.change >= 0 ? '▲' : '▼'}
                        </span>
                        <span className="change-value">
                            {Math.abs(index.change).toFixed(2)}
                        </span>
                        <span className="change-percent">
                            ({index.change >= 0 ? '+' : ''}{index.change_rate?.toFixed(2)}%)
                        </span>
                    </div>
                </motion.div>
            ))}

            {/* 분석 요약 */}
            <motion.div
                className="analysis-summary glass"
                initial={{ opacity: 0, x: -20 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: 0.2 }}
            >
                <div className="summary-item">
                    <span className="summary-label">분석 알고리즘</span>
                    <span className="summary-value gradient-text">급등주 파동 이론</span>
                </div>
                <div className="summary-divider"></div>
                <div className="summary-item">
                    <span className="summary-label">분석 주기</span>
                    <span className="summary-value">10초</span>
                </div>
            </motion.div>
        </div>
    );
}

export default MarketOverview;
