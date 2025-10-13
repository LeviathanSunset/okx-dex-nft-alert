import telebot
import json
import time
import logging
import os
from datetime import datetime
from typing import Dict, List, Optional, Any
from .nft_crawler import NFTCrawler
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
        self.monitoring_active = False  # 监控状态
        self.monitoring_thread = None  # 监控线程
        self.historical_averages = {}  # 存储每个预设的历史均值
        
        # 动态异常低价警报配置 - 高频监控
        self.alert_config = {
            "dynamic_low_price_threshold": 0.3,  # 低于均价30%触发异常警报
            "sample_size": 5,                    # 取前5个NFT计算均价
            "min_price_threshold": 0.0,          # 不过滤任何价格
            "check_interval": 2,                 # 2秒检查一次
            "max_alerts_per_hour": 30,           # 高频检查，增加警报限制
            "price_drop_threshold": 0.2,         # 价格相对下降20%也触发警报
            "historical_sample_size": 20         # 历史均值样本大小
        }
        
        # 预设已经统一配置为1页5个NFT，无需额外修改
        
        # 设置机器人命令处理
        self.setup_bot_handlers()
    
    def setup_bot_handlers(self):
        """设置机器人命令处理"""

        @self.bot.message_handler(commands=['alert'])
        def handle_alert_command(message):
            """处理 /alert 命令"""
            self.handle_alert_command(message)

    def handle_alert_command(self, message):
            """处理 /alert 命令"""
            try:
                parts = message.text.split()
                if len(parts) == 1:
                    # 只有 /alert，显示状态
                    status = "🟢 监控中" if self.monitoring_active else "🔴 已停止"
                    response = f"📊 <b>NFT监控状态</b>\n" \
                              f"状态: {status}\n" \
                              f"检查频率: 2秒\n" \
                              f"监控项目:\n" \
                              f"  • 目标NFT项目1\n" \
                              f"  • 目标NFT项目2\n\n" \
                              f"💡 使用方法:\n" \
                              f"/alert on - 开启监控\n" \
                              f"/alert off - 停止监控"
                    self.send_message(response)
                    
                elif len(parts) == 2:
                    command = parts[1].lower()
                    
                    if command == "on":
                        if not self.monitoring_active:
                            self.start_monitoring_thread()
                            response = "✅ <b>NFT监控已开启</b>\n" \
                                      f"⏰ 每2秒扫描一次\n" \
                                      f"🎯 同时监控:\n" \
                                      f"  • 目标NFT项目1\n" \
                                      f"  • 目标NFT项目2"
                        else:
                            response = "⚠️ 监控已经在运行中"
                        self.send_message(response)
                        
                    elif command == "off":
                        if self.monitoring_active:
                            self.stop_monitoring_thread()
                            response = "⏹️ <b>NFT监控已停止</b>"
                        else:
                            response = "⚠️ 监控已经是停止状态"
                        self.send_message(response)
                        
                    else:
                        response = "❌ 未知命令\n使用: /alert on 或 /alert off"
                        self.send_message(response)
                        
                else:
                    response = "❌ 命令格式错误\n使用: /alert [on|off]"
                    self.send_message(response)
                    
            except Exception as e:
                logger.error(f"处理alert命令错误: {e}")
                self.send_message("❌ 命令处理出错")
    
    def send_message(self, message: str):
        """发送消息到Telegram"""
        try:
            if self.thread_id:
                self.bot.send_message(
                    chat_id=self.chat_id,
                    text=message,
                    parse_mode='HTML',
                    message_thread_id=self.thread_id
                )
            else:
                self.bot.send_message(
                    chat_id=self.chat_id,
                    text=message,
                    parse_mode='HTML'
                )
        except Exception as e:
            logger.error(f"发送消息失败: {e}")
    
    def start_monitoring_thread(self):
        """启动监控线程"""
        if self.monitoring_active:
            return
            
        self.monitoring_active = True
        self.monitoring_thread = threading.Thread(target=self._monitoring_loop, daemon=True)
        self.monitoring_thread.start()
        logger.info("监控线程已启动")
    
    def stop_monitoring_thread(self):
        """停止监控线程"""
        self.monitoring_active = False
        if self.monitoring_thread:
            self.monitoring_thread.join(timeout=5)
        logger.info("监控线程已停止")
    
    def _monitoring_loop(self):
        """监控主循环"""
        while self.monitoring_active:
            try:
                # 清理过期的警报记录
                current_hour = datetime.now().hour
                self.alert_sent = {k for k in self.alert_sent if k.endswith(str(current_hour))}
                
                # 扫描所有预设
                all_alerts = self.scan_all_presets()

                if all_alerts:
                    total_alerts = sum(len(alerts) for alerts in all_alerts.values())
                    if total_alerts > 0:
                        logger.info(f"发现 {total_alerts} 个价格异常")
                else:
                    logger.info("本轮扫描未发现价格异常")
                
                # 等待2秒
                time.sleep(2)
                
            except Exception as e:
                logger.error(f"监控循环错误: {e}")
                time.sleep(10)  # 出错时等待10秒再重试
    
    def start_bot_polling(self):
        """启动机器人轮询"""
        logger.info("启动Telegram机器人...")
        try:
            self.bot.polling(none_stop=True, interval=0)
        except Exception as e:
            logger.error(f"机器人运行错误: {e}")
            # 重启机器人
            time.sleep(5)
            self.start_bot_polling()
    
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
    
    def update_historical_average(self, preset_name: str, current_average: float):
        """更新预设的历史均值记录"""
        if preset_name not in self.historical_averages:
            self.historical_averages[preset_name] = []
        
        # 添加当前均值到历史记录
        self.historical_averages[preset_name].append(current_average)
        
        # 只保留最近的指定数量记录
        max_records = self.alert_config['historical_sample_size']
        if len(self.historical_averages[preset_name]) > max_records:
            self.historical_averages[preset_name] = self.historical_averages[preset_name][-max_records:]
    
    def get_historical_average(self, preset_name: str) -> Optional[float]:
        """获取预设的历史均值"""
        if preset_name not in self.historical_averages:
            return None
        
        history = self.historical_averages[preset_name]
        if len(history) == 0:
            return None
        
        # 计算历史均值的平均值
        return sum(history) / len(history)
    
    def generate_nft_link(self, nft_data: Dict) -> str:
        """生成NFT的OKX链接"""
        try:
            # 获取必要的字段
            contract_address = nft_data.get('contractAddress', '')
            token_id = nft_data.get('tokenId', '')
            project_id = nft_data.get('projectId') or nft_data.get('project', '')
            
            # 根据项目ID确定链类型 (更可靠的方法)
            solana_projects = {3860506}  # Solana项目ID集合
            ethereum_projects = {14779969}  # Ethereum项目ID集合
            
            # 确定链名称
            if project_id in solana_projects:
                chain_name = 'sol'
            elif project_id in ethereum_projects:
                chain_name = 'eth'
            else:
                # 后备方案：尝试从chain字段获取
                chain = nft_data.get('chain', 1)
                chain_names = {
                    1: 'eth',      # Ethereum
                    56: 'bsc',     # BSC
                    137: 'polygon', # Polygon
                    1101: 'sol'    # Solana
                }
                chain_name = chain_names.get(chain, 'eth')  # 默认ETH
            
            # 构造OKX NFT链接
            if contract_address and token_id:
                link = f"https://web3.okx.com/nft/asset/{chain_name}/{contract_address}/{token_id}"
                return link
            else:
                # 如果缺少信息，返回项目页面
                if project_id:
                    return f"https://web3.okx.com/nft/collection/{chain_name}/{project_id}"
                else:
                    return "https://web3.okx.com/nft"
                    
        except Exception as e:
            logger.error(f"生成NFT链接失败: {e}")
            return "https://web3.okx.com/nft"
    
    def get_project_currency(self, nft_data: Dict) -> str:
        """根据项目ID获取对应的货币符号"""
        project_id = nft_data.get('projectId') or nft_data.get('project', '')
        
        # 根据项目ID确定货币类型
        solana_projects = {3860506}
        
        if project_id in solana_projects:
            return "SOL"
        else:
            return "ETH"  # 默认为ETH

    def send_alert(self, message: str, parse_mode: str = 'HTML') -> bool:
        """发送警报消息到Telegram"""
        self.send_message(message)
        return True
    
    def analyze_price_anomaly(self, nft_data: Dict) -> Optional[str]:
        """分析价格异常"""
        try:
            current_price = float(nft_data.get('price', 0))
            nft_id = nft_data.get('id', 'unknown')
            project_id = nft_data.get('projectId', 'unknown')
            currency = self.get_project_currency(nft_data)
            
            # 检查绝对低价
            if current_price <= self.alert_config['absolute_low_price']:
                return f"🚨 <b>超低价警报!</b>\n" \
                       f"💎 NFT: {nft_data.get('name', 'Unknown')}\n" \
                       f"💰 价格: <b>{current_price} {currency}</b>\n" \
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
                                   f"💰 当前价格: <b>{current_price} {currency}</b>\n" \
                                   f"📊 之前价格: {previous_price} {currency}\n" \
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
            print(f"   🔎 扫描预设: {preset_name}")
            logger.info(f"扫描预设: {preset_name}")
            
            # 获取NFT数据（模拟模式关闭，获取真实数据）
            results = self.crawler.crawl_with_preset(
                preset_name,
                dry_run=False  # 关闭模拟模式
            )
            
            if not results:
                print(f"   ⚠️ 预设 {preset_name} 未获取到数据")
                logger.warning(f"预设 {preset_name} 未获取到数据")
                return alerts
            
            if len(results) == 0:
                print(f"   ℹ️ 预设 {preset_name} 返回空数据（可能需要认证）")
                return alerts
            
            print(f"   📦 获取到 {len(results)} 个NFT数据，分析前5个...")
            
            # 先收集所有有效价格来计算均值
            valid_prices = []
            nft_data_list = []
            
            for i, nft in enumerate(results[:5]):
                if not isinstance(nft, dict):
                    continue
                
                # 获取价格信息
                price_info = nft.get('sale') or nft.get('lastPrice') or {}
                price_usd = price_info.get('usdPrice', 0)
                
                try:
                    price_float = float(price_usd) if price_usd else 0.0
                    if price_float > 0:  # 只计算有效价格
                        valid_prices.append(price_float)
                        nft_data_list.append((nft, price_float, i+1))
                except (ValueError, TypeError):
                    continue
            
            # 计算当前批次的均值并更新历史记录
            if len(valid_prices) >= 2:  # 至少需要2个有效价格
                current_batch_average = sum(valid_prices) / len(valid_prices)
                
                # 更新历史均值记录
                self.update_historical_average(preset_name, current_batch_average)
                
                # 获取历史均值用于异常检测
                historical_avg = self.get_historical_average(preset_name)
                
                if historical_avg is not None:
                    # 使用历史均值计算阈值
                    threshold_price = historical_avg * 0.7  # 低于历史均值30%的阈值
                    history_count = len(self.historical_averages[preset_name])
                    
                    print(f"   📊 价格分析: 当前批次均价${current_batch_average:.2f}, 历史均价${historical_avg:.2f} (基于{history_count}次记录)")
                    print(f"   🎯 异常阈值: ${threshold_price:.2f} (历史均值的70%)")
                else:
                    # 如果没有足够的历史数据，使用当前批次均值
                    threshold_price = current_batch_average * 0.7
                    print(f"   📊 价格分析: 当前批次均价${current_batch_average:.2f} (首次检测，无历史数据)")
                    print(f"   🎯 异常阈值: ${threshold_price:.2f} (当前均值的70%)")
                
                # 检查每个NFT是否低于阈值
                for nft, price_float, nft_index in nft_data_list:
                    nft_name = nft.get('name', f'未知NFT#{nft_index}')
                    price_info = nft.get('sale') or nft.get('lastPrice') or {}
                    price_currency = price_info.get('currency', 'USD')
                    price_amount = price_info.get('price', 0)
                    currency_amount = float(price_amount) if price_amount else 0.0
                    
                    print(f"     💎 NFT {nft_index}: {nft_name}")
                    print(f"        💰 价格: ${price_float:.2f} USD ({currency_amount:.4f} {price_currency})")
                    
                    # 价格异常检测 - 使用历史均值进行检测
                    if price_float < threshold_price:
                        # 计算折扣百分比 - 使用历史均值或当前均值
                        reference_price = historical_avg if historical_avg is not None else current_batch_average
                        discount_percent = ((reference_price - price_float) / reference_price) * 100
                        
                        # 生成NFT链接
                        nft_link = self.generate_nft_link(nft)
                        
                        alert_message = f"🚨 <b>低价警报!</b>\n" \
                                       f"💎 NFT: {nft_name}\n" \
                                       f"💰 当前价格: <b>${price_float:.2f} USD</b>\n" \
                                       f"📊 参考价格: ${reference_price:.2f} USD\n" \
                                       f"📉 折扣: <b>{discount_percent:.1f}%</b>\n" \
                                       f"🏷️ 项目: {preset_name}\n" \
                                       f"🔗 链接: {nft_link}\n" \
                                       f"⏰ 时间: {datetime.now().strftime('%H:%M:%S')}"
                        
                        print(f"        🚨 价格异常: 低于均值{discount_percent:.1f}%")
                        alerts.append(alert_message)
                        
                        # 避免重复警报
                        alert_key = f"{preset_name}_{nft.get('id', 'unknown')}_{datetime.now().hour}"
                        if alert_key not in self.alert_sent:
                            self.alert_sent.add(alert_key)
                            
                            # 发送警报
                            if self.send_alert(alert_message):
                                logger.info(f"发送警报: {preset_name} - {nft_name}")
                    
                    # 限制每小时警报数量
                    if len(alerts) >= self.alert_config['max_alerts_per_hour']:
                        print(f"     ⚠️ 达到每小时警报上限 ({self.alert_config['max_alerts_per_hour']})")
                        break
            else:
                print(f"   ⚠️ 有效价格数据不足，无法进行异常检测")
            
        except Exception as e:
            logger.error(f"扫描预设 {preset_name} 时出错: {e}")
        
        return alerts
    
    def scan_all_presets(self) -> Dict[str, List[str]]:
        """扫描所有预设"""
        all_alerts = {}
        
        # 只监控两个目标NFT项目
        priority_presets = [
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
                       f"💰 低价阈值: {self.alert_config['absolute_low_price']}\n" \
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