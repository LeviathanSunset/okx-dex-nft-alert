#!/bin/bash
# NFT Alert Bot 日志清理脚本

LOG_DIR="/var/log/nft-alert-bot"
DAYS_TO_KEEP=1

echo "🧹 开始清理NFT Alert Bot日志..."
echo "📁 日志目录: $LOG_DIR"
echo "⏰ 保留天数: $DAYS_TO_KEEP 天"

# 删除超过指定天数的日志文件
find "$LOG_DIR" -name "*.log*" -type f -mtime +$DAYS_TO_KEEP -exec rm -f {} \;

# 显示当前日志文件
echo "📋 当前日志文件:"
ls -lah "$LOG_DIR"

echo "✅ 日志清理完成"