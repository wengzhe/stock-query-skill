---
name: stock-query
description: 股票实时查询技能，多数据源 fallback 机制。支持A股/港股的实时行情查询，自动在数据源失败时切换。
---

# 股票实时查询技能

基于 `stocks-ai-analyze` 仓库架构，使用 requests 实现，无需安装 akshare。

## 核心特性

### 🔄 多数据源 Fallback
- **主数据源**: 东方财富
- **备用数据源**: 新浪财经
- **自动切换**: 主数据源失败时自动切换到备用

### 🛡️ 重试机制
- 每个数据源自动重试 2 次
- 重试间隔 1 秒
- 所有数据源均失败时抛出错误

### 📊 支持数据
- 当前价格
- 涨跌额/涨跌幅
- 今开/昨收
- 最高/最低价
- 成交量/额
- 数据来源标注

## 使用方式

### 命令行

```bash
cd /home/agent/.openclaw/workspace/skills/stock-query/scripts

# 查询单只股票
./stock-query.sh 600519
./stock-query.sh 茅台

# 查询多只股票（逗号分隔）
./stock-query.sh 600519,000858,00700
```

### 对话中

```
爪爪，帮我查下茅台的股价
```
```
爪爪，600519怎么样了？
```
```
爪爪，腾讯和阿里今天的股价
```

## 测试

### 运行测试

```bash
cd /home/agent/.openclaw/workspace/skills/stock-query/scripts
./test.sh
```

### 测试内容

1. ✅ 东方财富数据源测试（A股/港股）
2. ✅ 新浪数据源测试（A股）
3. ✅ Fallback 集成测试
4. ✅ 端到端 CLI 模拟测试

### 预期输出

```
🧪 股票数据模块测试
📊 多数据源: 东方财富 → 新浪
🔄 Fallack 机制: 自动切换失败数据源
==================================================

=== 东方财富数据源测试 ===
  ✅ 东方财富-600519: OK (东方财富, 0.123s)
  ✅ 东方财富-000858: OK (东方财富, 0.098s)
  ...

=== 新浪数据源测试 ===
  ✅ 新浪-sh600519: OK (新浪, 0.087s)
  ...

=== Fallback 集成测试 ===
  ✅ fetch_realtime: OK (3 只股票)
     - 贵州茅台(600519): 1440.02 (-1.37%) [东方财富]
     ...

==================================================
📊 测试结果: 7/7 通过, 0 失败
✅ 所有测试通过！
```

## 支持的股票

### A股（代码/名称均支持）
- 600519 - 贵州茅台（茅台）
- 000858 - 五粮液
- 000333 - 美的集团（美的）
- 600036 - 招商银行（招行）

### 港股（4位代码）
- 00700 - 腾讯控股
- 09988 - 阿里巴巴
- 03690 - 美团

## 输出格式

```
📈 贵州茅台 (600519)                            
━━━━━━━━━━━━━━━━━━━━━━━━━
💰 当前价格: 1440.02
📈 涨跌幅: -1.37% (-19.98)
📊 今开: 1470.00 | 最高: 1460.05 | 最低: 1435.05
📦 成交量: 24152手 | 成交额: 35.07亿
🔌 数据源: 东方财富
```

## 技术架构

### 模块结构
```
scripts/
├── stock-query.sh      # Shell 入口
├── stock_query.py      # 主查询逻辑
├── stock_data.py       # 数据获取模块（fallback 核心）
└── test_stock_query.py # 测试模块
```

### 核心函数

#### 数据获取 (stock_data.py)
- `_retry(fn, retries, delay)` - 重试机制
- `_fallback(sources)` - 多数据源 fallback
- `fetch_realtime(codes)` - 主要入口

#### 数据源
- `_realtime_eastmoney(code)` - 东方财富 API
- `_realtime_sina(code)` - 新浪财经 API

#### 查询接口 (stock_query.py)
- `normalize_code(code)` - 代码规范化
- `format_stock(stock)` - 格式化输出

### 数据源优先级

1. **东方财富** （主数据源）
   - 支持A股/港股
   - 数据完整
   - 更新快

2. **新浪财经** （备用）
   - 支持A股（需sh/sz前缀）
   - 稳定性高
   - 自动切换

## 扩展方法

### 添加新股票

编辑 `stock_query.py` 中的 `STOCK_MAP`:

```python
STOCK_MAP = {
    "新股票名": "股票代码",
    # ...
}
```

### 添加新数据源

1. 在 `stock_data.py` 中实现 `_realtime_<provider>` 函数
2. 在 `fetch_realtime()` 中添加到 fallback 列表
3. 在测试文件中添加测试用例

## 依赖

- Python 3（系统自带）
- requests（`pip install requests`）

## 参考仓库

基于 wengzhe/stocks-ai-analyze 重新实现
- 保留: 多数据源 + fallback 架构
- 修改: 使用 requests 代替 akshare
- 优化: 聚焦实时行情，简化历史数据
