#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import argparse
import json
import os
import re
import shutil
import sys
import time
import subprocess
import shlex
import socket
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import List, Optional


PROJECT_ROOT = Path(__file__).resolve().parents[2]
SCRIPTS_DIR = PROJECT_ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

try:
    import autosystem_actions as aa  # type: ignore
except Exception as exc:
    print(f"ERRO ao importar autosystem_actions.py: {exc}", file=sys.stderr)
    raise


def parse_actions(value) -> List[str]:
    if isinstance(value, list):
        return [str(x).strip() for x in value if str(x).strip()]
    if isinstance(value, str):
        return [x for x in value.strip().split() if x]
    return []

def extract_exe_basename(cmd: str) -> str:
    if not cmd:
        return ""
    try:
        parts = shlex.split(cmd, posix=False)
    except Exception:
        parts = [cmd]
    if not parts:
        return ""
    first = parts[0].strip('"')
    if first.lower().endswith(".exe"):
        return os.path.basename(first)
    return ""


def normalize_existing_dir(path_value: str) -> str:
    if not path_value:
        return ""

    path = Path(str(path_value).strip().strip('"'))
    return str(path) if path.is_dir() else ""


def extract_windows_paths(cmd: str) -> List[Path]:
    if not cmd:
        return []

    matches = re.findall(r"([A-Za-z]:\\[^\"\r\n]+\.(?:exe|lnk|bat|cmd))", cmd, flags=re.IGNORECASE)
    return [Path(match) for match in matches]


def list_install_dirs(hinted_dir: str = "") -> List[Path]:
    candidates: List[Path] = []

    if hinted_dir:
        hinted = Path(hinted_dir)
        candidates.extend([hinted, hinted.parent])

    root = Path("C:/")
    if root.is_dir():
        try:
            for child in root.iterdir():
                if child.is_dir() and child.name.lower().startswith("autosystem"):
                    candidates.append(child)
        except Exception:
            pass

    intercamp_root = Path("C:/Arquivos Fiscais Intercamp")
    if intercamp_root.is_dir():
        try:
            for child in intercamp_root.iterdir():
                if child.is_dir() and "autosystem" in child.name.lower():
                    candidates.append(child)
        except Exception:
            pass

    unique: List[Path] = []
    seen = set()
    for candidate in candidates:
        normalized = str(candidate)
        if normalized in seen:
            continue
        seen.add(normalized)
        unique.append(candidate)

    return unique


def find_restart_executable(process_name: str, hinted_dir: str = "") -> Optional[Path]:
    if not process_name:
        return None

    exe_name = process_name if process_name.lower().endswith(".exe") else f"{process_name}.exe"
    matches: List[Path] = []

    resolved_from_path = shutil.which(exe_name) or shutil.which(process_name)
    if resolved_from_path:
        matches.append(Path(resolved_from_path))

    for install_dir in list_install_dirs(hinted_dir):
        candidate = install_dir / exe_name
        if candidate.is_file():
            matches.append(candidate)

    if not matches:
        return None

    def mtime(path: Path) -> float:
        try:
            return path.stat().st_mtime
        except Exception:
            return 0.0

    matches.sort(key=mtime, reverse=True)
    return matches[0]


def resolve_restart_target(process_name: str, start_cmd: str, start_cwd: str) -> tuple[str, str]:
    resolved_cwd = normalize_existing_dir(start_cwd)
    command_paths = extract_windows_paths(start_cmd)

    for command_path in command_paths:
        if command_path.exists():
            if not resolved_cwd and command_path.is_file():
                resolved_cwd = str(command_path.parent)
            return start_cmd, resolved_cwd

    fallback_executable = find_restart_executable(process_name, resolved_cwd or start_cwd)
    if fallback_executable:
        resolved_cmd = f'"{fallback_executable}"'
        resolved_cwd = str(fallback_executable.parent)
        print(f"Fallback restart target: {resolved_cmd} (cwd={resolved_cwd})")
        return resolved_cmd, resolved_cwd

    if command_paths:
        missing = ", ".join(str(path) for path in command_paths)
        raise FileNotFoundError(f"Start command referencia caminho inexistente: {missing}")

    return start_cmd, resolved_cwd


def wait_for_port(host: str, port: int, timeout_s: float) -> bool:
    if not host or not port:
        return False
    deadline = time.monotonic() + timeout_s
    while time.monotonic() < deadline:
        try:
            with socket.create_connection((host, port), timeout=1.0):
                return True
        except Exception:
            time.sleep(0.5)
    return False

class Handler(BaseHTTPRequestHandler):
    server_version = "SQLBridge/1.0"

    def _send(self, code: int, payload: dict):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):  # noqa: N802
        if self.path in ("/", "/health"):
            self._send(200, {"ok": True})
            return
        self._send(404, {"ok": False, "error": "not_found"})

    def do_POST(self):  # noqa: N802
        if self.path != "/run":
            self._send(404, {"ok": False, "error": "not_found"})
            return

        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length) if length > 0 else b"{}"
        try:
            data = json.loads(raw.decode("utf-8"))
        except Exception:
            self._send(400, {"ok": False, "error": "invalid_json"})
            return

        actions = parse_actions(data.get("actions"))
        restart = bool(data.get("restart", False))

        if not actions and not restart:
            self._send(400, {"ok": False, "error": "actions_required"})
            return

        acts = aa.actions()
        if actions:
            for name in actions:
                if name not in acts:
                    self._send(400, {"ok": False, "error": f"action_not_found: {name}"})
                    return

        process_name = data.get("process_name") or os.getenv("SERVICE_PROCESS_NAME", "")
        start_cmd = data.get("start_cmd") or os.getenv("SERVICE_START_CMD", "")
        start_cwd = data.get("start_cwd") or os.getenv("SERVICE_START_CWD", "")
        start_wait_ms = data.get("start_wait_ms") or os.getenv("SERVICE_START_WAIT_MS", "0")
        wait_port = data.get("wait_port") or os.getenv("SERVICE_START_WAIT_PORT", "")
        wait_host = data.get("wait_host") or os.getenv("SERVICE_START_WAIT_HOST", "127.0.0.1")
        try:
            start_wait_ms = int(start_wait_ms)
        except Exception:
            start_wait_ms = 0
        try:
            wait_port = int(wait_port) if str(wait_port).strip() else 0
        except Exception:
            wait_port = 0

        kill_candidates: List[str] = []
        if process_name:
            kill_candidates.append(process_name)
            if not process_name.lower().endswith(".exe"):
                kill_candidates.append(f"{process_name}.exe")

        if restart:
            start_cmd, start_cwd = resolve_restart_target(process_name, start_cmd, start_cwd)

        exe_from_start = extract_exe_basename(start_cmd)
        if exe_from_start:
            kill_candidates.append(exe_from_start)

        # normalize unique
        kill_candidates = list(dict.fromkeys([x for x in kill_candidates if x]))

        if restart:
            if not start_cmd:
                self._send(400, {"ok": False, "error": "start_cmd_required"})
                return
            if not kill_candidates:
                self._send(400, {"ok": False, "error": "process_name_required"})
                return

        conn = None
        try:
            if restart:
                for name in kill_candidates:
                    subprocess.run(
                        ["taskkill", "/F", "/IM", name],
                        capture_output=True,
                        text=True,
                        check=False,
                    )
                time.sleep(1.0)

            if actions:
                conn = aa.connect()
                dummy_args = argparse.Namespace()
                for name in actions:
                    acts[name](conn, dummy_args)

            if restart:
                subprocess.Popen(
                    start_cmd,
                    shell=True,
                    cwd=start_cwd or None,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
                if start_wait_ms > 0 and wait_port:
                    ok = wait_for_port(wait_host, wait_port, start_wait_ms / 1000.0)
                    if not ok:
                        raise RuntimeError(
                            f"Servico nao iniciou dentro de {start_wait_ms}ms. "
                            f"Porta {wait_host}:{wait_port} nao abriu."
                        )

            self._send(200, {"ok": True, "actions": actions})
        except Exception as exc:
            self._send(500, {"ok": False, "error": str(exc)})
        finally:
            if conn:
                conn.close()

    def log_message(self, fmt, *args):  # noqa: D401
        # Log simples para stdout
        print(fmt % args)


def main() -> int:
    parser = argparse.ArgumentParser(description="SQL bridge HTTP para Maestro runScript.")
    parser.add_argument("--host", default=os.getenv("SQL_BRIDGE_HOST", "127.0.0.1"))
    parser.add_argument("--port", type=int, default=int(os.getenv("SQL_BRIDGE_PORT", "5055")))
    args = parser.parse_args()

    server = ThreadingHTTPServer((args.host, args.port), Handler)
    print(f"SQL bridge escutando em http://{args.host}:{args.port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
