import { motion } from 'framer-motion';
import { TrendingUp, Shield, Target, Navigation, Zap } from 'lucide-react';
import './Sidebar.css';

function Sidebar({ onScannerOpen }) {
    const maxims = [
        { icon: <TrendingUp size={18} />, text: "2일선 5일선 골든크로스 매수포착", color: "#FFD700" },
        { icon: <Navigation size={18} />, text: "20일선을 뚫으면 시세 Start", color: "#FFA500" },
        { icon: <Target size={18} />, text: "60일선 1차 목표", color: "#4ADE80" },
        { icon: <Shield size={18} />, text: "120선 2차 목표", color: "#9CA3AF" },
        { icon: <Zap size={18} />, text: "급등신호를 신뢰하라", color: "#EF4444" }
    ];

    return (
        <aside className="sidebar">
            <div className="sidebar-header">
                <h3>👑 투자 5대 철칙</h3>
            </div>
            <div className="sidebar-content">
                <div className="maxims-list">
                    {maxims.map((maxim, index) => (
                        <motion.div
                            key={index}
                            className="maxim-item"
                            initial={{ opacity: 0, x: -20 }}
                            animate={{ opacity: 1, x: 0 }}
                            transition={{ delay: index * 0.1 }}
                        >
                            <span className="maxim-icon" style={{ color: maxim.color }}>
                                {maxim.icon}
                            </span>
                            <span className="maxim-text">{maxim.text}</span>
                        </motion.div>
                    ))}
                </div>
            </div>
            <div className="sidebar-footer">
                <div
                    className="vip-badge"
                    onClick={onScannerOpen}
                    style={{ cursor: 'pointer' }}
                >
                    🚀 VIP 전용 급등 검색기
                </div>
            </div>
        </aside>
    );
}

export default Sidebar;
