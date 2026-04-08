#!/bin/bash
# 股票查询测试脚本

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PYTHON_SCRIPT="$SCRIPT_DIR/test_stock_query.py"

echo "🧪 运行股票查询模块测试..."
echo ""

python3 "$PYTHON_SCRIPT"
