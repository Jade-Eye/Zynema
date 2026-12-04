# Experiments

Each experiment gets its own folder and a checked-in `experiment.yaml`. Keep the base model revision, dataset manifest, seed, adapter settings, and evaluation plan fixed in that file. Run outputs belong in `runs/<experiment_id>/<run_id>/`, not in the experiment definition.

Create metadata with `zynema new-experiment <name> --task character_image`, edit the placeholder model ID and dataset path, then run `zynema validate-experiment experiments/<name>/experiment.yaml`. Training launchers will be added with the first selected model backend.
