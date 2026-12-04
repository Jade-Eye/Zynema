# First image milestone: character and scenario baseline

## Goal

The first milestone is to define a character and reusable prompting approach, then generate a reviewable image of that character in a defined scenario. This establishes a baseline before deciding whether a trained character adapter is necessary. The broader image sequence is: (1) first character/scenario image, (2) multiple characters in the same scenario, and (3) multiple images of the same character in the same scenario to evaluate continuity. See [the development roadmap](development-roadmap.md) for the stage gates.

The image baseline is the first step in a local multi-model workflow. Different models may be used for image generation, character adaptation, audio, and video. Audio follows the image stages, and the first video draft follows audio. Keep each model's role explicit in experiment records.

## Character identity contract

Before training, record the character's invariant visual anchors in `visual_identity.identity_anchors` and attach reference assets in `visual_identity.reference_assets`. Anchors should describe visible, checkable traits such as face proportions, eye shape/color, hair, skin tone, body silhouette, palette, and distinctive marks. Mark which traits must survive transformation variants in each variant's `preserved_anchors`.

Each generated sample adds a state request. In the first evaluation set, state fields are expression, pose, camera angle, and lighting. A state may change the requested expression or viewpoint; it must not silently redefine the character's identity anchors. Keep the chosen vibe/style fixed throughout a comparison so identity consistency is the main variable.

## Evaluation set

Create a fixed prompt panel for one character that covers:

- At least five expressions, including neutral, happy, sad, angry, and surprised.
- Front, three-quarter, profile, and low/high camera viewpoints.
- Standing, seated, walking/action, and close portrait framing.
- Several prompt combinations that were not present in the training data.

Do not render the full cross-product unless data and compute make it practical. Use a balanced panel that varies one major factor at a time, plus a few combined changes. Store prompt text, reference IDs, requested state, seed, and generation settings in the evaluation manifest. Keep this panel fixed for base-model and adapted-model comparisons.

Split source material by original image session/source before creating crops or augmented copies. Keep evaluation references and prompts held out from training. Do not put near-duplicate frames in different splits.

## Review rubric

Review outputs side by side against the canonical reference. Score each dimension from 1 (fails) to 5 (strong):

| Dimension | What to check |
| --- | --- |
| Identity retention | Face, hair, body silhouette, palette, and distinctive marks match the profile. |
| Requested variation | Expression, pose, and camera angle match the requested state. |
| Image quality | Anatomy, face, hands, and composition are usable for the intended style. |
| Style control | The selected vibe stays stable across the panel. |

Record per-image scores and failure notes, not only an average. Mark an image as an identity failure if any explicitly required anchor is missing or materially changed. Compare the unadapted base model and each adapter with identical references, prompts, and settings wherever supported.

Initial acceptance is a review decision: the adapted model should retain all marked identity anchors throughout the held-out panel while correctly changing the requested expression, pose, and view. Add numeric score thresholds after reviewing the first baseline, so thresholds reflect the actual character and intended style rather than arbitrary defaults. Automated face/image similarity can be added as supporting evidence after a backend is chosen; it does not replace the anchor review.

## Run record

Every comparison should record:

- Character profile revision and reference asset IDs.
- Base model and immutable model revision; adapter/config revision if applicable.
- Dataset manifest revision and split assignment.
- Prompt panel revision, seeds, generation settings, and software versions.
- Peak VRAM, generation time, per-image rubric, and failure notes.

## Later stage: voice consistency on the same character

Use `character_id` to connect approved speech recordings and generated dialogue to this character profile. `voice_identity.identity_anchors` captures stable traits such as timbre, accent, pitch range, cadence, and pronunciation. Each utterance may vary in emotion and delivery while those voice anchors remain recognizable.

Evaluate a held-out set of short lines with varied emotion and delivery. Review speaker consistency, intelligibility, pronunciation, and requested emotion side by side against approved voice references. Keep the character ID and voice profile revision in every audio record so image and voice evaluations refer to the same character. Do not require a voice trainer until the image target and model family are settled.
