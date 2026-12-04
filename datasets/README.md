# Datasets

Keep source assets under modality-specific folders and describe them in JSONL manifests. The manifest schema is in `../schemas/dataset-record.schema.json`; `manifest.example.jsonl` shows the intended record shape. Use stable IDs and split by source scene, subject session, or recording session so derived frames/chunks cannot leak between train and test.

`catalog.json` tracks external Kaggle dataset sources and whether their data has been downloaded. It stores source metadata only; use Kaggle's attached dataset in a notebook when possible rather than copying large data into this workspace. Check each source's license and upstream asset terms before training or sharing derived artifacts.

Character profiles belong under `characters/<character_id>/`; they keep visual and voice identity joined under one stable character ID. The current Kaelen Vance profile is a draft and its supplied board is a reference asset, not a train record. Keep raw training media and large generated artifacts out of Git unless a specific asset is intentionally approved for the project.

Suggested folders: `characters/`, `environments/`, `images/`, `video/`, `voice/`, `music/`, and `splits/`.
