#!/usr/bin/env bash
set -e

echo ""
echo "========================================"
echo "  S7 PLC MCP Server - 安装脚本 (Linux/macOS)"
echo "========================================"
echo ""

# 检查 Python
if ! command -v python3 &> /dev/null; then
    echo "[错误] 未找到 python3，请先安装 Python 3.11+"
    exit 1
fi

PYVER=$(python3 --version 2>&1)
echo "[信息] $PYVER"

# 安装依赖
echo ""
echo "[信息] 正在安装依赖..."
python3 -m pip install -r requirements.txt

# 验证安装
echo ""
echo "[信息] 验证安装..."
python3 -c "import snap7; print('  python-snap7 OK')"
python3 -c "from mcp.server import FastMCP; print('  mcp SDK OK')"

echo ""
echo "========================================"
echo "  安装完成！"
echo "========================================"
echo ""
echo "下一步: 编辑 mcporter.json 添加 s7-plc 条目"
echo "配置模板请见 README.md"
echo ""
