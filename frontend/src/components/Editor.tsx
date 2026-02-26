import React from 'react';
import Editor from '@monaco-editor/react';
import { useStore } from '../store';
import { Play } from 'lucide-react';
import axios from 'axios';

export const SqlEditor: React.FC = () => {
    const { currentSql, setSql, setExecuting, addLog, setResult, fetchSchema, setLastExecutedSql } = useStore();

    const handleExecute = async () => {
        setExecuting(true);
        addLog('info', `Processing input...`);

        try {
            // ... (rest of logic same until success) ...

            // 1. Analyze / Generate SQL if NL
            addLog('info', 'Analyzing query intent...');
            const analyzeRes = await axios.post('/api/analyze', { text: currentSql });

            const { sql, explanation, safety } = analyzeRes.data;

            if (!safety.is_safe && safety.requires_confirmation) {
                if (!confirm(`WARNING: ${safety.warnings.join(' ')}\n\nDo you want to proceed?`)) {
                    setExecuting(false);
                    addLog('info', 'Execution cancelled by user.');
                    return;
                }
            }

            addLog('success', `Generated SQL: ${sql}`);
            addLog('info', `Explanation: ${explanation}`);

            // 2. Execute
            addLog('info', 'Executing query on database...');
            const execRes = await axios.post('/api/execute', { sql });

            if (execRes.data.success) {
                setResult(execRes.data);
                setLastExecutedSql(sql); // Show the code in results pane
                addLog('success', `Query executed successfully. ${execRes.data.row_count} rows returned.`);

                // Refresh schema in case table was created/dropped
                fetchSchema();
            } else {
                setResult({ success: false, error: execRes.data.error });
                addLog('error', `Execution Failed: ${execRes.data.error}`);
            }

        } catch (err: any) {
            addLog('error', `System Error: ${err.message}`);
        } finally {
            setExecuting(false);
        }
    };

    return (
        <div style={{ height: '100%', display: 'flex', flexDirection: 'column' }}>
            <div style={{
                padding: '8px',
                borderBottom: '1px solid var(--border-color)',
                display: 'flex',
                justifyContent: 'space-between',
                alignItems: 'center',
                background: 'var(--bg-secondary)'
            }}>
                <span style={{ fontSize: '0.9rem', color: 'var(--text-secondary)' }}>Input (SQL or Natural Language)</span>
                <button
                    onClick={handleExecute}
                    style={{
                        background: 'var(--text-success)',
                        color: 'var(--bg-primary)',
                        padding: '4px 12px',
                        borderRadius: '4px',
                        display: 'flex',
                        alignItems: 'center',
                        gap: '6px',
                        fontWeight: 'bold',
                        fontSize: '0.85rem'
                    }}
                >
                    <Play size={14} fill="currentColor" /> RUN
                </button>
            </div>
            <div style={{ flex: 1, paddingTop: '8px' }}>
                <Editor
                    height="100%"
                    defaultLanguage="sql"
                    theme="vs-dark"
                    value={currentSql}
                    onChange={(value) => setSql(value || '')}
                    options={{
                        minimap: { enabled: false },
                        fontSize: 14,
                        padding: { top: 10 },
                        automaticLayout: true
                    }}
                />
            </div>
        </div>
    );
};
