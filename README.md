# VoxNihon

**仓库**：[github.com/Glimora-X/VoxNihon](https://github.com/Glimora-X/VoxNihon) · `git clone https://github.com/Glimora-X/VoxNihon.git`

---

日语学习向的音频上传与转写服务：接收音频文件，使用 **OpenAI Whisper**（本地 Python）将日语语音转为文本。可选用云端 **OpenAI API** 做句子分析（`server.js`）。

## 环境要求

| 组件 | 说明 |
|------|------|
| Node.js | 18+ 推荐（ESM） |
| Python 3 | 已安装 `openai-whisper`，可执行 `python3` |
| Whisper 模型 | 官方 `small.pt`，默认路径：`~/.cache/whisper/small.pt`（首次可联网由库自动下载） |

## 安装

```bash
cd <项目根目录>
npm install
```

## 运行方式

### 1. 纯本地 Whisper（无需 OpenAI Key）

```bash
node server_local.js
```

- 上传字段名：`audio`
- 成功时响应体为**纯文本**转写结果

### 2. 带 OpenAI 的完整服务（转写 + 预留分析能力）

```bash
# 项目根目录创建 .env
echo 'OPENAI_API_KEY=sk-...' > .env

node server.js
```

- 需要有效的 `OPENAI_API_KEY`
- `/upload` 在 Whisper 成功时返回 JSON：`{ "text": "..." }`

## 测试上传

```bash
curl -F "audio=@test_audio.mp3" http://localhost:3000/upload
```

默认监听：**http://localhost:3000**

## Whisper 相关环境变量（Python）

在启动 Node **之前**导出，子进程会继承：

| 变量 | 作用 |
|------|------|
| `WHISPER_MODEL_PATH` | 显式指定 `small.pt` 文件路径 |
| `WHISPER_INSECURE_SSL=1` | 仅开发/可信网络：下载模型时跳过 HTTPS 证书校验 |
| `XDG_CACHE_HOME` | 覆盖缓存根目录（与 openai-whisper 默认逻辑一致） |

## 项目结构（简要）

```
├── server.js          # Express + OpenAI，需 .env
├── server_local.js    # 仅本地 Whisper
├── whisper_local.py   # openai-whisper 转写脚本
└── uploads/           # multer 临时上传目录（自动使用）
```

## 许可证

ISC（见 `package.json`）
