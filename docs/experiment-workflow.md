# Model experiment workflow

Zynema follows the staged local workflow in [development-roadmap.md](development-roadmap.md): character creation and prompting, characters sharing a scenario, same-character scenario continuity, audio training and generation, then a first video draft. Keep experiments scoped to a single question within the current stage.

## 1. Define the stage outcome

State what the experiment should establish. Examples include whether a character profile and prompt can produce a useful scenario image, whether multiple character identities can share a stable scene, whether repeated outputs preserve character and scene details, or whether generated speech preserves voice identity. Do not assume every stage uses the same model.

## 2. Prepare references and data

Create or revise character profiles, scenario records, prompt panels, and dataset manifests as needed. Record usage rights. Split image sources by original image session and audio by recording session before making crops or derived media. Keep fixed validation and test examples separate from training material.

## 3. Establish a baseline

Before adapting a model, record the model ID and immutable revision, prompt, references, inference settings, seed where supported, hardware, and outputs. When comparing models, hold the prompt and other controllable inputs steady. A baseline shows whether training or a different model is needed.

## 4. Adapt in small experiments

Use inference first, then parameter-efficient adaptation where it is useful and supported on the local Windows/GPU setup. Change one major factor at a time. Record configuration, logs, checkpoints, samples, software versions, and resource use under a unique run ID. Keep separate model records when multiple models or handoffs form one stage.

## 5. Evaluate

Use the same held-out prompts, references, and settings for every comparison wherever supported. Review examples side by side and record per-output notes, including failures.

- Character images: identity-anchor retention, scenario consistency, prompt adherence, image quality, and failure examples.
- Audio: speaker identity, intelligibility, pronunciation, requested emotion/delivery, and listening review.
- Video: character and scene continuity, temporal artifacts, audio sync, and editability.
- All stages: latency, peak VRAM, failures, model revisions, and settings used.

Do not accept a model based only on training examples or a single aggregate score. Preserve rejected and accepted runs for comparison.

## 6. Promote an artifact

Promote an adapter or model export only after reviewing held-out results. Store its base model and revision, adapter, configuration, data and prompt revisions, metrics, selected samples, and rights information together.

## Workbench and backend boundary

The workbench owns profiles, scenario and dataset manifests, experiment metadata, run organization, and comparison reports. Stage-specific backends own model loading, preprocessing, training, generation, and task-specific metrics. The roadmap's immediate implementation milestone is a repeatable local image baseline; add model backends when their role and local requirements are clear.
