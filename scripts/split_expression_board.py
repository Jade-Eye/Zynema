"""Split Kaelen's expression contact sheet and localize each face with YOLOv8-Face."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import cv2
import numpy as np
from uniface.detection import YOLOv8Face

ROOT = Path(__file__).resolve().parents[1]
CHARACTER_DIR = ROOT / "datasets" / "characters" / "kaelen-vance"
BOARD_PATH = CHARACTER_DIR / "expression-target-board.png"
TARGETS_PATH = CHARACTER_DIR / "expression-targets.json"
OUTPUT_DIR = CHARACTER_DIR / "expression-crops"

# Panel interiors measured from the supplied 1408 x 790 contact sheet.
# Fractions keep the layout stable if the board is later resized proportionally.
COLUMNS = [(0.021, 0.253), (0.261, 0.495), (0.503, 0.738), (0.745, 0.978)]
ROWS = [(0.086, 0.337), (0.351, 0.631), (0.643, 0.945)]


def crop_with_padding(tile: Any, bbox: tuple[float, float, float, float]) -> Any:
    """Return a face-centered crop with enough room for hair and jaw context."""
    height, width = tile.shape[:2]
    x1, y1, x2, y2 = bbox
    face_w = max(1.0, x2 - x1)
    face_h = max(1.0, y2 - y1)
    left = max(0, int(x1 - 0.35 * face_w))
    right = min(width, int(x2 + 0.35 * face_w))
    top = max(0, int(y1 - 0.25 * face_h))
    bottom = min(height, int(y2 + 0.45 * face_h))
    return tile[top:bottom, left:right]


def main() -> None:
    board = cv2.imread(str(BOARD_PATH), cv2.IMREAD_COLOR)
    if board is None:
        raise FileNotFoundError(f"Could not read image: {BOARD_PATH}")
    height, width = board.shape[:2]
    targets = json.loads(TARGETS_PATH.read_text(encoding="utf-8"))["targets"]
    if len(targets) != len(COLUMNS) * len(ROWS):
        raise ValueError("The target list count does not match the configured 4 x 3 panel grid.")

    detector = YOLOv8Face()
    panel_dir = OUTPUT_DIR / "panels"
    face_dir = OUTPUT_DIR / "faces"
    panel_dir.mkdir(parents=True, exist_ok=True)
    face_dir.mkdir(parents=True, exist_ok=True)
    records: list[dict[str, Any]] = []
    review_tiles: list[tuple[str, Any]] = []

    for index, target in enumerate(targets):
        row_index, column_index = divmod(index, len(COLUMNS))
        x_start, x_end = COLUMNS[column_index]
        y_start, y_end = ROWS[row_index]
        x1, x2 = round(x_start * width), round(x_end * width)
        y1, y2 = round(y_start * height), round(y_end * height)
        tile = board[y1:y2, x1:x2]

        detections = detector.detect(tile)
        if not detections:
            raise RuntimeError(f"YOLO found no face for target {target['target_id']!r}.")
        face = max(detections, key=lambda item: float(item.confidence))
        bbox = tuple(float(value) for value in face.bbox)
        focus_crop = crop_with_padding(tile, bbox)
        if focus_crop.size == 0:
            raise RuntimeError(f"YOLO returned an invalid face box for {target['target_id']!r}.")

        target_id = target["target_id"]
        panel_path = panel_dir / f"{index + 1:02d}_{target_id}.png"
        face_path = face_dir / f"{index + 1:02d}_{target_id}.png"
        if not cv2.imwrite(str(panel_path), tile) or not cv2.imwrite(str(face_path), focus_crop):
            raise OSError(f"Could not write crop files for {target_id!r}.")

        records.append(
            {
                "character_id": "kaelen-vance",
                "character_profile_revision": "v1.0-visual-approved",
                "target_id": target_id,
                "source_caption": target["source_caption"],
                "expression": target["expression"],
                "panel_crop": panel_path.relative_to(ROOT).as_posix(),
                "face_crop": face_path.relative_to(ROOT).as_posix(),
                "yolo_face_confidence": round(float(face.confidence), 4),
                "yolo_face_bbox_in_panel": [round(value, 2) for value in bbox],
                "face_detector": "UniFace YOLOv8-Face ONNX",
                "review_status": "needs_manual_review",
                "training_status": "not_approved",
                "notes": "Cropped from a captioned contact sheet; inspect for label overlap and image artifacts before training.",
            }
        )
        review_tiles.append((target["source_caption"], focus_crop))

    manifest_path = OUTPUT_DIR / "crop-manifest.jsonl"
    manifest_path.write_text(
        "\n".join(json.dumps(record, ensure_ascii=False) for record in records) + "\n",
        encoding="utf-8",
    )

    cell_w, cell_h, label_h = 300, 250, 36
    review = np.full((3 * (cell_h + label_h), 4 * cell_w, 3), 24, dtype=np.uint8)
    for index, (caption, crop) in enumerate(review_tiles):
        row_index, column_index = divmod(index, 4)
        x, y = column_index * cell_w, row_index * (cell_h + label_h)
        resized = cv2.resize(crop, (cell_w, cell_h), interpolation=cv2.INTER_AREA)
        review[y : y + cell_h, x : x + cell_w] = resized
        cv2.putText(
            review,
            caption.removeprefix("THE ")[:30],
            (x + 8, y + cell_h + 25),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.48,
            (235, 235, 235),
            1,
            cv2.LINE_AA,
        )
    preview_path = OUTPUT_DIR / "review-contact-sheet.jpg"
    cv2.imwrite(str(preview_path), review)
    print(f"Saved {len(records)} panel crops and face crops under {OUTPUT_DIR}")
    print(f"Review manifest: {manifest_path}")
    print(f"Review preview: {preview_path}")
    print("All crops remain unapproved until their captions and image quality are reviewed.")


if __name__ == "__main__":
    main()
