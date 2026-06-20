# 景小游 (ScenicGuide AI) — 项目架构与功能概览

> **版本：** v3.0.0
> **定位：** AI 数字人导游系统 —— "让每一处风景都会说话"
> **本文档用途：** 提供给 AI 助手（豆包）进行项目理解与优化建议

---

## 一、项目简介

景小游是一个**全栈 Web 应用**，将 Live2D 动画角色与大语言模型结合，打造可交互的虚拟导游。用户通过文字或语音与数字人对话，数字人实时以语音和口型动画进行回复，实现沉浸式的景区导览体验。

**核心数据流：**
```
用户文字/语音输入 → ASR语音识别(可选) → LLM大模型流式推理 → TTS语音合成(逐句) → Live2D角色口型同步播放
```

---

## 二、技术栈

### 后端 (Python 3.9+)

| 类别 | 技术 | 说明 |
|------|------|------|
| Web 框架 | FastAPI + Uvicorn | ASGI 服务器 |
| LLM 接入 | OpenAI Python SDK | 兼容 DeepSeek API |
| 语音识别 (ASR) | Faster Whisper（本地） + 浏览器 Web Speech API | 本地方案无需 API Key |
| 语音合成 (TTS) | Edge TTS（微软免费） + 阿里云 NLS（可选） | Edge TTS 无需 API Key |
| 音频处理 | PyDub + ffmpeg | MP3/WAV 互转 |
| 配置管理 | YACS + YAML | 支持运行时参数暴露 |
| RAG 检索增强 | BM25 (rank_bm25) + BGE-small-zh-v1.5 向量检索（可选） | 知识库问答 |
| 数据校验 | Pydantic | 请求/响应模型 |
| 通信协议 | WebSocket + SSE | 实时流式通信 |
| HTTP 客户端 | httpx, requests | |

### 前端 (TypeScript / Node.js 18+)

| 类别 | 技术 | 说明 |
|------|------|------|
| 框架 | Next.js 15.0.3 (React 19 RC) | SSR + App Router |
| UI 库 | HeroUI (原 NextUI) v2.7.5 | |
| 样式 | Tailwind CSS 3.4.1 | |
| 状态管理 | Zustand 5.0.1（带 localStorage 持久化） | |
| 数字人渲染 | Live2D Cubism SDK（完整 Core + Framework） | 12 个免费角色模型 |
| 流式通信 | @microsoft/fetch-event-source (SSE) | |
| 语音活动检测 | @ricky0123/vad-react (ONNX) | 浏览器端 VAD |
| 录音 | js-audio-recorder + lamejs | MP3 编码 |
| 国际化 | next-intl（中/英） | |
| Markdown 渲染 | react-markdown + remark-gfm | |
| 动画 | Framer Motion | |
| 包管理器 | pnpm | |

### 数据存储

| 存储方式 | 位置 | 内容 |
|----------|------|------|
| **SQLite 数据库** | `outputs/conversations.db` | 对话历史持久化（会话 + 消息）+ 游客行为数据（tourist_behavior 表），支持数据分析查询 |
| 文件持久化 | `configs/user_config.json` | 用户 API Key 配置 |
| 文件持久化 | `configs/digital_human_config.json` | 数字人配置（外观/语音/服装/性格） |
| 服务器内存 | EnginePool / AgentPool | 引擎和 Agent 单例实例 |
| 浏览器 localStorage | Zustand persist | 前端所有设置（引擎选择、参数、背景、角色、主题、聊天记录等） |

---

## 三、项目目录结构

```
(JingXiaoYou) — ScenicGuide AI/
├── main.py                              # 后端入口 - 启动 FastAPI 服务
├── requirements.txt                     # Python 依赖
├── docker-compose.yaml                  # Docker 生产部署（3 服务）
│
├── configs/                             # 配置目录
│   ├── config.yaml                      # 主配置（版本、端口、引擎列表、Agent 列表）
│   ├── config_template.yaml             # 配置模板
│   ├── user_config.json                 # 用户 API Key 持久化
│   ├── agents/
│   │   └── scenicGuideAgent.yaml        # 导游 Agent 配置
│   └── engines/
│       ├── asr/whisperAPI.yaml          # Whisper ASR 配置
│       ├── llm/deepseekAPI.yaml         # DeepSeek LLM 配置
│       └── tts/edgeAPI.yaml             # Edge TTS 配置
│
├── digitalHuman/                        # 后端 Python 核心包
│   ├── protocol.py                      # 共享数据模型、枚举、SSE/WebSocket 协议定义
│   ├── core/
│   │   ├── runner.py                    # BaseRunner 抽象类
│   │   └── openai.py                    # OpenAI 兼容的流式聊天封装
│   ├── engine/                          # 引擎抽象层
│   │   ├── engineBase.py                # 基类：BaseLLMEngine, BaseASREngine, BaseTTSEngine
│   │   ├── enginePool.py                # 单例引擎池
│   │   ├── builder.py                   # 引擎注册表
│   │   ├── asr/
│   │   │   ├── asrFactory.py            # ASR 工厂
│   │   │   └── whisperASR.py            # Whisper 实现
│   │   ├── llm/
│   │   │   ├── llmFactory.py            # LLM 工厂
│   │   │   └── deepseek_llm.py          # DeepSeek 实现
│   │   └── tts/
│   │       ├── ttsFactory.py            # TTS 工厂
│   │       ├── edgeTTS.py               # Edge TTS 实现
│   │       └── aliNLSTTS.py             # 阿里云 NLS 实现
│   ├── agent/                           # Agent 抽象层
│   │   ├── agentBase.py                 # BaseAgent 抽象类
│   │   ├── agentPool.py                 # 单例 Agent 池
│   │   ├── builder.py                   # Agent 注册表
│   │   ├── scenic_guide_agent.py        # 导游 Agent 核心实现
│   │   └── core/agentFactory.py         # Agent 工厂
│   ├── server/                          # FastAPI Web 层
│   │   ├── router.py                    # 应用创建、CORS、生命周期管理、路由注册
│   │   ├── models.py                    # Pydantic 请求/响应模型
│   │   ├── header.py                    # 请求头提取
│   │   ├── api/                         # API 路由定义
│   │   │   ├── agent/agent_api_v0.py    # Agent REST + SSE + 数字人配置
│   │   │   ├── analytics/analytics_api_v0.py  # ★ 数据分析 API
│   │   │   ├── rag/rag_api_v0.py        # RAG 知识库 CRUD + 搜索
│   │   │   ├── asr/asr_api_v0.py        # ASR REST + WebSocket
│   │   │   ├── tts/tts_api_v0.py        # TTS REST
│   │   │   ├── llm/llm_api_v0.py        # LLM REST + SSE
│   │   │   └── common/common_api_v0.py  # 心跳 + 健康检查
│   │   └── core/                        # API 业务逻辑实现
│   │       ├── api_agent_v0_impl.py
│   │       ├── api_analytics_v0_impl.py # ★ 数据分析实现
│   │       ├── api_asr_v0_impl.py
│   │       ├── api_tts_v0_impl.py
│   │       └── api_llm_v0_impl.py
│   ├── bin/app.py                       # Uvicorn 启动器
│   └── utils/                           # 工具类
│       ├── configParser.py              # YAML 配置加载
│       ├── database.py                  # ★ SQLite 对话持久化 + 数据分析查询
│       ├── env.py                       # 路径常量
│       ├── logger.py                    # 日志
│       ├── registry.py                  # 通用注册表模式（装饰器）
│       ├── audio.py                     # 音频格式转换
│       └── streamParser.py              # 流式响应解析（思考/正文分离）
│
├── scripts/
│   └── import_tourist_data.py           # 游客行为数据导入脚本（xlsx → SQLite）
│
├── services/
│   └── scenic_rag.py                    # RAG 服务：BM25 + 向量检索
│
├── web/                                 # 前端 Next.js 应用
│   ├── app/
│   │   ├── layout.tsx                   # 根布局（字体、国际化、Live2D 脚本）
│   │   ├── (products)/sentio/           # 主应用路由组
│   │   │   ├── page.tsx                 # 入口页 → 渲染 App
│   │   │   ├── app.tsx                  # 主组件（Header + ChatBot + Live2D）
│   │   │   ├── settings.tsx             # 设置弹窗
│   │   │   ├── gallery.tsx              # 角色/背景画廊
│   │   │   ├── hooks/
│   │   │   │   ├── chat.ts              # 核心对话逻辑（Agent SSE → TTS → Live2D 音频队列）
│   │   │   │   ├── live2d.ts            # Live2D 角色管理
│   │   │   │   └── appConfig.ts         # 应用配置管理
│   │   │   └── components/
│   │   │       ├── header.tsx           # 顶部栏
│   │   │       ├── live2d.tsx           # Live2D 画布 + 背景渲染
│   │   │       ├── chatbot/             # 聊天组件（消息展示、输入框、语音、VAD）
│   │   │       ├── settings/            # 设置组件（基础、背景、引擎、参数）
│   │   │       └── selector/            # 语音选择器
│   │   └── (admin)/admin/               # ★ 管理后台路由组
│   │       ├── layout.tsx               # 管理后台布局（侧边栏导航）
│   │       ├── page.tsx                 # 重定向到 dashboard
│   │       ├── dashboard/               # 数据看板
│   │       │   ├── page.tsx             # 看板页面（Victory 图表）
│   │       │   └── components/          # 图表组件（8 个）
│   │       ├── knowledge/               # 知识库管理
│   │       │   ├── page.tsx             # 文档列表 + 编辑器
│   │       │   └── components/          # 列表、编辑器组件
│   │       └── digital-human/           # 数字人配置
│   │           ├── page.tsx             # 配置表单（4 个 Tab）
│   │           └── components/          # 外观、语音、服装、性格 Tab
│   ├── lib/
│   │   ├── api/                         # API 客户端（REST + WebSocket）
│   │   ├── store/
│   │   │   ├── sentio.ts                # 主应用 Zustand 状态
│   │   │   └── admin.ts                 # ★ 管理后台状态
│   │   ├── live2d/                      # Live2D Cubism SDK（完整 Core + Framework）
│   │   ├── utils/                       # 工具（音频转换、WebSocket、Web Speech）
│   │   ├── protocol.ts                  # TypeScript 类型定义
│   │   └── constants.ts                 # 常量（角色列表、背景预设等）
│   ├── i18n/                            # 国际化（zh/en）
│   └── public/
│       ├── embed.js                     # 可嵌入小组件脚本
│       └── sentio/
│           ├── backgrounds/             # 背景素材（图片 + 视频）
│           ├── characters/free/         # 12 个免费 Live2D 角色
│           └── vad/                     # VAD ONNX 模型
│
├── docker/                              # Docker 配置
│   ├── adhServer.Dockerfile             # 后端镜像
│   ├── adhWeb.Dockerfile                # 前端镜像
│   ├── nginx.Dockerfile                 # Nginx 反向代理镜像
│   └── nginx/default.conf               # Nginx 路由配置
│
├── logs/                                # 运行时日志
└── outputs/                             # 运行时输出（音频文件、RAG 数据）
```

---

## 四、核心功能详解

### 4.1 AI 导游 Agent（ScenicGuideAgent）

- 基于 LLM 的专业导游角色，通过 system prompt 定义人设
- 每个会话维护最多 **5 轮对话历史**（基于 conversation_id）
- 响应通过 **SSE（Server-Sent Events）流式返回**
- 支持接入 RAG 知识库，实现景区知识增强问答

### 4.2 双聊天模式

| 模式 | 说明 |
|------|------|
| **对话模式** | 传统聊天界面，支持文字输入 + 语音输入 |
| **沉浸模式** | VAD 自动语音检测，全屏 Live2D 展示 |

### 4.3 三种 ASR 语音识别方案

| 方案 | 特点 |
|------|------|
| 浏览器 Web Speech API | 免费，仅支持 Chrome/Edge |
| 本地 Whisper (faster-whisper) | 自动下载模型，支持 CPU，模型可选 tiny/base/small/medium/large-v3 |
| WebSocket 流式 ASR | 自定义二进制协议（18 字节动作头 + 4 字节载荷长度 + 变长载荷） |

### 4.4 TTS 语音合成

- **Edge TTS**（默认）：微软免费服务，59+ 种语音，覆盖中英文，可配置语速/音量/音调
- **阿里云 NLS**（可选）：需 SDK 和 API 凭证

### 4.5 Live2D 数字人

- 集成完整 **Cubism SDK**（Core + Framework）
- 内置 **3 个免费角色模型**：HaruGreeter, Hiyori, Tsumiki
- **口型同步**：TTS 音频驱动 Live2D 嘴部动画，可配置 lip factor
- 支持表情、动作、物理模拟

### 4.6 RAG 知识库服务

- **BM25 关键词检索** + 可选 **BGE-small-zh-v1.5 向量检索**
- 支持文档分块、FAQ 匹配、混合搜索
- 知识库存放于 `knowledge_base/` 目录

### 4.7 流式播放流水线（核心亮点）

```
Agent SSE 响应 → 按标点分句 → 逐句发送 TTS → 音频推入 Live2D 音频队列 → 逐句播放 + 口型同步
```

这是一个精心设计的流式架构，实现了"边生成边播放"的低延迟体验。

### 4.8 管理后台

访问 `http://localhost:3000/admin`，基于 SQLite 对话数据分析和 RAG 知识库：

- **数据看板**：14 种图表（Victory 库），展示服务量趋势、游客关注点、热门问答、路线偏好、消费分析、满意度、访问高峰，以及游客行为分析（月度趋势、景点热度、消费结构、年龄分布、满意度分布）
- **知识库管理**：文档列表 + 在线编辑器，支持添加/编辑/删除文档，保存后自动重新索引
- **数字人配置**：外观（模型/缩放/唇形）、语音（引擎/语速/音调/音色）、服装风格、性格设置

### 4.9 其他功能

- **背景画廊**：静态图片、动态视频、渐变/纯色预设、自定义上传
- **设置面板**：动态引擎配置，所有参数在 UI 中可调
- **国际化**：中文 + 英文（next-intl）
- **可嵌入组件**：`public/embed.js` 支持嵌入到其他页面

---

## 五、API 接口一览

所有接口前缀：`/adh`

### Agent API (`/adh/agent/v0`)

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/engine` | 列出所有 Agent 引擎 |
| GET | `/engine/default` | 获取默认 Agent 引擎 |
| GET | `/engine/{engine}` | 获取 Agent 引擎参数 |
| POST | `/engine/{engine}` | 创建 Agent 会话 |
| POST | `/engine` | **Agent 推理（SSE 流式）** — 核心接口 |
| POST | `/config/save` | 保存 API Key 到服务器 |
| GET | `/config/load` | 加载已保存的 API Key 配置 |
| GET | `/digital-human/config` | 加载数字人配置 |
| PUT | `/digital-human/config` | 保存数字人配置 |

### Analytics API (`/adh/analytics/v0`)

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/overview` | 数据总览 KPI（总会话/消息/平均/今日） |
| GET | `/service-volume?days=30` | 服务量趋势（按日期分组） |
| GET | `/tourist-concerns` | 游客关注点分布（关键词分析） |
| GET | `/hot-questions?limit=10` | 热门问答 Top N |
| GET | `/route-preferences` | 路线偏好（景点组合） |
| GET | `/consumption` | 消费话题分析 |
| GET | `/satisfaction` | 满意度指标（参与度/完成率/回访率） |
| GET | `/peak-hours` | 访问高峰时段（24h 分布） |
| GET | `/tourist-overview` | 游客行为总览 KPI（总游客/平均消费/停留/满意度） |
| GET | `/tourist-monthly-trend` | 月度访问趋势 |
| GET | `/tourist-attractions` | 景点访问热度排名 |
| GET | `/tourist-consumption` | 消费结构分析（门票/餐饮/购物/交通/娱乐） |
| GET | `/tourist-age-distribution` | 年龄段分布 |
| GET | `/tourist-satisfaction` | 满意度评分分布 |

### RAG API (`/adh/rag/v0`)

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/stats` | 知识库统计信息 |
| GET | `/documents` | 列出所有文档 |
| GET | `/documents/{filename}` | 获取单个文档内容 |
| POST | `/search` | 搜索知识库 |
| POST | `/documents` | 添加文档 |
| PUT | `/documents/{filename}` | 更新文档内容 |
| DELETE | `/documents/{filename}` | 删除文档 |

### ASR API (`/adh/asr/v0`)

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/engine` | 列出 ASR 引擎 |
| POST | `/engine` | 语音转文字（二进制音频） |
| POST | `/engine/file` | 语音转文字（文件上传） |
| WS | `/engine/stream` | 流式 ASR（WebSocket 二进制协议） |

### TTS API (`/adh/tts/v0`)

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/engine` | 列出 TTS 引擎 |
| GET | `/engine/{engine}/voice` | 获取语音列表 |
| POST | `/engine` | 文字转语音 |

### LLM API (`/adh/llm/v0`)

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/engine` | 列出 LLM 引擎 |
| POST | `/engine` | LLM 推理（SSE 流式） |

---

## 六、部署架构

### 本地开发

```bash
# 后端
python main.py          # 端口 8880

# 前端
cd web && npm run dev   # 端口 3000

# 导入游客行为数据（可选）
python scripts/import_tourist_data.py   # 从 docs/示范景区公开资料包/*.xlsx 导入

# 访问
http://localhost:3000
```

### Docker 生产部署（docker-compose）

| 服务 | 镜像 | 角色 |
|------|------|------|
| `adh-nginx` | scenic-guide-nginx:v3.0.0 | Nginx 反向代理（暴露端口 8880） |
| `adh-web` | scenic-guide-web:v3.0.0 | Next.js 前端（内部端口 3000） |
| `adh-api` | scenic-guide-server:v3.0.0 | FastAPI 后端（内部端口 8880） |

**Nginx 路由规则：**
- `/` → 前端服务 (web:3000)
- `/adh/` → 后端 API (api:8880)
- WebSocket 代理支持（ASR 流式 + 心跳）

---

## 七、架构设计模式

1. **注册表 + 工厂模式**：引擎和 Agent 通过装饰器注册（`@LLMEngines.register("DeepSeek")`），通过工厂实例化。扩展新引擎只需新建文件加装饰器，无需修改已有代码。

2. **单例池管理**：`EnginePool` 和 `AgentPool` 使用线程安全的单例模式管理实例。

3. **流式管道架构**：前端实现了 Agent SSE → 分句 → 逐句 TTS → Live2D 音频队列的完整流式管道。

4. **自定义二进制 WebSocket 协议**：流式 ASR 使用 18 字节动作头 + 4 字节载荷长度 + 变长载荷的自定义协议。

5. **无数据库架构**：服务端完全无状态（对话历史除外），简化部署但重启后历史丢失。

---

## 八、已知局限与潜在优化方向

> 以下为项目现状中可改进的方面。

### 8.1 数据持久化 ✅ 已改进
- ~~对话历史仅存内存~~ → 已使用 SQLite 持久化（`outputs/conversations.db`）
- 无用户系统、无会话持久化（按 conversation_id 管理）
- 前端设置仅存 localStorage，换设备即丢失

### 8.2 安全性
- CORS 可配置（`config.yaml` 中 `CORS_ORIGINS`）
- 无认证/授权机制（无登录、无 JWT、无 OAuth）
- 用户识别仅依赖 HTTP 请求头，默认 "tester"

### 8.3 可扩展性
- 单进程 SQLite 存储，不支持水平扩展
- 无消息队列，无法处理高并发

### 8.4 前端架构
- 使用 React 19 RC 版本，存在稳定性风险
- Live2D Cubism SDK 完整打包在项目中（较大体积）

### 8.5 后端架构
- 异步处理可进一步优化（部分同步调用阻塞事件循环）

### 8.6 RAG 服务 ✅ 已改进
- BM25 检索精度有限，向量检索为可选
- ~~知识库管理缺少 CRUD 接口~~ → 已实现完整 CRUD（添加/查询/更新/删除文档）
- 支持在线编辑和搜索测试

### 8.7 测试与 CI/CD ✅ 已改进
- ~~未发现单元测试或集成测试~~ → 87 个测试用例（pytest）
- CI/CD 流水线配置待完善
- 代码质量检查（ESLint 已配置）

### 8.8 国际化
- 仅支持中/英两种语言
- 管理后台已完整支持 i18n

---

## 九、第三方服务依赖汇总

| 服务 | 用途 | 是否需要 API Key |
|------|------|-----------------|
| DeepSeek | LLM 大模型推理 | 是 |
| Faster Whisper | 本地语音识别 | 否（本地运行） |
| Edge TTS | 语音合成 | 否（免费） |
| 阿里云 NLS | 语音合成（可选） | 是 |
| Live2D Cubism SDK | 2D 角色动画 | 否（内置） |
| HuggingFace | 模型下载托管 | 否 |
| ONNX Runtime | 浏览器端 VAD 推理 | 否（内置） |

---

## 十、技术栈版本速查

| 组件 | 版本 |
|------|------|
| Python | 3.9+ (Docker: 3.10.15) |
| Node.js | 18+ |
| FastAPI | (见 requirements.txt) |
| Next.js | 15.0.3 |
| React | 19 RC |
| HeroUI | 2.7.5 |
| Zustand | 5.0.1 |
| Tailwind CSS | 3.4.1 |
| pnpm | 9 |
