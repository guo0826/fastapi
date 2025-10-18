#!/bin/bash

# 企业OA系统登录页面启动脚本

echo "=========================================="
echo "企业OA系统登录页面"
echo "Enterprise OA System Login Page"
echo "=========================================="
echo ""

# 检查Python版本
if ! command -v python3 &> /dev/null; then
    echo "错误: 未找到Python3"
    echo "请先安装Python 3.8或更高版本"
    exit 1
fi

PYTHON_VERSION=$(python3 --version | cut -d' ' -f2 | cut -d'.' -f1,2)
echo "✓ Python版本: $PYTHON_VERSION"

# 检查并安装依赖
echo ""
echo "检查依赖包..."

if ! python3 -c "import fastapi" 2>/dev/null; then
    echo "正在安装依赖包..."
    pip3 install -r requirements.txt
else
    echo "✓ 依赖包已安装"
fi

# 启动应用
echo ""
echo "=========================================="
echo "启动应用..."
echo "=========================================="
echo ""
echo "访问地址: http://127.0.0.1:8000"
echo "测试账户:"
echo "  邮箱: admin@company.com"
echo "  密码: secret"
echo ""
echo "按 Ctrl+C 停止服务"
echo ""

uvicorn main:app --host 0.0.0.0 --port 8000 --reload
