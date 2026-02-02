import React, { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { X, Search, Zap, TrendingUp, BarChart3 } from 'lucide-react';
import axios from 'axios';

function SurgeScanner({ isOpen, onClose, onStockSelect }) {
    const [isLoading, setIsLoading] = useState(false);
    const [results, setResults] = useState([]);
    const [market, setMarket] = useState('KOSDAQ');
    const [searchLimit, setSearchLimit] = useState(50);

    const limits = [2, 5, 10, 30, 50, 100, 200, 300, 500, 1000];

    const runScan = async () => {
        setIsLoading(true);
        try {
            const response = await axios.get(`/api/scanner/run?market=${market}&limit=${searchLimit}`);
            setResults(response.data.results);
        } catch (error) {
            console.error('Scanner failed:', error);
        } finally {
            setIsLoading(false);
        }
    };

    if (!isOpen) return null;

    return (
        <motion.div
            className="scanner-overlay"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            style={{
                position: 'fixed',
                top: 0,
                left: 0,
                right: 0,
                bottom: 0,
                background: 'rgba(0,0,0,0.8)',
                zIndex: 1000,
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                padding: '20px'
            }}
        >
            <motion.div
                className="scanner-modal"
                initial={{ scale: 0.9, y: 20 }}
                animate={{ scale: 1, y: 0 }}
                style={{
                    width: '100%',
                    maxWidth: '800px',
                    height: '80vh',
                    background: '#1a1a1a',
                    borderRadius: '24px',
                    border: '1px solid #333',
                    display: 'flex',
                    flexDirection: 'column',
                    overflow: 'hidden'
                }}
            >
                <div className="scanner-header" style={{ padding: '24px', borderBottom: '1px solid #333', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
                        <Search color="#FFD700" size={24} />
                        <h2 style={{ margin: 0, color: '#fff' }}>종목 발굴기</h2>
                    </div>
                    <button onClick={onClose} style={{ background: 'none', border: 'none', color: '#888', cursor: 'pointer' }}>
                        <X size={24} />
                    </button>
                </div>

                <div className="scanner-controls" style={{ padding: '20px', background: '#222', display: 'flex', flexDirection: 'column', gap: '16px' }}>
                    <div style={{ display: 'flex', gap: '12px', alignItems: 'center' }}>
                        <select
                            value={market}
                            onChange={(e) => setMarket(e.target.value)}
                            style={{ padding: '8px 16px', borderRadius: '8px', background: '#333', color: '#fff', border: 'none', minWidth: '120px' }}
                        >
                            <option value="KOSDAQ">코스닥 (KOSDAQ)</option>
                            <option value="KOSPI">코스피 (KOSPI)</option>
                            <option value="ALL">전체 시장</option>
                        </select>
                        <button
                            onClick={runScan}
                            disabled={isLoading}
                            style={{
                                padding: '8px 24px',
                                borderRadius: '8px',
                                background: '#FFD700',
                                color: '#000',
                                border: 'none',
                                fontWeight: '600',
                                cursor: 'pointer',
                                opacity: isLoading ? 0.6 : 1
                            }}
                        >
                            {isLoading ? '스캔 중...' : '검색 시작'}
                        </button>
                    </div>

                    <div className="limit-buttons" style={{ display: 'flex', flexWrap: 'wrap', gap: '8px', alignItems: 'center' }}>
                        <span style={{ color: '#aaa', fontSize: '13px', marginRight: '4px' }}>검색 종목 수:</span>
                        {limits.map(limit => (
                            <button
                                key={limit}
                                onClick={() => setSearchLimit(limit)}
                                style={{
                                    padding: '6px 12px',
                                    borderRadius: '6px',
                                    background: searchLimit === limit ? '#FFD700' : '#333',
                                    color: searchLimit === limit ? '#000' : '#ccc',
                                    border: 'none',
                                    fontSize: '12px',
                                    fontWeight: '600',
                                    cursor: 'pointer',
                                    transition: 'all 0.2s'
                                }}
                            >
                                {limit}
                            </button>
                        ))}
                    </div>
                </div>

                <div className="scanner-results" style={{ flex: 1, overflowY: 'auto', padding: '20px' }}>
                    {results.length === 0 ? (
                        <div style={{ height: '100%', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', color: '#666' }}>
                            <Search size={48} style={{ marginBottom: '16px' }} />
                            <p>발굴 시작 버튼을 눌러 시장 조사를 시작하세요.</p>
                        </div>
                    ) : (
                        <div style={{ display: 'grid', gridTemplateColumns: '1fr', gap: '12px' }}>
                            {results.map((item, idx) => (
                                <motion.div
                                    key={item.code}
                                    initial={{ opacity: 0, x: -10 }}
                                    animate={{ opacity: 1, x: 0 }}
                                    transition={{ delay: idx * 0.05 }}
                                    onClick={() => onStockSelect(item)}
                                    onDoubleClick={() => onStockSelect(item)}
                                    style={{
                                        padding: '16px',
                                        background: '#252525',
                                        borderRadius: '12px',
                                        cursor: 'pointer',
                                        display: 'flex',
                                        justifyContent: 'space-between',
                                        alignItems: 'center',
                                        border: '1px solid transparent'
                                    }}
                                    whileHover={{ background: '#333', borderColor: '#444' }}
                                >
                                    <div style={{ flex: 1 }}>
                                        <div style={{ fontWeight: '700', color: '#fff', fontSize: '16px' }}>{item.name}</div>
                                        <div style={{ fontSize: '12px', color: '#888' }}>{item.code} | {item.status}</div>
                                    </div>
                                    <div style={{ display: 'flex', alignItems: 'center', gap: '20px' }}>
                                        <div style={{ textAlign: 'right' }}>
                                            <div style={{ color: item.change_rate > 0 ? '#ef4444' : '#3b82f6', fontWeight: '800', fontSize: '18px' }}>
                                                {item.change_rate > 0 ? '+' : ''}{item.change_rate}%
                                            </div>
                                            <div style={{ fontSize: '12px', color: '#aaa' }}>{item.current_price.toLocaleString()}원</div>
                                        </div>
                                        <button
                                            onClick={(e) => {
                                                e.stopPropagation();
                                                onStockSelect(item);
                                            }}
                                            style={{
                                                padding: '6px 12px',
                                                background: '#FFD700',
                                                color: '#000',
                                                border: 'none',
                                                borderRadius: '6px',
                                                fontSize: '12px',
                                                fontWeight: '700',
                                                cursor: 'pointer'
                                            }}
                                        >
                                            챠트보기
                                        </button>
                                    </div>
                                </motion.div>
                            ))}
                        </div>
                    )}
                </div>
            </motion.div>
        </motion.div>
    );
}

export default SurgeScanner;
