# NFT扫描器 (NFT Scanner)

一个功能全面的NFT市场数据爬取和分析工具，专门用于OKX NFT市场，现已集成 **Telegram 价格警报机器人**！

## 🚀 功能特性

### 🕷️ 爬虫功能
- **预设爬虫模式**: 热门收藏、低价淘宝、新上架、特定属性等
- **自定义Payload**: 支持直接导入JSON格式的请求载荷
- **智能分页**: 自动处理分页和游标，支持大批量数据抓取
- **灵活配置**: YAML配置文件，支持认证信息和自定义设置

### 📦 Payload管理
- **保存和重用**: 保存常用的payload配置
- **标签系统**: 使用标签组织和筛选payload
- **导入导出**: 支持payload的导入导出功能

### 📊 数据分析
- **价格统计**: 最低价、最高价、平均价、中位数
- **项目分布**: 各项目的NFT数量统计
- **趋势分析**: 时间序列数据分析

### 🔔 **Telegram 价格警报** (新功能)
- **实时监控**: 自动监控前5个NFT的价格变化
- **多重触发**: 绝对低价 + 价格暴跌双重警报
- **群组支持**: 支持发送到特定群组和话题thread
- **智能限制**: 防止警报轰炸，每小时限制警报数量

### 🎯 预设模式

| 预设名称 | 描述 | 用途 |
|---------|------|------|
| `popular_collections` | 热门收藏 | 爬取知名NFT项目 |
| `low_price_hunting` | 低价淘宝 | 寻找低价NFT机会 |
| `new_listings` | 新上架 | 监控最新上架的NFT |
| `specific_traits` | 特定属性 | 根据属性筛选NFT |
| `whale_watching` | 鲸鱼观察 | 监控高价值交易 |
| `bulk_analysis` | 批量分析 | 大批量数据收集 |

## 📋 使用方法

### 🔔 Telegram 价格警报 (推荐)

```bash
# 1. 配置Telegram机器人
python main.py alert config --bot-token "YOUR_BOT_TOKEN" --chat-id "YOUR_CHAT_ID"

# 2. 测试警报功能
python main.py alert test

# 3. 启动价格监控
python main.py alert start

# 4. 自定义检查间隔（秒）
python main.py alert start --interval 180
```

详细配置请参考: [Telegram机器人配置指南](TELEGRAM_GUIDE.md)

### 快速开始

1. **初始化默认配置**:
```bash
python main.py payload init
```

2. **查看可用预设**:
```bash
python main.py preset list
```

3. **模拟爬取** (不发送真实请求):
```bash
python main.py crawl --preset popular_collections --dry-run
```

### 爬虫命令

```bash
# 使用预设爬取
python main.py crawl --preset popular_collections --projects 3860506,14779969 --pages 5

# 使用自定义payload
python main.py crawl --payload '{"projectIn":[3860506],"pageNum":1,"pageSize":20}'

# 使用已保存的payload
python main.py crawl --payload-name collector_crypt_page1

# 模拟运行（推荐先测试）
python main.py crawl --preset low_price_hunting --dry-run
```

### Payload管理

```bash
# 列出所有payload
python main.py payload list

# 按标签筛选
python main.py payload list --tag solana

# 添加新payload
python main.py payload add my_payload '{"projectIn":[123456],"pageNum":1}' --desc "我的自定义payload" --tags "test,custom"

# 查看payload详情
python main.py payload info collector_crypt_page1

# 获取payload (JSON格式)
python main.py payload get collector_crypt_page1
```

### 数据分析

```bash
# 分析爬取结果
python main.py analyze results.json

# 保存分析结果
python main.py analyze results.json --output analysis.json
```

## ⚙️ 配置文件

### config/settings.yaml

```yaml
# 基本设置
crawler:
  base_url: "https://web3.okx.com"
  request:
    timeout: 30
    delay_between_requests: 1
    max_retries: 3

# 认证信息（从浏览器开发者工具获取）
auth:
  cookie: ""
  devid: ""
  ok_verify_sign: ""
  # ... 其他认证字段

# 自定义项目和预设
projects:
  popular: [3860506, 14779969]
  test: [1234567, 9876543]
```

## 🔧 认证设置

要进行真实的数据爬取，需要设置认证信息：

1. 打开浏览器，访问OKX NFT市场
2. 打开开发者工具 (F12)
3. 切换到Network标签
4. 执行一个NFT搜索请求
5. 复制请求头中的认证信息到配置文件

关键认证字段：
- `cookie`: 完整的cookie字符串
- `devid`: 设备ID
- `ok-verify-sign`: 验证签名
- `ok-verify-token`: 验证令牌
- `x-fptoken`: 指纹令牌

## 📁 项目结构

```
nftScan/
├── main.py                 # 主程序入口
├── nft_crawler.py          # 爬虫核心类
├── payload_manager.py      # Payload管理器
├── payload_comparator.py   # Payload比较工具
├── nft_payload_analyzer.py # 深度分析工具
├── crawler_cli.py          # 命令行工具（备用）
├── config/
│   └── settings.yaml       # 配置文件
├── payloads.json          # Payload存储文件
└── results/               # 爬取结果目录
```

## 🛡️ 注意事项

1. **遵守服务条款**: 请遵守OKX的服务条款和robots.txt
2. **合理请求频率**: 默认设置了1秒延迟，避免过频请求
3. **认证安全**: 不要在公共仓库中提交真实的认证信息
4. **测试优先**: 建议先使用`--dry-run`模式测试
5. **数据存储**: 爬取的数据仅用于个人分析，请勿商用

## 🎯 使用场景

- **市场研究**: 分析NFT市场趋势和价格波动
- **投资分析**: 寻找被低估的NFT项目
- **数据监控**: 监控特定项目的交易活动
- **价格追踪**: 跟踪心仪NFT的价格变化
- **批量分析**: 收集大量数据进行统计分析

## 🔄 更新日志

### v1.0 (2025-09-15)
- ✅ 完整的爬虫框架
- ✅ 预设爬虫模式
- ✅ Payload管理系统
- ✅ 数据分析工具
- ✅ 命令行界面
- ✅ 配置文件支持

## 📞 支持

如遇问题或需要新功能，请：
1. 检查配置文件是否正确
2. 确认网络连接正常
3. 验证认证信息是否有效
4. 查看错误日志获取详细信息

---

**免责声明**: 本工具仅用于学习和研究目的，使用者需遵守相关法律法规和服务条款。