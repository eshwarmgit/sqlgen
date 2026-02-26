import React, { useState } from 'react';
import { useStore } from '../store';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';
import { Table, BarChart2, Code } from 'lucide-react';

export const Results: React.FC = () => {
    const { result, lastExecutedSql } = useStore();
    const [view, setView] = useState<'table' | 'chart' | 'query'>('table');

    if (!result || !result.success) {
        return (
            <div style={{
                height: '100%',
                display: 'flex',
                flexDirection: 'column',
                alignItems: 'center',
                justifyContent: 'center',
                color: 'var(--text-secondary)',
                padding: '20px',
                textAlign: 'center'
            }}>
                {result?.friendly_error ? (
                    <>
                        <div style={{
                            fontSize: '1.1rem',
                            color: '#e2e8f0',
                            marginBottom: '12px',
                            maxWidth: '600px',
                            lineHeight: '1.5'
                        }}>
                            {result.friendly_error}
                        </div>
                        <div style={{
                            fontSize: '0.85rem',
                            color: '#ef4444',
                            opacity: 0.8,
                            maxWidth: '600px',
                            background: 'rgba(239, 68, 68, 0.1)',
                            padding: '8px 12px',
                            borderRadius: '4px',
                            marginTop: '8px'
                        }}>
                            Details: {result.error}
                        </div>
                    </>
                ) : (
                    result?.error ? <span style={{ color: 'var(--text-error)' }}>{result.error}</span> : "Run a query to see results"
                )}
            </div>
        );
    }

    const { columns, rows } = result;

    return (
        <div style={{ height: '100%', display: 'flex', flexDirection: 'column' }}>
            <div style={{
                padding: '8px',
                borderBottom: '1px solid var(--border-color)',
                display: 'flex',
                justifyContent: 'space-between',
                alignItems: 'center'
            }}>
                <div style={{ display: 'flex', gap: '10px' }}>
                    <button
                        onClick={() => setView('table')}
                        style={{
                            background: view === 'table' ? 'var(--bg-tertiary)' : 'transparent',
                            color: view === 'table' ? 'white' : 'var(--text-secondary)',
                            padding: '4px 8px',
                            borderRadius: '4px',
                            display: 'flex',
                            alignItems: 'center',
                            gap: '6px',
                            cursor: 'pointer'
                        }}
                    >
                        <Table size={16} /> Table
                    </button>
                    <button
                        onClick={() => setView('chart')}
                        style={{
                            background: view === 'chart' ? 'var(--bg-tertiary)' : 'transparent',
                            color: view === 'chart' ? 'white' : 'var(--text-secondary)',
                            padding: '4px 8px',
                            borderRadius: '4px',
                            display: 'flex',
                            alignItems: 'center',
                            gap: '6px',
                            cursor: 'pointer'
                        }}
                    >
                        <BarChart2 size={16} /> Chart
                    </button>
                    <button
                        onClick={() => setView('query')}
                        style={{
                            background: view === 'query' ? 'var(--bg-tertiary)' : 'transparent',
                            color: view === 'query' ? 'white' : 'var(--text-secondary)',
                            padding: '4px 8px',
                            borderRadius: '4px',
                            display: 'flex',
                            alignItems: 'center',
                            gap: '6px',
                            cursor: 'pointer'
                        }}
                    >
                        <Code size={16} /> Query
                    </button>
                </div>
            </div>

            <div style={{ flex: 1, overflow: 'auto', padding: '16px' }}>
                {view === 'table' && (
                    <table style={{
                        width: '100%',
                        borderCollapse: 'collapse',
                        fontSize: '0.9rem',
                        textAlign: 'left'
                    }}>
                        <thead>
                            <tr style={{ borderBottom: '1px solid var(--border-color)' }}>
                                {columns.map((col: string) => (
                                    <th key={col} style={{ padding: '8px', color: 'var(--text-secondary)' }}>{col}</th>
                                ))}
                            </tr>
                        </thead>
                        <tbody>
                            {rows.map((row: any, i: number) => (
                                <tr key={i} style={{ borderBottom: '1px solid var(--border-color)' }}>
                                    {columns.map((col: string) => (
                                        <td key={col} style={{ padding: '8px' }}>{String(row[col])}</td>
                                    ))}
                                </tr>
                            ))}
                        </tbody>
                    </table>
                )}

                {view === 'chart' && (
                    <div style={{ height: '100%', minHeight: '300px' }}>
                        {columns.length >= 2 ? (
                            <ResponsiveContainer width="100%" height="100%">
                                <BarChart data={rows}>
                                    <CartesianGrid strokeDasharray="3 3" stroke="#444" />
                                    <XAxis dataKey={columns[0]} stroke="var(--text-secondary)" />
                                    <YAxis stroke="var(--text-secondary)" />
                                    <Tooltip contentStyle={{ backgroundColor: 'var(--bg-secondary)', border: '1px solid var(--border-color)' }} />
                                    <Bar dataKey={columns[1]} fill="var(--text-accent)" />
                                </BarChart>
                            </ResponsiveContainer>
                        ) : (
                            <div>Not enough data for chart (need at least 2 cols)</div>
                        )}
                    </div>
                )}

                {view === 'query' && (
                    <div style={{
                        padding: '16px',
                        background: 'var(--bg-secondary)',
                        borderRadius: '8px',
                        border: '1px solid var(--border-color)',
                        fontFamily: 'monospace',
                        color: 'var(--text-accent)',
                        whiteSpace: 'pre-wrap',
                        fontSize: '0.9rem'
                    }}>
                        {lastExecutedSql || "No query available."}
                    </div>
                )}
            </div>
        </div>
    );
};
