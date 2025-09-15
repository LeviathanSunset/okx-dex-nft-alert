import json
import os
from datetime import datetime
from typing import Dict, List, Optional

class PayloadManager:
    """Payload管理器 - 保存、加载和管理常用的payload"""
    
    def __init__(self, storage_file: str = "payloads.json"):
        self.storage_file = storage_file
        self.payloads = self.load_payloads()
    
    def load_payloads(self) -> Dict:
        """加载已保存的payload"""
        if os.path.exists(self.storage_file):
            try:
                with open(self.storage_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                print(f"加载payload失败: {e}")
                return {}
        return {}
    
    def save_payloads(self) -> None:
        """保存payload到文件"""
        try:
            with open(self.storage_file, 'w', encoding='utf-8') as f:
                json.dump(self.payloads, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"保存payload失败: {e}")
    
    def add_payload(self, name: str, payload: Dict, description: str = "", tags: List[str] = None) -> None:
        """添加新的payload"""
        self.payloads[name] = {
            "payload": payload,
            "description": description,
            "tags": tags or [],
            "created_at": datetime.now().isoformat(),
            "usage_count": 0
        }
        self.save_payloads()
        print(f"✅ Payload '{name}' 已保存")
    
    def get_payload(self, name: str) -> Optional[Dict]:
        """获取指定名称的payload"""
        if name in self.payloads:
            # 增加使用计数
            self.payloads[name]["usage_count"] += 1
            self.payloads[name]["last_used"] = datetime.now().isoformat()
            self.save_payloads()
            return self.payloads[name]["payload"]
        return None
    
    def list_payloads(self, tag: str = None) -> List[str]:
        """列出所有payload名称"""
        if tag:
            return [name for name, data in self.payloads.items() 
                   if tag in data.get("tags", [])]
        return list(self.payloads.keys())
    
    def delete_payload(self, name: str) -> bool:
        """删除指定的payload"""
        if name in self.payloads:
            del self.payloads[name]
            self.save_payloads()
            print(f"✅ Payload '{name}' 已删除")
            return True
        return False
    
    def export_payload(self, name: str, file_path: str) -> bool:
        """导出单个payload到文件"""
        if name in self.payloads:
            try:
                with open(file_path, 'w', encoding='utf-8') as f:
                    json.dump(self.payloads[name]["payload"], f, ensure_ascii=False, indent=2)
                print(f"✅ Payload '{name}' 已导出到 {file_path}")
                return True
            except Exception as e:
                print(f"导出失败: {e}")
        return False
    
    def import_payload_from_file(self, name: str, file_path: str, description: str = "") -> bool:
        """从文件导入payload"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                payload = json.load(f)
            self.add_payload(name, payload, description)
            return True
        except Exception as e:
            print(f"导入失败: {e}")
            return False
    
    def search_payloads(self, keyword: str) -> List[str]:
        """搜索包含关键词的payload"""
        results = []
        keyword = keyword.lower()
        
        for name, data in self.payloads.items():
            if (keyword in name.lower() or 
                keyword in data.get("description", "").lower() or
                any(keyword in tag.lower() for tag in data.get("tags", []))):
                results.append(name)
        
        return results
    
    def get_stats(self) -> Dict:
        """获取payload统计信息"""
        if not self.payloads:
            return {"total": 0}
        
        stats = {
            "total": len(self.payloads),
            "most_used": max(self.payloads.items(), 
                           key=lambda x: x[1].get("usage_count", 0))[0],
            "tags": {}
        }
        
        # 统计标签使用情况
        for data in self.payloads.values():
            for tag in data.get("tags", []):
                stats["tags"][tag] = stats["tags"].get(tag, 0) + 1
        
        return stats
    
    def print_payload_info(self, name: str) -> None:
        """打印payload详细信息"""
        if name not in self.payloads:
            print(f"❌ Payload '{name}' 不存在")
            return
        
        data = self.payloads[name]
        print(f"📝 Payload: {name}")
        print(f"📄 描述: {data.get('description', '无')}")
        print(f"🏷️ 标签: {', '.join(data.get('tags', []))}")
        print(f"📅 创建时间: {data.get('created_at', '未知')}")
        print(f"📊 使用次数: {data.get('usage_count', 0)}")
        print(f"🕐 最后使用: {data.get('last_used', '从未')}")
        print(f"💾 Payload内容:")
        print(json.dumps(data["payload"], ensure_ascii=False, indent=2))

# 预设一些常用的payload
def create_default_payloads():
    """创建默认的payload集合"""
    manager = PayloadManager()
    
    # 示例payload集合
    default_payloads = {
        "collector_crypt_page1": {
            "payload": {
                "sources": [],
                "stateIn": [],
                "nameSearch": "",
                "sortBy": "makeOrderUsd",
                "ownerAddressIn": [],
                "contentTypes": [],
                "projectIn": [3860506],
                "pageNum": 1,
                "pageSize": 6,
                "cursor": "",
                "attributeFilter": []
            },
            "description": "Collector Crypt项目第一页数据",
            "tags": ["solana", "first_page", "collector_crypt"]
        },
        
        "new_project_page1": {
            "payload": {
                "sources": [],
                "stateIn": [],
                "nameSearch": "",
                "sortBy": "makeOrderUsd",
                "ownerAddressIn": [],
                "contentTypes": [],
                "projectIn": [14779969],
                "pageNum": 1,
                "pageSize": 6,
                "cursor": "",
                "attributeFilter": []
            },
            "description": "新项目第一页数据",
            "tags": ["solana", "first_page", "new_project"]
        },
        
        "low_price_hunt": {
            "payload": {
                "sources": [],
                "stateIn": ["LISTED"],
                "nameSearch": "",
                "sortBy": "makeOrderUsd",
                "ownerAddressIn": [],
                "contentTypes": [],
                "projectIn": [],
                "pageNum": 1,
                "pageSize": 50,
                "cursor": "",
                "attributeFilter": []
            },
            "description": "低价NFT扫描",
            "tags": ["price_hunting", "listed", "all_projects"]
        },
        
        "recent_listings": {
            "payload": {
                "sources": [],
                "stateIn": ["LISTED"],
                "nameSearch": "",
                "sortBy": "listed_time",
                "ownerAddressIn": [],
                "contentTypes": [],
                "projectIn": [],
                "pageNum": 1,
                "pageSize": 30,
                "cursor": "",
                "attributeFilter": []
            },
            "description": "最新上架的NFT",
            "tags": ["recent", "listed", "time_sorted"]
        }
    }
    
    # 添加默认payload
    for name, config in default_payloads.items():
        if name not in manager.payloads:  # 只添加不存在的
            manager.add_payload(
                name, 
                config["payload"], 
                config["description"], 
                config["tags"]
            )
    
    return manager

# 命令行工具
def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='Payload管理器')
    subparsers = parser.add_subparsers(dest='command', help='可用命令')
    
    # 列出payload
    list_parser = subparsers.add_parser('list', help='列出所有payload')
    list_parser.add_argument('--tag', type=str, help='按标签筛选')
    
    # 添加payload
    add_parser = subparsers.add_parser('add', help='添加新payload')
    add_parser.add_argument('name', type=str, help='payload名称')
    add_parser.add_argument('payload', type=str, help='JSON格式的payload')
    add_parser.add_argument('--desc', type=str, default='', help='描述')
    add_parser.add_argument('--tags', type=str, help='标签，用逗号分隔')
    
    # 获取payload
    get_parser = subparsers.add_parser('get', help='获取payload')
    get_parser.add_argument('name', type=str, help='payload名称')
    
    # 删除payload
    del_parser = subparsers.add_parser('delete', help='删除payload')
    del_parser.add_argument('name', type=str, help='payload名称')
    
    # 信息查看
    info_parser = subparsers.add_parser('info', help='查看payload信息')
    info_parser.add_argument('name', type=str, help='payload名称')
    
    # 搜索
    search_parser = subparsers.add_parser('search', help='搜索payload')
    search_parser.add_argument('keyword', type=str, help='搜索关键词')
    
    # 统计
    stats_parser = subparsers.add_parser('stats', help='显示统计信息')
    
    # 初始化默认
    init_parser = subparsers.add_parser('init', help='初始化默认payload')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    manager = PayloadManager()
    
    if args.command == 'list':
        payloads = manager.list_payloads(args.tag)
        print(f"📋 Payload列表 {'(标签: ' + args.tag + ')' if args.tag else ''}:")
        for name in payloads:
            data = manager.payloads[name]
            tags = ', '.join(data.get('tags', []))
            print(f"  {name:30} - {data.get('description', '')} [{tags}]")
    
    elif args.command == 'add':
        try:
            payload = json.loads(args.payload)
            tags = args.tags.split(',') if args.tags else []
            manager.add_payload(args.name, payload, args.desc, tags)
        except json.JSONDecodeError as e:
            print(f"❌ JSON解析失败: {e}")
    
    elif args.command == 'get':
        payload = manager.get_payload(args.name)
        if payload:
            print(json.dumps(payload, ensure_ascii=False, indent=2))
        else:
            print(f"❌ Payload '{args.name}' 不存在")
    
    elif args.command == 'delete':
        if not manager.delete_payload(args.name):
            print(f"❌ Payload '{args.name}' 不存在")
    
    elif args.command == 'info':
        manager.print_payload_info(args.name)
    
    elif args.command == 'search':
        results = manager.search_payloads(args.keyword)
        print(f"🔍 搜索结果 (关键词: {args.keyword}):")
        for name in results:
            data = manager.payloads[name]
            print(f"  {name} - {data.get('description', '')}")
    
    elif args.command == 'stats':
        stats = manager.get_stats()
        print("📊 Payload统计:")
        print(f"  总数: {stats['total']}")
        if stats['total'] > 0:
            print(f"  最常用: {stats['most_used']}")
            print(f"  标签使用情况:")
            for tag, count in stats['tags'].items():
                print(f"    {tag}: {count}")
    
    elif args.command == 'init':
        create_default_payloads()
        print("✅ 默认payload已初始化")

if __name__ == "__main__":
    main()