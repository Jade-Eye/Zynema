# Zynema model files

Trained adapters in this folder are working candidates. Filenames ending in `_W` are not finalized. When a model is selected as final, rename that adapter to `_F` and remove the other candidates for that model family.

These are Stable Diffusion 1.5 LoRA adapter weights, not full base models. The base model (`sd-legacy/stable-diffusion-v1-5`) and IP-Adapter weights remain in the Hugging Face cache and are not duplicated in this repository. Training datasets and source images also remain external because they are large and have separate dataset licensing.

| Family | Checkpoint | Status |
| --- | ---: | --- |
| SFHQ general style | 500, 1000, 1500, 2000 steps | Working candidates |
| Zynema doctor character (7-image pilot) | 50, 100, 150, 200 steps | Working candidates |
| Zynema doctor character (10-image pilot) | 50, 100, 150, 200 steps | Working candidates |
| Zynema doctor character (12-image pilot) | 50, 100, 150, 200, 250, 300 steps | Working candidates |

The 12-image pilot's step 100 checkpoint is currently the most promising working candidate, but no adapter has been finalized. Keep candidates ending in `_W` until an adapter is explicitly selected as final.
