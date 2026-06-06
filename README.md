# 🏆 景小游 (JingXiaoYou) — ScenicGuide AI

> **「景小游，让每一处风景都会说话」**

> *Live2D × DeepSeek 大模型，AI驱动的景区数字导游系统*

Fork 自 [awesome-digital-human-live2d](https://github.com/wan-h/awesome-digital-human-live2d)，精简改造为纯在线景区导游应用。

[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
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
├── docker-compose.yaml              # Docker 生产部署
├── docker-compose-quickStart.yaml   # Docker 快速体验
│
├── configs/                         # ===== 配置文件 =====
│   ├── config.yaml                  # 主配置（引擎列表、默认引擎、端口）
│   ├── config_template.yaml         # 配置模板
│   ├── user_config.json             # 用户保存的 API Key
│   ├── agents/
│   │   └── scenicGuideAgent.yaml    # 景小游导游智能体
│   └── engines/
│       ├── asr/
│       │   └── whisperAPI.yaml      # 本地 Whisper 语音识别
│       ├── llm/
│       │   └── deepseekAPI.yaml     # DeepSeek 大模型
│       └── tts/
│           └── edgeAPI.yaml         # Edge TTS 语音合成
│
├── digitalHuman/                    # ===== 后端核心代码 =====
│   ├── agent/                       # 智能体层
│   │   ├── agentBase.py             # 智能体基类
│   │   ├── agentPool.py             # 智能体池（单例）
│   │   ├── builder.py               # Agent 注册器
│   │   ├── scenic_guide_agent.py    # ★ 景小游导游智能体
│   │   └── core/
│   │       └── agentFactory.py      # 智能体工厂
│   │
│   ├── engine/                      # 引擎层
│   │   ├── engineBase.py            # 引擎基类
│   │   ├── enginePool.py            # 引擎池（单例）
│   │   ├── builder.py               # 引擎注册器
│   │   ├── asr/
│   │   │   ├── whisperASR.py        # Whisper 语音识别
│   │   │   └── asrFactory.py        # ASR 工厂
│   │   ├── llm/
│   │   │   ├── deepseek_llm.py      # DeepSeek LLM
│   │   │   └── llmFactory.py        # LLM 工厂
│   │   └── tts/
│   │       ├── edgeTTS.py           # Edge TTS
│   │       └── ttsFactory.py        # TTS 工厂
│   │
│   ├── server/                      # FastAPI Web 服务层
│   │   ├── router.py                # 路由 + 启动初始化
│   │   ├── models.py                # Pydantic 模型
│   │   ├── header.py                # 请求头处理器
│   │   └── api/                     # API 路由
│   │       ├── agent/               # Agent API（流式对话）
│   │       ├── asr/                 # ASR API（语音转文字）
│   │       ├── tts/                 # TTS API（文字转语音）
│   │       ├── llm/                 # LLM API
│   │       └── common/              # 心跳检测
│   │
│   ├── core/                        # 核心基础类
│   │   ├── runner.py                # BaseRunner 抽象基类
│   │   └── openai.py                # OpenAI 协议 LLM 调用封装
│   │
│   └── utils/                       # 工具函数
│       ├── configParser.py          # 配置加载器
│       ├── env.py                   # 路径常量
│       ├── logger.py                # 日志工具
│       ├── registry.py              # 注册器模式
│       └── audio.py                 # 音频格式转换
│
├── web/                             # ===== 前端 Next.js 应用 =====
│   ├── app/
│   │   ├── layout.tsx               # 根布局
│   │   └── (products)/sentio/       # 主应用
│   │       ├── app.tsx              # 应用入口
│   │       ├── settings.tsx         # 设置弹窗（基础/背景/ASR/TTS/Agent）
│   │       ├── gallery.tsx          # 画廊（角色/背景/图片素材）
│   │       ├── hooks/               # 自定义 Hooks
│   │       │   ├── chat.ts          # 对话逻辑（Agent→TTS→Live2D）
│   │       │   ├── live2d.ts        # Live2D 角色切换
│   │       │   └── appConfig.ts     # 应用配置管理
│   │       └── components/
│   │           ├── header.tsx       # 顶栏
│   │           ├── live2d.tsx       # Live2D 画布 + 背景渲染
│   │           ├── chatbot/         # 聊天模块
│   │           │   ├── index.tsx    # 聊天容器
│   │           │   ├── record.tsx   # 聊天记录展示
│   │           │   └── input.tsx    # 输入框（语音/文字）
│   │           └── settings/        # 设置子组件
│   │               ├── basic.tsx    # 基础设置
│   │               ├── background.tsx # 页面背景设置
│   │               ├── engine.tsx   # 引擎选择+参数配置
│   │               └── params.tsx   # 动态参数表单
│   ├── lib/                         # 前端工具库
│   │   ├── api/server.ts            # REST API 封装
│   │   ├── api/websocket.ts         # WebSocket 客户端（流式ASR）
│   │   ├── live2d/                  # Live2D Cubism SDK
│   │   ├── store/sentio.ts          # Zustand 状态管理
│   │   ├── constants.ts             # 常量（含景区主题背景预设）
│   │   ├── protocol.ts              # 前端协议定义
│   │   └── utils/                   # 音频/语音工具
│   ├── i18n/locales/                # 国际化（中/英）
│   └── public/sentio/               # 静态资源（角色/背景/VAD）
│
├── docker/                          # Docker 配置
│   ├── adhServer.Dockerfile         # 后端镜像
│   ├── adhWeb.Dockerfile            # 前端镜像
│   └── nginx/                       # Nginx 配置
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
| 主页面 | `http://localhost:3000` |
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

---

## API 接口

### Agent API (`/adh/agent/v0`)

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/engine` | 获取 Agent 引擎列表 |
| GET | `/engine/default` | 获取默认引擎 |
| GET | `/engine/{name}` | 获取引擎参数配置 |
| POST | `/engine` | **流式对话**（SSE，核心接口） |
| POST | `/config/save` | 保存 API Key 到服务端 |
| GET | `/config/load` | 加载已保存的配置 |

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

## 致谢

Fork 自 [awesome-digital-human-live2d](https://github.com/wan-h/awesome-digital-human-live2d)，感谢原作者 **一力辉** 的开源贡献。

### 依赖的开源项目
- [Live2D Cubism SDK](https://www.live2d.com/)
- [DeepSeek](https://platform.deepseek.com/)
- [Faster Whisper](https://github.com/SYSTRAN/faster-whisper)
- [Edge TTS](https://github.com/rany2/edge-tts)
- [FastAPI](https://fastapi.tiangolo.com/)
- [Next.js](https://nextjs.org/)
- [HeroUI](https://www.heroui.com/)
