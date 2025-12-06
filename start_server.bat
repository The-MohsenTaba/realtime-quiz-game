@echo off
echo ========================================
echo 🎮 Django Quiz Game Server
echo ========================================
echo.

echo 🔧 Setting Django settings...
set DJANGO_SETTINGS_MODULE=quizgame.settings
echo ✓ DJANGO_SETTINGS_MODULE=%DJANGO_SETTINGS_MODULE%
echo.

echo 🔍 Checking installations...
python --version
if %ERRORLEVEL% NEQ 0 (
    echo ❌ Python not found!
    pause
    exit /b 1
)
where daphne >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo ❌ Daphne not found! Install with: pip install daphne
    pause
    exit /b 1
)
echo ✓ Daphne found
echo.

echo 🚀 Starting Daphne ASGI server on port 8000...
echo 📡 WebSocket URL: ws://127.0.0.1:8000/ws/game/[game_id]/
echo 🛑 Press Ctrl+C to stop the server
echo.

daphne -p 8000 quizgame.asgi:application

echo.
echo 👋 Server stopped.
pause