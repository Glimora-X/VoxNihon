#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
whisper_local.py — 仅使用 openai-whisper

官方 small.pt 与 openai-whisper 默认一致，放在：
  ~/.cache/whisper/small.pt
（若设置了 XDG_CACHE_HOME，则为 $XDG_CACHE_HOME/whisper/small.pt）

可选：WHISPER_MODEL_PATH 指向任意 .pt 文件。
首次联网下载时，openai-whisper 会写入上述缓存目录。

若下载报 SSL 证书错误：可手动放入 small.pt，或设 WHISPER_INSECURE_SSL=1（仅可信网络），
或运行 macOS 自带 Python 的「Install Certificates.command」。
"""

import os
import ssl
import sys

# 无 TTY 时避免 print 被缓冲，便于 Node 子进程看到日志
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(line_buffering=True)
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(line_buffering=True)

# 公司代理 / 自签证书导致 HTTPS 校验失败时，仅开发环境可设 WHISPER_INSECURE_SSL=1（须在 import whisper 之前）
_insecure = os.environ.get("WHISPER_INSECURE_SSL", "").strip().lower()
if _insecure in ("1", "true", "yes"):
    ssl._create_default_https_context = ssl._create_unverified_context

import whisper  # noqa: E402

MODEL_NAME = "small"


def official_whisper_cache_dir() -> str:
    """与 openai-whisper 中 load_model(download_root=None) 使用的目录一致。"""
    default = os.path.join(os.path.expanduser("~"), ".cache")
    return os.path.join(os.getenv("XDG_CACHE_HOME", default), "whisper")


def resolve_checkpoint() -> str:
    """返回用于 load_model 的第一个参数：本地 .pt 路径，或模型名 'small'。"""
    explicit = os.environ.get("WHISPER_MODEL_PATH", "").strip()
    if explicit:
        if not os.path.isfile(explicit):
            print(f"错误：WHISPER_MODEL_PATH 不是有效文件: {explicit}", file=sys.stderr)
            sys.exit(1)
        return explicit

    pt = os.path.join(official_whisper_cache_dir(), f"{MODEL_NAME}.pt")
    if os.path.isfile(pt):
        return pt
    return MODEL_NAME


def _print_ssl_help(err: BaseException) -> None:
    pt_target = os.path.join(official_whisper_cache_dir(), f"{MODEL_NAME}.pt")
    print(
        "\n模型下载失败（常见原因：HTTPS 证书校验失败，如公司代理、Python 未信任系统证书）。\n"
        f"  异常: {err}\n"
        "可选处理：\n"
        f"  1) 将官方 small.pt 放到（与 openai-whisper 默认一致）: {pt_target}\n"
        "  2) 启动前执行: export WHISPER_INSECURE_SSL=1  （仅可信网络，跳过证书校验）\n"
        "  3) macOS: 打开 /Applications/Python 3.x/Install Certificates.command\n",
        file=sys.stderr,
        flush=True,
    )


def main() -> None:
    if len(sys.argv) < 2:
        print("用法: whisper_local.py <音频文件路径>", file=sys.stderr)
        sys.exit(2)

    audio_path = sys.argv[1]
    if not os.path.exists(audio_path):
        print(f"音频文件不存在: {audio_path}", file=sys.stderr)
        sys.exit(1)

    spec = resolve_checkpoint()
    if spec == MODEL_NAME:
        cache = official_whisper_cache_dir()
        print(
            f"未找到本地 {MODEL_NAME}.pt，将从官方源下载到: {cache}",
            flush=True,
        )
    else:
        print(f"加载本地 checkpoint: {spec}", flush=True)

    try:
        if spec == MODEL_NAME:
            # 与库默认一致：download_root=None
            model = whisper.load_model(MODEL_NAME, download_root=None)
        else:
            model = whisper.load_model(spec)
    except OSError as e:
        if spec == MODEL_NAME:
            _print_ssl_help(e)
        else:
            print(f"加载模型失败: {e}", file=sys.stderr)
        raise SystemExit(1) from e

    print("模型加载完成 ✅", flush=True)
    print(f"开始转写音频: {audio_path}", flush=True)
    result = model.transcribe(audio_path, language="ja")
    print(result["text"], flush=True)


if __name__ == "__main__":
    main()
