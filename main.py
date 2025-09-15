#!/usr/bin/env python3
"""
NFT扫描器主程序
整合了爬虫、payload管理和分析功能

使用方法:
1. 基本爬取: python main.py crawl --preset popular_collections
2. 自定义爬取: python main.py crawl --payload '{"projectIn":[123]}'
3. Payload管理: python main.py payload list
4. 分析结果: python main.py analyze results.json
        elif args.alert_action == 'config':
            # 配置警报
            config_manager = NFTAlertConfig()
            
            if args.bot_token:
                config_manager.update_env_file('TELEGRAM_BOT_TOKEN', args.bot_token)
                print(f"✅ Bot Token 已设置")
            
            if args.chat_id:
                config_manager.update_env_file('TELEGRAM_CHAT_ID', args.chat_id)
                print(f"✅ Chat ID 已设置")
            
            if args.thread_id:
                config_manager.update_env_file('TELEGRAM_THREAD_ID', args.thread_id)
                print(f"✅ Thread ID 已设置")
            
            print(f"💾 配置已保存到: config/.env")arse
import sys
import os
import json
from datetime import datetime

# 导入我们的模块
from nft_crawler import NFTCrawler
from payload_manager import PayloadManager, create_default_payloads

def setup_crawler_command(subparsers):
    """设置爬虫命令"""
    crawl_parser = subparsers.add_parser('crawl', help='执行NFT爬取')
    
    # 互斥组：预设 vs 自定义payload
    group = crawl_parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--preset', type=str, help='使用预设配置')
    group.add_argument('--payload', type=str, help='使用自定义JSON payload')
    group.add_argument('--payload-name', type=str, help='使用已保存的payload名称')
    
    crawl_parser.add_argument('--projects', type=str, help='项目ID列表，用逗号分隔')
    crawl_parser.add_argument('--pages', type=int, default=5, help='最大爬取页数')
    crawl_parser.add_argument('--output', type=str, help='输出文件名')
    crawl_parser.add_argument('--dry-run', action='store_true', help='模拟运行')
    crawl_parser.add_argument('--analyze', action='store_true', help='分析结果')

def setup_payload_command(subparsers):
    """设置payload管理命令"""
    payload_parser = subparsers.add_parser('payload', help='管理payload')
    payload_subparsers = payload_parser.add_subparsers(dest='payload_action')
    
    # 列出
    list_p = payload_subparsers.add_parser('list', help='列出payload')
    list_p.add_argument('--tag', help='按标签筛选')
    
    # 添加
    add_p = payload_subparsers.add_parser('add', help='添加payload')
    add_p.add_argument('name', help='payload名称')
    add_p.add_argument('payload', help='JSON payload')
    add_p.add_argument('--desc', help='描述')
    add_p.add_argument('--tags', help='标签，逗号分隔')
    
    # 获取
    get_p = payload_subparsers.add_parser('get', help='获取payload')
    get_p.add_argument('name', help='payload名称')
    
    # 删除
    del_p = payload_subparsers.add_parser('delete', help='删除payload')
    del_p.add_argument('name', help='payload名称')
    
    # 信息
    info_p = payload_subparsers.add_parser('info', help='查看详细信息')
    info_p.add_argument('name', help='payload名称')
    
    # 比较
    compare_p = payload_subparsers.add_parser('compare', help='比较两个payload')
    compare_p.add_argument('payload1', help='第一个payload (JSON或名称)')
    compare_p.add_argument('payload2', help='第二个payload (JSON或名称)')
    
    # 初始化
    payload_subparsers.add_parser('init', help='初始化默认payload')

def setup_analyze_command(subparsers):
    """设置分析命令"""
    analyze_parser = subparsers.add_parser('analyze', help='分析爬取结果')
    analyze_parser.add_argument('file', help='结果文件路径')
    analyze_parser.add_argument('--output', help='分析结果输出文件')

def setup_preset_command(subparsers):
    """设置预设命令"""
    preset_parser = subparsers.add_parser('preset', help='管理爬虫预设')
    preset_subparsers = preset_parser.add_subparsers(dest='preset_action')
    
    # 列出预设
    preset_subparsers.add_parser('list', help='列出所有预设')
    
    # 查看预设详情
    info_p = preset_subparsers.add_parser('info', help='查看预设详情')
    info_p.add_argument('name', help='预设名称')

def handle_crawl_command(args):
    """处理爬取命令"""
    try:
        config_file = 'config/settings.yaml' if os.path.exists('config/settings.yaml') else None
        crawler = NFTCrawler(config_file)
        
        results = []
        
        if args.preset:
            # 使用预设
            project_ids = [int(x.strip()) for x in args.projects.split(',')] if args.projects else None
            
            preset_config = crawler.presets.get_preset(args.preset)
            if preset_config:
                preset_config['max_pages'] = args.pages
            
            results = crawler.crawl_with_preset(
                args.preset,
                project_ids=project_ids,
                dry_run=args.dry_run
            )
            
        elif args.payload:
            # 使用自定义payload
            payload = json.loads(args.payload)
            results = crawler.crawl_with_payload(
                payload,
                max_pages=args.pages,
                dry_run=args.dry_run
            )
            
        elif args.payload_name:
            # 使用已保存的payload
            manager = PayloadManager()
            payload = manager.get_payload(args.payload_name)
            if not payload:
                print(f"❌ Payload '{args.payload_name}' 不存在")
                return
            
            results = crawler.crawl_with_payload(
                payload,
                max_pages=args.pages,
                dry_run=args.dry_run
            )
        
        # 处理结果
        if results and not args.dry_run:
            print(f"✅ 爬取完成，获得 {len(results)} 条数据")
            
            # 保存结果
            filename = crawler.save_results(results, args.output)
            
            # 分析结果
            if args.analyze:
                analysis = crawler.analyze_results(results)
                print("\n📊 数据分析:")
                print(json.dumps(analysis, ensure_ascii=False, indent=2))
        
        elif args.dry_run:
            print("🔍 模拟运行完成")
        
    except Exception as e:
        print(f"❌ 爬取失败: {e}")

def handle_payload_command(args):
    """处理payload管理命令"""
    manager = PayloadManager()
    
    if args.payload_action == 'list':
        payloads = manager.list_payloads(args.tag)
        print(f"📋 Payload列表 {'(标签: ' + args.tag + ')' if args.tag else ''}:")
        for name in payloads:
            data = manager.payloads[name]
            tags = ', '.join(data.get('tags', []))
            print(f"  {name:30} - {data.get('description', '')} [{tags}]")
    
    elif args.payload_action == 'add':
        try:
            payload = json.loads(args.payload)
            tags = args.tags.split(',') if args.tags else []
            manager.add_payload(args.name, payload, args.desc or '', tags)
        except json.JSONDecodeError as e:
            print(f"❌ JSON解析失败: {e}")
    
    elif args.payload_action == 'get':
        payload = manager.get_payload(args.name)
        if payload:
            print(json.dumps(payload, ensure_ascii=False, indent=2))
        else:
            print(f"❌ Payload '{args.name}' 不存在")
    
    elif args.payload_action == 'delete':
        if not manager.delete_payload(args.name):
            print(f"❌ Payload '{args.name}' 不存在")
    
    elif args.payload_action == 'info':
        manager.print_payload_info(args.name)
    
    elif args.payload_action == 'compare':
        print("❌ Payload比较功能已移除")
        print("💡 使用单独的分析工具进行payload比较")
    
    elif args.payload_action == 'init':
        create_default_payloads()
        print("✅ 默认payload已初始化")

def handle_analyze_command(args):
    """处理分析命令"""
    try:
        with open(args.file, 'r', encoding='utf-8') as f:
            results = json.load(f)
        
        crawler = NFTCrawler()
        analysis = crawler.analyze_results(results)
        
        print("📊 爬取结果分析:")
        print(json.dumps(analysis, ensure_ascii=False, indent=2))
        
        if args.output:
            with open(args.output, 'w', encoding='utf-8') as f:
                json.dump(analysis, f, ensure_ascii=False, indent=2)
            print(f"\n💾 分析结果已保存至: {args.output}")
        
    except Exception as e:
        print(f"❌ 分析失败: {e}")

def setup_alert_command(subparsers):
    """设置警报命令"""
    alert_parser = subparsers.add_parser('alert', help='NFT价格警报功能')
    alert_subparsers = alert_parser.add_subparsers(dest='alert_action')
    
    # 启动监控
    start_p = alert_subparsers.add_parser('start', help='启动价格监控')
    start_p.add_argument('--interval', type=int, default=300, help='检查间隔（秒）')
    start_p.add_argument('--config', type=str, default='alert_config.json', help='配置文件')
    
    # 测试警报
    test_p = alert_subparsers.add_parser('test', help='测试警报功能')
    test_p.add_argument('--config', type=str, default='alert_config.json', help='配置文件')
    
    # 配置警报
    config_p = alert_subparsers.add_parser('config', help='配置警报设置')
    config_p.add_argument('--bot-token', help='Telegram机器人Token')
    config_p.add_argument('--chat-id', help='群组Chat ID')
    config_p.add_argument('--thread-id', help='Thread ID (可选)')

def handle_alert_command(args):
    """处理警报命令"""
    try:
        from nft_alert_bot import NFTAlertBot, NFTAlertConfig
        
        if args.alert_action == 'start':
            # 启动监控
            config_manager = NFTAlertConfig()
            telegram_config = config_manager.get_telegram_config()
            monitoring_config = config_manager.get_monitoring_config()
            
            if not telegram_config.get('bot_token') or not telegram_config.get('chat_id'):
                print("❌ 请先在 config/.env 文件中配置 Telegram 机器人信息")
                print("设置: TELEGRAM_BOT_TOKEN 和 TELEGRAM_CHAT_ID")
                return
            
            alert_bot = NFTAlertBot(
                bot_token=telegram_config['bot_token'],
                chat_id=telegram_config['chat_id'],
                thread_id=telegram_config.get('thread_id')
            )
            
            alert_bot.alert_config.update(monitoring_config)
            alert_bot.start_monitoring(args.interval)
            
        elif args.alert_action == 'test':
            # 测试警报
            config_manager = NFTAlertConfig()
            telegram_config = config_manager.get_telegram_config()
            
            if not telegram_config.get('bot_token') or not telegram_config.get('chat_id'):
                print("❌ 请先在 config/.env 文件中配置 Telegram 机器人信息")
                return
            
            alert_bot = NFTAlertBot(
                bot_token=telegram_config['bot_token'],
                chat_id=telegram_config['chat_id'],
                thread_id=telegram_config.get('thread_id')
            )
            
            print("🧪 测试警报功能...")
            if alert_bot.test_alert():
                print("✅ 测试成功！")
            else:
                print("❌ 测试失败！")
                
        elif args.alert_action == 'config':
            # 配置警报
            config_manager = NFTAlertConfig(args.config)
            
            if args.bot_token:
                config_manager.config['telegram']['bot_token'] = args.bot_token
                print(f"✅ Bot Token 已设置")
            
            if args.chat_id:
                config_manager.config['telegram']['chat_id'] = args.chat_id
                print(f"✅ Chat ID 已设置")
            
            if args.thread_id:
                config_manager.config['telegram']['thread_id'] = args.thread_id
                print(f"✅ Thread ID 已设置")
            
            config_manager.save_config()
            print(f"� 配置已保存到: {args.config}")
        
        else:
            print("❌ 请指定警报操作: start, test, 或 config")
            
    except ImportError:
        print("❌ 警报功能需要安装 pyTelegramBotAPI 库")
        print("运行: pip install pyTelegramBotAPI")
    except Exception as e:
        print(f"❌ 警报操作失败: {e}")

def handle_preset_command(args):
    """处理预设命令"""
    crawler = NFTCrawler()
    
    if args.preset_action == 'list':
        print("📋 可用预设:")
        for preset_name in crawler.presets.list_presets():
            preset = crawler.presets.get_preset(preset_name)
            print(f"  {preset_name:20} - {preset.get('name', '')}")
            print(f"    {preset.get('description', '')}")
            print()
    
    elif args.preset_action == 'info':
        preset = crawler.presets.get_preset(args.name)
        if preset:
            print(f"📝 预设: {args.name}")
            print(json.dumps(preset, ensure_ascii=False, indent=2))
        else:
            print(f"❌ 预设 '{args.name}' 不存在")

def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description='NFT扫描器 - 功能全面的NFT数据爬取和分析工具',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用示例:
  # 爬取
  python main.py crawl --preset popular_collections --projects 3860506,14779969
  python main.py crawl --payload '{"projectIn":[123],"pageNum":1}'
  python main.py crawl --payload-name collector_crypt_page1
  
  # Payload管理
  python main.py payload list
  python main.py payload add my_payload '{"projectIn":[123]}'
  
  # 价格警报
  python main.py alert config --bot-token YOUR_TOKEN --chat-id YOUR_CHAT_ID
  python main.py alert test
  python main.py alert start
  
  # 分析
  python main.py analyze results.json
  
  # 预设管理
  python main.py preset list
        """
    )
    
    subparsers = parser.add_subparsers(dest='command', help='可用命令')
    
    # 设置各个命令
    setup_crawler_command(subparsers)
    setup_payload_command(subparsers)
    setup_analyze_command(subparsers)
    setup_preset_command(subparsers)
    setup_alert_command(subparsers)  # 添加警报命令
    
    # 解析参数
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        print("\n🚀 NFT扫描器已准备就绪！")
        print("💡 使用 'python main.py <命令> --help' 获取详细帮助")
        print("🔔 新增功能: Telegram价格警报 - 使用 'python main.py alert --help'")
        return
    
    # 执行相应命令
    try:
        if args.command == 'crawl':
            handle_crawl_command(args)
        elif args.command == 'payload':
            handle_payload_command(args)
        elif args.command == 'analyze':
            handle_analyze_command(args)
        elif args.command == 'preset':
            handle_preset_command(args)
        elif args.command == 'alert':
            handle_alert_command(args)
    except KeyboardInterrupt:
        print("\n⚠️ 用户中断操作")
    except Exception as e:
        print(f"❌ 执行失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()