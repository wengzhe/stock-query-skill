#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""股票数据获取模块 - 多数据源 fallback 机制
基于 stocks-ai-analyze 仓库架构，使用 requests 实现
"""

import time
import requests

# ============================================================
# 核心工具函数
# ============================================================

def _retry(fn, retries=2, delay=1):
    """重试机制"""
    for i in range(retries):
        try:
            return fn()
        except Exception:
            if i == retries - 1:
                raise
            time.sleep(delay)


def _fallback(sources):
    """多数据源 fallback - 依次尝试，返回第一个成功的结果"""
    errors = []
    for name, fn in sources:
        try:
            data = fn()
            if data is not None:
                return data
        except Exception as e:
            errors.append(f"{name}: {type(e).__name__}: {e}")
        time.sleep(0.5)
    raise RuntimeError(f"所有数据源均失败: {'; '.join(errors)}")


# ============================================================
# 实时行情 - 东方财富 → 新浪
# ============================================================

def _realtime_eastmoney(code):
    """东方财富实时行情"""
    # 代码格式转换
    if code.startswith("sh"):
        secid = f"1.{code[2:]}"  # 1=沪市
    elif code.startswith("sz"):
        secid = f"0.{code[2:]}"  # 0=深市
    elif code.startswith("hk"):
        secid = f"116.{code[2:]}"  # 116=港股
    else:
        # 自动识别
        if code.isdigit() and len(code) == 5:
            secid = f"116.{code}"  # 港股（5位代码）
        elif code.isdigit() and len(code) == 4:
            secid = f"116.{code}"  # 港股（4位代码）
        elif code.startswith("6"):
            secid = f"1.{code}"  # 沪市
        else:
            secid = f"0.{code}"  # 深市

    # 使用 stock/get 接口（支持港股如小米01810）
    url = "http://push2.eastmoney.com/api/qt/stock/get"
    params = {
        "ut": "fa5fd1943c7b386f172d6893dbfba10b",
        "fltt": "2",
        "invt": "2",
        "volt": "2",
        "fields": "f43,f44,f45,f46,f47,f48,f50,f51,f52,f57,f58,f60,f107",
        "secid": secid
    }

    resp = requests.get(url, params=params, timeout=5)
    data = resp.json()

    if data.get("rc") != 0:
        raise ValueError(f"东方财富API错误: {data}")

    item = data.get("data", {})
    if not item:
        raise ValueError("未返回数据")

    # stock/get 接口字段映射
    # f43:当前价, f44:今开, f45:最低, f46:最高
    # f47:成交量, f48:成交额, f50:涨跌额, f51:涨跌幅(%)
    # f52:最低, f57:代码, f58:名称, f60:昨收, f107:市场

    code_result = item.get("f57", "")
    name = item.get("f58", "")
    current = item.get("f43", 0)
    open_price = item.get("f44", 0)
    low = item.get("f45", 0)
    high = item.get("f46", 0)
    volume = item.get("f47", 0)
    amount = item.get("f48", 0)
    pre_close = item.get("f60", 0)
    market = item.get("f107", 0)

    # 手动计算涨跌幅（API返回的f50/f51不准确）
    if pre_close > 0:
        change = current - pre_close
        change_percent = (change / pre_close) * 100
    else:
        change = 0
        change_percent = 0

    return {
        "name": name,
        "code": code_result,
        "current": current,
        "pre_close": pre_close,
        "change": change,
        "change_percent": change_percent,
        "open": open_price,
        "high": high,
        "low": low,
        "volume": volume,
        "amount": amount,
        "source": "东方财富"
    }


def _realtime_sina(code):
    """新浪实时行情（备用）"""
    # 新浪API
    url = f"http://hq.sinajs.cn/list={code}"

    resp = requests.get(url, timeout=5)
    resp.encoding = 'gbk'
    data = resp.text

    if not data or "var hq_str" not in data:
        raise ValueError("新浪无数据")

    # 解析新浪格式: var hq_str_sh600519="贵州茅台,1440.02,1445.00,..."
    value = data.split('"')[1].strip()
    if not value:
        raise ValueError("新浪返回空数据")

    fields = value.split(',')
    if len(fields) < 32:
        raise ValueError(f"新浪数据格式错误: {len(fields)} 个字段")

    name = fields[0]
    current = float(fields[3]) if fields[3] else 0
    pre_close = float(fields[2]) if fields[2] else 0
    open_price = float(fields[1]) if fields[1] else 0
    high = float(fields[4]) if fields[4] else 0
    low = float(fields[5]) if fields[5] else 0
    volume = int(fields[8]) if fields[8] else 0
    amount = float(fields[9]) if fields[9] else 0

    if pre_close > 0:
        change = current - pre_close
        change_percent = (change / pre_close) * 100
    else:
        change = 0
        change_percent = 0

    return {
        "name": name,
        "code": code,
        "current": current,
        "pre_close": pre_close,
        "change": change,
        "change_percent": change_percent,
        "open": open_price,
        "high": high,
        "low": low,
        "volume": volume,
        "amount": amount,
        "source": "新浪"
    }


def _realtime_tencent(code):
    """腾讯实时行情（备用）"""
    # 转换代码格式
    if code.startswith("sh"):
        tcode = f"sh{code[2:]}"
    elif code.startswith("sz"):
        tcode = f"sz{code[2:]}"
    elif code.startswith("hk"):
        tcode = f"hk{code[2:]}"
    elif code.isdigit() and (len(code) == 5 or len(code) == 4):
        tcode = f"hk{code}"  # 港股
    elif code.startswith("6"):
        tcode = f"sh{code}"  # 沪市
    else:
        tcode = f"sz{code}"  # 深市

    url = f"http://qt.gtimg.cn/q={tcode}"

    resp = requests.get(url, timeout=5)
    resp.encoding = 'gbk'
    data = resp.text

    if not data or 'v_' not in data:
        raise ValueError("腾讯无数据")

    # 解析腾讯格式: v_hk01810="100~小米集团-W~01810~32.640~..."
    value = data.split('"')[1]
    fields = value.split('~')

    if len(fields) < 45:
        raise ValueError(f"腾讯数据格式错误: {len(fields)} 个字段")

    name = fields[1]
    code_result = fields[2]
    current = float(fields[3]) if fields[3] else 0
    pre_close = float(fields[4]) if fields[4] else 0
    open_price = float(fields[5]) if fields[5] else 0
    high = float(fields[33]) if fields[33] else 0
    low = float(fields[34]) if fields[34] else 0
    volume = float(fields[6]) if fields[6] else 0
    amount = float(fields[37]) if fields[37] else 0

    if pre_close > 0:
        change = current - pre_close
        change_percent = (change / pre_close) * 100
    else:
        change = 0
        change_percent = 0

    return {
        "name": name,
        "code": code_result,
        "current": current,
        "pre_close": pre_close,
        "change": change,
        "change_percent": change_percent,
        "open": open_price,
        "high": high,
        "low": low,
        "volume": int(volume),
        "amount": amount,
        "source": "腾讯财经"
    }


def fetch_realtime(codes):
    """获取实时行情 - 东方财富 → 新浪 → 腾讯 fallback"""
    results = []

    for code in codes:
        try:
            stock = _fallback([
                ("东方财富", lambda: _retry(lambda: _realtime_eastmoney(code))),
                ("新浪", lambda: _retry(lambda: _realtime_sina(code))),
                ("腾讯", lambda: _retry(lambda: _realtime_tencent(code))),
            ])
            results.append(stock)
        except Exception as e:
            print(f"⚠️  获取 {code} 失败: {e}")

    return results


# ============================================================
# 测试函数（供 test_stock_query.py 使用）
# ============================================================

def _test_eastmoney(code):
    """测试东方财富数据源"""
    return _retry(lambda: _realtime_eastmoney(code))

def _test_sina(code):
    """测试新浪数据源"""
    return _retry(lambda: _realtime_sina(code))
