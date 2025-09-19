#!/bin/bash
# NFT Alert Bot 服务管理脚本

case "$1" in
    start)
        echo "🚀 启动NFT Alert Bot服务..."
        sudo systemctl start nft-alert-bot.service
        ;;
    stop)
        echo "⏹️ 停止NFT Alert Bot服务..."
        sudo systemctl stop nft-alert-bot.service
        ;;
    restart)
        echo "🔄 重启NFT Alert Bot服务..."
        sudo systemctl restart nft-alert-bot.service
        ;;
    status)
        echo "📊 NFT Alert Bot服务状态:"
        sudo systemctl status nft-alert-bot.service --no-pager
        ;;
    logs)
        echo "📋 NFT Alert Bot服务日志:"
        sudo journalctl -u nft-alert-bot.service -f
        ;;
    enable)
        echo "✅ 启用NFT Alert Bot开机自启..."
        sudo systemctl enable nft-alert-bot.service
        ;;
    disable)
        echo "❌ 禁用NFT Alert Bot开机自启..."
        sudo systemctl disable nft-alert-bot.service
        ;;
    *)
        echo "使用方法: $0 {start|stop|restart|status|logs|enable|disable}"
        echo ""
        echo "命令说明:"
        echo "  start   - 启动服务"
        echo "  stop    - 停止服务"
        echo "  restart - 重启服务"
        echo "  status  - 查看状态"
        echo "  logs    - 查看实时日志"
        echo "  enable  - 启用开机自启"
        echo "  disable - 禁用开机自启"
        exit 1
        ;;
esac