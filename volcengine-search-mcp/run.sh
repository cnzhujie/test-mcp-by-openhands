#!/bin/bash
# 火山引擎搜索MCP Server启动脚本

# 检查Python版本
python_version=$(python3 -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')
echo "Python版本: $python_version"

# 检查虚拟环境
if [ ! -d "venv" ]; then
    echo "虚拟环境不存在，正在创建..."
    python3 -m venv venv
fi

# 激活虚拟环境
if [ -f "venv/bin/activate" ]; then
    source venv/bin/activate
    echo "虚拟环境已激活"
else
    echo "错误：无法激活虚拟环境"
    exit 1
fi

# 检查依赖
if [ ! -f "requirements.txt" ]; then
    echo "错误：requirements.txt 文件不存在"
    exit 1
fi

# 安装依赖
echo "正在检查依赖..."
pip install -r requirements.txt

# 检查环境变量
if [ ! -f ".env" ]; then
    echo "警告：.env 文件不存在"
    echo "请复制 .env.example 为 .env 并填写你的API Key"
    cp .env.example .env
    echo "已创建 .env 文件，请编辑该文件并填写你的API Key"
    exit 1
fi

# 加载环境变量
export $(grep -v '^#' .env | xargs)

# 检查API Key
if [ -z "$VOLCENGINE_API_KEY" ] || [ "$VOLCENGINE_API_KEY" = "your_api_key_here" ]; then
    echo "错误：请先在 .env 文件中设置 VOLCENGINE_API_KEY"
    exit 1
fi

echo "API Key 已配置"
echo "启动火山引擎搜索MCP Server..."

# 运行MCP服务器
python main.py