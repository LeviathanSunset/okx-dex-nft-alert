import telebot
import json
import time
import logging
import os
from datetime import datetime
from typing import Dict, List, Optional, Any
from nft_crawler import NFTCrawler
import threading
from dotenv import load_dotenv

# 加载环境变量
load_dotenv('config/.env')

# 设置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class NFTAlertBot:
    """NFT价格警报机器人"""
    
    def __init__(self, bot_token: str, chat_id: str, thread_id: str = None):
        self.bot = telebot.TeleBot(bot_token)
        self.chat_id = chat_id
        self.thread_id = thread_id  # 群组中的特定话题ID
        self.crawler = NFTCrawler()
        self.price_history = {}  # 存储价格历史
        self.alert_sent = set()  # 避免重复发送警报
        
        # 动态异常低价警报配置 - 高频监控
        self.alert_config = {
            "dynamic_low_price_threshold": 0.3,  # 低于均价30%触发异常警报
            "sample_size": 5,                    # 取前5个NFT计算均价
            "min_price_threshold": 0.0,          # 不过滤任何价格
            "check_interval": 2,                 # 2秒检查一次
            "max_alerts_per_hour": 30,           # 高频检查，增加警报限制
            "price_drop_threshold": 0.2          # 价格相对下降20%也触发警报
        }
        
        # 预设已经统一配置为1页5个NFT，无需额外修改
    
    def update_presets_for_alerts(self):
        """更新所有预设为第一页前5个NFT"""
        for preset_name in self.crawler.presets.list_presets():
            preset = self.crawler.presets.get_preset(preset_name)
            if preset:
                preset['page_size'] = 5  # 前5个
                preset['max_pages'] = 1  # 只看第一页
                
                # 如果没有指定项目，使用热门项目
                if not preset.get('projects'):
                    preset['projects'] = [3860506, 14779969]
    
    def send_alert(self, message: str, parse_mode: str = 'HTML') -> bool:
        """发送警报消息到Telegram"""
        try:
            if self.thread_id:
                # 发送到特定thread
                self.bot.send_message(
                    chat_id=self.chat_id,
                    text=message,
                    message_thread_id=self.thread_id,
                    parse_mode=parse_mode,
                    disable_web_page_preview=True
                )
            else:
                # 发送到群组
                self.bot.send_message(
                    chat_id=self.chat_id,
                    text=message,
                    parse_mode=parse_mode,
                    disable_web_page_preview=True
                )
            
            logger.info(f"警报发送成功: {message[:50]}...")
            return True
            
        except Exception as e:
            logger.error(f"发送警报失败: {e}")
            return False
    
    def analyze_price_anomaly(self, nft_data: Dict) -> Optional[str]:
        """分析价格异常"""
        try:
            current_price = float(nft_data.get('price', 0))
            nft_id = nft_data.get('id', 'unknown')
            project_id = nft_data.get('projectId', 'unknown')
            
            # 检查绝对低价
            if current_price <= self.alert_config['absolute_low_price']:
                return f"🚨 <b>超低价警报!</b>\n" \
                       f"💎 NFT: {nft_data.get('name', 'Unknown')}\n" \
                       f"💰 价格: <b>{current_price} SOL</b>\n" \
                       f"🏷️ 项目ID: {project_id}\n" \
                       f"🔗 ID: {nft_id}\n" \
                       f"⏰ 时间: {datetime.now().strftime('%H:%M:%S')}"
            
            # 检查价格历史变化
            if nft_id in self.price_history:
                historical_prices = self.price_history[nft_id]
                if len(historical_prices) >= 2:
                    previous_price = historical_prices[-2]
                    if previous_price > 0:
                        price_drop = (previous_price - current_price) / previous_price
                        
                        if price_drop >= self.alert_config['price_drop_threshold']:
                            return f"📉 <b>价格暴跌警报!</b>\n" \
                                   f"💎 NFT: {nft_data.get('name', 'Unknown')}\n" \
                                   f"💰 当前价格: <b>{current_price} SOL</b>\n" \
                                   f"📊 之前价格: {previous_price} SOL\n" \
                                   f"📉 跌幅: <b>{price_drop*100:.1f}%</b>\n" \
                                   f"🏷️ 项目ID: {project_id}\n" \
                                   f"⏰ 时间: {datetime.now().strftime('%H:%M:%S')}"
            
            # 更新价格历史
            if nft_id not in self.price_history:
                self.price_history[nft_id] = []
            
            self.price_history[nft_id].append(current_price)
            
            # 只保留最近10条记录
            if len(self.price_history[nft_id]) > 10:
                self.price_history[nft_id] = self.price_history[nft_id][-10:]
            
            return None
            
        except Exception as e:
            logger.error(f"价格分析错误: {e}")
            return None
    
    def scan_preset_for_alerts(self, preset_name: str) -> List[str]:
        """扫描特定预设寻找异常低价"""
        alerts = []
        
        try:
            logger.info(f"扫描预设: {preset_name}")
            
            # 获取NFT数据（模拟模式关闭，获取真实数据）
            results = self.crawler.crawl_with_preset(
                preset_name,
                dry_run=False  # 关闭模拟模式
            )
            
            if not results:
                logger.warning(f"预设 {preset_name} 未获取到数据")
                return alerts
            
            # 分析前5个NFT
            for i, nft in enumerate(results[:self.alert_config['min_items_check']]):
                alert_message = self.analyze_price_anomaly(nft)
                
                if alert_message:
                    # 添加预设信息
                    preset_info = f"📋 预设: <b>{preset_name}</b>\n"
                    full_alert = preset_info + alert_message
                    alerts.append(full_alert)
                    
                    # 避免重复警报
                    alert_key = f"{preset_name}_{nft.get('id', 'unknown')}_{datetime.now().hour}"
                    if alert_key not in self.alert_sent:
                        self.alert_sent.add(alert_key)
                        
                        # 发送警报
                        if self.send_alert(full_alert):
                            logger.info(f"发送警报: {preset_name} - {nft.get('name', 'Unknown')}")
                    
                    # 限制每小时警报数量
                    if len(alerts) >= self.alert_config['max_alerts_per_hour']:
                        break
            
        except Exception as e:
            logger.error(f"扫描预设 {preset_name} 时出错: {e}")
        
        return alerts
    
    def scan_all_presets(self) -> Dict[str, List[str]]:
        """扫描所有预设"""
        all_alerts = {}
        
        # 重点监控的预设 - 使用新的3个预设
        priority_presets = [
            "ultra_low_price",   # 异常低价监控
            "target_nft_1",      # 目标NFT项目1  
            "target_nft_2"       # 目标NFT项目2
        ]
        
        for preset_name in priority_presets:
            alerts = self.scan_preset_for_alerts(preset_name)
            if alerts:
                all_alerts[preset_name] = alerts
        
        return all_alerts
    
    def start_monitoring(self, interval: int = None):
        """开始监控"""
        if interval is None:
            interval = self.alert_config['check_interval']
        
        logger.info(f"开始NFT价格监控，检查间隔: {interval}秒")
        
        # 发送启动通知
        start_message = f"🤖 <b>NFT价格监控启动</b>\n" \
                       f"⏰ 检查间隔: {interval//60}分钟\n" \
                       f"📊 监控项目: 前{self.alert_config['min_items_check']}个NFT\n" \
                       f"💰 低价阈值: {self.alert_config['absolute_low_price']} SOL\n" \
                       f"📉 跌幅阈值: {self.alert_config['price_drop_threshold']*100}%\n" \
                       f"🕐 启动时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        
        self.send_alert(start_message)
        
        try:
            while True:
                try:
                    # 清理过期的警报记录
                    current_hour = datetime.now().hour
                    self.alert_sent = {k for k in self.alert_sent if k.endswith(str(current_hour))}
                    
                    # 扫描所有预设
                    all_alerts = self.scan_all_presets()
                    
                    if all_alerts:
                        summary = f"📊 <b>监控摘要</b> - {datetime.now().strftime('%H:%M')}\n"
                        total_alerts = sum(len(alerts) for alerts in all_alerts.values())
                        summary += f"🚨 发现 {total_alerts} 个价格异常"
                        
                        # 可选：发送摘要
                        if total_alerts > 3:  # 只有异常较多时才发送摘要
                            self.send_alert(summary)
                    
                    else:
                        logger.info("本轮扫描未发现价格异常")
                    
                    # 等待下次检查
                    time.sleep(interval)
                    
                except Exception as e:
                    logger.error(f"监控循环错误: {e}")
                    time.sleep(60)  # 出错时等待1分钟再重试
                    
        except KeyboardInterrupt:
            logger.info("监控被用户中断")
            stop_message = f"⏹️ <b>NFT价格监控已停止</b>\n" \
                          f"🕐 停止时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
            self.send_alert(stop_message)
    
    def test_alert(self):
        """测试警报功能"""
        test_message = f"🧪 <b>测试警报</b>\n" \
                      f"✅ Telegram机器人正常工作\n" \
                      f"📱 群组ID: {self.chat_id}\n" \
                      f"💬 Thread ID: {self.thread_id or '主群组'}\n" \
                      f"⏰ 测试时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        
        return self.send_alert(test_message)

class NFTAlertConfig:
    """警报配置管理"""
    
    def __init__(self, config_file: str = None):
        # 从环境变量加载配置
        self.config = self.load_from_env()
    
    def load_from_env(self) -> Dict:
        """从环境变量加载配置"""
        config = {
            "telegram": {
                "bot_token": os.getenv("TELEGRAM_BOT_TOKEN", ""),
                "chat_id": os.getenv("TELEGRAM_CHAT_ID", ""),
                "thread_id": os.getenv("TELEGRAM_THREAD_ID") or None
            },
            "monitoring": {
                "check_interval": int(os.getenv("ALERT_CHECK_INTERVAL", "300")),
                "price_drop_threshold": float(os.getenv("PRICE_DROP_THRESHOLD", "0.3")),
                "absolute_low_price": float(os.getenv("ABSOLUTE_LOW_PRICE", "0.1")),
                "min_items_check": int(os.getenv("MIN_ITEMS_CHECK", "5")),
                "max_alerts_per_hour": int(os.getenv("MAX_ALERTS_PER_HOUR", "10"))
            },
            "presets": [
                "popular_collections",
                "low_price_hunting",
                "new_listings"
            ]
        }
        
        return config
    
    def get_telegram_config(self) -> Dict:
        """获取Telegram配置"""
        return self.config.get("telegram", {})
    
    def get_monitoring_config(self) -> Dict:
        """获取监控配置"""
        return self.config.get("monitoring", {})
    
    def update_env_file(self, key: str, value: str):
        """更新.env文件中的配置"""
        env_file = 'config/.env'
        
        # 读取现有内容
        lines = []
        if os.path.exists(env_file):
            with open(env_file, 'r', encoding='utf-8') as f:
                lines = f.readlines()
        
        # 更新或添加配置
        key_found = False
        for i, line in enumerate(lines):
            if line.startswith(f"{key}="):
                lines[i] = f"{key}={value}\n"
                key_found = True
                break
        
        if not key_found:
            lines.append(f"{key}={value}\n")
        
        # 写回文件
        with open(env_file, 'w', encoding='utf-8') as f:
            f.writelines(lines)

def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description='NFT价格警报机器人')
    parser.add_argument('--test', action='store_true', help='测试警报功能')
    parser.add_argument('--interval', type=int, default=300, help='检查间隔（秒）')
    
    args = parser.parse_args()
    
    # 加载配置
    config_manager = NFTAlertConfig()
    telegram_config = config_manager.get_telegram_config()
    monitoring_config = config_manager.get_monitoring_config()
    
    # 检查配置
    if not telegram_config.get('bot_token') or not telegram_config.get('chat_id'):
        print("❌ 请在 config/.env 文件中设置 TELEGRAM_BOT_TOKEN 和 TELEGRAM_CHAT_ID")
        print("📝 参考配置文件: config/.env")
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
        
        if args.test:
            # 测试模式
            print("🧪 测试警报功能...")
            if alert_bot.test_alert():
                print("✅ 测试成功！")
            else:
                print("❌ 测试失败！")
        else:
            # 开始监控
            alert_bot.start_monitoring(args.interval)
            
    except Exception as e:
        logger.error(f"启动失败: {e}")
        print(f"❌ 启动失败: {e}")

if __name__ == "__main__":
    main()