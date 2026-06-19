# 🏆 景小游 (JingXiaoYou) — ScenicGuide AI

> **「景小游，让每一处风景都会说话」**

> *Live2D × DeepSeek 大模型，AI驱动的景区数字导游系统*

[![License](https://img.shields.io/badge/license-MIT-blue.svg)](https://opensource.org/licenses/MIT)
[![Python](https://img.shields.io/badge/python-3.9+-green.svg)](https://www.python.org/)
[![Node](https://img.shields.io/badge/node-18+-green.svg)](https://nodejs.org/)

---

## 项目定位

| 项目 | 说明 |
|------|------|
| **品牌名** | 景小游 (JingXiaoYou) |
| **系统名** | ScenicGuide AI — Digital Human Tour Guide System |
| **主口号** | 景小游，让每一处风景都会说话 |
| **引擎架构** | DeepSeek (LLM) + Whisper (ASR) + Edge TTS (TTS) |
| **开箱即用** | 内置 API Key，零配置启动 |

---


---

## 项目架构

```
scenic-guide-digital-human/
│
├── main.py                          # 后端入口，启动 FastAPI 服务
├── requirements.txt                 # Python 依赖
├── pytest.ini                       # 测试配置
├── docker-compose.yaml              # Docker 生产部署
│
├── configs/                         # ===== 配置文件 =====
│   ├── config.yaml                  # 主配置（引擎列表、默认引擎、端口）
│   ├── config_template.yaml         # 配置模板
│   ├── user_config.json             # 用户保存的 API Key
│   ├── digital_human_config.json    # 数字人配置（外观/语音/服装/性格）
│   ├── agents/
│   │   └── scenicGuideAgent.yaml    # 景小游导游智能体
│   └── engines/
│       ├── asr/whisperAPI.yaml      # 本地 Whisper 语音识别
│       ├── llm/deepseekAPI.yaml     # DeepSeek 大模型
│       └── tts/edgeAPI.yaml         # Edge TTS 语音合成
│
├── digitalHuman/                    # ===== 后端核心代码 =====
│   ├── agent/                       # 智能体层
│   │   ├── scenic_guide_agent.py    # ★ 景小游导游智能体
│   │   └── ...
│   ├── engine/                      # 引擎层（ASR/LLM/TTS）
│   ├── server/                      # FastAPI Web 服务层
│   │   ├── router.py                # 路由 + 启动初始化
│   │   ├── api/                     # API 路由
│   │   │   ├── agent/               # Agent API（流式对话 + 数字人配置）
│   │   │   ├── analytics/           # ★ Analytics API（数据分析看板）
│   │   │   ├── rag/                 # RAG API（知识库 CRUD）
│   │   │   ├── asr/                 # ASR API（语音转文字）
│   │   │   ├── tts/                 # TTS API（文字转语音）
│   │   │   ├── llm/                 # LLM API
│   │   │   └── common/              # 心跳检测
│   │   └── core/                    # API 业务逻辑实现
│   └── utils/
│       ├── database.py              # ★ SQLite 对话持久化 + 数据分析
│       └── ...
│
├── services/
│   └── scenic_rag.py                # RAG 服务（BM25 + 向量检索 + CRUD）
│
├── knowledge_base/                  # 景区知识库（.txt 文档）
│   ├── 灵山胜境_景点介绍.txt
│   ├── 灵山胜境_FAQ.txt
│   └── 灵山胜境_游览指南.txt
│
├── tests/                           # 测试套件（87 个测试）
│   ├── test_agent.py
│   ├── test_api_health.py
│   ├── test_analytics_api.py        # ★ Analytics API 测试
│   ├── test_database_analytics.py   # ★ 数据库分析方法测试
│   ├── test_rag_admin_api.py        # ★ RAG Admin API 测试
│   ├── test_digital_human_config.py # ★ 数字人配置 API 测试
│   ├── test_rag_service.py
│   ├── test_rag_integration.py
│   └── test_protocol.py
│
├── web/                             # ===== 前端 Next.js 应用 =====
│   ├── app/
│   │   ├── (products)/sentio/       # 主应用（数字人对话）
│   │   └── (admin)/admin/           # ★ 管理后台
│   │       ├── dashboard/           # 数据看板（Victory 图表）
│   │       ├── knowledge/           # 知识库管理（CRUD）
│   │       └── digital-human/       # 数字人配置（外观/语音/服装）
│   ├── lib/
│   │   ├── api/server.ts            # REST API 封装
│   │   ├── store/                   # Zustand 状态管理
│   │   └── ...
│   └── ...
│
├── docker/                          # Docker 配置
└── assets/                          # 项目截图
```

---

## 快速启动

### 环境要求

| 依赖 | 版本 | 说明 |
|------|------|------|
| Python | 3.9+ | 后端运行 |
| Node.js | 18+ | 前端运行 |
| ffmpeg | 可选 | EdgeTTS 语音合成需要 |
| Chrome/Edge | 最新 | 浏览器语音识别需要 |

### 1. 安装依赖

```bash
# Python 后端
pip install -r requirements.txt

# 前端
cd web
npm install && cd ..
```

### 2. 配置文件

```bash
cp configs/config_template.yaml configs/config.yaml
```

默认配置已内置 DeepSeek API Key，**无需额外配置即可使用**。如需更换密钥，启动后在设置页修改。

### 3. 启动服务

```bash
# 终端1 — 后端（端口 8880）
python main.py

# 终端2 — 前端（端口 3000）
cd web
npm run dev
```

### 4. 访问

| 页面 | 地址 |
|------|------|
| 主页面（数字人对话） | `http://localhost:3000` |
| 管理后台 | `http://localhost:3000/admin` |
| 后端 API 文档 | `http://localhost:8880/docs` |

---

## 引擎体系

### 默认引擎（开箱即用）

| 类型 | 引擎 | 说明 |
|------|------|------|
| **LLM** | DeepSeek | 云端 API，配置文件已预填 Key |
| **ASR** | Whisper (本地) | 首次自动下载模型 (~145MB)，CPU即可运行 |
| **ASR** | 浏览器内置 | Chrome/Edge 自带，点击麦克风即用 |
| **TTS** | Edge TTS | 微软免费 TTS，无需 API Key |
| **Agent** | ScenicGuide | 景小游导游智能体 |

### 引擎切换

所有引擎均支持通过前端设置页切换，无需修改配置文件。

---

## 核心功能

### 1. 对话模式

| 模式 | 说明 | 激活方式 |
|------|------|----------|
| **对话模式** | 文字+语音输入，聊天框交互 | 默认 |
| **沉浸模式** | VAD语音检测自动对话，Live2D全屏 | 顶栏开关切换 |

### 2. ScenicGuideAgent 工作流程

```
用户输入 → DeepSeek 大模型流式生成 → Edge TTS 逐句合成语音 → Live2D 播放
```

- 系统预设导游角色 Prompt（专业又亲切的景区导游）
- 支持 5 轮对话上下文记忆
- 流式输出，边生成边播放

### 3. 页面背景设置

设置面板 → 页面背景 Tab，提供 6 款景区主题预设：
- **实景类**：山水晨曦、园林雅韵、古建风韵（渐变模拟）
- **纯色类**：古风青、山水绿、雅致米白
- **自定义上传**：支持上传本地图片作为背景

点击即预览，选择自动保存，刷新不丢失。

### 4. Live2D 数字人

- 支持 Haru、Kei、Chitose 等 12 款免费 Live2D 角色
- 画廊可切换角色，支持自定义模型导入
- 唇形同步：TTS 音频驱动口型动画

### 5. 管理后台 ⭐ NEW

访问 `http://localhost:3000/admin`，包含三大功能模块：

#### 数据看板 (`/admin/dashboard`)

| 图表 | 数据来源 | 说明 |
|------|----------|------|
| KPI 卡片 | SQLite | 总会话数、总消息数、平均消息/会话、今日会话 |
| 服务量趋势 | SQLite | 近 30 天每日会话数和消息数（折线图） |
| 游客关注点 | 关键词分析 | 门票价格、开放时间、交通路线等 10 类话题（饼图） |
| 热门问答 | 用户消息聚类 | Top 10 高频问题（排名列表） |
| 路线偏好 | 景点关键词 | 用户常问的景点组合路线（柱状图） |
| 消费分析 | 关键词分析 | 餐饮、门票、交通等消费话题分布（柱状图） |
| 满意度 | 对话模式推断 | 参与度、完成率、回访率（仪表盘） |
| 访问高峰 | 时间分布 | 24 小时会话分布（面积图） |

#### 知识库管理 (`/admin/knowledge`)

- 文档列表：查看所有知识库文档及分块数
- 文档编辑：在线编辑文档内容，保存后自动重新索引
- 添加文档：创建新的知识库文档（.txt 格式）
- 删除文档：删除不需要的文档
- 搜索测试：验证知识库检索效果

#### 数字人配置 (`/admin/digital-human`)

| 配置项 | 说明 |
|--------|------|
| 外观设置 | Live2D 模型选择、缩放、唇形系数 |
| 语音设置 | TTS 引擎、语速、音调、音量、音色 |
| 服装风格 | 样式预设、主色/副色配置 |
| 性格设置 | 名称、问候语、系统提示词后缀 |

---

## API 接口

### Agent API (`/adh/agent/v0`)

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/engine` | 获取 Agent 引擎列表 |
| GET | `/engine/default` | 获取默认引擎 |
| GET | `/engine/{name}` | 获取引擎参数配置 |
| POST | `/engine/{name}` | 创建会话 |
| POST | `/engine` | **流式对话**（SSE，核心接口） |
| POST | `/config/save` | 保存 API Key 到服务端 |
| GET | `/config/load` | 加载已保存的配置 |
| GET | `/digital-human/config` | 加载数字人配置 |
| PUT | `/digital-human/config` | 保存数字人配置 |

### Analytics API (`/adh/analytics/v0`) ⭐ NEW

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/overview` | 数据总览 KPI |
| GET | `/service-volume?days=30` | 服务量趋势 |
| GET | `/tourist-concerns` | 游客关注点分布 |
| GET | `/hot-questions?limit=10` | 热门问答 Top N |
| GET | `/route-preferences` | 路线偏好 |
| GET | `/consumption` | 消费分析 |
| GET | `/satisfaction` | 满意度指标 |
| GET | `/peak-hours` | 访问高峰时段 |

### RAG API (`/adh/rag/v0`)

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/stats` | 知识库统计信息 |
| GET | `/documents` | 列出所有文档 |
| GET | `/documents/{filename}` | 获取文档内容 ⭐ NEW |
| POST | `/search` | 搜索知识库 |
| POST | `/documents` | 添加文档 |
| PUT | `/documents/{filename}` | 更新文档内容 ⭐ NEW |
| DELETE | `/documents/{filename}` | 删除文档 |

### ASR API (`/adh/asr/v0`)

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/engine` | 语音转文字 |
| POST | `/engine/file` | 语音文件转文字 |
| WS | `/engine/stream` | 流式语音识别 |

### TTS API (`/adh/tts/v0`)

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/engine` | 获取 TTS 引擎列表 |
| GET | `/engine/{engine}/voice` | 获取语音列表 |
| POST | `/engine` | 文字转语音 |

---

## Docker 部署

详见 [DEPLOY.md](./DEPLOY.md)

```bash
docker-compose up -d
# 访问 http://localhost:8880
```

---

## 常见问题

**Q: 启动时提示 ffmpeg 缺失？**

EdgeTTS 依赖 ffmpeg 进行音频处理。安装方法：
- Windows: `winget install ffmpeg` 或从 [ffmpeg.org](https://ffmpeg.org) 下载
- Mac: `brew install ffmpeg`
- Linux: `apt install ffmpeg`

**Q: 语音识别不能用？**

- 使用 Chrome 或 Edge 浏览器
- 允许浏览器麦克风权限
- 或切换至 Whisper 引擎（首次需下载模型约 145MB）

**Q: 如何更换 API Key？**

打开设置 → AI智能体 Tab → 输入新密钥 → 点击保存。密钥仅存储在服务端。

**Q: 启动时报 `can't open file 'E:\妗岄潰\main.py'` 或提示找不到 main.py？**

这是因为终端当前所在目录不是项目根目录。错误信息中如果出现乱码（如 `妗岄潰`），说明路径中包含中文字符（如 `桌面`），终端编码不完全兼容非 ASCII 字符，但不影响实际使用。

**解决方法：**

先 `cd` 切换到项目根目录再运行：

```bash
cd "项目所在路径"
python main.py
``` 

> **怎么找到正确路径？** 在文件管理器中打开项目文件夹，点击地址栏复制完整路径，然后在终端中执行 `cd "粘贴的路径"`。

**常见误区和排查：**

```bash
# ❌ 错误：在用户目录下直接运行
PS C:\Users\xxx> python main.py
# → can't open file 'C:\Users\xxx\main.py': No such file or directory

# ❌ 错误：路径中有中文，但引号未闭合或拼写不对
PS E:\> python "E:\桌面\main.py"
# → 实际上 main.py 在子文件夹中，不在桌面根目录

# ✅ 正确：先 cd 到项目目录
PS E:\> cd "E:\桌面\景小游 (JingXiaoYou) — ScenicGuide AI"
PS E:\...> python main.py
```

**通用判断方法：** 如果你在执行任何 `python xxx.py` 时遇到 `No such file or directory` 错误：

1. 先执行 `pwd`（Mac/Linux）或 `echo %cd%`（Windows CMD）或 `Get-Location`（PowerShell）查看当前目录
2. 再执行 `ls`（Mac/Linux）或 `dir`（Windows）确认目标脚本是否在当前目录中
3. 如果不在，用 `cd` 切换到正确目录后再运行

**Q: 端口被占用？**

```bash
# Windows
netstat -ano | findstr :8880
taskkill /F /PID <PID>

# Mac/Linux
lsof -i :8880
kill -9 <PID>
```

---

### 依赖的开源项目
- [Live2D Cubism SDK](https://www.live2d.com/)
- [DeepSeek](https://platform.deepseek.com/)
- [Faster Whisper](https://github.com/SYSTRAN/faster-whisper)
- [Edge TTS](https://github.com/rany2/edge-tts)
- [FastAPI](https://fastapi.tiangolo.com/)
- [Next.js](https://nextjs.org/)
- [HeroUI](https://www.heroui.com/)
