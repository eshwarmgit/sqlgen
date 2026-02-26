@echo off
echo Starting SQLGen Application...

:: Start Backend
start "SQLGen Backend" cmd /k "cd backend && call venv\Scripts\activate && uvicorn app.main:app --reload"

:: Start Frontend 
start "SQLGen Frontend" cmd /k "cd frontend && npm run dev"

echo Servers started!
echo Backend: http://localhost:8000
echo Frontend: http://localhost:5173
