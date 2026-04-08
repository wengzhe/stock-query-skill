#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""股票实时查询 - 多数据源 fallback 机制
基于 stocks-ai-analyze 仓库的架构，使用 requests 实现
"""

import sys
import time
from pathlib import Path

# 脚本目录
SCRIPT_DIR = Path(__file__).parent
sys.path.insert(0, str(SCRIPT_DIR))

try:
    import stock_data as sd
except ImportError:
    print("❌ 未找到 stock_data 模块")
    sys.exit(1)

# 新浪股票映射
STOCK_MAP = {
    "茅台": "600519", "贵州茅台": "600519",
    "五粮液": "000858",
    "美的": "000333", "美的集团": "000333",
    "招商银行": "600036", "招行": "600036",
    "腾讯": "00700",
    "阿里巴巴": "09988",
    "美团": "03690",
    "小米": "01810", "小米集团": "01810",
}

def normalize_code(code):
    """规范化股票代码"""
    code = code.strip()

    # 名称映射
    if code in STOCK_MAP:
        code = STOCK_MAP[code]

    return code

def fetch_realtime(codes):
    """获取实时行情（多数据源 fallback）"""
    return sd.fetch_realtime(codes)

def format_stock(stock):
    """格式化单只股票输出"""
    emoji = "📈" if stock["change"] > 0 else "📉" if stock["change"] < 0 else "➡️"
    change_str = f"+{stock['change_percent']:.2f}% ({stock['change']:+.2f})" if stock["change"] > 0 else f"{stock['change_percent']:.2f}% ({stock['change']:+.2f})"
    amount_billion = stock["amount"] / 100000000 if stock["amount"] else 0

    code = stock["code"].replace("sh", "").replace("sz", "").upper()

    output = f"""{emoji} {stock['name']} ({code}){' ' * 30}
━━━━━━━━━━━━━━━━━━━━━━━━━
💰 当前价格: {stock['current']:.2f}
📈 涨跌幅: {change_str}
📊 今开: {stock['open']:.2f} | 最高: {stock['high']:.2f} | 最低: {stock['low']:.2f}
📦 成交量: {stock['volume']}手 | 成交额: {amount_billion:.2f}亿"""
    return output

def main():
    if len(sys.argv) < 2:
        print("⚠️  用法: python3 stock_query.py <股票代码或名称>")
        print("  示例: python3 stock_query.py 600519")
        print("  示例: python3 stock_query.py 茅台")
        print("\n📊 支持的股票:")
        print("  A股: 茅台(600519), 五粮液(000858), 美的(000333), 招行(600036)")
        print("  港股: 腾讯(00700), 阿里巴巴(09988), 美团(03690)")
        sys.exit(1)

    # 支持多个股票（逗号分隔）
    queries = [q.strip() for q in sys.argv[1].split(',') if q.strip()]
    codes = [normalize_code(q) for q in queries]

    # 获取实时行情（带数据源信息）
    stocks = fetch_realtime(codes)

    if stocks:
        for stock in stocks:
            print(format_stock(stock))
            print(f"🔌 数据源: {stock['source']}")
            print()
    else:
        print(f"❌ 未找到股票: {sys.argv[1]}")
        print("💡 提示: 支持代码(600519/000858/00700)或名称(茅台/腾讯)")

if __name__ == "__main__":
    main()
