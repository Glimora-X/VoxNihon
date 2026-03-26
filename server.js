// VoxNihon — server.js
import express from "express";
import multer from "multer";
import cors from "cors";
import fs from "fs";
import { spawn } from "child_process";
import OpenAI from "openai";

import "dotenv/config"; // 加载 .env 中的 OPENAI_API_KEY

const app = express();
const upload = multer({ dest: "uploads/" });

app.use(cors());
app.use(express.json());

// 初始化 OpenAI 客户端，增加超时
const openai = new OpenAI({
  apiKey: process.env.OPENAI_API_KEY,
  timeout: 120_000, // 120秒
});

// 检查 API Key
if (!process.env.OPENAI_API_KEY) {
  throw new Error("❌ 请先配置 OPENAI_API_KEY");
}

// 上传音频 + Whisper 转写 + 日语逐句分析
app.post("/upload", upload.single("audio"), (req, res) => {
  if (!req.file) {
    return res.status(400).send("No file uploaded.");
  }

  const filePath = req.file.path;
  console.log(`收到文件: ${filePath} 大小: ${req.file.size} bytes`);

  // ==============================
  // 调用 Python Whisper 转写
  // ==============================
  const py = spawn("python3", ["whisper_local.py", filePath]);

  let transcript = "";
  py.stdout.on("data", (data) => {
    transcript += data.toString();
  });

  py.stderr.on("data", (data) => {
    console.error(`Whisper 错误: ${data}`);
  });

  py.on("close", (code) => {
    if (code === 0) {
      console.log("Whisper 转写完成:", transcript);
      res.json({ text: transcript });
    } else {
      res.status(500).send("Whisper 转写失败");
    }
  });
});

// 日语句子分析函数
async function analyzeJapaneseSentence(sentence) {
  const prompt = `
あなたは日本語教師です。
以下の日本語の文章を分析してください：

"${sentence}"

JSON形式で出力してください：
{
  "translation": "翻译成中文",
  "words": ["生词列表"],
  "grammar": "语法点说明",
  "highlights": ["重要表达"],
  "style": "文体或口语/书面风格"
}
`;

  try {
    const completion = await openai.chat.completions.create({
      model: "gpt-4o-mini",
      messages: [{ role: "user", content: prompt }],
      temperature: 0,
    });

    const content = completion.choices[0].message.content;

    try {
      return JSON.parse(content);
    } catch {
      return { error: "parse failed", raw: content };
    }
  } catch (err) {
    console.error("🔥 分析失败:", err);
    return { error: err.message };
  }
}

app.listen(3000, () => {
  console.log("✅ VoxNihon — http://localhost:3000");
});
