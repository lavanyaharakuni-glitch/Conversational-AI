@echo off
echo ===================================================
echo   Pushing ConversaAI to GitHub Repository
echo   Repository: https://github.com/lavanyaharakuni-glitch/Conversational-AI.git
echo ===================================================
echo.

echo [1/5] Initializing Git repository...
git init

echo [2/5] Staging project files...
git add .

echo [3/5] Creating commit...
git commit -m "Initial commit: Complete ConversaAI conversational engine with Flask, NLP, and Gemini integration"

echo [4/5] Setting main branch and remote origin...
git branch -M main
git remote remove origin >nul 2>&1
git remote add origin https://github.com/lavanyaharakuni-glitch/Conversational-AI.git

echo [5/5] Pushing to GitHub...
git push -u origin main

echo.
if %ERRORLEVEL% EQU 0 (
    echo ===================================================
    echo   SUCCESS! All code has been pushed to GitHub.
    echo   View your repository at:
    echo   https://github.com/lavanyaharakuni-glitch/Conversational-AI
    echo ===================================================
) else (
    echo ===================================================
    echo   NOTE: If you were asked to sign in or encountered
    echo   an authentication error, please sign in via the
    echo   browser popup or enter your Personal Access Token.
    echo ===================================================
)
pause
