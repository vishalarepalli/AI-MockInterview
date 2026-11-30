@echo off
echo ==============================================
echo Running AI Interview Buddy Test Suite...
echo ==============================================
cd backend
call .\venv\Scripts\activate
pytest -v tests/test_api.py
pause
