Write-Host "===================================================" -ForegroundColor Cyan
Write-Host "  Pushing ConversaAI to GitHub Repository" -ForegroundColor Cyan
Write-Host "  Repository: https://github.com/lavanyaharakuni-glitch/Conversational-AI.git" -ForegroundColor Cyan
Write-Host "===================================================" -ForegroundColor Cyan
Write-Host ""

Write-Host "[1/5] Initializing Git repository..." -ForegroundColor Yellow
git init

Write-Host "[2/5] Staging project files..." -ForegroundColor Yellow
git add .

Write-Host "[3/5] Creating commit..." -ForegroundColor Yellow
git commit -m "Initial commit: Complete ConversaAI conversational engine with Flask, NLP, and Gemini integration"

Write-Host "[4/5] Setting main branch and remote origin..." -ForegroundColor Yellow
git branch -M main
try { git remote remove origin } catch {}
git remote add origin https://github.com/lavanyaharakuni-glitch/Conversational-AI.git

Write-Host "[5/5] Pushing to GitHub..." -ForegroundColor Yellow
git push -u origin main

if ($LASTEXITCODE -eq 0) {
    Write-Host ""
    Write-Host "===================================================" -ForegroundColor Green
    Write-Host "  SUCCESS! All code has been pushed to GitHub." -ForegroundColor Green
    Write-Host "  View your repository at:" -ForegroundColor Green
    Write-Host "  https://github.com/lavanyaharakuni-glitch/Conversational-AI" -ForegroundColor Green
    Write-Host "===================================================" -ForegroundColor Green
} else {
    Write-Host ""
    Write-Host "===================================================" -ForegroundColor Red
    Write-Host "  Please complete authentication in the prompt/browser." -ForegroundColor Red
    Write-Host "===================================================" -ForegroundColor Red
}
