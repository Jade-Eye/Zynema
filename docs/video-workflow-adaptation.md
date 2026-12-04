# Applying the shared ComfyUI LoRA workflow to Kaelen

## Keep from the workflow

1. Build a small approved anchor set before expanding it: a clean face portrait, an upper-body view, and a full-body view.
2. Use a reference-guided image-edit model to make controlled variations. For full-body targets, use a pose guide (such as DWPose/OpenPose) to hold body proportions and requested pose.
3. Change one major variable at a time in the first dataset pass: expression, camera angle, or pose. Keep Kaelen's signature outfit fixed for the initial identity adapter; add outfit changes in a later editability test.
4. Review every generated variation against Kaelen's approved face, eye color, hair, facial marks, build, and pendant before accepting it. Discard identity drift, bad anatomy, text, watermarks, and merged details.
5. Upscale only images that pass review. Keep original and upscaled variants linked; do not count both as independent training examples.
6. Store a caption file beside every approved image for AI Toolkit (`image.png` + `image.txt`). Keep the structured JSONL manifest as the source of truth; export the paired text files from it when the trainer is selected.
7. Save intermediate checkpoints and compare them with the same fixed prompt panel, seed, and sampler settings. Do not assume the largest step count is automatically best.

## Hardware split

The tutorial's Qwen route uses Qwen-Image-2512 for generation, Qwen-Image-Edit-2511 for variations, and a Qwen LoRA trainer. Qwen-Image-2512 is a 20B-parameter model. The current AI Toolkit Qwen example is explicitly a 24 GB VRAM configuration; it uses quantization, low-VRAM mode, gradient checkpointing, cached text embeddings, batch size 1, and 512/768/1024 resolution buckets. This is not the local 8 GB route.

Two viable paths remain:

- **Local first experiment:** SD 1.5 LoRA with the current low-memory setup. This tests the dataset and identity-locking process on existing hardware, with a likely quality trade-off versus newer large models.
- **Qwen quality route:** generate/edit with Qwen and train on a rented high-VRAM GPU using AI Toolkit. This follows the tutorial more closely and has a cloud cost, so do not launch a paid run until the dataset and budget are approved.

## Kaelen's current readiness

- `reference-front-neutral.png` is the cleanest anchor, but its small lower-right overlay must be cropped out or the image kept as reference-only.
- `expression-target-board.png` is useful for its expression vocabulary. Its 12 extracted crops are still marked for manual review because the labels overlap the images.
- The face close-up anchor is covered. A clean upper-body image and a clean full-body image are still needed before generating pose variations.
- Keep the character profile and its revision attached to each accepted image and caption.

## Dataset output format

```text
kaelen_vance/
  images/
    0001.png
    0001.txt
    0002.png
    0002.txt
  manifest.jsonl
```

Caption order should be stable: unique trigger token, invariant appearance, then the current state (expression, pose, camera angle, clothing, and lighting). Captions describe the image; do not copy board headings or overlay text into them.
