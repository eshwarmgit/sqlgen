import { useEffect } from 'react';
import { Shell } from './components/Shell';
import { useStore } from './store';

function App() {
    const { fetchSchema, addLog } = useStore();

    useEffect(() => {
        // Initial fetch
        fetchSchema().then((success) => {
            if (success) {
                addLog('success', 'Database schema loaded.');
            }
        });
    }, [fetchSchema, addLog]);

    return (
        <div className="app-container">
            <Shell />
        </div>
    );
}

export default App;
