# 煤矿设备检修监管平台启动脚本

Write-Host "========================================" -ForegroundColor Green
Write-Host "  煤矿设备检修监管平台启动脚本" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green

# 检查Python
Write-Host "`n[1/4] 检查Python环境..." -ForegroundColor Yellow
$pythonVersion = python --version 2>&1
if ($LASTEXITCODE -ne 0) {
    Write-Host "错误: 未找到Python，请安装Python 3.11+" -ForegroundColor Red
    exit 1
}
Write-Host "✓ $pythonVersion" -ForegroundColor Green

# 检查Node.js
Write-Host "`n[2/4] 检查Node.js环境..." -ForegroundColor Yellow
$nodeVersion = & cmd /c "node --version" 2>&1
if ($LASTEXITCODE -ne 0) {
    Write-Host "错误: 未找到Node.js，请安装Node.js 18+" -ForegroundColor Red
    exit 1
}
Write-Host "✓ $nodeVersion" -ForegroundColor Green

# 安装后端依赖
Write-Host "`n[3/4] 安装后端依赖..." -ForegroundColor Yellow
Set-Location -Path "backend"

# 创建虚拟环境
if (-not (Test-Path "venv")) {
    Write-Host "创建Python虚拟环境..." -ForegroundColor Cyan
    python -m venv venv
}

# 激活虚拟环境并安装依赖
Write-Host "安装Python依赖..." -ForegroundColor Cyan
& .\venv\Scripts\Activate.ps1
pip install -r requirements.txt

Set-Location -Path ".."

# 安装前端依赖
Write-Host "`n[4/4] 安装前端依赖..." -ForegroundColor Yellow
Set-Location -Path "frontend"

# 使用cmd运行npm（避免执行策略问题）
& cmd /c "npm install"

Set-Location -Path ".."

Write-Host "`n========================================" -ForegroundColor Green
Write-Host "  依赖安装完成！" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green

Write-Host "`n启动说明：" -ForegroundColor Cyan
Write-Host "1. 启动后端：" -ForegroundColor White
Write-Host "   cd backend" -ForegroundColor Gray
Write-Host "   .\venv\Scripts\Activate.ps1" -ForegroundColor Gray
Write-Host "   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000" -ForegroundColor Gray

Write-Host "`n2. 启动前端（新终端）：" -ForegroundColor White
Write-Host "   cd frontend" -ForegroundColor Gray
Write-Host "   npm run dev" -ForegroundColor Gray

Write-Host "`n3. 访问地址：" -ForegroundColor White
Write-Host "   前端: http://localhost:3000" -ForegroundColor Gray
Write-Host "   后端API: http://localhost:8000" -ForegroundColor Gray
Write-Host "   API文档: http://localhost:8000/docs" -ForegroundColor Gray

Write-Host "`n按任意键退出..." -ForegroundColor Yellow
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
