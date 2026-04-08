#!/usr/bin/env python3
import sys
import requests

sys.path.insert(0, '.')

url = "http://push2.eastmoney.com/api/qt/stock/get"
params = {
    "ut": "fa5fd1943c7b386f172d6893dbfba10b",
    "fltt": "2",
    "invt": "2",
    "volt": "2",
    "fields": "f43,f44,f45,f46,f47,f48,f50,f51,f52,f57,f58,f60,f107",
    "secid": "116.01810"
}

resp = requests.get(url, params=params, timeout=5)
data = resp.json()

print("原始数据:")
import json
print(json.dumps(data, indent=2, ensure_ascii=False))

item = data.get("data", {})
print("\n关键字段:")
print(f"f43 (当前价): {item.get('f43')}")
print(f"f50 (涨跌额): {item.get('f50')}")
print(f"f51 (涨跌幅): {item.get('f51')}")
print(f"f60 (昨收): {item.get('f60')}")

# 手动计算涨跌幅
current = item.get('f43', 0)
pre_close = item.get('f60', 0)
if pre_close > 0:
    calc_change = (current - pre_close) / pre_close * 100
    print(f"\n手动计算涨跌幅: {calc_change:.2f}%")
