# NFT Scanner - Telegram机器人控制

🎯 **极简NFT监控系统** - 通过Telegram机器人一键控制监控开关

## 🚀 核心特色

- **2秒超高频监控** - 实时捕获两个目标NFT的价格异常
- **Telegram一键控制** - `/alert on/off` 随时开关监控
- **双重精准监控** - 专注监控两个目标NFT项目
- **智能异常检测** - 基于5个NFT平均价格动态计算

## ⚡ 快速开始

### 1. 配置Telegram机器人

编辑 `config/.env` 文件：
```
TELEGRAM_BOT_TOKEN=你的机器人token
TELEGRAM_CHAT_ID=你的群组ID
```

### 2. 启动系统

```bash
python main.py
```

### 3. Telegram控制指令

- `/alert` - 查看监控状态
- `/alert on` - 开启监控 (同时扫描两个目标NFT)
- `/alert off` - 停止监控

## 📊 监控项目

当使用 `/alert on` 时，系统会同时监控两个目标NFT项目：

1. **目标NFT项目1** - 项目ID: 3860506
2. **目标NFT项目2** - 项目ID: 14779969

## 🔧 项目配置

编辑 `nft_crawler.py` 中的项目ID来自定义监控目标：

```python
"target_nft_1": {
    "projects": [3860506],  # 替换为您的目标项目ID
},
"target_nft_2": {
    "projects": [14779969],  # 替换为您的目标项目ID
}
```

## 🛠️ 依赖安装

```bash
pip install -r requirements.txt
```

## 📁 项目结构

```
nftScan/
├── main.py              # 主程序 - Telegram机器人启动
├── nft_crawler.py       # NFT爬虫核心 - 2个目标NFT预设
├── nft_alert_bot.py     # Telegram机器人 - 监控控制
├── config/
│   └── .env            # Telegram配置文件
└── requirements.txt     # 依赖包列表
```

## 🎯 系统特点

- **极简设计** - 删除了67%的无用文件和代码
- **专注监控** - 只保留两个目标NFT项目的价格检测功能  
- **即开即用** - 配置Telegram后一键启动
- **高效稳定** - 2秒监控频率，资源占用极低

让NFT监控变得简单高效！🚀