@echo off
echo ==============================================
echo Starting AI Interview Buddy Backend (FastAPI)...
echo ==============================================
cd backend
call .\venv\Scripts\activate
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
pause
