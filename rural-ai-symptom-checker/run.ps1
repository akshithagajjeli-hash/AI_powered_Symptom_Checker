# Rural AI Symptom Checker - Single Run Command
Write-Host "🚀 Starting Rural AI Symptom Checker..." -ForegroundColor Green
Write-Host ""

# Navigate to backend directory
Set-Location -Path "$PSScriptRoot\backend"

Write-Host "📦 Installing dependencies..." -ForegroundColor Yellow
pip install -r requirements.txt

Write-Host ""
Write-Host "🔥 Starting FastAPI server..." -ForegroundColor Cyan
Write-Host "🌐 Application will be available at: http://127.0.0.1:8000/" -ForegroundColor White
Write-Host ""

# Start the FastAPI server
uvicorn main:app --reload --host 127.0.0.1 --port 8000

Write-Host ""
Write-Host "✅ Server stopped." -ForegroundColor Green
Write-Host "Press any key to exit..." -ForegroundColor Gray
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")