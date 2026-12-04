# Zynema development roadmap

## Direction

Build Zynema as a local, staged character-to-media workflow. One or more models may serve different stages; the workflow should connect them while keeping character identity, scenario details, prompts, and evaluation records consistent. Select or train each model for its stage based on local hardware and measured results. Do not assume one model must handle the entire pipeline.

The current hardware target is Windows with an NVIDIA GeForce RTX 5060 Laptop GPU and 8 GB VRAM. Begin with inference and small parameter-efficient adaptations. Large models may need quantization, offloading, or a later hardware decision; check actual local support and memory use before committing to a model.

## Stages

### 1. Character creation, prompting, and first scenario image

- Define a character profile with stable visual identity anchors and approved reference assets.
- Establish a reusable prompt structure that separates character identity from scenario, pose, expression, camera, and style.
- Generate and review an image of the character in a defined scenario. Record the model, revision, prompt, settings, seed, and reference inputs.
- Treat this as the first image-generation baseline, before deciding whether character-specific training is needed.

**Gate:** the character profile and prompt can produce an image that represents the intended character in the chosen scenario well enough to establish a reviewable baseline.

### 2. Multiple characters in the same scenario

- Add characters with their own identity profiles and approved references.
- Hold the scenario, composition, style, and other relevant settings steady while changing character identity.
- Review whether each character remains distinct and whether the shared scene remains coherent.

**Gate:** identity changes when requested, while the shared scenario and visual treatment remain sufficiently stable.

### 3. Multiple images of the same character in the same scenario

- Generate a set of images for one character in a fixed scenario, varying framing, pose, expression, or camera direction as defined by the evaluation panel.
- Compare identity anchors and scenario details across outputs; record drift and continuity failures.
- Use the results to decide whether prompt changes, reference conditioning, or a character-specific adapter/model is needed.

**Gate:** a held-out prompt panel demonstrates acceptable character and scenario continuity, with failures documented.

### 4. Audio training and generation

- Prepare approved, rights-documented voice references linked to the same character ID.
- Establish a voice baseline and evaluate speaker identity, intelligibility, pronunciation, and requested emotion or delivery.
- Train or adapt a local audio model only if baseline results justify it and the hardware supports the workflow.

**Gate:** generated speech is reviewable against a held-out set of lines and voice identity anchors.

### 5. First video draft

- Combine the approved character, scenario, image continuity, and audio workflow into a short first draft.
- Start with a small shot plan and evaluate identity drift, scene continuity, temporal artifacts, audio sync, and editability.
- Evaluate [Wan 2.1 in Diffusers](https://huggingface.co/docs/diffusers/en/using-diffusers/text-img2vid) as one possible video model, alongside alternatives. The official Diffusers examples document higher VRAM requirements than this 8 GB GPU provides: about 11 GB for Wan 2.1 T2V 1.3B in Diffusers v0.33, and about 13 GB for the 14B example with group offloading. Treat local execution as unconfirmed unless a supported low-memory configuration is measured successfully.
- Select one or more local video/audio/image models based on measured capability; keep a record of each model and handoff. If the available local hardware cannot run the chosen video path, record that constraint and revisit a smaller model or hardware option.

**Gate:** a complete draft exists and its limitations and next improvements are recorded.

## Shared experiment practice

For every stage, keep prompts, character/profile revisions, scenario records, references, model IDs and immutable revisions, settings, seeds where supported, software versions, hardware use, outputs, and review notes together. Split source material by original image session or recording before making crops or derived media. Keep held-out evaluation material fixed and separate from training. Review outputs side by side; automated similarity measures are supporting evidence, not a replacement for checking the required identity and scene anchors.

The workbench manages profiles, manifests, experiment records, and comparisons. Stage-specific backends handle model loading, inference, training, and task-specific evaluation. The first implementation milestone is Stage 1's repeatable local image baseline, not a full end-to-end video system.
