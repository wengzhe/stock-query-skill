#!/usr/bin/env python3
# 简单测试
import sys
sys.path.insert(0, '.')
from stock_data import fetch_realtime

try:
    stocks = fetch_realtime(['600519'])
    if stocks:
        s = stocks[0]
        print(f"✅ {s['name']}({s['code']}): {s['current']:.2f}, 涨跌{s['change_percent']:.2f}% [{s['source']}]")
    else:
        print('❌ 未获取到数据')
except Exception as e:
    print(f"❌ 错误: {e}")
    import traceback
    traceback.print_exc()
