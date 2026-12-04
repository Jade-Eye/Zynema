"""Local experiment records and safe wrappers around the official Kaggle CLI."""

from __future__ import annotations

import csv
import io
import json
import os
import platform
import re
import shutil
import subprocess
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
DATA_ROOT = Path(os.environ.get("ZYNEMA_DATA_DIR", ROOT / "workspace")).expanduser()
STAGES = [
    "1 · Character and prompt baseline",
    "2 · More characters, same scenario",
    "3 · Same character continuity",
    "4 · Audio training and generation",
    "5 · First video draft",
]


def ensure_data_root() -> Path:
    DATA_ROOT.mkdir(parents=True, exist_ok=True)
    (DATA_ROOT / "experiments").mkdir(exist_ok=True)
    (DATA_ROOT / "remote-runs").mkdir(exist_ok=True)
    (DATA_ROOT / "accepted-models").mkdir(exist_ok=True)
    return DATA_ROOT


def _registry_path() -> Path:
    return ensure_data_root() / "experiments.json"


def load_experiments() -> list[dict[str, Any]]:
    path = _registry_path()
    if not path.exists():
        return []
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return []
    return value if isinstance(value, list) else []


def add_experiment(name: str, stage: str, model: str, backend: str, notes: str) -> dict[str, Any]:
    item = {
        "id": uuid.uuid4().hex[:10],
        "name": name.strip(),
        "stage": stage,
        "model": model.strip(),
        "backend": backend,
        "notes": notes.strip(),
        "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "status": "planned",
        "model_revision": "",
        "dataset_manifest": "",
        "seed": None,
        "evaluation": [],
    }
    items = load_experiments()
    items.insert(0, item)
    _registry_path().write_text(json.dumps(items, indent=2), encoding="utf-8")
    (ensure_data_root() / "experiments" / f"{item['id']}.json").write_text(
        json.dumps(item, indent=2), encoding="utf-8"
    )
    return item


def kaggle_executable() -> str | None:
    located = shutil.which("kaggle")
    if located:
        return located
    for candidate in (ROOT / ".venv" / "Scripts" / "kaggle.exe", ROOT / ".venv" / "bin" / "kaggle"):
        if candidate.exists():
            return str(candidate)
    return None


def _clean_error(value: str) -> str:
    value = re.sub(r"(?i)(authorization\s*:\s*bearer\s+)\S+", r"\1[hidden]", value)
    value = re.sub(r'(?i)("(?:key|token|password)"\s*:\s*")[^"]+("?)', r"\1[hidden]\2", value)
    return value[-5000:]


def kaggle_command(args: list[str], credential_dir: str = "", timeout: int = 90) -> tuple[int, str]:
    executable = kaggle_executable()
    if not executable:
        return 127, "Kaggle CLI is not installed in this Python environment."
    env = os.environ.copy()
    selected = credential_dir.strip()
    if selected:
        env["KAGGLE_CONFIG_DIR"] = selected
    try:
        result = subprocess.run(
            [executable, *args], capture_output=True, text=True, timeout=timeout, env=env, check=False
        )
    except subprocess.TimeoutExpired:
        return 124, f"Kaggle CLI did not finish within {timeout} seconds."
    except OSError as exc:
        return 126, _clean_error(str(exc))
    output = "\n".join(part.strip() for part in (result.stdout, result.stderr) if part.strip())
    return result.returncode, _clean_error(output)


def kaggle_version(credential_dir: str = "") -> tuple[bool, str]:
    code, output = kaggle_command(["--version"], credential_dir, timeout=15)
    return code == 0, output or "Kaggle CLI did not return a version."


def quota_rows(output: str) -> list[dict[str, str]]:
    """Parse CLI CSV when available; keep the original output for other formats."""
    lines = [line for line in output.splitlines() if line.strip()]
    for start, line in enumerate(lines):
        if "," not in line:
            continue
        try:
            rows = list(csv.DictReader(io.StringIO("\n".join(lines[start:]))))
        except csv.Error:
            continue
        if rows and any("quota" in (key or "").lower() for key in rows[0]):
            return [{str(k): str(v or "") for k, v in row.items()} for row in rows]
    return []


def local_hardware() -> dict[str, str]:
    data = {
        "Computer": platform.node(),
        "System": f"{platform.system()} {platform.release()}",
        "Python": platform.python_version(),
        "Data folder": str(ensure_data_root()),
        "NVIDIA GPU": "Not detected",
    }
    executable = shutil.which("nvidia-smi")
    if not executable:
        return data
    try:
        result = subprocess.run(
            [executable, "--query-gpu=name,memory.total,memory.free,driver_version", "--format=csv,noheader,nounits"],
            capture_output=True,
            text=True,
            timeout=8,
            check=False,
        )
        if result.returncode == 0 and result.stdout.strip():
            data["NVIDIA GPU"] = result.stdout.strip().replace("\n", "\n")
    except (OSError, subprocess.TimeoutExpired):
        data["NVIDIA GPU"] = "Could not query driver"
    return data


def safe_kernel_slug(value: str) -> bool:
    return bool(re.fullmatch(r"[A-Za-z0-9_-]+/[A-Za-z0-9_-]+(?:/\d+)?", value.strip()))


def validate_kernel_package(path_text: str, credential_dir: str = "") -> tuple[Path | None, dict[str, Any] | None, list[str]]:
    """Check a Kaggle package without printing file contents or secret values."""
    errors: list[str] = []
    try:
        folder = Path(path_text).expanduser().resolve(strict=True)
    except (OSError, RuntimeError):
        return None, None, ["Package folder does not exist or cannot be opened."]
    if not folder.is_dir():
        return None, None, ["Select a folder containing kernel-metadata.json."]

    if credential_dir.strip():
        secret_root = Path(credential_dir).expanduser().resolve()
        if folder == secret_root or secret_root in folder.parents:
            errors.append("The package folder is inside the configured credentials folder.")

    try:
        metadata = json.loads((folder / "kernel-metadata.json").read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError):
        return folder, None, errors + ["Could not read a valid kernel-metadata.json."]
    if not isinstance(metadata, dict):
        return folder, None, errors + ["Kernel metadata must contain a JSON object."]
    for field in ("id", "title", "code_file"):
        if not isinstance(metadata.get(field), str) or not metadata[field].strip():
            errors.append(f"Kernel metadata is missing {field}.")
    kernel_id = metadata.get("id", "")
    if not isinstance(kernel_id, str) or not safe_kernel_slug(kernel_id):
        errors.append("Kernel ID must use the account/notebook-slug format.")
    if metadata.get("is_private") is not True:
        errors.append("Kernel metadata must mark this training notebook as private.")

    code_file = metadata.get("code_file", "")
    if isinstance(code_file, str) and code_file:
        code_path = (folder / code_file).resolve()
        try:
            code_path.relative_to(folder)
        except ValueError:
            errors.append("The code file must be inside the package folder.")
        else:
            if not code_path.is_file():
                errors.append("The code file named in kernel metadata was not found.")

    secret_name = re.compile(r"(?i)(^\.env(?:\..*)?$|kaggle\.json$|access_token$|credentials?\.(json|toml|ya?ml)$)")
    secret_value = re.compile(
        r"(?i)(?:KAGGLE_API_TOKEN|KAGGLE_KEY|NVIDIA_API_KEY|NVIDIA_TOKEN|API_KEY|ACCESS_TOKEN|SECRET_KEY)\s*[:=]\s*[\"']?[A-Za-z0-9._~+/=-]{12,}|\bBearer\s+[A-Za-z0-9._~+/=-]{16,}|\bnvapi-[A-Za-z0-9._~+/=-]{16,}"
    )
    for item in folder.rglob("*"):
        if not item.is_file():
            continue
        relative = item.relative_to(folder)
        if any(part in {".git", "__pycache__", ".venv"} for part in relative.parts):
            errors.append(f"Remove generated or hidden folder before upload: {relative}")
            continue
        if secret_name.search(item.name):
            errors.append(f"Potential credential file found: {relative}")
            continue
        try:
            if item.stat().st_size <= 10_000_000 and secret_value.search(item.read_text(encoding="utf-8")):
                errors.append(f"Possible credential value found in: {relative}")
        except (OSError, UnicodeError):
            continue
    return folder, metadata, errors


def output_folder(slug: str) -> Path:
    clean = re.sub(r"[^A-Za-z0-9_-]+", "_", slug.strip())
    folder = (ensure_data_root() / "remote-runs" / clean).resolve()
    folder.relative_to(ensure_data_root().resolve())
    folder.mkdir(parents=True, exist_ok=True)
    return folder
