#!/usr/bin/env python3
from __future__ import annotations

import argparse
import importlib
import os
import re
import subprocess
import sys
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from urllib.parse import parse_qs, urlparse


TIMESTAMP_RE = re.compile(r"(\d{4}-\d{2}-\d{2})_(\d{2})-(\d{2})(?=\.apk$)", re.IGNORECASE)
FOLDER_ID_RE = re.compile(r"/folders/([a-zA-Z0-9_-]+)")
VERSION_RE = re.compile(r"(\d+(?:\.\d+)+)")
DEFAULT_USER_AGENT = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/98.0.4758.102 Safari/537.36"
)
MAX_MTIME_SKEW_SECONDS = 2


@dataclass(frozen=True)
class DriveApk:
    id: str
    path: str
    local_path: Path
    modified_time: datetime | None = None


def gdown_version_tuple(module) -> tuple[int, ...]:
    raw = str(getattr(module, "__version__", "")).strip()
    parts = []
    for part in raw.split("."):
        match = re.match(r"(\d+)", part)
        if not match:
            break
        parts.append(int(match.group(1)))
    return tuple(parts)


def try_import_gdown():
    importlib.invalidate_caches()
    try:
        import site

        user_site = site.getusersitepackages()
        if isinstance(user_site, str) and user_site:
            site.addsitedir(user_site)
    except Exception:
        pass

    try:
        return importlib.import_module("gdown")
    except Exception:
        return None


def ensure_gdown():
    module = try_import_gdown()
    if module is not None and gdown_version_tuple(module) >= (5, 0, 0):
        return module

    print("Dependencia 'gdown' ausente ou desatualizada. Instalando/atualizando...", file=sys.stderr)
    attempts = (
        ["--user"],
        [],
    )
    for install_args in attempts:
        cmd = [sys.executable, "-m", "pip", "install", "--quiet", *install_args, "gdown>=5.0.0"]
        try:
            subprocess.check_call(cmd)
        except Exception:
            continue

        module = try_import_gdown()
        if module is not None:
            return module

    raise RuntimeError("Falha ao instalar/importar a dependencia 'gdown'.")


def extract_folder_id(folder_url: str) -> str:
    parsed = urlparse(folder_url.strip())
    if parsed.scheme not in {"http", "https"}:
        raise RuntimeError("URL invalida: use http/https.")
    if "drive.google.com" not in parsed.netloc.lower():
        raise RuntimeError("URL invalida: o link deve ser do Google Drive.")

    match = FOLDER_ID_RE.search(parsed.path)
    if match:
        return match.group(1)

    q = parse_qs(parsed.query)
    if q.get("id"):
        return q["id"][0]

    raise RuntimeError("URL invalida: nao foi possivel identificar o ID da pasta.")


def list_drive_apks(gdown_module, folder_id: str, output_dir: Path):
    kwargs = {
        "id": folder_id,
        "output": str(output_dir),
        "quiet": True,
        "use_cookies": False,
        "remaining_ok": True,
        "skip_download": True,
    }

    try:
        files = gdown_module.download_folder(**kwargs)
    except TypeError:
        kwargs.pop("use_cookies", None)
        kwargs.pop("remaining_ok", None)
        kwargs.pop("skip_download", None)
        files = gdown_module.download_folder(**kwargs)

    if not files:
        raise RuntimeError("Nao foi possivel acessar o link da pasta no Google Drive.")

    apks = [f for f in files if str(getattr(f, "path", "")).lower().endswith(".apk")]
    if not apks:
        raise RuntimeError("Link valido, mas nao existem arquivos .apk na pasta do Drive.")

    return [
        DriveApk(
            id=str(getattr(apk, "id", "")).strip(),
            path=str(getattr(apk, "path", "")),
            local_path=Path(str(getattr(apk, "local_path", output_dir / Path(str(getattr(apk, "path", ""))).name))),
        )
        for apk in apks
    ]


def get_gdown_download_module():
    return importlib.import_module("gdown.download")


def resolve_remote_file_response(download_module, session, file_id: str):
    if not file_id:
        raise RuntimeError("Nao foi possivel obter o ID do arquivo remoto.")

    url = f"https://drive.google.com/uc?id={file_id}"
    original_url = url

    while True:
        response = session.get(url, stream=True, verify=True)

        if url == original_url and response.status_code == 500:
            response.close()
            url = f"https://drive.google.com/open?id={file_id}"
            continue

        if "Content-Disposition" in response.headers:
            return response

        content_type = response.headers.get("Content-Type", "")
        if content_type.startswith("text/html"):
            try:
                url = download_module.get_url_from_gdrive_confirmation(response.text)
            finally:
                response.close()
            continue

        response.close()
        raise RuntimeError(f"Resposta inesperada ao consultar metadados do arquivo remoto: {file_id}")


def fetch_remote_modified_time(download_module, session, file_id: str) -> datetime | None:
    response = resolve_remote_file_response(download_module, session, file_id)
    try:
        return download_module._get_modified_time_from_response(response)
    finally:
        response.close()


def attach_remote_metadata(drive_apks: list[DriveApk]) -> list[DriveApk]:
    if not drive_apks:
        return []

    download_module = get_gdown_download_module()
    session = download_module._get_session(
        proxy=None,
        use_cookies=False,
        user_agent=DEFAULT_USER_AGENT,
    )

    try:
        enriched = []
        for drive_apk in drive_apks:
            enriched.append(
                DriveApk(
                    id=drive_apk.id,
                    path=drive_apk.path,
                    local_path=drive_apk.local_path,
                    modified_time=fetch_remote_modified_time(download_module, session, drive_apk.id),
                )
            )
        return enriched
    finally:
        session.close()

def parse_timestamp_from_name(name: str) -> datetime | None:
    match = TIMESTAMP_RE.search(name)
    if not match:
        return None

    date_part = match.group(1)
    hour = match.group(2)
    minute = match.group(3)
    try:
        return datetime.strptime(f"{date_part} {hour}:{minute}", "%Y-%m-%d %H:%M")
    except ValueError:
        return None


def parse_version_from_name(name: str) -> tuple[int, ...]:
    match = VERSION_RE.search(name)
    if not match:
        return ()
    return tuple(int(part) for part in match.group(1).split("."))


def apk_name_sort_key(name: str) -> tuple[int, float, tuple[int, ...], str]:
    ts = parse_timestamp_from_name(name)
    ver = parse_version_from_name(name)
    if ts is not None:
        return (2, ts.timestamp(), ver, name.lower())
    if ver:
        return (1, 0.0, ver, name.lower())
    return (0, 0.0, (), name.lower())

def apk_sort_key(drive_apk: DriveApk) -> tuple[int, float, tuple[int, ...], str]:
    name = Path(drive_apk.path).name
    if drive_apk.modified_time is not None:
        return (3, drive_apk.modified_time.timestamp(), parse_version_from_name(name), name.lower())
    return apk_name_sort_key(name)


def select_latest_remote_apk(drive_apks: list[DriveApk]) -> DriveApk:
    return max(drive_apks, key=apk_sort_key)


def local_file_matches_remote(target: Path, drive_apk: DriveApk) -> bool:
    if not target.exists():
        return False

    if drive_apk.modified_time is None:
        return True

    return abs(target.stat().st_mtime - drive_apk.modified_time.timestamp()) <= MAX_MTIME_SKEW_SECONDS


def apply_remote_modified_time(target: Path, drive_apk: DriveApk) -> None:
    if drive_apk.modified_time is None:
        return

    mtime = drive_apk.modified_time.timestamp()
    os.utime(target, (mtime, mtime))


def download_remote_apk(gdown_module, drive_apk: DriveApk, output_dir: Path) -> Path:
    name = Path(drive_apk.path).name
    target = output_dir / name

    file_id = str(getattr(drive_apk, "id", "")).strip()
    if not file_id:
        raise RuntimeError(f"Nao foi possivel obter o ID do arquivo remoto: {name}")

    downloaded = gdown_module.download(
        url=f"https://drive.google.com/uc?id={file_id}",
        output=str(target),
        quiet=True,
        use_cookies=False,
        fuzzy=True,
    )
    if not downloaded:
        raise RuntimeError(f"Falha ao baixar APK mais recente do Drive: {name}")

    downloaded_path = Path(downloaded).resolve()
    apply_remote_modified_time(downloaded_path, drive_apk)
    return downloaded_path


def resolve_latest_remote_apk(gdown_module, drive_apk: DriveApk, output_dir: Path) -> Path:
    name = Path(drive_apk.path).name
    target = output_dir / name
    if local_file_matches_remote(target, drive_apk):
        apply_remote_modified_time(target, drive_apk)
        return target.resolve()

    if target.exists():
        target.unlink()

    return download_remote_apk(gdown_module, drive_apk, output_dir)


def prune_stale_local_apks(output_dir: Path, keep_apk: Path) -> None:
    keep_apk = keep_apk.resolve()
    for apk_file in output_dir.rglob("*.apk"):
        if not apk_file.is_file():
            continue
        if apk_file.resolve() == keep_apk:
            continue
        apk_file.unlink()


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Baixa APKs de uma pasta do Google Drive e retorna a APK mais recente."
    )
    parser.add_argument("--folder-url", required=True, help="URL da pasta publica no Google Drive")
    parser.add_argument("--output-dir", required=True, help="Diretorio local para armazenar APKs")
    args = parser.parse_args()

    output_dir = Path(args.output_dir).resolve()
    output_dir.mkdir(parents=True, exist_ok=True)

    try:
        gdown_module = ensure_gdown()
        folder_id = extract_folder_id(args.folder_url)
        drive_apks = list_drive_apks(gdown_module, folder_id, output_dir)
        drive_apks = attach_remote_metadata(drive_apks)
        remote_latest = select_latest_remote_apk(drive_apks)
        latest = resolve_latest_remote_apk(gdown_module, remote_latest, output_dir)
        prune_stale_local_apks(output_dir, latest)
        print(str(latest))
        return 0
    except Exception as exc:
        print(f"ERRO: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
