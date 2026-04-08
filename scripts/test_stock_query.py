#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""股票数据模块测试 - 验证多数据源 fallback 机制"""

import sys
from stock_data import (
    # 公开接口
    fetch_realtime,
    # 内部数据源（单独测试）
    _test_eastmoney,
    _test_sina,
)

PASS, FAIL, TOTAL = 0, 0, 0


def check(name, fn, validate=None):
    """测试单个函数"""
    global PASS, FAIL, TOTAL
    TOTAL += 1
    try:
        import time
        t0 = time.time()
        result = fn()
        elapsed = time.time() - t0

        assert result is not None, "返回结果为None"
        assert result.get("name"), "缺少name字段"
        assert result.get("current", 0) >= 0, "当前价格异常"

        if validate:
            validate(result)

        PASS += 1
        print(f"  ✅ {name}: OK ({result['source']}, {elapsed:.3f}s)")
        return result
    except Exception as e:
        FAIL += 1
        print(f"  ❌ {name}: {type(e).__name__}: {e}")
        return None


def assert_fields(data, required):
    """验证必需字段"""
    missing = [f for f in required if f not in data]
    assert not missing, f"缺少字段: {missing}"


# ============================================================
# 单数据源测试
# ============================================================

def test_realtime_eastmoney():
    print("\n=== 东方财富数据源测试 ===")
    A_STOCKS = ["600519", "000858", "000333"]
    HK_STOCKS = ["00700", "09988"]

    for code in A_STOCKS + HK_STOCKS:
        check(f"东方财富-{code}", lambda c=code: _test_eastmoney(c),
              lambda d: assert_fields(d, ["name", "current", "change_percent"]))


def test_realtime_sina():
    print("\n=== 新浪数据源测试 ===")
    # 新浪需要带前缀
    A_STOCKS = ["sh600519", "sz000858", "sz000333"]

    for code in A_STOCKS:
        check(f"新浪-{code}", lambda c=code: _test_sina(c),
              lambda d: assert_fields(d, ["name", "current", "change_percent"]))


# ============================================================
# Fallback 集成测试
# ============================================================

def test_fetch_realtime():
    print("\n=== Fallback 集成测试 ===")
    codes = ["600519", "000858", "00700"]
    results = fetch_realtime(codes)

    global PASS, FAIL, TOTAL
    TOTAL += 1

    if results and len(results) == len(codes):
        PASS += 1
        print(f"  ✅ fetch_realtime: OK ({len(results)} 只股票)")
        for stock in results:
            change_str = f"+{stock['change_percent']:.2f}%" if stock['change'] > 0 else f"{stock['change_percent']:.2f}%"
            print(f"     - {stock['name']}({stock['code']}): {stock['current']:.2f} ({change_str}) [{stock['source']}]")
    else:
        FAIL += 1
        print(f"  ❌ fetch_realtime: 期望 {len(codes)} 只, 实际 {len(results) if results else 0} 只")


# ============================================================
# 端到端测试（模拟命令行使用）
# ============================================================

def test_cli_simulation():
    """模拟命令行使用场景"""

    # 模拟: 茅台
    print(f"\n=== 模拟查询 ===")
    print(">>> 查询: 茅台")

    try:
        import stock_query
        stocks = stock_query.fetch_realtime(["600519"])
        if stocks:
            print(stock_query.format_stock(stocks[0]))
            print()
        else:
            print("❌ 未获取到数据")
    except Exception as e:
        print(f"❌ 查询失败: {e}")


# ============================================================
# 主程序
# ============================================================

if __name__ == "__main__":
    print("🧪 股票数据模块测试")
    print("📊 多数据源: 东方财富 → 新浪")
    print("🔄 Fallack 机制: 自动切换失败数据源")
    print("=" * 50)

    test_realtime_eastmoney()
    test_realtime_sina()
    test_fetch_realtime()
    test_cli_simulation()

    print(f"\n{'=' * 50}")
    print(f"📊 测试结果: {PASS}/{TOTAL} 通过, {FAIL} 失败")

    if FAIL == 0:
        print("✅ 所有测试通过！")
        sys.exit(0)
    else:
        print(f"⚠️  有 {FAIL} 个测试失败")
        sys.exit(1)
