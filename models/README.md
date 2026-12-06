# Zynema model files

Trained adapters in this folder are working candidates unless the filename ends in `_F`. The selected Zynema doctor character, storybook anime style, and realistic 3D anime style adapters are finalized. Earlier doctor-character candidates have been removed from this folder. The SFHQ adapters remain working candidates.

These are Stable Diffusion 1.5 LoRA adapter weights, not full base models. The base model (`sd-legacy/stable-diffusion-v1-5`) and IP-Adapter weights remain in the Hugging Face cache and are not duplicated in this repository. Training datasets and source images also remain external because they are large and have separate dataset licensing.

| Family | Checkpoint | Status |
| --- | ---: | --- |
| SFHQ general style | 500, 1000, 1500, 2000 steps | Working candidates |
| Zynema doctor character | 16 images, rank 8, step 200 | Final |
| Storybook anime style | 200 images, rank 8, step 300 | Final |
| Realistic 3D anime style | 200 images, rank 8, step 600 | Final |

The selected adapter is `zynema_doc_16img_r8_step200_F.safetensors`. Step 200 gave the best balance of identity anchors and prompt adherence in the checkpoint comparisons. Use the caption trigger `zynema_doc character` when generating this character. Cross-character checks retained the requested gender and age when this LoRA was used without its trigger, although beard, smile, and stylization can still carry over. For unrelated characters, use the base model with their own reference image or a separate character adapter.

The style adapters are `zynema_storybook_anime_r8_step300_F.safetensors` and `zynema_photoreal_3d_anime_r8_step600_F.safetensors`. Use the trigger `Storybook Anime Style` for the 2D illustrated style and `Photoreal 3D Anime Style` for the realistic 3D-rendered anime style. In holdout comparisons, scale 0.75 gave the best balance for both; adding explicit style wording such as `2D hand-drawn anime illustration, clean ink outlines, cel shading` or `stylized 3D animated character, realistic skin and fabric textures` improved consistency. The anime adapter produced a clear style across adult women, teens, children, and older men after prompt refinement. The 3D adapter retained age and scene detail at moderate strength; strength 1.0 can shift age, pose, or framing more noticeably.
