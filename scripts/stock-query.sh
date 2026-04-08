#!/bin/bash
# 股票实时查询脚本
# 支持A股/港股查询

QUERY="$1"

if [ -z "$QUERY" ]; then
    echo "⚠️  请提供股票代码或名称"
    echo "  示例: ./stock-query.sh 600519"
    echo "  示例: ./stock-query.sh 茅台"
    exit 1
fi

# 脚本目录
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PYTHON="$SCRIPT_DIR/stock_query.py"

if [ ! -f "$PYTHON" ]; then
    echo "❌ Python脚本不存在: $PYTHON"
    exit 1
fi

python3 "$PYTHON" "$QUERY"
