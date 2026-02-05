import React from 'react';
import { useStore } from '../store';
import { Database, Table, Columns } from 'lucide-react';

export const SchemaView: React.FC = () => {
    const { schema } = useStore();
    const tables = Object.keys(schema);

    return (
        <div style={{ padding: '10px', height: '100%', overflowY: 'auto' }}>
            <div style={{ display: 'flex', alignItems: 'center', marginBottom: '10px', color: 'var(--text-secondary)' }}>
                <Database size={16} style={{ marginRight: '8px' }} />
                <span style={{ fontWeight: 'bold' }}>EXPLORER</span>
            </div>

            {tables.length === 0 && (
                <div style={{ color: 'var(--text-secondary)', fontSize: '0.9rem' }}>
                    No schema loaded. Check connection.
                </div>
            )}

            {tables.map(tableName => (
                <div key={tableName} style={{ marginBottom: '8px' }}>
                    <div style={{ display: 'flex', alignItems: 'center', color: 'var(--text-primary)', cursor: 'pointer' }}>
                        <Table size={14} style={{ marginRight: '6px', color: 'var(--text-accent)' }} />
                        <span>{tableName}</span>
                    </div>
                    <div style={{ marginLeft: '20px', marginTop: '4px' }}>
                        {schema[tableName].columns.map(col => (
                            <div key={col.name} style={{ display: 'flex', fontSize: '0.85rem', color: 'var(--text-secondary)', marginBottom: '2px' }}>
                                <Columns size={12} style={{ marginRight: '6px', opacity: 0.7 }} />
                                <span style={{ marginRight: '8px' }}>{col.name}</span>
                                <span style={{ fontSize: '0.75rem', opacity: 0.5 }}>{col.type}</span>
                            </div>
                        ))}
                    </div>
                </div>
            ))}
        </div>
    );
};
