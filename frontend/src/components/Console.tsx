import React, { useEffect, useRef } from 'react';
import { useStore } from '../store';
import { Terminal } from 'lucide-react';

export const Console: React.FC = () => {
    const { logs } = useStore();
    const endRef = useRef<HTMLDivElement>(null);

    useEffect(() => {
        endRef.current?.scrollIntoView({ behavior: 'smooth' });
    }, [logs]);

    return (
        <div style={{
            height: '100%',
            display: 'flex',
            flexDirection: 'column',
            backgroundColor: 'var(--bg-primary)',
            borderTop: '1px solid var(--border-color)'
        }}>
            <div style={{
                padding: '8px 16px',
                borderBottom: '1px solid var(--border-color)',
                display: 'flex',
                alignItems: 'center',
                gap: '8px',
                fontSize: '0.8rem',
                textTransform: 'uppercase',
                letterSpacing: '1px'
            }}>
                <Terminal size={14} />
                Output
            </div>
            <div style={{
                flex: 1,
                overflowY: 'auto',
                padding: '10px',
                fontFamily: 'var(--font-code)',
                fontSize: '0.9rem'
            }}>
                {logs.map((log, i) => (
                    <div key={i} style={{ marginBottom: '4px', display: 'flex' }}>
                        <span style={{ color: 'var(--text-secondary)', marginRight: '10px', fontSize: '0.8rem' }}>
                            [{new Date(log.timestamp).toLocaleTimeString()}]
                        </span>
                        <span style={{
                            color: log.type === 'error' ? 'var(--text-error)' :
                                log.type === 'success' ? 'var(--text-success)' : 'var(--text-primary)'
                        }}>
                            {log.message}
                        </span>
                    </div>
                ))}
                <div ref={endRef} />
            </div>
        </div>
    );
};
