"""无头 CLI —— 基于内嵌 TeyMerClient。"""

from __future__ import annotations

import argparse
import asyncio
import json

from teymer import __version__
from teymer.client import TeyMerClient


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="teymer", description="天冥（TeyMer）无头 CLI")
    parser.add_argument("--version", action="store_true", help="显示版本")
    parser.add_argument("--print", dest="print_text", help="一次性问答，结果打印到 stdout")
    parser.add_argument("--json", action="store_true", help="以 JSON 行输出流事件")
    parser.add_argument("message", nargs="*", help="要发送的消息（等价于 --print）")
    return parser


async def _run_print(text: str) -> str:
    return await TeyMerClient().achat(text)


async def _run_json(text: str) -> None:
    client = TeyMerClient()
    async for evt in client.stream(text):
        print(json.dumps({"event": evt.event, "data": evt.data}, ensure_ascii=False, default=str), flush=True)


def main(argv: list[str] | None = None) -> int:
    args = _build_parser().parse_args(argv)
    if args.version:
        print(f"TeyMer {__version__}")
        return 0
    text = args.print_text or " ".join(args.message).strip()
    if text:
        if args.json:
            asyncio.run(_run_json(text))
        else:
            print(asyncio.run(_run_print(text)))
        return 0
    _build_parser().print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
