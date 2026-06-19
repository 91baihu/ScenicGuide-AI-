# 景小游 API 接口参考文档

> 所有接口前缀：`/adh`
> 基础地址：`http://localhost:8880`（本地开发）或 `http://<服务器IP>:8880`（生产部署）

---

## 一、Agent API（导游对话 — 核心接口）

**路径前缀：** `/adh/agent/v0`

### 1.1 列出所有 Agent 引擎

```
GET /adh/agent/v0/engine
```

**响应示例：**
```json
{
  "code": 0,
  "data": [
    {
      "engineName": "scenicGuideAgent",
      "description": "景小游智能导游",
      "metadata": {}
    }
  ]
}
```

### 1.2 获取默认 Agent 引擎

```
GET /adh/agent/v0/engine/default
```

### 1.3 获取 Agent 引擎参数

```
GET /adh/agent/v0/engine/{engineName}
```

**响应包含：** 引擎支持的参数列表（参数名、描述、类型、是否必填、可选值、默认值）

### 1.4 创建 Agent 会话

```
POST /adh/agent/v0/engine/{engineName}
```

**请求体：**
```json
{
  "conversationId": "可选，不传则自动生成"
}
```

**响应：** 返回 conversationId，后续对话需携带此 ID

### 1.5 Agent 推理（SSE 流式） ⭐ 核心接口

```
POST /adh/agent/v0/engine
Content-Type: application/json
```

**请求体：**
```json
{
  "engineName": "scenicGuideAgent",
  "conversationId": "会话ID",
  "input": {
    "text": "请介绍一下故宫的历史"
  },
  "params": {
    "apiKey": "可选，覆盖默认配置",
    "baseUrl": "可选",
    "model": "可选"
  }
}
```

**响应：** SSE 流式返回（text/event-stream）

```
data: {"type": "think", "content": "让我想想..."}
data: {"type": "text", "content": "故宫，"}
data: {"type": "text", "content": "又称紫禁城，"}
data: {"type": "text", "content": "是明清两代的皇家宫殿..."}
data: [DONE]
```

**事件类型：**
- `think` — 模型思考过程（部分模型支持）
- `text` — 正文内容（逐 token 流式返回）
- `[DONE]` — 流式结束标记

### 1.6 保存 API Key 配置

```
POST /adh/agent/v0/config/save
Content-Type: application/json
```

**请求体：**
```json
{
  "apiKey": "sk-xxx",
  "baseUrl": "https://api.deepseek.com/v1",
  "model": "deepseek-v4-flash"
}
```

### 1.7 加载已保存的 API Key 配置

```
GET /adh/agent/v0/config/load
```

### 1.8 加载数字人配置

```
GET /adh/agent/v0/digital-human/config
```

**响应示例：**
```json
{
  "code": 0,
  "data": {
    "appearance": { "model": "HaruGreeter", "scale": 1.0, "lip_factor": 5.0 },
    "voice": { "engine": "default", "speed": 1.0, "pitch": 1.0, "volume": 1.0 },
    "clothing": { "style": "default", "color_primary": "#10b981", "color_secondary": "#0ea5e9" },
    "personality": { "name": "景小游", "greeting": "你好！我是景小游，很高兴为你服务！" }
  }
}
```

### 1.9 保存数字人配置

```
PUT /adh/agent/v0/digital-human/config
Content-Type: application/json
```

**请求体：** 同 1.8 响应结构，支持部分更新

---

## 二、Analytics API（数据分析） ⭐ NEW

**路径前缀：** `/adh/analytics/v0`

### 2.1 数据总览

```
GET /adh/analytics/v0/overview
```

**响应示例：**
```json
{
  "code": 0,
  "data": {
    "total_conversations": 1234,
    "total_messages": 5678,
    "avg_messages_per_conversation": 4.6,
    "today_conversations": 42,
    "today_messages": 168
  }
}
```

### 2.2 服务量趋势

```
GET /adh/analytics/v0/service-volume?days=30
```

**参数：** `days` — 查询天数（1-365，默认 30）

**响应示例：**
```json
{
  "code": 0,
  "data": [
    { "date": "2026-06-01", "conversations": 15, "messages": 67 },
    { "date": "2026-06-02", "conversations": 23, "messages": 98 }
  ]
}
```

### 2.3 游客关注点

```
GET /adh/analytics/v0/tourist-concerns
```

**响应示例：**
```json
{
  "code": 0,
  "data": [
    { "category": "门票价格", "count": 156, "percentage": 23.5 },
    { "category": "开放时间", "count": 98, "percentage": 14.8 }
  ]
}
```

### 2.4 热门问答

```
GET /adh/analytics/v0/hot-questions?limit=10
```

### 2.5 路线偏好

```
GET /adh/analytics/v0/route-preferences
```

### 2.6 消费分析

```
GET /adh/analytics/v0/consumption
```

### 2.7 满意度指标

```
GET /adh/analytics/v0/satisfaction
```

**响应示例：**
```json
{
  "code": 0,
  "data": {
    "avg_engagement_score": 7.8,
    "completion_rate": 0.85,
    "return_rate": 0.32
  }
}
```

### 2.8 访问高峰

```
GET /adh/analytics/v0/peak-hours
```

**响应示例：**
```json
{
  "code": 0,
  "data": [
    { "hour": "09", "count": 45 },
    { "hour": "14", "count": 67 }
  ]
}
```

---

## 三、RAG API（知识库管理）

**路径前缀：** `/adh/rag/v0`

### 3.1 知识库统计

```
GET /adh/rag/v0/stats
```

### 3.2 列出所有文档

```
GET /adh/rag/v0/documents
```

### 3.3 获取文档内容 ⭐ NEW

```
GET /adh/rag/v0/documents/{filename}
```

**响应示例：**
```json
{
  "code": 0,
  "data": {
    "filename": "灵山胜境_FAQ.txt",
    "content": "Q：灵山大佛有多高？\nA：灵山大佛高88米...",
    "chunks": 5
  }
}
```

### 3.4 搜索知识库

```
POST /adh/rag/v0/search
Content-Type: application/json
```

**请求体：**
```json
{ "query": "门票多少钱", "top_k": 5 }
```

### 3.5 添加文档

```
POST /adh/rag/v0/documents
Content-Type: application/json
```

**请求体：**
```json
{ "filename": "新文档.txt", "content": "文档内容..." }
```

### 3.6 更新文档内容 ⭐ NEW

```
PUT /adh/rag/v0/documents/{filename}
Content-Type: application/json
```

**请求体：**
```json
{ "content": "更新后的文档内容..." }
```

### 3.7 删除文档

```
DELETE /adh/rag/v0/documents/{filename}
```

---

## 四、LLM API（大模型推理）

**路径前缀：** `/adh/llm/v0`

### 4.1 列出 LLM 引擎

```
GET /adh/llm/v0/engine
```

### 4.2 获取默认 LLM 引擎

```
GET /adh/llm/v0/engine/default
```

### 4.3 获取 LLM 引擎参数

```
GET /adh/llm/v0/engine/{engineName}
```

### 4.4 LLM 推理（SSE 流式）

```
POST /adh/llm/v0/engine
Content-Type: application/json
```

**请求体：**
```json
{
  "engineName": "DeepSeek",
  "input": {
    "messages": [
      {"role": "system", "content": "你是一个专业的导游"},
      {"role": "user", "content": "介绍一下长城"}
    ]
  },
  "params": {
    "apiKey": "sk-xxx",
    "baseUrl": "https://api.deepseek.com/v1",
    "model": "deepseek-v4-flash"
  }
}
```

**响应：** SSE 流式返回

---

## 五、TTS API（语音合成）

**路径前缀：** `/adh/tts/v0`

### 5.1 列出 TTS 引擎

```
GET /adh/tts/v0/engine
```

### 5.2 获取默认 TTS 引擎

```
GET /adh/tts/v0/engine/default
```

### 5.3 获取 TTS 引擎参数

```
GET /adh/tts/v0/engine/{engineName}
```

### 5.4 获取语音列表

```
GET /adh/tts/v0/engine/{engineName}/voice
```

**响应示例（Edge TTS）：**
```json
{
  "code": 0,
  "data": [
    {"name": "zh-CN-XiaoxiaoNeural", "gender": "Female"},
    {"name": "zh-CN-YunxiNeural", "gender": "Male"},
    {"name": "en-US-JennyNeural", "gender": "Female"}
  ]
}
```

### 5.5 文字转语音

```
POST /adh/tts/v0/engine
Content-Type: application/json
```

**请求体：**
```json
{
  "engineName": "EdgeTTS",
  "input": {
    "text": "欢迎来到故宫博物院"
  },
  "params": {
    "voice": "zh-CN-XiaoxiaoNeural",
    "rate": "+0%",
    "volume": "+0%",
    "pitch": "+0Hz"
  }
}
```

**响应：** 音频二进制数据（MP3 格式）

**Content-Type:** `audio/mpeg`

---

## 六、ASR API（语音识别）

**路径前缀：** `/adh/asr/v0`

### 6.1 列出 ASR 引擎

```
GET /adh/asr/v0/engine
```

### 6.2 获取默认 ASR 引擎

```
GET /adh/asr/v0/engine/default
```

### 6.3 获取 ASR 引擎参数

```
GET /adh/asr/v0/engine/{engineName}
```

### 6.4 语音转文字（二进制音频）

```
POST /adh/asr/v0/engine
Content-Type: application/octet-stream
```

**请求体：** 原始音频二进制数据

### 6.5 语音转文字（文件上传）

```
POST /adh/asr/v0/engine/file
Content-Type: multipart/form-data
```

**表单字段：** `file` — 音频文件

### 6.6 流式 ASR（WebSocket）

```
ws://localhost:8880/adh/asr/v0/engine/stream
```

**二进制协议格式：**

```
[动作头 18字节] [载荷长度 4字节] [载荷 N字节]
```

**动作类型：**
- `ENGINE_START` — 初始化引擎
- `ENGINE_END` — 结束引擎
- `PARTIAL_INPUT` — 中间音频片段
- `FINAL_INPUT` — 最终音频片段

---

## 七、Common API（通用）

**路径前缀：** `/adh/common/v0`

### 7.1 心跳检测

```
ws://localhost:8880/adh/common/v0/heartbeat
```

WebSocket ping/pong 心跳

---

## 八、请求/响应通用结构

### 通用响应格式

```json
{
  "code": 0,
  "message": "success",
  "data": { ... }
}
```

**错误码：**
- `0` — 成功
- 非 `0` — 失败，`message` 包含错误信息

### 请求头说明

| Header | 说明 | 默认值 |
|--------|------|--------|
| `user-id` | 用户标识 | `tester` |
| `request-id` | 请求标识 | 自动生成 |
| `cookie` | Cookie 信息 | — |

---

## 九、前端数据流完整链路

```
用户输入（文字/语音）
    │
    ▼
[ASR 语音识别] ← 可选，语音输入时触发
    │
    ▼
[Agent API] POST /adh/agent/v0/engine (SSE)
    │
    ▼ 流式返回 text tokens
    │
[前端分句器] 按标点符号（。！？等）分句
    │
    ▼ 逐句发送
    │
[TTS API] POST /adh/tts/v0/engine
    │
    ▼ 返回 MP3 音频
    │
[Live2D 音频队列] 逐句播放 + 口型同步
```
