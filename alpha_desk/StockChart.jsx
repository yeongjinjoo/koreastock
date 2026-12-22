import React from 'react';
import { AreaChart, Area, XAxis, YAxis, Tooltip, ResponsiveContainer } from 'recharts';

export default function StockChart({ data }) {
  if (!data || !data.daily || data.daily.length === 0) return null;
  const { stock_code, current_price, price_label, daily } = data;
  const firstPrice = daily[0]?.close;
  const isUp = current_price >= firstPrice;
  const changeAmt = current_price - firstPrice;
  const changePct = firstPrice ? ((changeAmt / firstPrice) * 100).toFixed(2) : '0.00';
  const color = isUp ? '#ff4757' : '#4dabf7';
  const chartData = daily.map(d => ({
    date: `${String(d.date).slice(4, 6)}/${String(d.date).slice(6, 8)}`,
    price: d.close,
  }));
  return (
    <div style={{ backgroundColor: '#1a1a2e', borderRadius: '12px', padding: '16px', marginTop: '10px' }}>
      <div style={{ color: '#888', fontSize: '13px', marginBottom: '2px' }}>{stock_code}</div>
      <div style={{ color: 'white', fontSize: '26px', fontWeight: 'bold', lineHeight: 1.2 }}>
        {current_price?.toLocaleString()}원
        <span style={{ fontSize: '12px', color: '#666', marginLeft: '6px' }}>({price_label})</span>
      </div>
      <div style={{ color, fontSize: '15px', marginBottom: '12px', marginTop: '4px' }}>
        {isUp ? '▲' : '▼'} {Math.abs(changeAmt).toLocaleString()}원&nbsp;
        ({isUp ? '+' : ''}{changePct}%)
        <span style={{ color: '#555', fontSize: '12px', marginLeft: '6px' }}>첫 관측일 대비</span>
      </div>
      <ResponsiveContainer width="100%" height={110}>
        <AreaChart data={chartData} margin={{ top: 4, right: 4, left: 0, bottom: 0 }}>
          <defs>
            <linearGradient id={`grad_${stock_code}`} x1="0" y1="0" x2="0" y2="1">
              <stop offset="5%" stopColor={color} stopOpacity={0.35} />
              <stop offset="95%" stopColor={color} stopOpacity={0} />
            </linearGradient>
          </defs>
          <XAxis dataKey="date" tick={{ fontSize: 10, fill: '#555' }} tickLine={false} axisLine={false} interval={5} />
          <YAxis domain={['auto', 'auto']} tick={{ fontSize: 10, fill: '#555' }} tickLine={false} axisLine={false} width={44} tickFormatter={v => `${(v / 1000).toFixed(0)}k`} />
          <Tooltip
            contentStyle={{ backgroundColor: '#2a2a3e', border: 'none', borderRadius: '8px', fontSize: '13px' }}
            labelStyle={{ color: '#aaa' }}
            formatter={v => [`${v.toLocaleString()}원`, '종가']}
          />
          <Area type="monotone" dataKey="price" stroke={color} strokeWidth={2} fill={`url(#grad_${stock_code})`} dot={false} />
        </AreaChart>
      </ResponsiveContainer>
    </div>
  );
}
