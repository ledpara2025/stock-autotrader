import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { X, Trophy, List, Upload, ArrowRight } from 'lucide-react';

function SurgeDashboard({ isOpen, onClose, onStockSelect }) {
    const [activeTab, setActiveTab] = useState('recommendations');
    const [themeInput, setThemeInput] = useState('');
    const [processedThemes, setProcessedThemes] = useState([]);

    const handleStockClick = (stock, interval = 'D') => {
        // stock이 문자열(이름)인 경우 객체로 변환하여 전달
        const target = typeof stock === 'string' ? { name: stock } : stock;
        onStockSelect(target, interval);
        onClose();
    };

    // 하루 10종목 추천 데이터 (Mock)
    const recommendations = [
        { name: '삼성전자', code: '005930', date: '2026-02-01', price: '72,000 ~ 73,500', reason: '실적 턴어라운드 및 AI 반도체 수요 폭증' },
        { name: 'SK하이닉스', code: '000660', date: '2026-02-01', price: '185,000 ~ 190,000', reason: 'HBM4 기술 선도 및 고마진 메모리 비중 확대' },
        { name: '에코프로비엠', code: '247540', date: '2026-02-01', price: '210,000 ~ 215,000', reason: '양극재 수출 물량 증대 및 바닥권 탈출' },
        { name: '대주전자재료', code: '078600', date: '2026-02-01', price: '120,000 ~ 124,000', reason: '실리콘 음극재 적용 모델 확대 기대감' },
        { name: '한올바이오파마', code: '009420', date: '2026-02-01', price: '45,000 ~ 46,200', reason: '자가면역질환 신약 임상 모멘텀 유효' },
        { name: '셀트리온', code: '068270', date: '2026-02-01', price: '198,000 ~ 202,000', reason: '램시마SC 미국 점유율 가파른 상승세' },
        { name: '주성엔지니어링', code: '036930', date: '2026-02-01', price: '32,000 ~ 33,500', reason: '해외 반도체 제조사향 신규 장비 공급' },
        { name: '이수페타시스', code: '007660', date: '2026-02-01', price: '48,000 ~ 50,000', reason: 'AI 가속기용 MLB 기판 주문 폭주' },
        { name: '리노공업', code: '058470', date: '2026-02-01', price: '220,000 ~ 225,000', reason: '온디바이스 AI 칩 테스트 소켓 수요 증가' },
        { name: '알테오젠', code: '196170', date: '2026-02-01', price: '190,000 ~ 195,000', reason: '머크와의 키트루다SC 독점 계약 전환 수혜' },
    ];

    const handleThemeUpload = () => {
        // 입력된 텍스트를 "종목 테마 간단설명" 순으로 정렬/가공
        // 예시 데이터: "삼성전자 반도체 최강자\n현대자동차 자동차 전기차선두"
        const lines = themeInput.split('\n').filter(line => line.trim() !== '');
        const processed = lines.map(line => {
            const parts = line.split(/\s+/);
            return {
                name: parts[0] || 'Unknown',
                theme: parts[1] || 'None',
                desc: parts.slice(2).join(' ') || '설명 없음'
            };
        });
        setProcessedThemes(processed);
    };

    if (!isOpen) return null;

    return (
        <motion.div
            className="surge-overlay"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            style={{
                position: 'fixed', top: 0, left: 0, right: 0, bottom: 0,
                background: 'rgba(0,0,0,0.85)', zIndex: 1100,
                display: 'flex', alignItems: 'center', justifyContent: 'center', padding: '20px'
            }}
        >
            <motion.div
                className="surge-content"
                initial={{ scale: 0.9, y: 30 }}
                animate={{ scale: 1, y: 0 }}
                style={{
                    width: '100%', maxWidth: '1000px', height: '85vh',
                    background: '#151515', borderRadius: '24px',
                    border: '1px solid #333', display: 'flex', flexDirection: 'column'
                }}
            >
                {/* 헤더 */}
                <div style={{ padding: '24px', borderBottom: '1px solid #222', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                    <div style={{ display: 'flex', gap: '24px' }}>
                        <h2
                            onClick={() => setActiveTab('recommendations')}
                            style={{
                                margin: 0, cursor: 'pointer', color: activeTab === 'recommendations' ? '#ff4d4d' : '#666',
                                fontSize: '22px', borderBottom: activeTab === 'recommendations' ? '2px solid #ff4d4d' : 'none',
                                paddingBottom: '4px'
                            }}
                        >
                            추천종목
                        </h2>
                        <h2
                            onClick={() => setActiveTab('themes')}
                            style={{
                                margin: 0, cursor: 'pointer', color: activeTab === 'themes' ? '#ff4d4d' : '#666',
                                fontSize: '22px', borderBottom: activeTab === 'themes' ? '2px solid #ff4d4d' : 'none',
                                paddingBottom: '4px'
                            }}
                        >
                            테마종목
                        </h2>
                    </div>
                    <button onClick={onClose} style={{ background: 'none', border: 'none', color: '#888', cursor: 'pointer' }}>
                        <X size={28} />
                    </button>
                </div>

                <div style={{ flex: 1, overflowY: 'auto', padding: '32px' }}>
                    {activeTab === 'recommendations' ? (
                        <div style={{ display: 'grid', gridTemplateColumns: '1fr', gap: '16px' }}>
                            <div style={{ display: 'flex', padding: '12px', borderBottom: '1px solid #333', color: '#888', fontWeight: '600' }}>
                                <div style={{ flex: 1.5 }}>종목명</div>
                                <div style={{ flex: 1 }}>포착일</div>
                                <div style={{ flex: 1.5 }}>매수단가(범위)</div>
                                <div style={{ flex: 3 }}>추천이유</div>
                                <div style={{ width: '100px' }}>액션</div>
                            </div>
                            {recommendations.map((item, idx) => (
                                <motion.div
                                    key={idx}
                                    initial={{ opacity: 0, x: -10 }}
                                    animate={{ opacity: 1, x: 0 }}
                                    transition={{ delay: idx * 0.05 }}
                                    onDoubleClick={() => handleStockClick(item, 'D')}
                                    style={{
                                        display: 'flex', padding: '20px', background: '#1e1e1e',
                                        borderRadius: '12px', border: '1px solid rgba(42, 226, 174, 0.13)', alignItems: 'center',
                                        cursor: 'pointer'
                                    }}
                                    whileHover={{ background: '#222' }}
                                >
                                    <div
                                        style={{ flex: 1.5, fontWeight: '700', color: '#fff' }}
                                        onClick={() => handleStockClick(item, 'D')}
                                    >
                                        {item.name}
                                    </div>
                                    <div style={{ flex: 1, color: '#aaa', fontSize: '14px' }}>{item.date}</div>
                                    <div style={{ flex: 1.5, color: '#ff4d4d', fontWeight: '600' }}>{item.price}</div>
                                    <div style={{ flex: 3, color: '#ddd', fontSize: '14px', lineHeight: '1.4' }}>{item.reason}</div>
                                    <div style={{ width: '100px', display: 'flex', justifyContent: 'flex-end' }}>
                                        <button
                                            onClick={(e) => {
                                                e.stopPropagation();
                                                handleStockClick(item, 'D');
                                            }}
                                            style={{
                                                padding: '6px 12px', background: '#ff4d4d', color: '#fff',
                                                border: 'none', borderRadius: '6px', fontSize: '12px', fontWeight: '600', cursor: 'pointer'
                                            }}
                                        >
                                            챠트보기
                                        </button>
                                    </div>
                                </motion.div>
                            ))}
                        </div>
                    ) : (
                        <div style={{ display: 'flex', flexDirection: 'column', gap: '24px' }}>
                            <div style={{ background: '#1e1e1e', padding: '24px', borderRadius: '16px', border: '1px solid #333' }}>
                                <label style={{ color: '#aaa', marginBottom: '12px', display: 'block' }}>테마 데이터 업로드 (텍스트 입력)</label>
                                <textarea
                                    placeholder="예: 삼성전자 반도체 AI반도체 대장주"
                                    value={themeInput}
                                    onChange={(e) => setThemeInput(e.target.value)}
                                    style={{
                                        width: '100%', height: '120px', background: '#111', color: '#fff',
                                        border: '1px solid #333', borderRadius: '8px', padding: '16px', marginBottom: '16px'
                                    }}
                                />
                                <button
                                    onClick={handleThemeUpload}
                                    style={{
                                        background: '#ff4d4d', color: '#fff', border: 'none', padding: '10px 24px',
                                        borderRadius: '8px', fontWeight: '600', cursor: 'pointer'
                                    }}
                                >
                                    정렬 및 업데이트
                                </button>
                            </div>

                            {processedThemes.length > 0 && (
                                <div style={{ display: 'grid', gridTemplateColumns: '1fr', gap: '12px' }}>
                                    <div style={{ display: 'flex', padding: '12px', color: '#888', borderBottom: '1px solid #333' }}>
                                        <div style={{ flex: 1.5 }}>종목</div>
                                        <div style={{ flex: 1 }}>테마</div>
                                        <div style={{ flex: 3 }}>간단설명</div>
                                        <div style={{ width: '100px' }}>액션</div>
                                    </div>
                                    {processedThemes.map((item, idx) => (
                                        <motion.div
                                            key={idx}
                                            onDoubleClick={() => handleStockClick(item, 'D')}
                                            style={{
                                                display: 'flex', padding: '16px', background: '#1e1e1e', borderRadius: '12px',
                                                alignItems: 'center', cursor: 'pointer'
                                            }}
                                            whileHover={{ background: '#222' }}
                                        >
                                            <div
                                                style={{ flex: 1.5, fontWeight: '700', color: '#ff4d4d' }}
                                                onClick={() => handleStockClick(item, 'D')}
                                            >
                                                {item.name}
                                            </div>
                                            <div style={{ flex: 1, color: '#aaa' }}>{item.theme}</div>
                                            <div style={{ flex: 3, color: '#ddd' }}>{item.desc}</div>
                                            <div style={{ width: '100px', display: 'flex', justifyContent: 'flex-end' }}>
                                                <button
                                                    onClick={(e) => {
                                                        e.stopPropagation();
                                                        handleStockClick(item, 'D');
                                                    }}
                                                    style={{
                                                        padding: '6px 12px', background: '#ff4d4d', color: '#fff',
                                                        border: 'none', borderRadius: '6px', fontSize: '12px', fontWeight: '600', cursor: 'pointer'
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
                    )}
                </div>

                <div style={{ padding: '24px', borderTop: '1px solid #222', textAlign: 'center' }}>
                    <p style={{ margin: 0, color: '#555', fontSize: '12px' }}>© Surge Mate AI Daily Recommendations</p>
                </div>
            </motion.div>
        </motion.div>
    );
}

export default SurgeDashboard;
