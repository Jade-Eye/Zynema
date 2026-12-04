# Zynema personal model workbench

Zynema is a local control panel for researching the models behind a personal AI video workflow. Kaggle can provide temporary training compute; every model candidate must be downloaded and qualified on the target local machine before it is accepted. This project is for personal, non-commercial use.

## Start the workbench

From PowerShell in this folder:

```powershell
.venv\Scripts\Activate.ps1
python -m pip install -e .
streamlit run streamlit_app.py
```

The app opens locally. The existing `.venv` is retained. PyTorch and model-specific libraries are installed only after choosing a concrete task and checking Windows and 8 GB GPU fit.

## Kaggle access

The Kaggle compute page can query weekly quota, inspect a notebook's current status, upload and run a prepared private kernel package, and download notebook outputs. A package must include `kernel-metadata.json` and its own training code. Before upload, Zynema checks that the kernel is private, the code file exists, and common credential filenames or token patterns are absent. Review the package yourself before submitting it; automated checks cannot guarantee that code contains no sensitive material.

For Kaggle access, use the Kaggle CLI's supported token file in a separate credentials folder. Zynema defaults to `C:\SecData` and passes that folder as `KAGGLE_CONFIG_DIR` only for the requested CLI command. It does not copy credentials into the project or save their values. The Kaggle CLI recognizes its supported `kaggle.json` or `access_token` file formats in that folder.

No Kaggle job is launched automatically. A queued notebook is shown as waiting; refresh its status when needed. Save outputs locally for offline review. Kaggle is temporary compute, not an always-on serving host.

## Five-stage workflow

1. Create a character and prompt baseline, then generate the first character-in-scenario images.
2. Compare multiple characters in the same scenario.
3. Check continuity across multiple images of the same character and scenario.
4. Train or adapt audio models and generate speech.
5. Assemble and review a first video draft.

Different model families can serve each stage. Start with pretrained models and small adaptations such as LoRA when they make sense; record model and dataset revisions, prompts, settings, seeds, hardware, outputs, and review results. Full foundation-model training is outside the local GPU's practical scope.

## Local data and privacy

Experiment records and downloaded Kaggle outputs live under `workspace/` by default. Set `ZYNEMA_DATA_DIR` before launching the app to place them on another local drive. Keep credentials outside this folder. The app currently records experiments and helps with Kaggle account/run operations; the specific trainer is selected after choosing the first model, dataset format, and evaluation gate.

## Local qualification

The intended target is Windows, Python 3.12, and an NVIDIA RTX 5060 Laptop GPU with 8 GB VRAM. Check actual driver visibility and free VRAM, install only task-appropriate runtimes, and measure generation time and memory before accepting a model. A Kaggle success alone does not establish local compatibility.
