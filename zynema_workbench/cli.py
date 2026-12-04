"""Small setup and experiment-management CLI; model code stays backend-specific."""

from __future__ import annotations

import importlib.metadata
import json
import platform
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

import typer
import yaml
from rich.console import Console
from rich.table import Table

app = typer.Typer(no_args_is_help=True, help="Zynema model-development workbench")
console = Console()


@app.command()
def doctor() -> None:
    """Show Python, PyTorch, and available accelerator details."""
    table = Table(title="Zynema model workbench")
    table.add_column("Check")
    table.add_column("Result")
    table.add_row("Python", platform.python_version())
    table.add_row("Platform", f"{platform.system()} {platform.release()} ({platform.machine()})")

    try:
        import torch  # type: ignore[import-not-found]

        table.add_row("PyTorch", torch.__version__)
        table.add_row("CUDA available to PyTorch", str(torch.cuda.is_available()))
        if torch.cuda.is_available():
            for index in range(torch.cuda.device_count()):
                props = torch.cuda.get_device_properties(index)
                vram_gb = props.total_memory / (1024**3)
                table.add_row(f"GPU {index}", f"{props.name}, {vram_gb:.1f} GiB VRAM")
    except ImportError:
        table.add_row("PyTorch", "not installed")

    nvidia_smi = shutil.which("nvidia-smi")
    if nvidia_smi:
        try:
            result = subprocess.run(
                [nvidia_smi, "--query-gpu=name,memory.total,driver_version", "--format=csv,noheader"],
                capture_output=True,
                text=True,
                timeout=5,
                check=False,
            )
            if result.returncode == 0 and result.stdout.strip():
                table.add_row("NVIDIA driver report", result.stdout.strip().replace("\n", "; "))
        except (OSError, subprocess.TimeoutExpired):
            table.add_row("NVIDIA driver report", "could not query")

    console.print(table)
    if platform.system() == "Windows":
        console.print("[dim]Install CUDA-enabled PyTorch from the official selector if CUDA is unavailable.[/dim]")


@app.command("validate-experiment")
def validate_experiment(path: Path = typer.Argument(..., exists=True, readable=True)) -> None:
    """Check required experiment metadata before starting a run."""
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        raise typer.BadParameter(f"Invalid YAML: {exc}") from exc
    if not isinstance(data, dict):
        raise typer.BadParameter("Experiment file must contain a YAML object.")

    required = {"experiment_id", "task", "base_model", "dataset_manifest", "seed", "evaluation"}
    missing = sorted(required - data.keys())
    if missing:
        raise typer.BadParameter(f"Missing required fields: {', '.join(missing)}")
    if data["task"] not in {"character_image", "video", "character_voice", "music"}:
        raise typer.BadParameter("task must be character_image, video, character_voice, or music")
    console.print(f"[green]Experiment metadata valid:[/green] {data['experiment_id']} ({data['task']})")


@app.command("validate-dataset")
def validate_dataset(
    path: Path = typer.Argument(..., exists=True, readable=True),
    check_files: bool = typer.Option(False, "--check-files", help="Also verify each media path exists."),
) -> None:
    """Validate JSONL records, unique IDs, split labels, and scene-level leakage."""
    try:
        rows = read_jsonl(path)
    except (OSError, ValueError) as exc:
        raise typer.BadParameter(str(exc)) from exc
    if not rows:
        raise typer.BadParameter("Dataset manifest has no records.")

    required = {"asset_id", "kind", "path", "split", "scene_id", "rights"}
    valid_kinds = {"character_image", "video_frame", "video_clip", "character_voice", "music", "sound_effect"}
    valid_splits = {"train", "validation", "test"}
    ids: set[str] = set()
    scene_splits: dict[str, set[str]] = {}
    errors: list[str] = []
    for index, row in enumerate(rows, 1):
        missing = sorted(required - row.keys())
        if missing:
            errors.append(f"record {index}: missing {', '.join(missing)}")
            continue
        asset_id = str(row["asset_id"])
        if asset_id in ids:
            errors.append(f"record {index}: duplicate asset_id {asset_id!r}")
        ids.add(asset_id)
        if row["kind"] not in valid_kinds:
            errors.append(f"record {index}: invalid kind {row['kind']!r}")
        elif row["kind"] in {"character_image", "video_frame", "video_clip", "character_voice"}:
            if not row.get("character_id"):
                errors.append(f"record {index}: {row['kind']} requires character_id")
            if not row.get("character_profile_revision"):
                errors.append(f"record {index}: {row['kind']} requires character_profile_revision")
        if row["split"] not in valid_splits:
            errors.append(f"record {index}: invalid split {row['split']!r}")
        scene_splits.setdefault(str(row["scene_id"]), set()).add(str(row["split"]))
        if check_files and not (path.parent / str(row["path"])).is_file():
            errors.append(f"record {index}: media file not found: {row['path']}")

    for scene_id, splits in scene_splits.items():
        if len(splits) > 1:
            errors.append(f"scene {scene_id!r} appears across splits: {', '.join(sorted(splits))}")
    if errors:
        for error in errors:
            console.print(f"[red]ERROR[/red] {error}")
        raise typer.Exit(code=1)

    present_splits = {str(row["split"]) for row in rows}
    console.print(
        f"[green]Dataset manifest valid:[/green] {len(rows)} records, "
        f"splits: {', '.join(sorted(present_splits))}"
    )


@app.command("new-experiment")
def new_experiment(
    experiment_id: str = typer.Argument(..., help="Short, filesystem-safe experiment name."),
    task: str = typer.Option("character_image", help="character_image, video, character_voice, or music"),
) -> None:
    """Create a starter experiment file without launching training."""
    allowed = {"character_image", "video", "character_voice", "music"}
    if task not in allowed:
        raise typer.BadParameter(f"task must be one of: {', '.join(sorted(allowed))}")
    if not experiment_id.replace("-", "").replace("_", "").isalnum():
        raise typer.BadParameter("experiment_id may contain only letters, digits, hyphens, and underscores")
    folder = Path("experiments") / experiment_id
    folder.mkdir(parents=True, exist_ok=False)
    manifest = "datasets/manifest.example.jsonl"
    data: dict[str, Any] = {
        "experiment_id": experiment_id,
        "task": task,
        "base_model": {"id": "CHOOSE_MODEL", "revision": "PIN_REVISION"},
        "dataset_manifest": manifest,
        "adapter": {"method": "lora", "rank": 16},
        "hardware": {"precision": "bf16_if_supported_else_fp16", "gradient_checkpointing": True},
        "seed": 42,
        "evaluation": {"validation_split": "validation", "test_split": "test", "human_review": True},
    }
    target = folder / "experiment.yaml"
    target.write_text(yaml.safe_dump(data, sort_keys=False, allow_unicode=True), encoding="utf-8")
    console.print(f"Created [cyan]{target}[/cyan]. Choose and pin a real model before training.")


@app.command("versions")
def versions() -> None:
    """List installed workbench and model-stack packages."""
    names = ["zynema-workbench", "torch", "torchvision", "torchaudio", "diffusers", "transformers", "accelerate", "peft"]
    table = Table(title="Installed model packages")
    table.add_column("Package")
    table.add_column("Version")
    for name in names:
        try:
            version = importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:
            version = "not installed"
        table.add_row(name, version)
    console.print(table)


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    """Read JSONL with line-specific diagnostics; used by dataset tooling."""
    rows: list[dict[str, Any]] = []
    for line_no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError as exc:
            raise ValueError(f"{path}:{line_no}: {exc.msg}") from exc
        if not isinstance(row, dict):
            raise ValueError(f"{path}:{line_no}: each record must be a JSON object")
        rows.append(row)
    return rows
