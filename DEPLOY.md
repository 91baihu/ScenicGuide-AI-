# 景小游 ScenicGuide AI — 部署指南

## 环境要求
- Python 3.9+
- Node.js 18+
- Chrome / Edge 浏览器（语音识别需要）

---

## 方式一：源码部署（推荐开发使用）

### 1. 克隆项目
```bash
git clone <your-repo-url>
cd scenic-guide-digital-human
```

### 2. 安装后端依赖
```bash
pip install -r requirements.txt
```

### 3. 安装前端依赖
```bash
cd web && npm install && cd ..
```

### 4. 配置文件
```bash
cp configs/config_template.yaml configs/config.yaml
```
按需修改 `config.yaml` 中的引擎配置。

### 5. 启动服务
```bash
# 终端1 - 后端 (端口 8880)
python main.py

# 终端2 - 前端 (端口 3000)
cd web && npm run dev
```

### 6. 访问
浏览器打开 `http://localhost:3000`

---

## 方式二：Docker 部署（推荐生产使用）

### 1. 构建镜像
```bash
docker-compose build
```

### 2. 启动
```bash
docker-compose up -d
```

### 3. 访问
浏览器打开 `http://localhost:8880`

---

## 引擎配置

### 离线模式（免费，开箱即用）
| 引擎 | 方式 | 说明 |
|------|------|------|
| 语音识别 | 浏览器内置 | Chrome/Edge 自带，点击麦克风即用 |
| 大模型 | RAG 知识库 | BM25 检索，直接返回知识库答案 |
| 语音合成 | Edge TTS | 微软免费 TTS |

### 在线模式（需 API Key）
| 引擎 | 配置 |
|------|------|
| DeepSeek | 设置页填入 `api_key`、`base_url`、`model` |
| Ollama (免费本地) | 安装 Ollama → `ollama pull qwen2.5:1.5b` → 设置中切换引擎 |

### 管理后台
- 知识库管理：`http://localhost:3000/admin/knowledge`
- 数字人配置：`http://localhost:3000/admin/digital-human`

---

## 目录结构
```
scenic-guide-digital-human/
├── configs/              # 引擎配置文件
├── digitalHuman/         # 后端核心代码
│   ├── agent/            # 智能体（ScenicGuide等）
│   ├── engine/           # 引擎（ASR/TTS/LLM）
│   └── server/           # FastAPI 服务
├── knowledge_base/       # 知识库文档（6个分类txt）
├── services/             # RAG 知识库服务
├── web/                  # 前端 Next.js 应用
│   ├── app/admin/        # 管理后台页面
│   └── lib/              # 工具库
├── docker-compose.yaml   # Docker 部署配置
├── requirements.txt      # Python 依赖
└── README.md
```

## 常见问题

**Q: 启动报错端口被占用？**
```bash
# Windows 查找并释放端口
netstat -ano | findstr :8880
taskkill /F /PID <PID>
```

**Q: 语音识别不能用？**
- 确保使用 Chrome 或 Edge 浏览器
- 允许浏览器麦克风权限
- 如仍无效，在设置中切换到 Whisper 引擎（首次需下载模型 ~145MB）

**Q: 如何添加自定义知识？**
- 访问 `http://localhost:3000/admin/knowledge`
- 上传 .txt 文件或手动输入
- 点击"重载知识库"生效
