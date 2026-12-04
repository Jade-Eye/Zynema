# Candidate route for local character-image adaptation

## Candidate for image adaptation

If Stage 1's image baseline shows that character-specific training is needed, evaluate a **Stable Diffusion 1.5 LoRA** as a lower-memory candidate for the RTX 5060 Laptop GPU with 8 GB VRAM. Initial experiment settings could use 512 px training images, batch size 1, FP16, gradient checkpointing, and gradient accumulation, with text-encoder training off. These are starting points to verify on the actual machine, not a fixed commitment for the whole Zynema workflow.

Use Hugging Face Diffusers' LoRA training flow and its `imagefolder` data format. The official example documents `train_data_dir`, caption metadata, batch size 1, gradient accumulation, and 512 px training. SDXL remains a later quality comparison because its official guide warns that it is compute-intensive and recommends several memory-saving options.

For a reference-only baseline before or alongside LoRA training, evaluate a compatible identity-preserving generation method using Kaelen's clean portrait. The image path may use more than one model; this note covers only a possible character-image adaptation route. Audio and video models will be selected separately for later roadmap stages.

## Dataset plan

Use only approved Kaelen images for his identity adapter. Public human datasets do not teach the model who Kaelen is; they are useful only for testing general pipeline behavior, and their terms or size can make them unsuitable for this project.

- **Subjects200K:** public synthetic pairs for general subject-driven generation. The image field is a composite of two images; the collection covers broad subject categories and scene changes. It is not a ready-made Kaelen identity set. Use a small sample for pipeline testing only if needed.
- **Multi-PIE:** multi-view and expression images of real participants, but the official source says the 305 GB dataset is obtained through an order process. It is not needed for this fictional character.
- **CelebV-HQ:** useful research material for face attributes and video, but its official agreement restricts it to non-commercial research and prohibits commercial exploitation and redistribution.
- **FaceID-6M / ConsistentID:** FaceID-6M is a large generic face customization dataset; ConsistentID is a method, with its own FGID training dataset. Neither is needed to train a single fictional character.
- **RenderPeople / THuman2.0:** 3D human scans can support rendered multi-view research, but they are not direct captioned images for a character LoRA. RenderPeople is commercial; use THuman2.0 only if we later need a separate 3D pose/geometry benchmark and confirm its terms.

## Data readiness

The front portrait is the canonical reference. The expression contact-sheet crops are still review-only because labels overlap the images. Before training, curate standalone images across expressions, head angles, and body poses; keep source scene/session groups together when splitting train, validation, and test. Do not put the canonical test prompts or reference images into training.

The expected Diffusers `imagefolder` layout is:

```text
train/
  0001.png
  0002.png
  metadata.jsonl
```

Each line in `metadata.jsonl` maps `file_name` to a concise `text` caption. Captions should use one unique trigger token for Kaelen, describe invariant visible features, and then label the requested state (expression, pose, angle, outfit, and lighting). Do not caption watermark marks or collage labels as character features.

Example caption:

```json
{"file_name":"0001.png","text":"portrait of kaelenvance, adult man with light skin, blue-gray eyes, dark messy medium-length hair, short dark stubble, narrow forehead and cheek scars, worn black leather jacket, silver S-shaped pendant, neutral expression, front view, cool soft light"}
```

No model weights are downloaded for this route yet. Start training only after the image set is approved; the current expression crops are not in an approved training split.

The transcript workflow adaptation, including the cloud Qwen option, is documented in `video-workflow-adaptation.md`.
