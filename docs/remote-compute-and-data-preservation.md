# Remote compute and data preservation

## Purpose

Use online compute to make progress before Zynema has a larger offline machine, while keeping authored data and experiment history portable. Treat Kaggle and NVIDIA services as separate tools, not as one combined training computer. Recheck provider terms, limits, and pricing before production use because they can change.

## Provider roles

### Kaggle

Kaggle notebooks can provide remote GPU or TPU sessions for experiments. Your currently reported account quota is **30 GPU-hours per week and 20 TPU-hours per week**; recheck your Kaggle account because weekly quotas can change. These weekly quotas are separate from per-session limits: Kaggle's notebook documentation currently lists 12-hour CPU/GPU sessions and 9-hour TPU sessions. It also describes versioned notebook outputs, up to 20 GB of saved notebook output, and scratch space that does not persist beyond a session.

Accelerator availability is a separate concern from quota. Kaggle notes that GPU and TPU sessions may wait in a queue when demand is high. For a versioned notebook job submitted as a Kaggle kernel, the official CLI provides `kaggle kernels status <owner>/<kernel>` and reports states such as queued, running, complete, and errored. Do not treat remaining quota as a promise that a TPU session will start immediately. Interactive session allocation is visible in Kaggle's UI; use the kernel status command for submitted notebook runs.

**Commercial-use boundary:** Kaggle's current Terms of Use state that services are for personal, non-commercial use. Do not use Kaggle compute for paid Zynema deliverables or client production unless Kaggle gives written authorization or its terms change to allow it. Limit it to permitted personal learning and prototyping.

Use a Kaggle GPU for PyTorch/Diffusers experiments when available. Use a TPU only when the selected training code explicitly supports that TPU runtime; a Kaggle token does not make a CUDA/Diffusers trainer TPU-compatible. Treat saved notebook versions as a useful secondary copy, not the only archive.

### NVIDIA

First identify which NVIDIA credential is available:

- An **NVIDIA Endpoints / Build API key** authenticates requests to hosted inference endpoints. It can help prototype calls to remote models, but it does not provide a GPU machine or train a model.
- An **NGC API key** authenticates access to NVIDIA model/catalog artifacts and container services within its permissions. It does not itself provide GPU compute.

Do not assume either token grants training capacity. If the key is from a different NVIDIA service, record its exact service name and permissions before planning its role.

### Paid production compute

For any paid client work or commercial production, select a compute or inference service whose terms explicitly permit the intended commercial use. Keep provider-specific scripts thin so the experiment can move to a larger local workstation later. Record the provider, accelerator, region if applicable, job ID, cost limit, data sent, and output location for each remote run.

## Portable run archive

Every remote experiment should have one export folder, for example `runs/<run_id>/portable/`, containing:

1. `run-manifest.json`: experiment ID, stage, timestamps, model IDs and immutable revisions, licenses, dataset/profile/scenario revisions, hardware, precision, settings, seed where supported, package versions, and output list.
2. `data-manifest.jsonl`: stable sample IDs, source paths or asset IDs, rights/provenance, source session, train/validation/test split, captions, and checksums. Keep original media and derived media linked; never replace originals with crops.
3. The exact notebook or training script, configuration files, and dependency lock file.
4. Training logs, evaluation results, review notes, contact sheets, selected outputs, and known failure cases.
5. Final adapter or model export and its config. Keep only selected intermediate checkpoints needed to reproduce or resume the run; document anything omitted.
6. A `SHA256SUMS` file covering the exported data and artifacts.

Never put API keys, access tokens, or credentials in this archive, notebook output, logs, source control, public dataset, or model card.

## Kaggle export procedure

1. Write durable artifacts only under `/kaggle/working/zynema-exports/<run_id>/`. Treat all other scratch paths as temporary.
2. Save small, resumable checkpoints at sensible intervals and include the manifest, logs, and configuration with them.
3. Save a Kaggle notebook version with outputs. Respect the current output-size limit and session time limit.
4. Download the complete export to the Zynema workspace as soon as the run finishes. Verify file counts and SHA-256 checksums.
5. Make a second backup on storage controlled by the project owner. Do not let Kaggle or another single service be the only copy of irreplaceable material.
6. Remove temporary duplicate base-model downloads only after confirming the exact model ID, revision, license, and retrieval path are recorded. For a future fully offline setup, archive the exact base weights too when space and license permit.

## Data retention priorities

Preserve these first because they are project-specific or hard to recreate:

1. Original character/reference images, source media, voice recordings, and rights records.
2. Approved character and voice profiles, scenario descriptions, prompts, captions, evaluation panels, and split assignments.
3. Accepted and rejected generated samples with review notes. Rejected examples help diagnose drift.
4. Training scripts/configuration, dependency versions, logs, and model revisions.
5. Final adapters, checkpoints selected for resuming, and evaluation reports.
6. Exact base-model weights where license and storage allow; otherwise preserve immutable revision identifiers and checksums until an offline copy can be acquired.

Keep a canonical copy in the Zynema project data store and a separate backup. Use private, access-controlled storage for unreleased character or client assets. Review model and dataset licenses before publishing any artifact or using it in paid work.

## Credential handling

Use Kaggle's notebook Secrets feature for tokens in Kaggle. On the local machine, use environment variables or a credential manager. Do not paste tokens into chat, notebooks, source files, commits, screenshots, or logs. If a token is exposed, revoke or rotate it through its provider.

## Launch path toward income

Do not make earnings depend on finishing model training first. Start with a small, human-reviewed image deliverable for one character and scenario using tools whose commercial terms permit the work. Keep a record of inputs and rights from the first customer job. Expand into same-scenario multi-character packs, continuity sets, audio, and video only after each stage has a repeatable quality gate. Keep Kaggle experiments separate from these paid deliveries under Kaggle's current terms.

## Provider references

- [Kaggle Terms of Use](https://www.kaggle.com/terms)
- [Kaggle Notebooks documentation](https://www.kaggle.com/docs/notebooks)
- [Kaggle User Secrets announcement](https://www.kaggle.com/product-feedback/114053)
- [NVIDIA NGC User Guide: API keys](https://docs.nvidia.com/ngc/latest/ngc-user-guide.html)
- [NVIDIA AI Workbench FAQ: NGC vs. Endpoints keys](https://docs.nvidia.com/ai-workbench/reference/faq)
