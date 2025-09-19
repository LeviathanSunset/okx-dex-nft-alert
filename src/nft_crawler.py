import requests
import json
import time
import base64
from datetime import datetime
from typing import Dict, List, Optional, Any
import os

class NFTCrawlerPresets:
    """NFT爬虫预设配置类"""
    
    def __init__(self):
        self.base_url = "https://web3.okx.com"
        self.endpoint = "/priapi/v1/nft/secondary/market"
        
        # 通用请求头 - 更新为完整的头部信息
        self.headers = {
            "accept": "application/json",
            "accept-encoding": "gzip, deflate, br, zstd",
            "accept-language": "en-US,en;q=0.9,zh-HK;q=0.8,zh-CN;q=0.7,zh;q=0.6,es-MX;q=0.5,es;q=0.4,ru-RU;q=0.3,ru;q=0.2",
            "app-type": "web",
            "content-type": "application/json",
            "origin": "https://web3.okx.com",
            "referer": "https://web3.okx.com/nft/collection/sol/collector-crypt",
            "sec-ch-ua": '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"',
            "sec-ch-ua-mobile": "?0",
            "sec-ch-ua-platform": '"Windows"',
            "sec-fetch-dest": "empty",
            "sec-fetch-mode": "cors",
            "sec-fetch-site": "same-origin",
            "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36",
            "x-cdn": "https://web3.okx.com",
            "x-locale": "en_US",
            "x-utc": "0",
            "x-zkdex-env": "0",
            "priority": "u=1, i"
        }
        
        # 精简爬虫预设 - 只监控两个目标NFT项目
        self.presets = {
            "target_nft_1": {
                "name": "目标NFT项目1", 
                "description": "监控特定NFT项目1的所有交易",
                "projects": [3860506],  # 请替换为您要监控的项目ID
                "sort_by": "makeOrderUsd",
                "page_size": 5,   # 每页5个NFT
                "max_pages": 1,   # 只爬1页
                "filters": {
                    "stateIn": ["LISTED"]
                }
            },
            "target_nft_2": {
                "name": "目标NFT项目2",
                "description": "监控特定NFT项目2的所有交易", 
                "projects": [14779969],  # 项目2的真实ID
                "sort_by": "makeOrderUsd",
                "page_size": 6,   # 每页6个NFT
                "max_pages": 1,   # 只爬1页
                "filters": {
                    "stateIn": []  # 不过滤状态
                }
            }
        }
    
    def get_preset(self, preset_name: str) -> Dict:
        """获取预设配置"""
        return self.presets.get(preset_name, {})
    
    def list_presets(self) -> List[str]:
        """列出所有可用预设"""
        return list(self.presets.keys())
    
    def create_custom_preset(self, name: str, config: Dict) -> None:
        """创建自定义预设"""
        self.presets[name] = config

class NFTCrawler:
    """NFT爬虫主类"""
    
    def __init__(self, config_file: str = None):
        self.presets = NFTCrawlerPresets()
        self.session = requests.Session()
        self.session.headers.update(self.presets.headers)
        self.results = []
        
        # 尝试加载API认证配置
        self.load_api_config(config_file)
    
    def load_api_config(self, config_file: str = None):
        """加载API认证配置"""
        if not config_file:
            config_file = "config/api_config.json"
        
        try:
            if os.path.exists(config_file):
                with open(config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    
                # 更新认证头部
                auth_headers = config.get("okx_api", {}).get("headers", {})
                if auth_headers:
                    self.session.headers.update(auth_headers)
                    print("✅ 已加载API认证配置")
                else:
                    print("⚠️ API配置文件为空，将使用基础配置")
            else:
                print(f"ℹ️ 未找到配置文件 {config_file}，将使用基础配置")
                print("💡 可创建 config/api_config.json 文件来配置认证信息")
        except Exception as e:
            print(f"⚠️ 加载API配置失败: {e}")
            print("💡 将使用基础配置继续运行")
    
    def import_payload(self, payload_json: str) -> Dict:
        """从JSON字符串导入payload"""
        try:
            payload = json.loads(payload_json)
            print(f"✅ 成功导入payload: {len(payload)} 个字段")
            return payload
        except json.JSONDecodeError as e:
            print(f"❌ Payload导入失败: {e}")
            return {}
    
    def create_payload_from_preset(self, preset_name: str, project_id: int = None, page_num: int = 1, cursor: str = "") -> Dict:
        """根据预设创建payload"""
        preset = self.presets.get_preset(preset_name)
        if not preset:
            raise ValueError(f"预设 '{preset_name}' 不存在")
        
        # 基础payload结构
        payload = {
            "sources": [],
            "stateIn": preset.get("filters", {}).get("stateIn", []),
            "nameSearch": "",
            "sortBy": preset.get("sort_by", "makeOrderUsd"),
            "ownerAddressIn": [],
            "contentTypes": [],
            "projectIn": [project_id] if project_id else preset.get("projects", []),
            "pageNum": page_num,
            "pageSize": preset.get("page_size", 6),
            "cursor": cursor if cursor else "",
            "attributeFilter": []
        }
        
        # 为SOL项目(project_id=3860506)添加特定的attributeFilter
        if project_id == 3860506 or (not project_id and 3860506 in preset.get("projects", [])):
            payload.update({
                "sources": [],
                "stateIn": [],
                "nameSearch": "",
                "sortBy": "makeOrderUsd",
                "ownerAddressIn": [],
                "contentTypes": [],
                "projectIn": [3860506],
                "pageNum": page_num,  # 保持页数不变
                "pageSize": 6,
                "cursor": cursor,  # 使用传入的cursor，不硬编码
                "attributeFilter": [
                    {
                        "type": 1,
                        "traitType": "Product Code",
                        "values": ["MOONBIRDS12"]
                    }
                ]
            })
        
        return payload
    
    def crawl_with_preset(self, preset_name: str, project_ids: List[int] = None, dry_run: bool = True) -> List[Dict]:
        """使用预设进行爬取"""
        preset = self.presets.get_preset(preset_name)
        if not preset:
            print(f"❌ 预设 '{preset_name}' 不存在")
            return []
        
        print(f"🚀 开始爬取: {preset['name']}")
        print(f"📝 描述: {preset['description']}")
        
        # 确定要爬取的项目
        target_projects = project_ids or preset.get("projects", [])
        if not target_projects:
            print("⚠️ 未指定项目ID，将使用示例项目")
            target_projects = [3860506, 14779969]  # 示例项目
        
        all_results = []
        
        for project_id in target_projects:
            print(f"\n🎯 爬取项目: {project_id}")
            
            cursor = ""
            for page in range(1, preset.get("max_pages", 5) + 1):
                payload = self.create_payload_from_preset(preset_name, project_id, page, cursor)
                
                if dry_run:
                    print(f"  📄 第{page}页 Payload:")
                    print(f"    {json.dumps(payload, ensure_ascii=False)}")
                else:
                    result = self.make_request(payload)
                    if result:
                        # 修复：正确处理API响应结构
                        data_field = result.get("data", {})
                        
                        if isinstance(data_field, dict):
                            # NFT列表在data.list字段中
                            nft_list = data_field.get("list", [])
                            all_results.extend(nft_list)
                            
                            # 更新cursor用于下一页
                            cursor = data_field.get("cursor", "")
                        else:
                            # 兼容其他可能的数据结构
                            all_results.extend(data_field if isinstance(data_field, list) else [])
                            cursor = result.get("nextCursor", "")
                        
                        if not cursor:
                            print(f"  ✅ 项目 {project_id} 爬取完成")
                            break
                    
                    # 添加延迟避免被限制
                    time.sleep(1)
        
        return all_results
    
    def crawl_with_payload(self, payload: Dict, max_pages: int = 5, dry_run: bool = True) -> List[Dict]:
        """使用自定义payload进行爬取"""
        print(f"🚀 使用自定义Payload爬取")
        print(f"📝 Payload: {json.dumps(payload, ensure_ascii=False)}")
        
        if dry_run:
            print("🔍 模拟模式 - 不会发送真实请求")
            return []
        
        all_results = []
        cursor = payload.get("cursor", "")
        
        for page in range(max_pages):
            payload["pageNum"] = page + 1
            payload["cursor"] = cursor
            
            result = self.make_request(payload)
            if result:
                all_results.extend(result.get("data", []))
                cursor = result.get("nextCursor", "")
                if not cursor:
                    break
            
            time.sleep(1)  # 延迟
        
        return all_results
    
    def make_request(self, payload: Dict) -> Optional[Dict]:
        """发送请求"""
        timestamp = int(time.time() * 1000)
        url = f"{self.presets.base_url}{self.presets.endpoint}?t={timestamp}"
        
        try:
            response = self.session.post(url, json=payload, timeout=30)
            response.raise_for_status()
            data = response.json()
            return data
        except requests.exceptions.RequestException as e:
            print(f"❌ 请求失败: {e}")
            print("💡 提示: 需要有效的认证信息才能访问OKX API")
            # 不返回假数据，而是返回空结果
            return {
                "data": {
                    "list": [],
                    "cursor": "",
                    "total": 0
                }
            }
    
    def save_results(self, results: List[Dict], filename: str = None) -> str:
        """保存爬取结果"""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"nft_crawl_results_{timestamp}.json"
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(results, f, ensure_ascii=False, indent=2)
        
        print(f"💾 结果已保存至: {filename}")
        return filename
    
    def analyze_results(self, results: List[Dict]) -> Dict:
        """分析爬取结果"""
        if not results:
            return {"error": "无数据"}
        
        analysis = {
            "total_count": len(results),
            "price_stats": {},
            "project_distribution": {},
            "timestamp": datetime.now().isoformat()
        }
        
        prices = []
        projects = {}
        
        for item in results:
            if item.get("price"):
                prices.append(float(item["price"]))
            
            project_id = item.get("projectId")
            if project_id:
                projects[project_id] = projects.get(project_id, 0) + 1
        
        if prices:
            analysis["price_stats"] = {
                "min": min(prices),
                "max": max(prices),
                "avg": sum(prices) / len(prices),
                "median": sorted(prices)[len(prices) // 2]
            }
        
        analysis["project_distribution"] = projects
        
        return analysis

# 使用示例和测试
def main():
    """主函数 - 演示各种爬取模式"""
    crawler = NFTCrawler()
    
    print("🎯 === NFT爬虫系统 ===\n")
    
    # 1. 列出所有预设
    print("📋 可用预设:")
    for preset_name in crawler.presets.list_presets():
        preset = crawler.presets.get_preset(preset_name)
        print(f"  - {preset_name}: {preset.get('name', '')} - {preset.get('description', '')}")
    
    print("\n" + "="*60 + "\n")
    
    # 2. 使用预设爬取（模拟模式）
    print("🚀 使用 'popular_collections' 预设进行模拟爬取:")
    crawler.crawl_with_preset("popular_collections", project_ids=[3860506], dry_run=True)
    
    print("\n" + "="*60 + "\n")
    
    # 3. 导入payload示例
    print("📥 导入自定义Payload:")
    sample_payload = {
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
    }
    
    payload_json = json.dumps(sample_payload)
    imported = crawler.import_payload(payload_json)
    
    if imported:
        print("🔄 使用导入的Payload进行模拟爬取:")
        crawler.crawl_with_payload(imported, max_pages=2, dry_run=True)
    
    print("\n" + "="*60 + "\n")
    
    # 4. 创建自定义预设
    print("🛠️ 创建自定义预设:")
    custom_preset = {
        "name": "我的自定义预设",
        "description": "专门用于测试的预设",
        "projects": [3860506],
        "sort_by": "makeOrderUsd",
        "page_size": 10,
        "max_pages": 2,
        "filters": {
            "stateIn": ["LISTED"]
        }
    }
    
    crawler.presets.create_custom_preset("my_custom", custom_preset)
    print(f"✅ 自定义预设已创建: {custom_preset['name']}")
    
    # 使用自定义预设
    crawler.crawl_with_preset("my_custom", dry_run=True)

if __name__ == "__main__":
    main()