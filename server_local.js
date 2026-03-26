import express from "express";
import multer from "multer";
import { spawn } from "child_process";
import path from "path";

const app = express();
const upload = multer({ dest: "uploads/" });

app.post("/upload", upload.single("audio"), (req, res) => {
  if (!req.file) return res.status(400).send("未上传音频文件");

  const audioPath = path.resolve(req.file.path);
  console.log(`收到文件: ${audioPath} 大小: ${req.file.size} bytes`);

  const python = spawn("python3", ["whisper_local.py", audioPath]);

  let output = "";
  let errorOutput = "";

  python.stdout.on("data", (data) => output += data.toString());
  python.stderr.on("data", (data) => errorOutput += data.toString());

  python.on("close", (code) => {
    if (code === 0) res.send(output);
    else {
      console.error("Python 错误:", errorOutput);
      res.status(500).send(`Whisper 转写失败:\n${errorOutput}`);
    }
  });
});

app.listen(3000, () =>
  console.log("VoxNihon (local Whisper) — http://localhost:3000")
);