#!/usr/bin/env python3

import argparse
import sys
import os
import json
from datetime import datetime

from nft_crawler import NFTCrawler
from payload_manager import PayloadManager, create_default_payloads

def setup_crawler_command(subparsers):
    crawl_parser = subparsers.add_parser('crawl', help='Execute NFT crawling')
    
    group = crawl_parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--preset', type=str, help='Use preset configuration')
    group.add_argument('--payload', type=str, help='Use custom JSON payload')
    group.add_argument('--payload-name', type=str, help='Use saved payload name')
    
    crawl_parser.add_argument('--projects', type=str, help='Project ID list, comma separated')
    crawl_parser.add_argument('--pages', type=int, default=1, help='Maximum pages to crawl')
    crawl_parser.add_argument('--output', type=str, help='Output filename')
    crawl_parser.add_argument('--dry-run', action='store_true', help='Simulate run')
    crawl_parser.add_argument('--analyze', action='store_true', help='Analyze results')

def setup_payload_command(subparsers):
    payload_parser = subparsers.add_parser('payload', help='Manage payloads')
    payload_subparsers = payload_parser.add_subparsers(dest='payload_action')
    
    list_p = payload_subparsers.add_parser('list', help='List payloads')
    list_p.add_argument('--tag', help='Filter by tag')
    
    add_p = payload_subparsers.add_parser('add', help='Add payload')
    add_p.add_argument('name', help='Payload name')
    add_p.add_argument('payload', help='JSON payload')
    add_p.add_argument('--desc', help='Description')
    add_p.add_argument('--tags', help='Tags, comma separated')
    
    get_p = payload_subparsers.add_parser('get', help='Get payload')
    get_p.add_argument('name', help='Payload name')
    
    del_p = payload_subparsers.add_parser('delete', help='Delete payload')
    del_p.add_argument('name', help='Payload name')
    
    info_p = payload_subparsers.add_parser('info', help='View detailed info')
    info_p.add_argument('name', help='Payload name')
    
    payload_subparsers.add_parser('init', help='Initialize default payloads')

def setup_alert_command(subparsers):
    alert_parser = subparsers.add_parser('alert', help='NFT price alert functionality')
    alert_subparsers = alert_parser.add_subparsers(dest='alert_action')
    
    start_p = alert_subparsers.add_parser('start', help='Start price monitoring')
    start_p.add_argument('--interval', type=int, default=300, help='Check interval (seconds)')
    
    test_p = alert_subparsers.add_parser('test', help='Test alert functionality')
    
    config_p = alert_subparsers.add_parser('config', help='Configure alert settings')
    config_p.add_argument('--bot-token', help='Telegram bot token')
    config_p.add_argument('--chat-id', help='Chat ID')
    config_p.add_argument('--thread-id', help='Thread ID (optional)')

def setup_preset_command(subparsers):
    preset_parser = subparsers.add_parser('preset', help='Manage crawler presets')
    preset_subparsers = preset_parser.add_subparsers(dest='preset_action')
    
    preset_subparsers.add_parser('list', help='List all presets')
    
    info_p = preset_subparsers.add_parser('info', help='View preset details')
    info_p.add_argument('name', help='Preset name')

def handle_crawl_command(args):
    try:
        config_file = 'config/settings.yaml' if os.path.exists('config/settings.yaml') else None
        crawler = NFTCrawler(config_file)
        
        results = []
        
        if args.preset:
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
            payload = json.loads(args.payload)
            results = crawler.crawl_with_payload(
                payload,
                max_pages=args.pages,
                dry_run=args.dry_run
            )
            
        elif args.payload_name:
            manager = PayloadManager()
            payload = manager.get_payload(args.payload_name)
            if not payload:
                print(f"Payload '{args.payload_name}' not found")
                return
            
            results = crawler.crawl_with_payload(
                payload,
                max_pages=args.pages,
                dry_run=args.dry_run
            )
        
        if results and not args.dry_run:
            print(f"Crawl complete, got {len(results)} items")
            
            filename = crawler.save_results(results, args.output)
            
            if args.analyze:
                analysis = crawler.analyze_results(results)
                print("Data analysis:")
                print(json.dumps(analysis, ensure_ascii=False, indent=2))
        
        elif args.dry_run:
            print("Dry run complete")
        
    except Exception as e:
        print(f"Crawl failed: {e}")

def handle_payload_command(args):
    manager = PayloadManager()
    
    if args.payload_action == 'list':
        payloads = manager.list_payloads(args.tag)
        print(f"Payload list:")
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
            print(f"JSON parse failed: {e}")
    
    elif args.payload_action == 'get':
        payload = manager.get_payload(args.name)
        if payload:
            print(json.dumps(payload, ensure_ascii=False, indent=2))
        else:
            print(f"Payload '{args.name}' not found")
    
    elif args.payload_action == 'delete':
        if not manager.delete_payload(args.name):
            print(f"Payload '{args.name}' not found")
    
    elif args.payload_action == 'info':
        manager.print_payload_info(args.name)
    
    elif args.payload_action == 'init':
        create_default_payloads()
        print("Default payloads initialized")

def handle_alert_command(args):
    try:
        from nft_alert_bot import NFTAlertBot, NFTAlertConfig
        
        if args.alert_action == 'start':
            config_manager = NFTAlertConfig()
            telegram_config = config_manager.get_telegram_config()
            monitoring_config = config_manager.get_monitoring_config()
            
            if not telegram_config.get('bot_token') or not telegram_config.get('chat_id'):
                print("Please configure Telegram bot info in config/.env file")
                print("Set: TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID")
                return
            
            alert_bot = NFTAlertBot(
                bot_token=telegram_config['bot_token'],
                chat_id=telegram_config['chat_id'],
                thread_id=telegram_config.get('thread_id')
            )
            
            alert_bot.alert_config.update(monitoring_config)
            alert_bot.start_monitoring(args.interval)
            
        elif args.alert_action == 'test':
            config_manager = NFTAlertConfig()
            telegram_config = config_manager.get_telegram_config()
            
            if not telegram_config.get('bot_token') or not telegram_config.get('chat_id'):
                print("Please configure Telegram bot info in config/.env file")
                return
            
            alert_bot = NFTAlertBot(
                bot_token=telegram_config['bot_token'],
                chat_id=telegram_config['chat_id'],
                thread_id=telegram_config.get('thread_id')
            )
            
            print("Testing alert functionality...")
            if alert_bot.test_alert():
                print("Test successful!")
            else:
                print("Test failed!")
                
        elif args.alert_action == 'config':
            config_manager = NFTAlertConfig()
            
            if args.bot_token:
                config_manager.update_env_file('TELEGRAM_BOT_TOKEN', args.bot_token)
                print("Bot Token set")
            
            if args.chat_id:
                config_manager.update_env_file('TELEGRAM_CHAT_ID', args.chat_id)
                print("Chat ID set")
            
            if args.thread_id:
                config_manager.update_env_file('TELEGRAM_THREAD_ID', args.thread_id)
                print("Configuration saved to: config/.env")
        
        else:
            print("Please specify alert action: start, test, or config")
            
    except ImportError:
        print("Alert functionality requires dependencies")
        print("Run: pip install pyTelegramBotAPI python-dotenv")
    except Exception as e:
        print(f"Alert operation failed: {e}")

def handle_preset_command(args):
    crawler = NFTCrawler()
    
    if args.preset_action == 'list':
        print("Available presets:")
        for preset_name in crawler.presets.list_presets():
            preset = crawler.presets.get_preset(preset_name)
            print(f"  {preset_name:20} - {preset.get('name', '')}")
            print(f"    {preset.get('description', '')}")
            print()
    
    elif args.preset_action == 'info':
        preset = crawler.presets.get_preset(args.name)
        if preset:
            print(f"Preset: {args.name}")
            print(json.dumps(preset, ensure_ascii=False, indent=2))
        else:
            print(f"Preset '{args.name}' not found")

def main():
    parser = argparse.ArgumentParser(
        description='NFT Scanner - Comprehensive NFT data crawling and analysis tool'
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    setup_crawler_command(subparsers)
    setup_payload_command(subparsers)
    setup_alert_command(subparsers)
    setup_preset_command(subparsers)
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        print("\nNFT Scanner ready!")
        print("Use 'python main.py <command> --help' for detailed help")
        print("New feature: Telegram price alerts - use 'python main.py alert --help'")
        return
    
    try:
        if args.command == 'crawl':
            handle_crawl_command(args)
        elif args.command == 'payload':
            handle_payload_command(args)
        elif args.command == 'alert':
            handle_alert_command(args)
        elif args.command == 'preset':
            handle_preset_command(args)
    except KeyboardInterrupt:
        print("\nOperation interrupted by user")
    except Exception as e:
        print(f"Execution failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()