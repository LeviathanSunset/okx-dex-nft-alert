# NFT价格警报机器人使用指南

## 🚀 快速开始

### 1. 创建Telegram机器人

1. 找到 @BotFather 在Telegram
2. 发送 `/newbot` 命令
3. 按提示设置机器人名称
4. 保存获得的Bot Token

### 2. 获取群组信息

1. 将机器人添加到目标群组
2. 发送消息 `/start` 给机器人
3. 使用以下方法获取Chat ID:

```bash
# 方法1: 通过API获取
curl https://api.telegram.org/bot<YOUR_BOT_TOKEN>/getUpdates

# 方法2: 转发群组消息给 @userinfobot
```

### 3. 配置警报系统

```bash
# 配置机器人信息
python main.py alert config --bot-token "YOUR_BOT_TOKEN" --chat-id "YOUR_CHAT_ID"

# 如果是群组话题，还需要thread-id
python main.py alert config --thread-id "THREAD_ID"
```

### 4. 测试警报

```bash
python main.py alert test
```

### 5. 启动监控

```bash
# 使用默认5分钟间隔
python main.py alert start

# 自定义检查间隔（秒）
python main.py alert start --interval 180
```

## ⚙️ 配置选项

编辑 `alert_config.json` 文件：

```json
{
  "telegram": {
    "bot_token": "YOUR_BOT_TOKEN",
    "chat_id": "YOUR_CHAT_ID", 
    "thread_id": null
  },
  "monitoring": {
    "check_interval": 300,        // 检查间隔（秒）
    "price_drop_threshold": 0.3,  // 价格下降阈值（30%）
    "absolute_low_price": 0.1,    // 绝对低价阈值（0.1 SOL）
    "min_items_check": 5,         // 检查前N个NFT
    "max_alerts_per_hour": 10     // 每小时最多警报数
  },
  "presets": [
    "popular_collections",
    "low_price_hunting", 
    "new_listings"
  ]
}
```

## 📊 监控预设

系统会监控以下预设（都已改为第一页前5个NFT）：

- **popular_collections**: 热门收藏项目
- **low_price_hunting**: 专门寻找低价NFT
- **new_listings**: 最新上架的NFT

## 🚨 警报触发条件

1. **绝对低价**: 价格 ≤ 0.1 SOL
2. **价格暴跌**: 价格下降 ≥ 30%
3. **只监控前5个NFT**: 减少噪音，关注最新/最热门的

## 📱 警报消息格式

### 低价警报
```
🚨 超低价警报!
💎 NFT: Cool Cat #1234
💰 价格: 0.05 SOL
🏷️ 项目ID: 3860506
🔗 ID: nft_12345
⏰ 时间: 14:30:15
```

### 价格下跌警报
```
📉 价格暴跌警报!
💎 NFT: Cool Cat #1234
💰 当前价格: 0.8 SOL
📊 之前价格: 1.2 SOL
📉 跌幅: 33.3%
🏷️ 项目ID: 3860506
⏰ 时间: 14:30:15
```

## 🔧 高级功能

### 自定义预设监控

```bash
# 只监控特定预设
python main.py alert start --presets "low_price_hunting,new_listings"
```

### 后台运行

```bash
# Linux/Mac后台运行
nohup python main.py alert start &

# Windows使用任务计划程序或创建服务
```

### 日志查看

警报机器人会输出详细日志：

```
2025-09-15 14:30:00 - INFO - 开始NFT价格监控，检查间隔: 300秒
2025-09-15 14:30:15 - INFO - 扫描预设: popular_collections
2025-09-15 14:30:20 - INFO - 发送警报: popular_collections - Cool Cat #1234
```

## ⚠️ 注意事项

1. **API限制**: 请遵守OKX的API使用限制
2. **网络稳定**: 确保网络连接稳定，避免误报
3. **机器人权限**: 确保机器人有群组发送消息权限
4. **存储空间**: 系统会保存价格历史，定期清理旧数据
5. **隐私保护**: 不要在公共场所暴露配置文件

## 🛠️ 故障排除

### 常见问题

1. **机器人无响应**
   ```bash
   python main.py alert test
   ```

2. **无法获取NFT数据**
   - 检查网络连接
   - 验证API endpoint是否可访问

3. **警报频率过高**
   - 调整 `max_alerts_per_hour` 设置
   - 提高 `absolute_low_price` 阈值

4. **群组收不到消息**
   - 确认机器人在群组中
   - 检查机器人权限
   - 验证 chat_id 正确性

### 调试模式

```bash
# 显示详细日志
python -u main.py alert start 2>&1 | tee alert.log
```

## 📈 性能优化

1. **检查间隔**: 根据需要调整，建议不低于5分钟
2. **监控项目**: 可以在预设中指定特定项目ID
3. **数据缓存**: 系统会缓存价格历史避免重复处理
4. **内存管理**: 定期重启避免内存泄漏

---

**提示**: 建议先在测试群组中试运行，确认无误后再在正式群组中使用。