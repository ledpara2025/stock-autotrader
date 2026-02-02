import { motion } from 'framer-motion';
import './SignalsPanel.css';

function SignalsPanel({ signals }) {
    if (!signals || signals.length === 0) {
        return (
            <div className="signals-empty">
                <span>📡</span>
                <p>새로운 시그널이 없습니다.</p>
            </div>
        );
    }

    const getSignalIcon = (type) => {
        const icons = {
            'BREAKOUT': '🚀',
            'PHASE1_READY': '⚡',
            'VOLUME_SPIKE': '📊'
        };
        return icons[type] || '📌';
    };

    const getSignalClass = (type) => {
        const classes = {
            'BREAKOUT': 'signal-breakout',
            'PHASE1_READY': 'signal-ready',
            'VOLUME_SPIKE': 'signal-volume'
        };
        return classes[type] || '';
    };

    return (
        <div className="signals-list">
            {signals.map((signal, index) => (
                <motion.div
                    key={`${signal.code}-${signal.signal_type}-${index}`}
                    className={`signal-item ${getSignalClass(signal.signal_type)}`}
                    initial={{ opacity: 0, x: 20 }}
                    animate={{ opacity: 1, x: 0 }}
                    transition={{ delay: index * 0.1 }}
                >
                    <div className="signal-icon">{getSignalIcon(signal.signal_type)}</div>
                    <div className="signal-content">
                        <div className="signal-header">
                            <span className="signal-stock">{signal.name}</span>
                            <span className="signal-score">{signal.score}점</span>
                        </div>
                        <p className="signal-message">{signal.message}</p>
                    </div>
                </motion.div>
            ))}
        </div>
    );
}

export default SignalsPanel;
