#!/usr/bin/env python3
import sys
import sys.path.insert(0, '.')
import sys.path.insert(0, '/home/agent/.openclaw/workspace/skills/stock-query/scripts')
import sys.path

sys.path.insert(0, '/home/agent/.openclaw/workspace/skills/stock-query/scripts')
from stock_data import _realtime_eastmoney

try:
    data = _realtime_eastmoney("600519")
    print(f"名称: {data['name']}")
    print(f"代码: {data['code']}")
    print(f"当前价: {data['current']} (原始: {data.get('_raw_current', 'N/A')})")
    print(f"涨跌幅: {data['change_percent']}")
except Exception as e:
    print(f"错误: {e}")
    import traceback
    traceback.print_exc()
