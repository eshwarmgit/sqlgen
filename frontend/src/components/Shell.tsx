import React from 'react';
import { SchemaView } from './SchemaView';
import { SqlEditor } from './Editor';
import { Console } from './Console';
import { Results } from './Results';

export const Shell: React.FC = () => {
    return (
        <div style={{ display: 'grid', gridTemplateColumns: '250px 1fr 1fr', gridTemplateRows: '1fr 200px', height: '100vh', width: '100vw' }}>

            {/* Left Sidebar */}
            <div style={{
                gridRow: '1 / -1',
                gridColumn: '1 / 2',
                borderRight: '1px solid var(--border-color)',
                backgroundColor: 'var(--bg-sidebar)'
            }}>
                <SchemaView />
            </div>

            {/* Main Editor Area */}
            <div style={{
                gridRow: '1 / 2',
                gridColumn: '2 / 3',
                borderRight: '1px solid var(--border-color)',
                backgroundColor: 'var(--bg-primary)'
            }}>
                <SqlEditor />
            </div>

            {/* Right Results Area */}
            <div style={{
                gridRow: '1 / 2',
                gridColumn: '3 / 4',
                backgroundColor: 'var(--bg-primary)'
            }}>
                <Results />
            </div>

            {/* Bottom Console Area (spans 2 columns) */}
            <div style={{
                gridRow: '2 / 3',
                gridColumn: '2 / 4',
                borderTop: '1px solid var(--border-color)',
                backgroundColor: 'var(--bg-primary)'
            }}>
                <Console />
            </div>

        </div>
    );
};
