@echo off
REM 火山引擎搜索MCP Server启动脚本（Windows）

REM 检查Python版本
python --version
if errorlevel 1 (
    echo 错误：Python未安装或不在PATH中
    pause
    exit /b 1
)

REM 检查虚拟环境
if not exist "venv" (
    echo 虚拟环境不存在，正在创建...
    python -m venv venv
)

REM 激活虚拟环境
call venv\Scripts\activate.bat
if errorlevel 1 (
    echo 错误：无法激活虚拟环境
    pause
    exit /b 1
)

REM 检查依赖
if not exist "requirements.txt" (
    echo 错误：requirements.txt 文件不存在
    pause
    exit /b 1
)

REM 安装依赖
echo 正在检查依赖...
pip install -r requirements.txt

REM 检查环境变量文件
if not exist ".env" (
    echo 警告：.env 文件不存在
    echo 请复制 .env.example 为 .env 并填写你的API Key
    copy .env.example .env
    echo 已创建 .env 文件，请编辑该文件并填写你的API Key
    pause
    exit /b 1
)

REM 检查API Key
setlocal enabledelayedexpansion
set API_KEY_FOUND=0
for /f "usebackq tokens=1,2 delims==" %%i in (".env") do (
    if "%%i"=="VOLCENGINE_API_KEY" (
        if not "%%j"=="your_api_key_here" (
            set API_KEY_FOUND=1
        )
    )
)

if !API_KEY_FOUND! equ 0 (
    echo 错误：请先在 .env 文件中设置 VOLCENGINE_API_KEY
    pause
    exit /b 1
)

echo API Key 已配置
echo 启动火山引擎搜索MCP Server...

REM 运行MCP服务器
python main.py

pause