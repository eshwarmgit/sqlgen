import React, { useEffect } from 'react';
import { Shell } from './components/Shell';
import { useStore } from './store';
import axios from 'axios';

function App() {
    const { setSchema, addLog } = useStore();

    useEffect(() => {
        // Initial fetch of schema
        const fetchSchema = async () => {
            try {
                const res = await axios.get('/api/schema');
                if (res.data.error) {
                    addLog('error', res.data.error);
                } else {
                    setSchema(res.data);
                    addLog('success', 'Database schema loaded.');
                }
            } catch (e) {
                addLog('error', 'Failed to connect to backend. Is it running?');
            }
        };

        fetchSchema();
    }, [setSchema, addLog]);

    return (
        <div className="app-container">
            <Shell />
        </div>
    );
}

export default App;
