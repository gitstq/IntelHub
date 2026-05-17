<p align="center">
  <img src="https://img.shields.io/badge/Python-3.8%2B-blue.svg" alt="Python 3.8+">
  <img src="https://img.shields.io/badge/License-MIT-green.svg" alt="MIT License">
  <img src="https://img.shields.io/badge/OSINT-Intelligence%20Gathering-orange.svg" alt="OSINT">
  <img src="https://img.shields.io/badge/Dependencies-Zero-success.svg" alt="Zero Dependencies">
</p>

<h1 align="center">IntelHub</h1>

<p align="center">
  <strong>Lightweight Multi-Source OSINT Aggregation & Visualization CLI Engine</strong><br>
  轻量级多源开源情报聚合与可视化 CLI 引擎<br>
  輕量級多源開源情報聚合與可視化 CLI 引擎
</p>

<p align="center">
  <a href="#english">English</a> | <a href="#简体中文">简体中文</a> | <a href="#繁體中文">繁體中文</a>
</p>

---

<a id="english"></a>

## 🎉 Project Introduction

**IntelHub** is a lightweight, zero-dependency, multi-source OSINT intelligence aggregation and visualization CLI engine. It is designed for security researchers, penetration testers, and developers who need a unified tool for open-source intelligence gathering.

### The Problem

OSINT reconnaissance typically requires juggling multiple specialized tools — one for DNS, another for WHOIS, a separate scanner for ports, and yet another for SSL checks. This fragmented workflow is inefficient, hard to reproduce, and often requires installing heavy dependencies that may conflict with your system.

### The Solution

IntelHub consolidates **10 built-in collectors** into a single, coherent CLI experience. Everything runs locally on your machine — no data is sent to external services. With zero external dependencies (pure Python standard library), it works out of the box on any system with Python 3.8+.

### What Makes IntelHub Different?

| Feature | IntelHub | Typical OSINT Tools |
|---|---|---|
| **Dependencies** | Zero (pure stdlib) | Often dozens of packages |
| **Data Privacy** | Fully local | May phone home |
| **Installation** | Single `pip install` | Complex setup |
| **Extensibility** | Modular collector architecture | Monolithic or plugin-heavy |
| **Output Formats** | Table, JSON, CSV, HTML, Markdown | Usually one or two |

---

## ✨ Core Features

- 🔍 **10 Built-in Collectors**: DNS resolver, WHOIS lookup, IP geolocation, HTTP header analysis, SSL certificate check, technology detection, port scanning, subdomain enumeration, email harvesting, social link discovery
- 🖥️ **Interactive TUI Dashboard**: Real-time terminal dashboard with menu navigation
- 📊 **Multi-format Output**: Table, JSON, CSV, HTML export formats
- 📄 **Report Generation**: Markdown, HTML, JSON, CSV report generation
- ⚡ **Zero Dependencies**: Pure Python standard library only
- 🎯 **Smart Target Parsing**: Auto-detect domain, IP, URL, CIDR, email targets
- 🔧 **Modular Architecture**: Easy to extend with custom collectors
- 📜 **Scan History**: Persistent scan result storage
- ⚙️ **Flexible Configuration**: JSON-based config with sensible defaults
- 🌍 **Multi-language Support**: English, Chinese (Simplified & Traditional)

---

## 🚀 Quick Start

### Requirements

- **Python 3.8** or higher
- No other dependencies required

### Installation

```bash
# Clone the repository
git clone https://github.com/gitstq/IntelHub.git
cd IntelHub

# Install from source
pip install .
```

### Run Directly (without installing)

```bash
PYTHONPATH=src python -m intelhub
```

### Usage Examples

```bash
# Basic domain scan
intelhub scan example.com

# Scan an IP address with JSON output
intelhub scan 192.168.1.1 --type ip --output json

# Deep scan with HTML report
intelhub scan example.com --deep --output html

# Launch the interactive dashboard
intelhub dashboard

# Generate a Markdown report
intelhub report example.com --format markdown --output ./reports

# List all available collector modules
intelhub modules --list

# Show current configuration
intelhub config --show
```

---

## 📖 Detailed Usage Guide

### CLI Commands

| Command | Description |
|---|---|
| `intelhub scan <target>` | Scan a target for OSINT data |
| `intelhub dashboard` | Launch the interactive TUI dashboard |
| `intelhub report <target>` | Generate a comprehensive OSINT report |
| `intelhub history` | View or manage scan history |
| `intelhub config` | Manage configuration settings |
| `intelhub modules` | List or manage collector modules |
| `intelhub version` | Show version information |
| `intelhub help` | Show detailed help |

### Deep Scan Mode

The `--deep` flag enables a more thorough scan. In deep mode, collectors perform additional queries and gather extended data. For example, the DNS resolver queries more record types, the port scanner checks a wider port range, and the subdomain enumerator uses an expanded wordlist.

```bash
# Enable deep scan for comprehensive results
intelhub scan example.com --deep
```

### Output Format Options

IntelHub supports multiple output formats for scan results:

| Format | Flag | Use Case |
|---|---|---|
| **Table** | `--output table` | Quick terminal overview (default) |
| **JSON** | `--output json` | Programmatic processing, scripting |
| **CSV** | `--output csv` | Spreadsheet analysis, data pipelines |
| **HTML** | `--output html` | Sharing results, archiving |

### Configuration Management

Configuration is stored in `~/.intelhub/config.json` and loaded with sensible defaults.

```bash
# Show current configuration
intelhub config --show

# Set a configuration value
intelhub config --set default_timeout=60

# Reset to defaults
intelhub config --reset
```

### Collector Module Management

```bash
# List all available modules
intelhub modules --list

# Enable a specific module
intelhub modules --enable ssl_certificate

# Disable a specific module
intelhub modules --disable port_scanner
```

### Common Use Cases

**Security Assessment:**
```bash
# Full reconnaissance of a target
intelhub scan target.com --deep --output json
intelhub report target.com --format html --output ./assessment
```

**Quick Domain Lookup:**
```bash
# Fast DNS and WHOIS check
intelhub scan example.com
```

**Infrastructure Audit:**
```bash
# Scan an IP range
intelhub scan 10.0.0.0/24 --type ip
```

**Email Reconnaissance:**
```bash
# Harvest emails and social links
intelhub scan example.com --deep
```

---

## 💡 Design Philosophy & Roadmap

### Why Zero Dependencies?

- **Reliability**: No version conflicts, no broken dependency chains
- **Security**: Smaller attack surface, no supply chain risk from third-party packages
- **Portability**: Runs anywhere Python runs — containers, air-gapped systems, embedded devices

### Why Python?

- **Ubiquity**: Available on virtually every system
- **Readability**: Easy to audit, modify, and extend
- **Standard Library**: Python's stdlib is incredibly rich — `socket`, `ssl`, `http.client`, `json`, `xml.etree`, and more cover most OSINT needs

### Modular Collector Architecture

Every collector inherits from `BaseCollector` and implements a `collect()` method. Adding a new collector is as simple as creating a new Python file and registering it. See [CONTRIBUTING.md](CONTRIBUTING.md) for details.

### Roadmap

- [ ] **More Collectors**: Reverse image search, DNS zone transfer, Shodan-style banner grabbing
- [ ] **API Server**: RESTful API for programmatic access
- [ ] **Web UI**: Browser-based dashboard for visual exploration
- [ ] **Plugin System**: Third-party plugin marketplace and loader
- [ ] **Scheduled Scans**: Cron-like scheduling for recurring reconnaissance

---

## 📦 Build & Deploy

### Install from Source

```bash
git clone https://github.com/gitstq/IntelHub.git
cd IntelHub
pip install .
```

### Run as Standalone Script

```bash
# Without installing
PYTHONPATH=src python -m intelhub scan example.com
```

### Docker

```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY . .

RUN pip install .

ENTRYPOINT ["intelhub"]
CMD ["help"]
```

```bash
# Build and run
docker build -t intelhub .
docker run --rm intelhub scan example.com
```

---

## 🤝 Contributing

We welcome contributions! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines on reporting bugs, suggesting features, and submitting code.

Quick start for contributors:

```bash
git clone https://github.com/gitstq/IntelHub.git
cd IntelHub
pip install -e .
python -m pytest tests/
```

---

## 📄 License

This project is licensed under the **MIT License**. See [LICENSE](LICENSE) for details.

---

<a id="简体中文"></a>

## 🎉 项目简介

**IntelHub** 是一款轻量级、零依赖的多源 OSINT（开源情报）聚合与可视化命令行引擎。它面向安全研究人员、渗透测试工程师和开发者，提供一站式的开源情报收集体验。

### 解决什么问题？

做 OSINT 侦察时，通常需要在多个专用工具之间来回切换 —— 查 DNS 用一个工具，查 WHOIS 用另一个，端口扫描又是单独的软件，SSL 证书检查还得再装一个。这种碎片化的工作流效率低下、难以复现，而且安装大量依赖还容易引发环境冲突。

### 我们的方案

IntelHub 将 **10 个内置采集器** 整合到一个统一的 CLI 工作流中。所有数据都在本地处理，不会向任何外部服务发送信息。由于完全基于 Python 标准库（零外部依赖），只要系统装了 Python 3.8+，开箱即用。

### 核心优势

| 特性 | IntelHub | 常见 OSINT 工具 |
|---|---|---|
| **外部依赖** | 零（纯标准库） | 通常需要十几个包 |
| **数据隐私** | 完全本地运行 | 可能向远程服务发送数据 |
| **安装方式** | 一条 `pip install` 搞定 | 配置复杂 |
| **可扩展性** | 模块化采集器架构 | 单体架构或插件臃肿 |
| **输出格式** | 表格、JSON、CSV、HTML、Markdown | 通常只支持一两种 |

---

## ✨ 核心特性

- 🔍 **10 个内置采集器**: DNS 解析、WHOIS 查询、IP 地理定位、HTTP 头部分析、SSL 证书检查、技术栈检测、端口扫描、子域名枚举、邮箱采集、社交链接发现
- 🖥️ **交互式 TUI 面板**: 实时终端仪表盘，支持菜单导航
- 📊 **多格式输出**: 表格、JSON、CSV、HTML 导出格式
- 📄 **报告生成**: 支持 Markdown、HTML、JSON、CSV 格式的完整报告
- ⚡ **零依赖**: 纯 Python 标准库实现
- 🎯 **智能目标解析**: 自动识别域名、IP、URL、CIDR、邮箱等目标类型
- 🔧 **模块化架构**: 轻松扩展自定义采集器
- 📜 **扫描历史**: 持久化存储扫描结果
- ⚙️ **灵活配置**: 基于 JSON 的配置文件，内置合理默认值
- 🌍 **多语言支持**: 英语、简体中文、繁体中文

---

## 🚀 快速上手

### 环境要求

- **Python 3.8** 或更高版本
- 无需安装任何其他依赖

### 安装

```bash
# 克隆仓库
git clone https://github.com/gitstq/IntelHub.git
cd IntelHub

# 从源码安装
pip install .
```

### 免安装直接运行

```bash
PYTHONPATH=src python -m intelhub
```

### 使用示例

```bash
# 基本域名扫描
intelhub scan example.com

# 扫描 IP 地址并输出 JSON
intelhub scan 192.168.1.1 --type ip --output json

# 深度扫描并生成 HTML 报告
intelhub scan example.com --deep --output html

# 启动交互式仪表盘
intelhub dashboard

# 生成 Markdown 格式报告
intelhub report example.com --format markdown --output ./reports

# 查看所有可用采集器模块
intelhub modules --list

# 查看当前配置
intelhub config --show
```

---

## 📖 详细使用指南

### 命令一览

| 命令 | 说明 |
|---|---|
| `intelhub scan <target>` | 对目标进行 OSINT 数据采集 |
| `intelhub dashboard` | 启动交互式 TUI 仪表盘 |
| `intelhub report <target>` | 生成完整的 OSINT 报告 |
| `intelhub history` | 查看或管理扫描历史记录 |
| `intelhub config` | 管理配置项 |
| `intelhub modules` | 查看或管理采集器模块 |
| `intelhub version` | 显示版本信息 |
| `intelhub help` | 显示详细帮助 |

### 深度扫描模式

`--deep` 参数会启用更全面的扫描策略。在深度模式下，各采集器会执行额外的查询并收集更详尽的数据。例如，DNS 解析器会查询更多记录类型，端口扫描器会扩大端口范围，子域名枚举会使用扩展字典。

```bash
# 启用深度扫描获取更全面的结果
intelhub scan example.com --deep
```

### 输出格式

IntelHub 支持多种输出格式，满足不同场景需求：

| 格式 | 参数 | 适用场景 |
|---|---|---|
| **表格** | `--output table` | 终端快速预览（默认） |
| **JSON** | `--output json` | 脚本处理、自动化集成 |
| **CSV** | `--output csv` | 电子表格分析、数据管线 |
| **HTML** | `--output html` | 结果分享、归档存档 |

### 配置管理

配置文件存储在 `~/.intelhub/config.json`，首次运行时自动生成并加载合理的默认值。

```bash
# 查看当前配置
intelhub config --show

# 修改配置项
intelhub config --set default_timeout=60

# 恢复默认配置
intelhub config --reset
```

### 采集器模块管理

```bash
# 列出所有可用模块
intelhub modules --list

# 启用指定模块
intelhub modules --enable ssl_certificate

# 禁用指定模块
intelhub modules --disable port_scanner
```

### 常见使用场景

**安全评估：**
```bash
# 对目标进行全面侦察
intelhub scan target.com --deep --output json
intelhub report target.com --format html --output ./assessment
```

**快速域名查询：**
```bash
# 快速 DNS 和 WHOIS 检查
intelhub scan example.com
```

**基础设施审计：**
```bash
# 扫描 IP 段
intelhub scan 10.0.0.0/24 --type ip
```

**邮箱侦察：**
```bash
# 采集邮箱和社交链接
intelhub scan example.com --deep
```

---

## 💡 设计理念与路线图

### 为什么坚持零依赖？

- **可靠性**：没有版本冲突，没有依赖链断裂的风险
- **安全性**：攻击面更小，不受第三方包供应链漏洞影响
- **可移植性**：只要能跑 Python 就能跑 IntelHub —— 容器、隔离网络、嵌入式设备统统没问题

### 为什么选择 Python？

- **普及度高**：几乎所有系统都预装了 Python
- **可读性强**：代码易于审计、修改和扩展
- **标准库丰富**：`socket`、`ssl`、`http.client`、`json`、`xml.etree` 等模块已经覆盖了大部分 OSINT 需求

### 模块化采集器架构

每个采集器都继承自 `BaseCollector`，只需实现 `collect()` 方法即可。添加新采集器就像新建一个 Python 文件并注册一样简单。详见 [CONTRIBUTING.md](CONTRIBUTING.md)。

### 路线图

- [ ] **更多采集器**: 反向图片搜索、DNS 区域传输、Shodan 风格的 Banner 抓取
- [ ] **API 服务**: 提供 RESTful API，方便程序化调用
- [ ] **Web 界面**: 浏览器端可视化仪表盘
- [ ] **插件系统**: 第三方插件市场与加载器
- [ ] **定时扫描**: 类似 Cron 的定时侦察任务调度

---

## 📦 构建与部署

### 从源码安装

```bash
git clone https://github.com/gitstq/IntelHub.git
cd IntelHub
pip install .
```

### 作为独立脚本运行

```bash
# 无需安装，直接运行
PYTHONPATH=src python -m intelhub scan example.com
```

### Docker 部署

```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY . .

RUN pip install .

ENTRYPOINT ["intelhub"]
CMD ["help"]
```

```bash
# 构建并运行
docker build -t intelhub .
docker run --rm intelhub scan example.com
```

---

## 🤝 参与贡献

欢迎参与贡献！请阅读 [CONTRIBUTING.md](CONTRIBUTING.md) 了解提交 Bug、建议功能和贡献代码的详细指南。

贡献者快速上手：

```bash
git clone https://github.com/gitstq/IntelHub.git
cd IntelHub
pip install -e .
python -m pytest tests/
```

---

## 📄 开源协议

本项目基于 **MIT 协议** 开源。详见 [LICENSE](LICENSE)。

---

<a id="繁體中文"></a>

## 🎉 專案簡介

**IntelHub** 是一款輕量級、零依賴的多源 OSINT（開源情報）聚合與視覺化命令列引擎。專為安全研究人員、滲透測試工程師與開發者打造，提供一站式的開源情報收集體驗。

### 解決什麼問題？

進行 OSINT 偵察時，通常需要在多個專用工具之間來回切換 —— 查 DNS 用一個工具、查 WHOIS 用另一個、連接埠掃描又是獨立的軟體、SSL 憑證檢查還得再裝一個。這種碎片化的工作流程效率低下、難以重現，而且安裝大量依賴還容易引發環境衝突。

### 我們的方案

IntelHub 將 **10 個內建採集器** 整合到一個統一的 CLI 工作流中。所有資料都在本機處理，不會向任何外部服務傳送資訊。由於完全基於 Python 標準函式庫（零外部依賴），只要系統裝了 Python 3.8+，開箱即用。

### 核心優勢

| 特性 | IntelHub | 常見 OSINT 工具 |
|---|---|---|
| **外部依賴** | 零（純標準函式庫） | 通常需要十幾個套件 |
| **資料隱私** | 完全本機執行 | 可能向遠端服務傳送資料 |
| **安裝方式** | 一條 `pip install` 搞定 | 配置繁瑣 |
| **可擴充性** | 模組化採集器架構 | 單體架構或外掛臃腫 |
| **輸出格式** | 表格、JSON、CSV、HTML、Markdown | 通常只支援一兩種 |

---

## ✨ 核心特性

- 🔍 **10 個內建採集器**: DNS 解析、WHOIS 查詢、IP 地理定位、HTTP 標頭分析、SSL 憑證檢查、技術棧偵測、連接埠掃描、子網域列舉、信箱採集、社群連結發現
- 🖥️ **互動式 TUI 面板**: 即時終端儀表板，支援選單導航
- 📊 **多格式輸出**: 表格、JSON、CSV、HTML 匯出格式
- 📄 **報告生成**: 支援 Markdown、HTML、JSON、CSV 格式的完整報告
- ⚡ **零依賴**: 純 Python 標準函式庫實作
- 🎯 **智慧目標解析**: 自動識別網域名稱、IP、URL、CIDR、信箱等目標類型
- 🔧 **模組化架構**: 輕鬆擴充自訂採集器
- 📜 **掃描歷史**: 持久化儲存掃描結果
- ⚙️ **靈活配置**: 基於 JSON 的設定檔，內建合理預設值
- 🌍 **多語言支援**: 英文、簡體中文、繁體中文

---

## 🚀 快速上手

### 環境需求

- **Python 3.8** 或更高版本
- 無需安裝任何其他依賴

### 安裝

```bash
# 複製仓库
git clone https://github.com/gitstq/IntelHub.git
cd IntelHub

# 從原始碼安裝
pip install .
```

### 免安裝直接執行

```bash
PYTHONPATH=src python -m intelhub
```

### 使用範例

```bash
# 基本網域掃描
intelhub scan example.com

# 掃描 IP 位址並輸出 JSON
intelhub scan 192.168.1.1 --type ip --output json

# 深度掃描並生成 HTML 報告
intelhub scan example.com --deep --output html

# 啟動互動式儀表板
intelhub dashboard

# 生成 Markdown 格式報告
intelhub report example.com --format markdown --output ./reports

# 查看所有可用採集器模組
intelhub modules --list

# 查看當前配置
intelhub config --show
```

---

## 📖 詳細使用指南

### 命令一覽

| 命令 | 說明 |
|---|---|
| `intelhub scan <target>` | 對目標進行 OSINT 資料採集 |
| `intelhub dashboard` | 啟動互動式 TUI 儀表板 |
| `intelhub report <target>` | 生成完整的 OSINT 報告 |
| `intelhub history` | 查看或管理掃描歷史紀錄 |
| `intelhub config` | 管理設定項 |
| `intelhub modules` | 查看或管理採集器模組 |
| `intelhub version` | 顯示版本資訊 |
| `intelhub help` | 顯示詳細說明 |

### 深度掃描模式

`--deep` 參數會啟用更全面的掃描策略。在深度模式下，各採集器會執行額外的查詢並收集更詳盡的資料。例如，DNS 解析器會查詢更多記錄類型，連接埠掃描器會擴大連接埠範圍，子網域列舉會使用擴充字典。

```bash
# 啟用深度掃描以獲取更全面的結果
intelhub scan example.com --deep
```

### 輸出格式

IntelHub 支援多種輸出格式，滿足不同情境需求：

| 格式 | 參數 | 適用情境 |
|---|---|---|
| **表格** | `--output table` | 終端快速預覽（預設） |
| **JSON** | `--output json` | 腳本處理、自動化整合 |
| **CSV** | `--output csv` | 試算表分析、資料管線 |
| **HTML** | `--output html` | 結果分享、歸檔儲存 |

### 設定管理

設定檔儲存在 `~/.intelhub/config.json`，首次執行時自動生成並載入合理的預設值。

```bash
# 查看當前設定
intelhub config --show

# 修改設定項
intelhub config --set default_timeout=60

# 恢復預設設定
intelhub config --reset
```

### 採集器模組管理

```bash
# 列出所有可用模組
intelhub modules --list

# 啟用指定模組
intelhub modules --enable ssl_certificate

# 停用指定模組
intelhub modules --disable port_scanner
```

### 常見使用情境

**安全評估：**
```bash
# 對目標進行全面偵察
intelhub scan target.com --deep --output json
intelhub report target.com --format html --output ./assessment
```

**快速網域查詢：**
```bash
# 快速 DNS 和 WHOIS 檢查
intelhub scan example.com
```

**基礎設施稽核：**
```bash
# 掃描 IP 網段
intelhub scan 10.0.0.0/24 --type ip
```

**信箱偵察：**
```bash
# 採集信箱和社群連結
intelhub scan example.com --deep
```

---

## 💡 設計理念與路線圖

### 為什麼堅持零依賴？

- **可靠性**：沒有版本衝突，沒有依賴鏈斷裂的風險
- **安全性**：攻擊面更小，不受第三方套件供應鏈漏洞影響
- **可攜性**：只要能跑 Python 就能跑 IntelHub —— 容器、隔離網路、嵌入式裝置統統沒問題

### 為什麼選擇 Python？

- **普及度高**：幾乎所有系統都預裝了 Python
- **可讀性強**：程式碼易於稽核、修改與擴充
- **標準函式庫豐富**：`socket`、`ssl`、`http.client`、`json`、`xml.etree` 等模組已經涵蓋了大部分 OSINT 需求

### 模組化採集器架構

每個採集器都繼承自 `BaseCollector`，只需實作 `collect()` 方法即可。新增採集器就像建立一個新的 Python 檔案並註冊一樣簡單。詳見 [CONTRIBUTING.md](CONTRIBUTING.md)。

### 路線圖

- [ ] **更多採集器**: 反向圖片搜尋、DNS 區域傳送、Shodan 風格的 Banner 抓取
- [ ] **API 服務**: 提供 RESTful API，方便程式化呼叫
- [ ] **Web 介面**: 瀏覽器端視覺化儀表板
- [ ] **外掛系統**: 第三方外掛市場與載入器
- [ ] **定時掃描**: 類似 Cron 的定時偵察任務排程

---

## 📦 建置與部署

### 從原始碼安裝

```bash
git clone https://github.com/gitstq/IntelHub.git
cd IntelHub
pip install .
```

### 作為獨立腳本執行

```bash
# 無需安裝，直接執行
PYTHONPATH=src python -m intelhub scan example.com
```

### Docker 部署

```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY . .

RUN pip install .

ENTRYPOINT ["intelhub"]
CMD ["help"]
```

```bash
# 建置並執行
docker build -t intelhub .
docker run --rm intelhub scan example.com
```

---

## 🤝 參與貢獻

歡迎參與貢獻！請閱讀 [CONTRIBUTING.md](CONTRIBUTING.md) 了解提交 Bug、建議功能和貢獻程式碼的詳細指南。

貢獻者快速上手：

```bash
git clone https://github.com/gitstq/IntelHub.git
cd IntelHub
pip install -e .
python -m pytest tests/
```

---

## 📄 開源授權

本專案基於 **MIT 授權** 開源。詳見 [LICENSE](LICENSE)。
