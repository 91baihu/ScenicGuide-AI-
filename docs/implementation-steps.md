# 景小游项目功能完善 — 分步实施手册

> **使用方式：** 每一步给出一个 Claude 命令，你在 Claude Code 中逐条执行。每步完成后有验证测试，确认无误再进入下一步。
>
> **前置条件：** Python 3.9+、Node.js 18+、pnpm 已安装，项目能正常 `python main.py` + `cd web && npm run dev` 启动。

---

## 第一阶段：基础补全（依赖修复 + 知识库搭建 + RAG 接入）

### 步骤 1：补全 Python 依赖 + 创建 knowledge_base 目录

**问题：** `requirements.txt` 缺少 `rank_bm25` 和 `numpy`，RAG 服务无法运行。`knowledge_base/` 目录不存在。

**Claude 命令：**
```
请帮我完成以下两项修改：

1. 编辑 requirements.txt，在文件末尾添加以下依赖（取消注释 numpy，新增 rank_bm25）：
   - numpy>=2.0.2
   - rank_bm25>=0.2.2

2. 在项目根目录创建 knowledge_base/ 目录，并在其中创建一个 .gitkeep 文件保证目录被 git 跟踪。

3. 在 .gitignore 中确认 knowledge_base/ 没有被忽略（如果被忽略了就移除该忽略规则）。
```

**验证测试：**
```bash
cd "E:/桌面/(JingXiaoYou) — ScenicGuide AI"
pip install rank_bm25 numpy
python -c "from rank_bm25 import BM25Okapi; print('rank_bm25 OK')"
python -c "import numpy; print('numpy OK', numpy.__version__)"
ls knowledge_base/
```

**预期结果：** 两个 import 成功，`knowledge_base/` 目录存在且包含 `.gitkeep`。

---

### 步骤 2：将景区资料包转换为 RAG 知识库文本文件

**问题：** `docs/示范景区公开资料包/` 中有 `.docx` 和 `.xlsx` 文件，但 RAG 服务只读取 `.txt` 文件。需要提取内容转为 txt。

**Claude 命令：**
```
请帮我完成以下任务：

1. 读取以下两个文档的内容（如果你无法直接读取 docx，请告诉我，我手动复制内容）：
   - docs/示范景区公开资料包/灵山胜境 景点结构化数据集.docx
   - docs/示范景区公开资料包/灵山胜境：历史、文化、景点特色与个性化游览指南.docx

2. 将文档内容整理为结构化的 txt 文件，保存到 knowledge_base/ 目录下：
   - knowledge_base/灵山胜境_景点介绍.txt — 包含景区历史、文化、景点特色
   - knowledge_base/灵山胜境_游览指南.txt — 包含游览路线、推荐、注意事项
   - knowledge_base/灵山胜境_FAQ.txt — 以"Q：xxx\nA：xxx"格式整理常见问题（至少10个）

3. 每个 txt 文件内容要完整、结构清晰，使用中文，适合 BM25 检索。
```

**验证测试：**
```bash
cd "E:/桌面/(JingXiaoYou) — ScenicGuide AI"
python -c "
from services.scenic_rag import get_rag_service
rag = get_rag_service()
count = rag.load_documents(force_reload=True)
print(f'Loaded {count} chunks')
results = rag.search('灵山大佛有多高')
for r in results[:3]:
    print(f'  [{r.score:.3f}] {r.source}: {r.content[:80]}...')
stats = rag.get_stats()
print(f'Stats: {stats}')
"
```

**预期结果：** 加载 3+ 个文档，搜索"灵山大佛有多高"返回相关结果，score > 0。

---

### 步骤 3：将 RAG 服务接入 ScenicGuideAgent

**问题：** `ScenicGuideAgent.run()` 直接调用 DeepSeek，没有使用 `ScenicRAGService`。需要在 Agent 中集成 RAG 检索。

**Claude 命令：**
```
请修改 digitalHuman/agent/scenic_guide_agent.py，将 RAG 服务集成到 Agent 中。具体要求：

1. 在文件顶部导入 RAG 服务：
   from services.scenic_rag import get_rag_service

2. 在 __init__ 方法中初始化 RAG：
   self._rag = get_rag_service()
   self._rag.load_documents()

3. 在 run 方法中，构建 messages 之前，先用 RAG 检索相关内容：
   - 调用 self._rag.search(query, top_k=3) 获取相关文档
   - 调用 self._rag.search_by_faq(query) 尝试 FAQ 精确匹配
   - 如果有检索结果，将它们拼接到 system prompt 之后作为上下文：
     "以下是景区知识库的相关信息，请结合这些内容回答用户问题：\n"
     + "\n---\n".join([r.content for r in results])

4. 保持原有的流式输出逻辑不变，不要破坏现有的错误处理和对话历史机制。

5. 在日志中添加 RAG 检索结果数量的输出，方便调试。
```

**验证测试：**
```bash
cd "E:/桌面/(JingXiaoYou) — ScenicGuide AI"
python -c "
import asyncio
from services.scenic_rag import get_rag_service
rag = get_rag_service()
rag.load_documents()

# 模拟 Agent 中的 RAG 调用流程
query = '灵山大佛的门票多少钱'
results = rag.search(query, top_k=3)
faq = rag.search_by_faq(query)
print(f'Query: {query}')
print(f'Search results: {len(results)}')
for r in results:
    print(f'  [{r.score:.3f}] {r.source}: {r.content[:100]}')
print(f'FAQ match: {faq}')
"
```

**预期结果：** 搜索"灵山大佛的门票多少钱"返回 3 条结果，如果 FAQ 文件中有对应问答则返回精确答案。

---

### 步骤 4：添加 RAG 管理 API 接口

**问题：** 知识库没有 CRUD 接口，无法通过 API 管理文档。

**Claude 命令：**
```
请在后端添加 RAG 知识库管理 API。具体要求：

1. 创建新文件 digitalHuman/server/api/rag/rag_api_v0.py，定义 FastAPI 路由：

   - GET  /adh/rag/v0/stats        — 获取知识库统计信息
   - GET  /adh/rag/v0/documents     — 列出所有文档
   - POST /adh/rag/v0/search        — 搜索知识库（请求体: {"query": "xxx", "top_k": 5}）
   - POST /adh/rag/v0/documents     — 添加文档（请求体: {"filename": "xxx.txt", "content": "xxx"}）
   - DELETE /adh/rag/v0/documents/{filename} — 删除文档

2. 在 digitalHuman/server/router.py 中注册新路由：
   - 导入 ragRouter
   - app.include_router(ragRouter, prefix=GLOABLE_PREFIX, tags=["RAG"])

3. 所有接口使用统一的 Response.ok()/Response.error() 格式返回。

4. search 接口返回结果包含 content、score、source、chunk_index 字段。
```

**验证测试：**
```bash
cd "E:/桌面/(JingXiaoYou) — ScenicGuide AI"

# 启动服务后测试（需要另开终端启动 python main.py）
# 或者直接用 pytest 测试：

python -c "
import asyncio
from httpx import AsyncClient, ASGITransport
from digitalHuman.server.router import app

async def test():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url='http://test') as client:
        # 测试统计接口
        resp = await client.get('/adh/rag/v0/stats')
        print(f'STATS: {resp.status_code} {resp.json()}')

        # 测试搜索接口
        resp = await client.post('/adh/rag/v0/search', json={'query': '灵山大佛', 'top_k': 3})
        print(f'SEARCH: {resp.status_code} {resp.json()}')

asyncio.run(test())
"
```

**预期结果：** 两个接口都返回 200 状态码，stats 返回文档统计，search 返回检索结果列表。

---

## 第二阶段：安全性加固

### 步骤 5：移除硬编码 API Key

**问题：** DeepSeek API Key 硬编码在 3 个文件中，存在安全风险。

**Claude 命令：**
```
请帮我移除项目中所有硬编码的 API Key。具体修改：

1. digitalHuman/agent/scenic_guide_agent.py:
   - 删除第 58 行的硬编码 API_KEY = "sk-efc28db22ea548a7ad66b8709073a46f"
   - 改为 API_KEY = "" （空字符串）
   - 保留从 user_config.json 加载的逻辑不变

2. configs/agents/scenicGuideAgent.yaml:
   - 将 default 中的 API Key 改为空字符串: ""

3. configs/engines/llm/deepseekAPI.yaml:
   - 将 api_key 的 default 改为空字符串: ""

4. 在 ScenicGuideAgent.run() 中，如果 API_KEY 为空，直接 yield 一个错误提示：
   "请先在设置中配置 DeepSeek API Key 后再使用"，然后 return。

5. 确保 load_agent_config() 逻辑仍然是获取 Key 的主要途径。
```

**验证测试：**
```bash
cd "E:/桌面/(JingXiaoYou) — ScenicGuide AI"
# 检查不再有硬编码 Key
grep -r "sk-efc28db22ea548a7ad66b8709073a46f" --include="*.py" --include="*.yaml" . && echo "FAIL: still has hardcoded key" || echo "PASS: no hardcoded key"
# 确认 user_config.json 中有 Key 作为后备
cat configs/user_config.json
```

**预期结果：** grep 不再匹配到硬编码 Key，`user_config.json` 中仍有 Key。

---

### 步骤 6：收紧 CORS 配置

**问题：** CORS 完全开放 `allow_origins=["*"]`，生产环境不安全。

**Claude 命令：**
```
请修改 digitalHuman/server/router.py 中的 CORS 配置：

1. 从 config.yaml 中读取 CORS 白名单（如果没有就添加配置项）
2. 在 configs/config.yaml 的 SERVER 下添加：
   CORS_ORIGINS: ["http://localhost:3000", "http://localhost:8880"]
3. 在 router.py 中改为：
   allow_origins=config.SERVER.CORS_ORIGINS if hasattr(config.SERVER, 'CORS_ORIGINS') else ["http://localhost:3000", "http://localhost:8880"]
4. 保持 allow_credentials=True, allow_methods=["*"], allow_headers=["*"] 不变
```

**验证测试：**
```bash
cd "E:/桌面/(JingXiaoYou) — ScenicGuide AI"
python -c "
from digitalHuman.server.router import app
cors = [m for m in app.middleware if hasattr(m, 'kwargs') and 'allow_origins' in str(m.kwargs)]
print('CORS middleware configured')
# 检查 config
from digitalHuman.utils import config
if hasattr(config.SERVER, 'CORS_ORIGINS'):
    print(f'CORS origins: {config.SERVER.CORS_ORIGINS}')
else:
    print('Using default CORS origins')
"
```

**预期结果：** 不再是 `["*"]`，而是具体的 localhost 地址列表。

---

### 步骤 7：添加基础请求频率限制

**问题：** 没有 Rate Limiting，API 可被无限调用。

**Claude 命令：**
```
请为项目添加基础的请求频率限制：

1. 在 requirements.txt 中添加 slowapi 依赖：
   slowapi>=0.1.9

2. 在 digitalHuman/server/router.py 中配置 slowapi：
   - 导入 from slowapi import Limiter
   - 导入 from slowapi.util import get_remote_address
   - 创建 limiter = Limiter(key_func=get_remote_address, default_limits=["60/minute"])
   - 将 limiter 添加到 app state: app.state.limiter = limiter
   - 添加异常处理器

3. 在 Agent 推理接口（POST /adh/agent/v0/engine）和 LLM 推理接口（POST /adh/llm/v0/engine）上添加限制：
   @router.post("/engine")
   @limiter.limit("20/minute")
   async def agent_inference(...)

4. 其他 GET 接口保持默认 60/分钟限制。
```

**验证测试：**
```bash
cd "E:/桌面/(JingXiaoYou) — ScenicGuide AI"
pip install slowapi
python -c "
from digitalHuman.server.router import app
print('App created successfully')
# 检查 limiter
if hasattr(app.state, 'limiter'):
    print(f'Rate limiter configured: {app.state.limiter}')
else:
    print('No limiter found')
"
```

**预期结果：** App 正常创建，limiter 已配置。

---

## 第三阶段：对话历史持久化

### 步骤 8：引入 SQLite 持久化对话历史

**问题：** 对话历史仅存内存，重启后丢失。

**Claude 命令：**
```
请为项目添加基于 SQLite 的对话历史持久化。具体要求：

1. 创建新文件 digitalHuman/utils/database.py，实现 ConversationDB 类：
   - 使用 Python 内置 sqlite3（无需额外依赖）
   - 数据库文件路径: outputs/conversations.db
   - 表结构:
     CREATE TABLE IF NOT EXISTS conversations (
       id TEXT PRIMARY KEY,
       created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
       updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
     );
     CREATE TABLE IF NOT EXISTS messages (
       id INTEGER PRIMARY KEY AUTOINCREMENT,
       conversation_id TEXT NOT NULL,
       role TEXT NOT NULL,
       content TEXT NOT NULL,
       created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
       FOREIGN KEY (conversation_id) REFERENCES conversations(id)
     );
   - 提供方法:
     - create_conversation(conversation_id: str) -> str
     - add_message(conversation_id: str, role: str, content: str)
     - get_history(conversation_id: str, limit: int = 10) -> List[dict]
     - list_conversations(limit: int = 50) -> List[dict]
     - delete_conversation(conversation_id: str)

2. 修改 digitalHuman/agent/scenic_guide_agent.py：
   - 导入 ConversationDB
   - 在 __init__ 中初始化 self._db = ConversationDB()
   - 在 run() 方法中：
     - 创建会话时同时在数据库中创建记录
     - 每次对话结束后，将 user 和 assistant 消息写入数据库
     - 加载历史时优先从数据库读取，内存 deque 作为缓存

3. 保持原有的 5 轮历史限制不变。
```

**验证测试：**
```bash
cd "E:/桌面/(JingXiaoYou) — ScenicGuide AI"
python -c "
from digitalHuman.utils.database import ConversationDB
db = ConversationDB()

# 创建会话
cid = db.create_conversation('test-conv-1')
print(f'Created conversation: {cid}')

# 添加消息
db.add_message(cid, 'user', '你好')
db.add_message(cid, 'assistant', '你好！我是景小游，有什么可以帮你的吗？')

# 查询历史
history = db.get_history(cid)
print(f'History: {history}')

# 列出会话
convs = db.list_conversations()
print(f'Conversations: {len(convs)}')

# 清理
db.delete_conversation(cid)
print('Test passed!')
"
```

**预期结果：** 所有操作成功执行，历史记录正确存储和读取。

---

## 第四阶段：后端架构优化

### 步骤 9：添加统一异常处理中间件

**问题：** 缺少统一的错误处理，异常直接抛出原始错误信息。

**Claude 命令：**
```
请为 FastAPI 应用添加统一的异常处理中间件：

1. 创建新文件 digitalHuman/server/exception_handler.py，定义：
   - 全局异常处理器，捕获所有未处理的异常
   - 返回统一格式: {"code": -1, "message": "错误描述", "data": null}
   - 日志记录完整堆栈信息

2. 在 digitalHuman/server/router.py 中注册异常处理器：
   app.add_exception_handler(Exception, global_exception_handler)

3. 对已知异常类型分别处理：
   - RequestValidationError → 返回 422 + 具体校验错误
   - HTTPException → 保持原有状态码
   - 其他异常 → 返回 500 + "服务器内部错误"

4. 确保 SSE 流式接口中的异常也能正确处理（yield eventStreamError）。
```

**验证测试：**
```bash
cd "E:/桌面/(JingXiaoYou) — ScenicGuide AI"
python -c "
import asyncio
from httpx import AsyncClient, ASGITransport
from digitalHuman.server.router import app

async def test():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url='http://test') as client:
        # 测试不存在的路由
        resp = await client.get('/adh/nonexistent')
        print(f'404 test: {resp.status_code}')

        # 测试正常接口
        resp = await client.get('/adh/agent/v0/engine')
        print(f'Agent list: {resp.status_code} {resp.json()[\"code\"]}')

asyncio.run(test())
"
```

**预期结果：** 404 返回统一格式，正常接口不受影响。

---

### 步骤 10：添加健康检查端点

**问题：** 没有健康检查接口，Docker/K8s 无法判断服务状态。

**Claude 命令：**
```
请在 digitalHuman/server/api/common/common_api_v0.py 中添加健康检查端点：

1. 添加 GET /adh/common/v0/health 接口：
   - 检查各组件状态:
     - engine_pool: 检查 EnginePool 是否已初始化
     - agent_pool: 检查 AgentPool 是否已初始化
     - rag_service: 检查 RAG 服务是否可用（可选）
   - 返回:
     {
       "code": 0,
       "data": {
         "status": "healthy",
         "version": "v3.0.0",
         "uptime": "运行时长",
         "components": {
           "engine_pool": "ok",
           "agent_pool": "ok",
           "rag_service": "ok/disabled"
         }
       }
     }

2. 记录服务启动时间，用于计算 uptime。
```

**验证测试：**
```bash
cd "E:/桌面/(JingXiaoYou) — ScenicGuide AI"
python -c "
import asyncio
from httpx import AsyncClient, ASGITransport
from digitalHuman.server.router import app

async def test():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url='http://test') as client:
        resp = await client.get('/adh/common/v0/health')
        data = resp.json()
        print(f'Health: {resp.status_code}')
        print(f'Status: {data[\"data\"][\"status\"]}')
        print(f'Components: {data[\"data\"][\"components\"]}')

asyncio.run(test())
"
```

**预期结果：** 返回 200，status 为 "healthy"，各组件状态为 "ok"。

---

### 步骤 11：添加 RAG 相关依赖到 requirements.txt 并确保 services/__init__.py 正确导出

**问题：** `services/__init__.py` 可能没有正确导出，且依赖不完整。

**Claude 命令：**
```
请检查并修复 services 包的导入链：

1. 检查 services/__init__.py 是否存在，如果不存在则创建：
   from services.scenic_rag import ScenicRAGService, get_rag_service

2. 确认 requirements.txt 中包含以下依赖：
   - rank_bm25>=0.2.2
   - numpy>=2.0.2

3. 在 services/scenic_rag.py 顶部添加对 rank_bm25 的 try-except 导入，
   如果未安装则给出清晰的错误提示。

4. 在 docker/adhServer.Dockerfile 中确认 numpy 和 rank_bm25 会被安装
   （requirements.txt 中有就会自动安装，确认即可）。
```

**验证测试：**
```bash
cd "E:/桌面/(JingXiaoYou) — ScenicGuide AI"
python -c "
from services import ScenicRAGService, get_rag_service
print('services import OK')
rag = get_rag_service()
print(f'RAG service created: {rag.knowledge_dir}')
"
```

**预期结果：** 导入成功，RAG 服务正常创建。

---

## 第五阶段：测试体系建设

### 步骤 12：创建后端基础测试框架 + 单元测试

**问题：** 没有任何测试代码。

**Claude 命令：**
```
请为项目创建后端测试框架和基础单元测试：

1. 创建 tests/ 目录，结构如下：
   tests/
   ├── conftest.py              # pytest fixtures
   ├── test_protocol.py         # protocol.py 单元测试
   ├── test_rag_service.py      # RAG 服务单元测试
   ├── test_agent.py            # Agent 单元测试
   └── test_api_health.py       # 健康检查 API 测试

2. tests/conftest.py:
   - 创建 ScenicRAGService 的 fixture（使用临时目录）
   - 创建 FastAPI TestClient fixture
   - 创建临时 knowledge_base 目录的 fixture

3. tests/test_protocol.py:
   - 测试 eventStreamText/eventStreamDone/eventStreamError 生成正确的 SSE 格式
   - 测试 struct_message/parse_message 二进制协议的编解码
   - 测试 RoleMessage 等 Pydantic 模型的创建和序列化

4. tests/test_rag_service.py:
   - 测试文档加载（创建临时 txt 文件）
   - 测试 BM25 搜索（写入已知内容，验证搜索结果）
   - 测试文档增删操作
   - 测试 get_stats() 返回正确统计

5. tests/test_api_health.py:
   - 测试 GET /adh/common/v0/health 返回 200
   - 测试 GET /adh/agent/v0/engine 返回引擎列表

6. 创建 pytest.ini 或 pyproject.toml 配置：
   [tool.pytest.ini_options]
   testpaths = ["tests"]
   asyncio_mode = "auto"
```

**验证测试：**
```bash
cd "E:/桌面/(JingXiaoYou) — ScenicGuide AI"
python -m pytest tests/ -v --tb=short 2>&1 | head -50
```

**预期结果：** 所有测试通过，输出 PASSED。

---

### 步骤 13：添加 RAG 服务集成测试

**问题：** 需要验证 RAG 与 Agent 的集成是否正确。

**Claude 命令：**
```
请创建 RAG 集成测试：

1. 创建 tests/test_rag_integration.py：

2. 测试用例：
   - test_rag_search_returns_relevant_results:
     写入一个包含"灵山大佛高88米"的 txt 文件，搜索"大佛高度"验证结果

   - test_rag_faq_matching:
     写入一个 FAQ 文件（Q：xxx\nA：xxx 格式），验证 search_by_faq 返回正确答案

   - test_rag_document_lifecycle:
     测试 add_document → search → remove_document 的完整生命周期

   - test_rag_empty_knowledge_base:
     测试空知识库时 search 返回空列表而不是报错

   - test_rag_reload_after_add:
     添加新文档后重新加载，验证新文档可被搜索到
```

**验证测试：**
```bash
cd "E:/桌面/(JingXiaoYou) — ScenicGuide AI"
python -m pytest tests/test_rag_integration.py -v
```

**预期结果：** 5 个测试全部通过。

---

## 第六阶段：LLM 多模型支持

### 步骤 14：支持多 LLM 提供商

**问题：** 仅支持 DeepSeek，无法切换到其他 LLM。

**Claude 命令：**
```
请为项目添加多 LLM 提供商支持：

1. 创建新配置文件 configs/engines/llm/openaiAPI.yaml：
   NAME: "OpenAI"
   VERSION: "v0.0.1"
   DESC: "OpenAI GPT 模型"
   META: { official: "https://openai.com/" }
   PARAMETERS: [
     { name: "api_key", description: "OpenAI API Key", type: "string", required: false, default: "" },
     { name: "base_url", description: "API Base URL", type: "string", required: false, default: "https://api.openai.com/v1" },
     { name: "model", description: "模型名称", type: "string", required: false, choices: ["gpt-4o", "gpt-4o-mini", "gpt-3.5-turbo"], default: "gpt-4o" }
   ]

2. 创建 digitalHuman/engine/llm/openai_llm.py：
   - 使用 @LLMEngines.register("OpenAI") 注册
   - 复用 OpenaiLLM.chat() 方法
   - 从配置读取 base_url, api_key, model

3. 修改 configs/config.yaml 的 LLM SUPPORT_LIST：
   SUPPORT_LIST: ["deepseekAPI.yaml", "openaiAPI.yaml"]

4. 修改 digitalHuman/agent/scenic_guide_agent.py：
   - 从 Agent 参数中读取 LLM 引擎选择（而不是硬编码 DeepSeek）
   - 支持通过 params 传入 base_url, api_key, model

5. 在前端设置面板中，LLM 引擎下拉列表应能显示所有已配置的引擎。
```

**验证测试：**
```bash
cd "E:/桌面/(JingXiaoYou) — ScenicGuide AI"
python -c "
from digitalHuman.engine.builder import LLMEngines
print(f'Registered LLM engines: {LLMEngines.list()}')
assert 'DeepSeek' in LLMEngines.list(), 'DeepSeek not registered'
assert 'OpenAI' in LLMEngines.list(), 'OpenAI not registered'
print('Multi-LLM support OK')
"
```

**预期结果：** 输出包含 DeepSeek 和 OpenAI 两个引擎。

---

## 第七阶段：前端优化

### 步骤 15：添加前端 Error Boundary

**问题：** 前端没有错误边界，组件崩溃会导致白屏。

**Claude 命令：**
```
请为前端添加全局 Error Boundary：

1. 创建 web/app/(products)/sentio/components/error-boundary.tsx：
   - 使用 React class component 的 componentDidCatch
   - 显示友好的错误页面（带"重新加载"按钮）
   - 将错误信息记录到 console

2. 在 web/app/(products)/sentio/app.tsx 中：
   - 用 ErrorBoundary 包裹主要组件（ChatBot + Live2D）
   - 确保单个组件崩溃不影响整体页面

3. 错误页面使用 HeroUI 的 Card 组件，样式与项目风格一致。
```

**验证测试：**
```bash
cd "E:/桌面/(JingXiaoYou) — ScenicGuide AI/web"
npx next build 2>&1 | tail -10
```

**预期结果：** 构建成功，无 TypeScript 错误。

---

### 步骤 16：Live2D 资源懒加载

**问题：** Live2D SDK 和角色资源全部打包，增加首屏加载时间。

**Claude 命令：**
```
请优化 Live2D 的加载性能，实现懒加载：

1. 修改 web/app/(products)/sentio/components/live2d.tsx：
   - 使用 React.lazy() 和 Suspense 包裹 Live2D 组件
   - 添加加载状态指示器（简单的 loading spinner）

2. 修改 web/app/(products)/sentio/app.tsx：
   - Live2D 组件改为动态导入：
     const Live2DComponent = dynamic(() => import('./components/live2d'), {
       loading: () => <div>加载数字人中...</div>,
       ssr: false
     })

3. 确保 Live2D 的 Cubism Core 脚本在 layout.tsx 中的加载方式改为 defer 或 async。
```

**验证测试：**
```bash
cd "E:/桌面/(JingXiaoYou) — ScenicGuide AI/web"
npx next build 2>&1 | tail -15
# 检查构建产物大小
ls -lh .next/static/chunks/ | head -20
```

**预期结果：** 构建成功，Live2D 相关代码在独立的 chunk 中。

---

## 第八阶段：国际化完善

### 步骤 17：提取硬编码中文到 i18n 文件

**问题：** 前端部分中文字符串硬编码在组件中，未走 i18n。

**Claude 命令：**
```
请扫描前端代码，将硬编码的中文字符串提取到 i18n 文件中：

1. 扫描 web/app/(products)/sentio/ 下所有 .tsx 文件，找出硬编码的中文。

2. 将这些字符串添加到 web/i18n/locales/zh.json 和 web/i18n/locales/en.json：
   - zh.json 中用中文
   - en.json 中用对应的英文翻译

3. 在组件中用 useTranslations() hook 替换硬编码字符串。

4. 重点检查以下文件：
   - app.tsx
   - settings.tsx
   - gallery.tsx
   - components/header.tsx
   - components/chatbot/ 下的所有文件

5. 不要修改已有的 i18n key，只新增缺失的。
```

**验证测试：**
```bash
cd "E:/桌面/(JingXiaoYou) — ScenicGuide AI/web"
# 检查是否还有硬编码中文（排除 node_modules、i18n 文件、注释）
grep -rn "[一-鿿]" app/(products)/sentio/ --include="*.tsx" | grep -v "node_modules" | grep -v "// " | grep -v "useTranslations" | grep -v "t(" | head -20
npx next build 2>&1 | tail -5
```

**预期结果：** 硬编码中文数量大幅减少，构建成功。

---

## 第九阶段：CI/CD 配置

### 步骤 18：添加 GitHub Actions CI 流水线

**问题：** 没有 CI/CD 配置，代码质量无保障。

**Claude 命令：**
```
请为项目添加 GitHub Actions CI 流水线：

1. 创建 .github/workflows/ci.yml，包含以下 jobs：

   lint-and-test:
     - 运行环境: ubuntu-latest
     - Python 3.10 + Node.js 18
     - 步骤:
       a. checkout 代码
       b. 安装 Python 依赖: pip install -r requirements.txt
       c. 安装前端依赖: cd web && pnpm install
       d. Python lint: python -m py_compile digitalHuman/**/*.py（基础语法检查）
       e. 运行后端测试: python -m pytest tests/ -v
       f. 前端构建检查: cd web && npx next build

2. 触发条件:
   - push 到 main/dev 分支
   - pull_request 到 main 分支

3. 添加缓存:
   - pip cache
   - pnpm store cache
```

**验证测试：**
```bash
cd "E:/桌面/(JingXiaoYou) — ScenicGuide AI"
cat .github/workflows/ci.yml
# 验证 YAML 语法
python -c "import yaml; yaml.safe_load(open('.github/workflows/ci.yml')); print('YAML syntax OK')"
```

**预期结果：** ci.yml 文件存在且 YAML 语法正确。

---

## 第十阶段：Docker 优化

### 步骤 19：为 Docker 添加健康检查

**问题：** Docker 服务没有健康检查配置。

**Claude 命令：**
```
请为 docker-compose.yaml 中的服务添加健康检查：

1. adh-api 服务添加：
   healthcheck:
     test: ["CMD", "curl", "-f", "http://localhost:8880/adh/common/v0/health"]
     interval: 30s
     timeout: 10s
     retries: 3
     start_period: 40s

2. adh-web 服务添加：
   healthcheck:
     test: ["CMD", "curl", "-f", "http://localhost:3000/"]
     interval: 30s
     timeout: 10s
     retries: 3
     start_period: 30s

3. adh-nginx 添加 depends_on 条件依赖：
   depends_on:
     adh-api:
       condition: service_healthy
     adh-web:
       condition: service_healthy

4. 在 Dockerfile 中确认安装了 curl（如果没有，添加 RUN apt-get install -y curl 或使用 wget）。
```

**验证测试：**
```bash
cd "E:/桌面/(JingXiaoYou) — ScenicGuide AI"
# 验证 docker-compose 配置语法
docker-compose config 2>&1 | head -5
# 检查 healthcheck 配置
grep -A 5 "healthcheck" docker-compose.yaml
```

**预期结果：** docker-compose config 无报错，healthcheck 配置存在。

---

## 执行顺序与依赖关系

```
阶段一（基础补全）:
  步骤 1 ─→ 步骤 2 ─→ 步骤 3 ─→ 步骤 4
  (依赖)    (依赖1)   (依赖2)   (独立)

阶段二（安全性）:
  步骤 5 ─→ 步骤 6 ─→ 步骤 7
  (独立)    (独立)    (独立)

阶段三（持久化）:
  步骤 8
  (独立，可与阶段二并行)

阶段四（后端架构）:
  步骤 9 ─→ 步骤 10 ─→ 步骤 11
  (独立)    (独立)     (依赖步骤1)

阶段五（测试）:
  步骤 12 ─→ 步骤 13
  (依赖步骤4,8) (依赖12)

阶段六（LLM扩展）:
  步骤 14
  (独立)

阶段七（前端优化）:
  步骤 15 ─→ 步骤 16
  (独立)     (独立)

阶段八（国际化）:
  步骤 17
  (独立)

阶段九（CI/CD）:
  步骤 18
  (依赖步骤12)

阶段十（Docker）:
  步骤 19
  (依赖步骤10)
```

---

## 快速启动指南

如果你想一次性执行多个步骤，可以用以下 Claude 命令：

**批量执行阶段一（步骤 1-4）：**
```
请按照 docs/implementation-steps.md 中的步骤 1 到 4，依次执行：
1. 补全 requirements.txt 依赖
2. 转换景区资料包为知识库 txt 文件
3. 将 RAG 服务接入 ScenicGuideAgent
4. 添加 RAG 管理 API 接口
每完成一步请告诉我进度。
```

**批量执行阶段二（步骤 5-7）：**
```
请按照 docs/implementation-steps.md 中的步骤 5 到 7，依次执行安全性加固：
5. 移除硬编码 API Key
6. 收紧 CORS 配置
7. 添加请求频率限制
每完成一步请告诉我进度。
```

**批量执行阶段五（步骤 12-13）：**
```
请按照 docs/implementation-steps.md 中的步骤 12 到 13，创建测试体系：
12. 创建后端测试框架和单元测试
13. 创建 RAG 集成测试
每完成一步请告诉我进度。
```
