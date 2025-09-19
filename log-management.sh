#!/bin/bash
# NFT Alert Bot 日志管理脚本

LOG_DIR="/var/log/nft-alert-bot"
PROJECT_DIR="/root/projects/okx-dex-nft-alert"

case "$1" in
    view)
        echo "📋 查看当前日志:"
        if [ -f "$LOG_DIR/nft-alert-bot.log" ]; then
            tail -20 "$LOG_DIR/nft-alert-bot.log"
        else
            echo "⚠️ 日志文件不存在，使用systemd日志:"
            journalctl -u nft-alert-bot.service -n 20 --no-pager
        fi
        ;;
    follow)
        echo "📊 实时监控日志 (按Ctrl+C停止):"
        if [ -f "$LOG_DIR/nft-alert-bot.log" ]; then
            tail -f "$LOG_DIR/nft-alert-bot.log"
        else
            journalctl -u nft-alert-bot.service -f
        fi
        ;;
    list)
        echo "📁 日志文件列表:"
        ls -lah "$LOG_DIR/"
        ;;
    clean)
        echo "🧹 手动清理旧日志..."
        "$PROJECT_DIR/cleanup-logs.sh"
        ;;
    rotate)
        echo "🔄 手动轮转日志..."
        logrotate -f /etc/logrotate.d/nft-alert-bot
        echo "✅ 日志轮转完成"
        ;;
    setup)
        echo "⚙️ 创建测试日志文件..."
        touch "$LOG_DIR/nft-alert-bot.log"
        echo "$(date) - 测试日志条目" >> "$LOG_DIR/nft-alert-bot.log"
        echo "✅ 测试文件已创建"
        ;;
    *)
        echo "NFT Alert Bot 日志管理工具"
        echo ""
        echo "使用方法: $0 {view|follow|list|clean|rotate|setup}"
        echo ""
        echo "命令说明:"
        echo "  view   - 查看最新20条日志"
        echo "  follow - 实时监控日志"
        echo "  list   - 列出所有日志文件"
        echo "  clean  - 手动清理旧日志"
        echo "  rotate - 手动轮转日志"
        echo "  setup  - 创建测试日志文件"
        echo ""
        echo "日志位置: $LOG_DIR"
        echo "自动清理: 每天凌晨1点"
        exit 1
        ;;
esac