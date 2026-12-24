"""Standalone config check + offline mock LLM demo."""
from __future__ import annotations

import argparse
import json
import re
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class CheckResult:
    ok: bool
    issues: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


REQUIRED_ENV = ["DEEPSEEK_API_KEY", "QQBOT_ACCESS_TOKEN", "QQBOT_WEBHOOK_SECRET", "QQBOT_OWNER_QQ", "QQBOT_DASHBOARD_TOKEN"]


def parse_env_file(path: str | Path) -> dict[str, str]:
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(p)
    out = {}
    for line in p.read_text(encoding="utf-8", errors="replace").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        out[k.strip()] = v.strip().strip('"').strip("'")
    return out


def check_config(env: dict[str, str], deepseek_base_url: str = "https://api.deepseek.com") -> CheckResult:
    issues, warnings = [], []
    for key in REQUIRED_ENV:
        val = env.get(key, "")
        if not val or val.strip() in {"sk-...", "your_key", "change-me", "change-me-onebot-token"}:
            issues.append(f"missing or placeholder: {key}")
    key = env.get("DEEPSEEK_API_KEY", "")
    if key and not re.match(r"^sk-[A-Za-z0-9_-]{8,}$", key):
        warnings.append("DEEPSEEK_API_KEY looks unusual")
    if env.get("QQBOT_DASHBOARD_TOKEN", "") in {"", "123456", "admin", "password"}:
        warnings.append("weak dashboard token")
    base = env.get("DEEPSEEK_BASE_URL", deepseek_base_url)
    if not base.startswith(("http://", "https://")):
        issues.append("invalid DEEPSEEK_BASE_URL")
    api = env.get("QQBOT_API_BASE", "http://127.0.0.1:3000")
    if not api.startswith(("http://", "https://")):
        issues.append("invalid QQBOT_API_BASE")
    return CheckResult(ok=not issues, issues=issues, warnings=warnings)


def probe_url(url: str, timeout: float = 2.0) -> bool:
    try:
        with urllib.request.urlopen(url, timeout=timeout) as r:
            return 200 <= r.status < 500
    except Exception:
        return False


class OfflineMockBot:
    """Deterministic reply generator for previewing UI without any API key."""
    def reply(self, text: str) -> str:
        t = (text or "").strip()
        if not t:
            return "鱼在，但是你没说话。"
        if any(k in t for k in ("你是谁", "who", "介绍")):
            return "我是大肥鱼，一只住在 QQ 里的 AI 鲸鱼娘。现在是离线 mock 模式。"
        if any(k in t for k in ("你好", "在吗", "hi")):
            return "在的，鱼在。"
        return f"（离线 mock）收到：{t[:40]}"


def demo() -> None:
    env = {"DEEPSEEK_API_KEY": "sk-" + "x" * 20, "QQBOT_ACCESS_TOKEN": "token", "QQBOT_WEBHOOK_SECRET": "secret",
           "QQBOT_OWNER_QQ": "10001", "QQBOT_DASHBOARD_TOKEN": "strong-token-123"}
    print("check ok:", check_config(env))
    bot = OfflineMockBot()
    for q in ["你好", "你是谁", "今天天气怎么样"]:
        print(q, "=>", bot.reply(q))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="dafeiyu offline mock & config check")
    sub = ap.add_subparsers(dest="cmd")
    c = sub.add_parser("check"); c.add_argument("--env-file", default=".env")
    sub.add_parser("demo")
    args = ap.parse_args(argv)
    if args.cmd == "check":
        try:
            env = parse_env_file(args.env_file)
        except FileNotFoundError:
            print(json.dumps({"ok": False, "issues": [".env not found"]}, ensure_ascii=False))
            return 1
        r = check_config(env)
        print(json.dumps({"ok": r.ok, "issues": r.issues, "warnings": r.warnings}, ensure_ascii=False, indent=2))
        return 0 if r.ok else 1
    else:
        demo()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
