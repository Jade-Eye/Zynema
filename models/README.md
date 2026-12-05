# Zynema model files

Trained adapters in this folder are working candidates unless the filename ends in `_F`. The selected Zynema doctor character adapter is finalized; its earlier doctor-character candidates have been removed from this folder. The SFHQ adapters remain working candidates.

These are Stable Diffusion 1.5 LoRA adapter weights, not full base models. The base model (`sd-legacy/stable-diffusion-v1-5`) and IP-Adapter weights remain in the Hugging Face cache and are not duplicated in this repository. Training datasets and source images also remain external because they are large and have separate dataset licensing.

| Family | Checkpoint | Status |
| --- | ---: | --- |
| SFHQ general style | 500, 1000, 1500, 2000 steps | Working candidates |
| Zynema doctor character | 16 images, rank 8, step 200 | Final |

The selected adapter is `zynema_doc_16img_r8_step200_F.safetensors`. Step 200 gave the best balance of identity anchors and prompt adherence in the checkpoint comparisons. Use the caption trigger `zynema_doc character` when generating this character. Cross-character checks retained the requested gender and age when this LoRA was used without its trigger, although beard, smile, and stylization can still carry over. For unrelated characters, use the base model with their own reference image or a separate character adapter.
