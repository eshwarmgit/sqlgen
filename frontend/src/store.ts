import { create } from 'zustand';

interface SchemaTable {
    columns: { name: string; type: string }[];
    primary_key: string[];
    foreign_keys: any[];
}

interface AppState {
    schema: Record<string, SchemaTable>;
    currentSql: string;
    isExecuting: boolean;
    logs: { type: 'info' | 'error' | 'success'; message: string; timestamp: number }[];
    result: any;
    setSchema: (schema: Record<string, SchemaTable>) => void;
    setSql: (sql: string) => void;
    addLog: (type: 'info' | 'error' | 'success', message: string) => void;
    setResult: (result: any) => void;
    setExecuting: (loading: boolean) => void;
    lastExecutedSql: string | null;
    setLastExecutedSql: (sql: string | null) => void;
    fetchSchema: () => Promise<boolean>;
}

export const useStore = create<AppState>((set, get) => ({
    schema: {},
    currentSql: "SELECT 1;",
    isExecuting: false,
    logs: [],
    result: null,
    lastExecutedSql: null,

    setSchema: (schema) => set({ schema }),
    setSql: (sql) => set({ currentSql: sql }),
    addLog: (type, message) => set((state) => ({
        logs: [...state.logs, { type, message, timestamp: Date.now() }]
    })),
    setResult: (result) => set({ result }),
    setExecuting: (isExecuting) => set({ isExecuting }),
    setLastExecutedSql: (sql) => set({ lastExecutedSql: sql }),

    fetchSchema: async () => {
        try {
            const response = await fetch('/api/schema');
            const data = await response.json();

            if (data.error) {
                get().addLog('error', `Schema Error: ${data.error}`);
                return false;
            } else {
                set({ schema: data });
                return true;
            }
        } catch (e) {
            console.error("Schema fetch failed:", e);
            get().addLog('error', 'Network error: Could not reach backend to fetch schema.');
            return false;
        }
    }
}));
