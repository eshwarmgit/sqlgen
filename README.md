# Offline AI SQL Agent

A privacy-first, offline AI system for interacting with MySQL databases using natural language.

## Architecture
- **Backend**: Python (FastAPI, SQLAlchemy, Pandas)
- **Frontend**: React (Vite, TypeScript, Monaco Editor)
- **AI**: Local LLM (via OpenAI-compatible API, e.g., Ollama)

## Prerequisites
1. **Python 3.10+** installed.
2. **Node.js 18+** installed.
3. **MySQL Database** running.
4. **Local LLM** (Optional, but recommended for NL features) e.g., [Ollama](https://ollama.com/) running on port 11434.

## Setup Instructions

### 1. Backend Setup
```bash
cd backend
python -m venv venv
# Windows
.\venv\Scripts\activate
# Linux/Mac
# source venv/bin/activate

pip install -r requirements.txt

# Rename .env.example to .env (already created as .env) and update DB credentials
```

### 2. Frontend Setup
```bash
cd frontend
npm install
npm install @monaco-editor/react recharts lucide-react axios zustand
npm run dev
```

### 3. Running the App

#### Quick Start (Single Command)
Simply run from the project root:
```bash
start_app.bat
```
This will open two terminal windows:
- Backend server at `http://localhost:8000`
- Frontend at `http://localhost:5173`

#### Manual Start (Alternative)
1. Start Backend: `cd backend && .\venv\Scripts\activate && uvicorn app.main:app --reload`
2. Start Frontend: `cd frontend && npm run dev`

## Features
- **Natural Language to SQL**: Convert plain English queries to SQL using local LLM
- **Human-Readable Error Messages**: SQL errors are automatically explained in simple language
- **Schema Viewer**: Browse database tables and columns
- **SQL Editor**: Monaco-based editor with syntax highlighting
- **Results Visualization**: View results as tables or charts
- **Safety Checks**: Warnings for destructive queries

