#!/usr/bin/env python3
"""
NFT Scanner - Telegram Bot Control
简化的NFT监控系统，通过Telegram机器人控制
"""

import os
import sys
from src.nft_alert_bot import NFTAlertBot, NFTAlertConfig
import logging

# 设置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def main():
    """主函数 - 启动Telegram机器人"""
    print("🤖 NFT Scanner - Telegram机器人启动中...")
    
    # 加载配置
    config_manager = NFTAlertConfig()
    telegram_config = config_manager.get_telegram_config()
    monitoring_config = config_manager.get_monitoring_config()
    
    # 检查配置
    if not telegram_config.get('bot_token') or not telegram_config.get('chat_id'):
        print("❌ 请在 config/.env 文件中设置 TELEGRAM_BOT_TOKEN 和 TELEGRAM_CHAT_ID")
        print("📝 参考配置文件: config/.env")
        print("\n💡 使用说明:")
        print("1. 配置好Telegram机器人后运行: python main.py")
        print("2. 在Telegram中使用指令:")
        print("   /alert - 查看监控状态")
        print("   /alert on - 开启监控") 
        print("   /alert off - 停止监控")
        return
    
    # 创建警报机器人
    try:
        alert_bot = NFTAlertBot(
            bot_token=telegram_config['bot_token'],
            chat_id=telegram_config['chat_id'],
            thread_id=telegram_config.get('thread_id')
        )
        
        # 更新警报配置
        alert_bot.alert_config.update(monitoring_config)
        
        print("✅ Telegram机器人配置成功")
        print(f"📱 群组ID: {telegram_config['chat_id']}")
        print("\n💡 在Telegram中使用以下指令:")
        print("   /alert - 查看监控状态")
        print("   /alert on - 开启监控")
        print("   /alert off - 停止监控")
        print("\n�️ 控制台监控模式:")
        print("   - 实时显示每次扫描结果")
        print("   - 显示NFT价格和异常检测")
        print("   - 2秒扫描间隔")
        print("\n�🚀 机器人正在运行，按 Ctrl+C 停止...")
        print("=" * 60)
        
        # 启动机器人轮询
        alert_bot.start_bot_polling()
            
    except KeyboardInterrupt:
        print("\n⏹️ 机器人已停止")
    except Exception as e:
        logger.error(f"启动失败: {e}")
        print(f"❌ 启动失败: {e}")

if __name__ == "__main__":
    main()