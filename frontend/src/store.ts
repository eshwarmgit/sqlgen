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
}

export const useStore = create<AppState>((set) => ({
    schema: {},
    currentSql: "SELECT 1;",
    isExecuting: false,
    logs: [],
    result: null,

    setSchema: (schema) => set({ schema }),
    setSql: (sql) => set({ currentSql: sql }),
    addLog: (type, message) => set((state) => ({
        logs: [...state.logs, { type, message, timestamp: Date.now() }]
    })),
    setResult: (result) => set({ result }),
    setExecuting: (isExecuting) => set({ isExecuting })
}));
