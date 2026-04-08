#!/bin/bash
# 每日小米股价推送脚本
# 时间: 每天 14:00
# 重试策略: 失败后延迟重试，10分钟内完成

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
STOCK_QUERY="$SCRIPT_DIR/stock-query.sh"
CODE="小米"
MAX_ATTEMPTS=5
TOTAL_TIMEOUT=600  # 10分钟

echo "🕐 小米股价推送任务启动: $(date '+%Y-%m-%d %H:%M:%S')"

start_time=$(date +%s)

for attempt in $(seq 1 $MAX_ATTEMPTS); do
    current_time=$(date +%s)
    elapsed=$((current_time - start_time))

    if [ $elapsed -ge $TOTAL_TIMEOUT ]; then
        echo "❌ 超时（10分钟），停止重试"
        exit 1
    fi

    echo "📍 第 $attempt 次尝试..."

    # 调用股票查询
    result=$($STOCK_QUERY "$CODE" 2>&1)

    if echo "$result" | grep -q "💰 当前价格"; then
        # 成功，推送到QQ
        echo "✅ 查询成功，准备推送"

        # 通过 openclaw 发送到QQ
        openclaw message send \
            --channel qqbot \
            --to "qqbot:c2c:1712D9E158DD6491F9410FD82CCE1BE4" \
            --message "📊 小米股价推送

$result"

        if [ $? -eq 0 ]; then
            echo "✅ 推送成功"
            exit 0
        else
            echo "⚠️  QQ推送失败，重试..."
        fi
    else
        echo "⚠️  查询失败: $result"
    fi

    # 延迟重试
    if [ $attempt -lt $MAX_ATTEMPTS ]; then
        sleep_time=$((attempt * 30))  # 30秒, 60秒, 90秒...
        echo "⏳ 延迟 $sleep_time 秒后重试..."
        sleep $sleep_time
    fi
done

echo "❌ 所有尝试均失败"
exit 1
