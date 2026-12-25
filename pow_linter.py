#!/usr/bin/env python3
"""x-pow-redteam-linter: Anti-Goodhart Red-Team Linter & X 280-Unit CJK Fold Simulator.

Catches the 4 silent killers of developer posts on X (Twitter):
1. X 280-Unit Fold Dead-Zone (275-339 weighted units where CJK=2, ASCII=1, URL=23): exposes exact
   character split where X hides your punchline or question behind "Show more / 显示更多".
2. Engagement-Bait & Marketing Bot Smell ("评论扣1", "评论留「", "自动发你", 'comment "yes"') -> Hard Veto 0!
3. AI Slop Clichés & Raw Markdown Leakage ("总而言之", "值得注意的是", "game-changer", `**bold**` in plain posts).
4. Self-Plagiarism / Corpus Duplication (3-gram Jaccard > 0.24 against your past posts) & Low Proof-of-Work.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any


BANNED_BAIT = (
    "评论扣1", "评论区扣", "评论留「", "评论留\"", "自动发你", "秒发配置", "点赞转发",
    "转发评论领", "总表见置顶", "comment \"yes\"", "like and rt", "dm me \"",
)
BANNED_CLICHES = (
    "总而言之", "综上所述", "值得注意的是", "随着人工智能的快速发展", "让我们拭目以待",
    "in conclusion", "game-changer", "delve into", "it's worth noting",
)


def x_weighted_units(text: str) -> int:
    cleaned = re.sub(r"https?://\S+", "X" * 23, text)
    return sum(1 if ord(c) <= 0x00FF else 2 for c in cleaned if c != "\r")


def split_x_fold(text: str, limit: int = 274) -> tuple[str, str]:
    acc = 0
    for i, ch in enumerate(text):
        w = 1 if ord(ch) <= 0x00FF else 2
        if acc + w > limit:
            return text[:i], text[i:]
        acc += w
    return text, ""


def ngrams(text: str, n: int = 3) -> set[str]:
    norm = re.sub(r"[^0-9a-z\u4e00-\u9fff]+", "", text.lower())
    if len(norm) < n:
        return {norm} if norm else set()
    return {norm[i : i + n] for i in range(len(norm) - n + 1)}


def audit_post(text: str, corpus_dir: Path | None = None) -> dict[str, Any]:
    body = text.strip()
    vetoes: list[str] = []
    warnings: list[str] = []
    low = body.lower()

    for b in BANNED_BAIT:
        if b.lower() in low:
            vetoes.append(f"HARD_VETO_BAIT: Lead-gen / engagement bait detected ('{b}')")
    for c in BANNED_CLICHES:
        if c.lower() in low:
            vetoes.append(f"HARD_VETO_AI_SLOP: Robotic AI cliché detected ('{c}')")
    if "```" in body or re.search(r"^#{1,6}\s", body, flags=re.M) or "**" in body:
        warnings.append("RAW_MARKDOWN: X standard posts do not render `#` headers, `**bold**`, or triple backticks")

    max_jacc = 0.0
    max_file = ""
    if corpus_dir and corpus_dir.exists():
        g_cur = ngrams(body, 3)
        for fp in sorted(corpus_dir.glob("**/*.md")):
            prev = fp.read_text("utf-8", errors="ignore").strip()
            if not prev or prev == body:
                continue
            g_prev = ngrams(prev, 3)
            if g_prev:
                j = len(g_cur & g_prev) / float(max(1, len(g_cur | g_prev)))
                if j > max_jacc:
                    max_jacc, max_file = round(j, 3), fp.name
        if max_jacc > 0.24:
            vetoes.append(f"HARD_VETO_DUPLICATE: 3-gram Jaccard {max_jacc} > 0.24 vs {max_file}")

    units = x_weighted_units(body)
    above, below = split_x_fold(body, 274)
    if units <= 274:
        fold_zone = "ZERO_FOLD_VISIBLE (100% visible without tapping Show More)"
        fold_pts = 25
    elif 275 <= units <= 339:
        fold_zone = f"DEADZONE_TAIL_CUTOFF (hides last {len(below)} chars behind Show More!)"
        fold_pts = 5
        warnings.append(f"Cut ~{((units - 270) // 2) + 1} CJK chars for 100% zero-fold, or expand >= 350 units with a cliffhanger")
    else:
        fold_zone = "LONG_EXPAND_POST (ensure above_fold ends on a strong hook)"
        fold_pts = 20

    lines = [ln.strip() for ln in body.splitlines() if ln.strip()]
    first_line = lines[0] if lines else ""
    last_line = lines[-1] if lines else ""

    pow_tokens = re.findall(r"(\$\d+(?:\.\d+)?|\d+%|\bexit\s+\d+|~/[\w./-]+|--[\w-]+|\b(?:launchd|plist|TCC|Ollama|API|Token|GPU|SQL|Rust|Python)\b)", body, flags=re.I)
    hook_pts = (15 if 10 <= len(first_line) <= 38 else 6) + (10 if re.search(r"\d", first_line) else 0)
    pow_pts = min(35, len(pow_tokens) * 7)
    dialogue_pts = 15 if ("?" in last_line or "？" in last_line) else 5

    score = 0 if vetoes else min(100, fold_pts + hook_pts + pow_pts + dialogue_pts)
    return {
        "passed": (not vetoes) and score >= 80,
        "score": score,
        "x_weighted_units": units,
        "fold_zone": fold_zone,
        "above_fold_preview": above,
        "below_fold_hidden": below,
        "proof_of_work_anchors": pow_tokens,
        "max_corpus_jaccard": max_jacc,
        "vetoes": vetoes,
        "warnings": warnings,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Anti-Goodhart Red-Team Linter & X 280-Unit Fold Simulator.")
    parser.add_argument("file", nargs="?", help="Markdown/text file to lint (or use --demo)")
    parser.add_argument("--corpus", default="", help="Optional directory of past .md posts for 3-gram dedup")
    parser.add_argument("--demo", action="store_true", help="Run bad-vs-good comparison demo")
    args = parser.parse_args()

    if args.demo:
        bad = "值得注意的是，今天我的 AI Agent 省了很多钱！想要完整配置的评论留「清单」自动发你（总表见置顶）。"
        good = (
            "Mac 挂 24 小时 launchd 脚本，千万别放 iCloud 目录！\n\n"
            "终端手动跑正常，交给 launchd 后台拉起直接报 exit 127——macOS TCC 默认拦截后台 /bin/zsh 读 Mobile Documents。"
            "迁到 ~/.local/share/ 独立目录配 rsync -au 后彻底稳了。\n\n"
            "你们在 Mac 挂常驻脚本习惯写 launchd 还是用 pm2？"
        )
        print("--- 1. Marketing Bot Slop (Expected: VETO 0) ---")
        print(json.dumps(audit_post(bad), ensure_ascii=False, indent=2))
        print("\n--- 2. Authentic Builder Proof-of-Work (Expected: PASS >= 85) ---")
        print(json.dumps(audit_post(good), ensure_ascii=False, indent=2))
        return 0

    if not args.file:
        parser.print_help()
        return 1
    txt = Path(args.file).read_text("utf-8")
    res = audit_post(txt, Path(args.corpus) if args.corpus else None)
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0 if res["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
