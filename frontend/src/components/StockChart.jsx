import React, { useMemo } from 'react';
import { ResponsiveContainer, ComposedChart, XAxis, YAxis, CartesianGrid, Tooltip, Legend, Bar, Line, Cell } from 'recharts';

function StockChart({ data, title, onIntervalChange, activeInterval }) {
    if (!data || data.length === 0) {
        return (
            <div className="chart-placeholder" style={{
                height: '500px', display: 'flex', alignItems: 'center', justifyContent: 'center',
                background: '#171717', borderRadius: '16px', color: '#666'
            }}>
                <p>차트 데이터를 불러오는 중이거나 데이터가 없습니다.</p>
            </div>
        );
    }

    const CustomTooltip = ({ active, payload, label }) => {
        if (active && payload && payload.length) {
            return (
                <div className="custom-tooltip" style={{
                    backgroundColor: 'rgba(23, 23, 23, 0.95)',
                    padding: '12px',
                    border: '1px solid #444',
                    borderRadius: '8px',
                    fontSize: '12px',
                    boxShadow: '0 4px 6px rgba(0,0,0,0.3)'
                }}>
                    <p className="label" style={{ margin: 0, color: '#aaa', borderBottom: '1px solid #333', paddingBottom: '4px', marginBottom: '8px' }}>{label}</p>
                    {payload.map((entry, index) => (
                        <p key={index} style={{ margin: '4px 0', color: entry.color, display: 'flex', justifyContent: 'space-between', gap: '16px' }}>
                            <span>{entry.name}:</span>
                            <span style={{ fontWeight: '600' }}>{entry.value?.toLocaleString()}</span>
                        </p>
                    ))}
                </div>
            );
        }
        return null;
    };

    const intervals = [
        { label: '일봉', value: 'D' },
        { label: '주봉', value: 'W' },
        { label: '분봉', value: 'M' }
    ];

    return (
        <div className="stock-chart-container" style={{ width: '100%', height: '540px', background: '#171717', padding: '24px', borderRadius: '20px', border: '1px solid #333' }}>
            <div className="chart-header" style={{ marginBottom: '24px', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <h3 style={{ margin: 0, fontSize: '20px', color: '#fff', fontWeight: '700' }}>
                    <span style={{ color: '#ff4d4d', marginRight: '8px' }}>●</span>
                    {title} 실시간 차트
                </h3>

                <div className="interval-selector" style={{ display: 'flex', gap: '8px', background: '#222', padding: '4px', borderRadius: '10px' }}>
                    {intervals.map((int) => (
                        <button
                            key={int.value}
                            onClick={() => onIntervalChange(int.value)}
                            style={{
                                padding: '6px 16px',
                                border: 'none',
                                borderRadius: '8px',
                                fontSize: '12px',
                                fontWeight: '600',
                                cursor: 'pointer',
                                background: activeInterval === int.value ? '#ff4d4d' : 'transparent',
                                color: activeInterval === int.value ? '#fff' : '#888',
                                transition: 'all 0.2s ease'
                            }}
                        >
                            {int.label}
                        </button>
                    ))}
                </div>
            </div>

            <ResponsiveContainer width="100%" height="88%">
                <ComposedChart data={data}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#222" vertical={false} />
                    <XAxis
                        dataKey="date"
                        stroke="#555"
                        fontSize={10}
                        tickLine={false}
                        axisLine={false}
                        dy={10}
                    />
                    <YAxis
                        yAxisId="left"
                        domain={['auto', 'auto']}
                        stroke="#555"
                        fontSize={10}
                        tickLine={false}
                        axisLine={false}
                        tickFormatter={(value) => value.toLocaleString()}
                    />
                    <YAxis
                        yAxisId="right"
                        orientation="right"
                        stroke="#555"
                        fontSize={10}
                        tickLine={false}
                        axisLine={false}
                        tickFormatter={(value) => (value / 1000000).toFixed(1) + 'M'}
                    />
                    <Tooltip content={<CustomTooltip />} />
                    <Legend
                        iconType="circle"
                        wrapperStyle={{ paddingTop: '20px', fontSize: '12px' }}
                    />

                    {/* 거래량: 양봉(빨강), 음봉(파랑) */}
                    <Bar
                        yAxisId="right"
                        dataKey="volume"
                        name="거래량"
                    >
                        {data.map((entry, index) => {
                            const isUp = entry.close >= entry.open;
                            return <Cell key={`cell-${index}`} fill={isUp ? 'rgba(239, 68, 68, 0.4)' : 'rgba(59, 130, 246, 0.4)'} />;
                        })}
                    </Bar>

                    {/* 5중 지표선 */}
                    <Line
                        yAxisId="left"
                        type="monotone"
                        dataKey="ma2"
                        name="2일선"
                        stroke="#ef4444"
                        strokeWidth={2}
                        dot={false}
                    />
                    <Line
                        yAxisId="left"
                        type="monotone"
                        dataKey="ma5"
                        name="5일선"
                        stroke="#FFD700"
                        strokeWidth={1.5}
                        dot={false}
                    />
                    <Line
                        yAxisId="left"
                        type="monotone"
                        dataKey="ma20"
                        name="20일선"
                        stroke="#FFA500"
                        strokeWidth={1.5}
                        dot={false}
                    />
                    <Line
                        yAxisId="left"
                        type="monotone"
                        dataKey="ma60"
                        name="60일선"
                        stroke="#4ADE80"
                        strokeWidth={1.5}
                        dot={false}
                    />
                    <Line
                        yAxisId="left"
                        type="monotone"
                        dataKey="ma120"
                        name="120일선"
                        stroke="#9CA3AF"
                        strokeWidth={1.5}
                        dot={false}
                    />

                    {/* 종가 라인 (기본) */}
                    <Line
                        yAxisId="left"
                        type="monotone"
                        dataKey="close"
                        name="종가"
                        stroke="#fff"
                        strokeWidth={1}
                        strokeDasharray="3 3"
                        dot={false}
                        opacity={0.5}
                    />
                </ComposedChart>
            </ResponsiveContainer>
        </div>
    );
}

export default StockChart;
