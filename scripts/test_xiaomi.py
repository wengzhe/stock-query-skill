#!/usr/bin/env python3
import sys
sys.path.insert(0, '.')
from stock_data import fetch_realtime

try:
    stocks = fetch_realtime(['01810'])
    if stocks:
        s = stocks[0]
        print(f"✅ {s['name']}({s['code']}): {s['current']:.2f}, 涨跌{s['change_percent']:.2f}% [{s['source']}]")
        print(f"   今开: {s['open']:.2f}, 最高: {s['high']:.2f}, 最低: {s['low']:.2f}")
    else:
        print('❌ 未获取到数据')
except Exception as e:
    print(f"❌ 错误: {e}")
    import traceback
    traceback.print_exc()
