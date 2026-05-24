"""可插拔健康检查框架"""
import argparse
import json
import os
import sqlite3
import subprocess
import sys

import requests
from dotenv import dotenv_values


def check_env(required_keys):
    env_path = os.environ.get("OPS_ENV_PATH", ".env")
    if not os.path.exists(env_path):
        return "FAIL", f".env 文件缺失: {env_path}"
    config = dotenv_values(env_path)
    missing = [k for k in required_keys if not config.get(k) or "xxx" in config.get(k, "")]
    if missing:
        return "WARN", f"未配置: {', '.join(missing)}"
    return "OK", f"{len(required_keys)} 个环境变量已配置"


def check_database(db_path=None, required_tables=None):
    path = db_path or os.environ.get("OPS_DB_PATH", "db/ops.db")
    if not os.path.exists(path):
        return "FAIL", f"数据库不存在: {path}"
    required = required_tables or ["leads", "quotes", "orders", "deliveries", "refunds"]
    conn = sqlite3.connect(path)
    tables = [r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()]
    conn.close()
    missing = [t for t in required if t not in tables]
    if missing:
        return "FAIL", f"缺少表: {', '.join(missing)}"
    return "OK", f"数据库正常，{len(tables)} 张表"


def check_url(url, label="HTTP"):
    try:
        resp = requests.get(url, timeout=3)
        if resp.status_code < 400:
            return "OK", f"{label} 在线 ({url})"
    except Exception:
        pass
    return "WARN", f"{label} 不可达 ({url})"


def check_command(cmd, label=None):
    label = label or cmd
    try:
        result = subprocess.run(cmd.split(), capture_output=True, text=True, timeout=5)
        if result.returncode == 0:
            return "OK", f"{label} 可用"
    except Exception:
        pass
    return "FAIL", f"{label} 未安装"


def check_files(paths, label="必要文件"):
    missing = [p for p in paths if not os.path.exists(p)]
    if missing:
        return "FAIL", f"{label} 缺失: {', '.join(missing)}"
    return "OK", f"{label} 就绪 ({len(paths)} 个)"


def run_checks(checks):
    print("=" * 50)
    print("  系统健康检查")
    print("=" * 50)
    all_ok = True
    for name, status, msg in checks:
        icon = {"OK": "[OK]", "WARN": "[!!]", "FAIL": "[XX]"}[status]
        print(f"  {icon} [{status:4s}] {name}: {msg}")
        if status == "FAIL":
            all_ok = False
    print("=" * 50)
    print(f"  状态: {'全部正常' if all_ok else '有问题需修复'}")
    return all_ok


def load_and_run(config_path=None):
    if config_path and os.path.exists(config_path):
        with open(config_path, "r", encoding="utf-8") as f:
            cfg = json.load(f)
    else:
        cfg = {
            "checks": [
                {"type": "env", "name": "环境变量", "keys": ["OPENAI_API_KEY"]},
                {"type": "database", "name": "数据库"},
                {"type": "files", "name": "合规模块", "paths": ["core/compliance/aigc_marker.py"]},
            ]
        }

    results = []
    for c in cfg["checks"]:
        t = c["type"]
        if t == "env":
            s, m = check_env(c.get("keys", []))
        elif t == "database":
            s, m = check_database(c.get("db_path"), c.get("tables"))
        elif t == "url":
            s, m = check_url(c["url"], c.get("name", "HTTP"))
        elif t == "command":
            s, m = check_command(c["cmd"], c.get("name"))
        elif t == "files":
            s, m = check_files(c.get("paths", []), c.get("name", "文件"))
        else:
            s, m = "WARN", f"未知检查类型: {t}"
        results.append((c.get("name", t), s, m))

    return run_checks(results)


def main():
    parser = argparse.ArgumentParser(description="系统健康检查")
    parser.add_argument("--config", default=None, help="检查配置 JSON 文件路径")
    args = parser.parse_args()
    ok = load_and_run(args.config)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
