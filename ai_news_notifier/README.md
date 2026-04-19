# AI热点新闻通知项目

## 项目简介

AI热点新闻通知项目是一个基于Python的自动化系统，通过AI技术每日定时筛选互联网上的AI领域热点新闻信息，并将筛选后的内容通过微信渠道自动推送给指定用户。

## 功能特点

- **新闻信息采集**：支持RSS源解析和网页内容爬取，覆盖多个权威AI信息来源
- **AI智能筛选**：集成豆包API对新闻内容进行智能分析，提取核心信息并评估重要性
- **内容格式化**：自动整理和格式化新闻内容，确保在微信中展示效果良好
- **微信推送**：对接Server酱API实现微信通知，支持多用户推送和失败重试
- **定时任务**：使用GitHub Actions实现稳定的每日定时执行
- **异常处理**：完善的错误处理机制，确保系统稳定运行
- **可配置化**：基于配置文件的参数管理，支持个性化设置

## 技术栈

- **新闻抓取**：feedparser + requests
- **AI筛选**：豆包API
- **微信推送**：Server酱
- **定时任务**：GitHub Actions
- **开发语言**：Python 3.9+
- **依赖管理**：pip + requirements.txt

## 安装与配置

### 1. 环境准备

- Python 3.9或更高版本
- Git

### 2. 克隆项目

```bash
git clone <项目仓库地址>
cd ai_news_notifier
```

### 3. 安装依赖

```bash
pip install -r requirements.txt
```

### 4. 配置环境变量

复制 `.env.example` 文件为 `.env`，并填写相关配置：

```bash
cp .env.example .env
```

编辑 `.env` 文件，填写以下内容：

- `DOUBAO_API_KEY`：豆包API密钥
- `SERVER_CHAN_KEY`：Server酱API密钥
- `USER1_OPENID`：用户1的OpenID（可选）
- `USER2_OPENID`：用户2的OpenID（可选）

### 5. 配置新闻来源

编辑 `config/config.yaml` 文件，可根据需要添加或修改新闻来源：

```yaml
news_sources:
  - name: "MIT Technology Review"
    type: "rss"
    url: "https://www.technologyreview.com/feed/"
    category: "tech"
  # 可添加更多新闻来源
```

### 6. 配置GitHub Actions

1. 登录GitHub，进入项目仓库
2. 点击 "Settings" -> "Secrets and variables" -> "Actions"
3. 添加以下 secrets：
   - `DOUBAO_API_KEY`：豆包API密钥
   - `SERVER_CHAN_KEY`：Server酱API密钥
   - `USER1_OPENID`：用户1的OpenID（可选）
   - `USER2_OPENID`：用户2的OpenID（可选）

## 使用方法

### 手动运行

```bash
python main.py
```

### 定时运行

项目已配置GitHub Actions，默认每天UTC时间00:00（北京时间08:00）自动运行。

### 手动触发

在GitHub Actions页面，点击 "Run workflow" 按钮可以手动触发任务。

## 项目结构

```
ai_news_notifier/
├── config/             # 配置文件
│   └── config.yaml     # 主配置文件
├── modules/            # 功能模块
│   ├── scraper.py      # 新闻采集模块
│   ├── ai_filter.py    # AI筛选模块
│   ├── formatter.py    # 内容格式化模块
│   └── pusher.py       # 微信推送模块
├── utils/              # 工具类
│   ├── config.py       # 配置管理
│   └── logger.py       # 日志管理
├── tests/              # 测试文件
│   ├── test_config.py  # 配置模块测试
│   └── test_formatter.py # 格式化模块测试
├── .env.example        # 环境变量模板
├── main.py             # 主脚本
└── requirements.txt    # 依赖文件
```

## 配置说明

### 新闻来源配置

```yaml
news_sources:
  - name: "新闻来源名称"
    type: "rss"  # 或 "web"
    url: "RSS源或网页URL"
    category: "分类标签"
```

### 采集器配置

```yaml
scraper:
  max_retries: 3        # 最大重试次数
  retry_delay: 2        # 重试延迟（秒）
  timeout: 10           # 请求超时（秒）
  user_agent: "用户代理字符串"
```

### AI筛选配置

```yaml
ai_filter:
  api_key: "豆包API密钥"
  model: "doubao-pro-1-5"  # 模型名称
  max_news: 10           # 最大新闻数量
  min_score: 0.7         # 最低评分阈值
  summary_length: 150     # 摘要长度
```

### 推送配置

```yaml
push:
  server_chan_key: "Server酱API密钥"
  users:
    - name: "用户1"
      openid: "用户1的OpenID"
    - name: "用户2"
      openid: "用户2的OpenID"
  max_push_per_day: 100   # 每日最大推送次数
  retry_interval: 5       # 重试间隔（秒）
  max_retries: 3          # 最大重试次数
```

### 定时任务配置

```yaml
schedule:
  hour: 8                # 执行小时（北京时间）
  minute: 0              # 执行分钟
  timezone: "Asia/Shanghai"  # 时区
```

### 日志配置

```yaml
logging:
  level: "INFO"          # 日志级别
  file: "logs/app.log"    # 日志文件路径
  max_bytes: 10485760    # 日志文件最大大小（10MB）
  backup_count: 5         # 日志文件备份数量
```

## 注意事项

1. **API密钥安全**：不要将API密钥直接提交到版本控制系统
2. **推送限制**：Server酱免费版每日最多推送100条消息
3. **网络访问**：确保运行环境能够访问互联网
4. **定时任务**：GitHub Actions的定时任务可能会有轻微延迟

## 故障排查

1. **查看日志**：检查 `logs/app.log` 文件获取详细错误信息
2. **GitHub Actions**：在Actions页面查看任务执行状态和日志
3. **API密钥**：确认API密钥是否正确配置
4. **网络连接**：检查网络连接是否正常

## 贡献

欢迎提交Issue和Pull Request来改进这个项目。

## 许可证

本项目采用MIT许可证。
