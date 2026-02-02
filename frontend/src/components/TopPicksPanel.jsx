import { motion } from 'framer-motion';
import { PlusCircle } from 'lucide-react';
import './TopPicksPanel.css';

function TopPicksPanel({ rankings, onStockClick, isLoading }) {
    if (isLoading) {
        return (
            <div className="loading-state">
                <div className="loading-spinner"></div>
                <p>실시간 정보를 불러오고 있습니다...</p>
            </div>
        );
    }

    const renderStockList = (title, stocks) => (
        <div className="ranking-section">
            <div className="ranking-header">
                <span className="header-icon">🏖️</span>
                <h3>{title}</h3>
                <span className="header-arrow">›</span>
            </div>
            <div className="ranking-list">
                {stocks?.map((stock, index) => (
                    <motion.div
                        key={stock.code}
                        className="ranking-item"
                        initial={{ opacity: 0, x: -10 }}
                        animate={{ opacity: 1, x: 0 }}
                        transition={{ delay: index * 0.05 }}
                        onClick={() => onStockClick(stock)}
                    >
                        <div className="stock-info">
                            <span className="stock-name">{stock.name}</span>
                            <span className="stock-code">{stock.code}</span>
                        </div>
                        <div className="stock-values">
                            <span className="stock-price">{stock.current_price?.toLocaleString()}</span>
                            <span className={`stock-change ${stock.change_rate >= 0 ? 'positive' : 'negative'}`}>
                                {stock.change_rate >= 0 ? '+' : ''}{stock.change_rate?.toFixed(2)}%
                            </span>
                        </div>
                        <button className="add-btn">
                            <PlusCircle size={20} />
                        </button>
                    </motion.div>
                ))}
            </div>
        </div>
    );

    return (
        <div className="top-rankings-container">
            {renderStockList('거래상위', rankings?.top_trading)}
            <div className="section-divider" />
            {renderStockList('상위 상승 종목', rankings?.top_gaining)}
        </div>
    );
}

export default TopPicksPanel;
