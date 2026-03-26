#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
whisper_download_and_load.py

功能：
1. 自动下载 Whisper-small 模型文件到本地缓存
2. 离线加载模型
3. 可选：命令行传入音频进行转写
"""

import os
import sys
import whisper
from huggingface_hub import hf_hub_download

# =========================
# 本地缓存模型路径
# =========================
CACHE_DIR = os.path.expanduser("~/.cache/whisper/small")
os.makedirs(CACHE_DIR, exist_ok=True)

# =========================
# 模型文件列表
# =========================
FILES_NEEDED = ["pytorch_model.bin", "config.json", "tokenizer.json", "vocab.json"]

print("检查并下载 Whisper-small 模型文件 ...")
for file_name in FILES_NEEDED:
    file_path = os.path.join(CACHE_DIR, file_name)
    if not os.path.exists(file_path):
        print(f"下载 {file_name} ...")
        hf_hub_download(
            repo_id="openai/whisper-small",
            filename=file_name,
            cache_dir=CACHE_DIR
        )
    else:
        print(f"{file_name} 已存在")

# =========================
# 加载模型
# =========================
print("加载 Whisper-small 模型 ...")
# 注意 download_root 是 ~/.cache/whisper，而不是 small
model = whisper.load_model("small", download_root=os.path.expanduser("~/.cache/whisper"))
print("模型加载完成 ✅")

# =========================
# 可选：命令行转写音频
# =========================
if len(sys.argv) > 1:
    audio_path = sys.argv[1]
    if not os.path.exists(audio_path):
        print(f"音频文件不存在: {audio_path}")
        sys.exit(1)
    print(f"开始转写音频: {audio_path}")
    result = model.transcribe(audio_path, language="ja")  # 日语
    print("转写结果:\n", result["text"])