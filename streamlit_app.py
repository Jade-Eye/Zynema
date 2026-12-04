from __future__ import annotations

import json
import os
from datetime import datetime
from pathlib import Path

import pandas as pd
import streamlit as st

from zynema_workbench.app_core import (
    DATA_ROOT,
    STAGES,
    add_experiment,
    ensure_data_root,
    kaggle_command,
    kaggle_version,
    load_experiments,
    local_hardware,
    output_folder,
    quota_rows,
    safe_kernel_slug,
    validate_kernel_package,
)


st.set_page_config(page_title="Zynema workbench", page_icon=":material/movie:", layout="wide")
ensure_data_root()

with st.sidebar:
    st.title("Zynema")
    st.caption("Personal model research workbench")
    page = st.radio(
        "Workspace",
        ["Overview", "Experiments", "Datasets", "Kaggle compute", "Local qualification", "Workflow"],
        label_visibility="collapsed",
    )
    st.divider()
    st.caption("Personal research only · models must pass local hardware review before acceptance")


def credential_folder() -> str:
    """Keep the path in the active UI session; never write credentials into project data."""
    default = os.environ.get("KAGGLE_CONFIG_DIR", r"C:\SecData")
    return st.text_input(
        "Credential folder",
        value=st.session_state.get("credential_folder", default),
        key="credential_folder",
        help="Used only as KAGGLE_CONFIG_DIR for this CLI action. Key files are not copied or displayed.",
    )


def render_overview() -> None:
    st.title("Model workbench")
    st.write("Build and compare personal-use models in stages. Train on Kaggle when useful, then qualify every candidate on this PC.")
    experiments = load_experiments()
    hardware = local_hardware()
    default_credentials = os.environ.get("KAGGLE_CONFIG_DIR", r"C:\SecData")
    has_kaggle, version = kaggle_version(default_credentials)

    with st.container(horizontal=True):
        st.metric("Experiments", len(experiments), border=True)
        st.metric("Kaggle CLI", "Ready" if has_kaggle else "Setup needed", border=True)
        st.metric("Local GPU", "Detected" if hardware["NVIDIA GPU"] != "Not detected" else "Not detected", border=True)

    a, b = st.columns(2)
    with a, st.container(border=True):
        st.subheader("Local machine")
        for label, value in hardware.items():
            st.write(f"**{label}:** {value}")
    with b, st.container(border=True):
        st.subheader("Kaggle connection")
        if has_kaggle:
            st.success(version)
            st.write("Credential files stay in their configured folder. Zynema supplies the folder path to the Kaggle command only when you request an action.")
        else:
            st.warning(version)
            st.write("Install the project dependencies, then return here to check quota and job status.")
        st.caption(f"Experiment records and downloaded outputs are stored under `{DATA_ROOT}`.")

    st.subheader("Five training stages")
    with st.container(horizontal=True):
        for index, stage in enumerate(STAGES, 1):
            st.metric(f"Stage {index}", stage.split("·", 1)[1].strip(), border=True)


def render_experiments() -> None:
    st.title("Experiments")
    st.write("Keep the model, task, data revision, settings, and review outcome together for each run.")
    with st.form("new_experiment", border=True):
        st.subheader("Plan an experiment")
        name = st.text_input("Experiment name", placeholder="Stage 1 image baseline")
        col1, col2 = st.columns(2)
        with col1:
            stage = st.selectbox("Stage", STAGES)
            backend = st.selectbox("Compute", ["Kaggle GPU", "Kaggle TPU", "This PC", "Compare local and Kaggle"])
        with col2:
            model = st.text_input("Base model or model family", placeholder="Choose a model before scheduling training")
            data_manifest = st.text_input("Dataset or evaluation manifest", placeholder="Optional local path or revision")
        notes = st.text_area("Goal and evaluation notes", placeholder="What should improve, and how will you review it?")
        submitted = st.form_submit_button("Save experiment", type="primary")
    if submitted:
        if not name.strip():
            st.error("Add an experiment name.")
        else:
            record = add_experiment(name, stage, model, backend, notes)
            record["dataset_manifest"] = data_manifest.strip()
            path = DATA_ROOT / "experiments" / f"{record['id']}.json"
            path.write_text(json.dumps(record, indent=2), encoding="utf-8")
            items = load_experiments()
            items[0] = record
            (DATA_ROOT / "experiments.json").write_text(json.dumps(items, indent=2), encoding="utf-8")
            st.success(f"Saved experiment {record['id']}.")

    items = load_experiments()
    st.subheader("Saved experiments")
    if not items:
        st.info("Your experiment list is empty. Create the first record above.")
        return
    rows = [{"ID": x.get("id"), "Name": x.get("name"), "Stage": x.get("stage"), "Compute": x.get("backend"), "Status": x.get("status"), "Created": x.get("created_at")} for x in items]
    st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
    selected = st.selectbox("Record details", [x["id"] for x in items], format_func=lambda key: next((x.get("name", key) for x in items if x["id"] == key), key))
    record = next(x for x in items if x["id"] == selected)
    st.json(record)


def render_kaggle() -> None:
    st.title("Kaggle compute")
    st.write("Check remaining accelerator time and inspect notebook runs. Every remote action is started manually.")
    folder = credential_folder()
    installed, version = kaggle_version(folder)
    if installed:
        st.success(version)
    else:
        st.error(version)
        return

    with st.container(border=True):
        st.subheader("Weekly accelerator quota")
        st.caption("Quota values come from Kaggle’s CLI response and may change while a session is running.")
        if st.button("Refresh quota", type="primary"):
            code, output = kaggle_command(["quota", "-v"], folder, timeout=45)
            st.session_state["quota_result"] = {"code": code, "output": output}
        result = st.session_state.get("quota_result")
        if result:
            if result["code"] == 0:
                rows = quota_rows(result["output"])
                if rows:
                    st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
                else:
                    st.code(result["output"] or "Kaggle returned no quota rows.")
            else:
                st.error(result["output"] or "Could not read quota. Check Kaggle CLI authentication.")
        else:
            st.info("Select Refresh quota to query your account.")

    with st.container(border=True):
        st.subheader("Notebook run status")
        slug = st.text_input("Kaggle notebook", placeholder="account/notebook-slug")
        if st.button("Check run status", key="check_kernel"):
            if not safe_kernel_slug(slug):
                st.error("Enter a notebook as account/notebook-slug.")
            else:
                code, output = kaggle_command(["kernels", "status", slug.strip()], folder, timeout=45)
                if code == 0:
                    st.info(output or "Kaggle returned no status text.")
                else:
                    st.error(output or "Could not check notebook status.")
        st.caption("Kaggle can queue accelerator sessions. A queued status is a wait state, not a failed run.")

    with st.container(border=True):
        st.subheader("Launch a prepared training notebook")
        st.write("Point to a private Kaggle kernel package that contains its training code and `kernel-metadata.json`.")
        package_path = st.text_input("Local kernel package folder", placeholder=r"C:\AI_Projects\Zynema\kaggle_jobs\stage1")
        if st.button("Check package", key="check_package"):
            folder_path, metadata, errors = validate_kernel_package(package_path, folder)
            st.session_state["kernel_package_check"] = {
                "path": str(folder_path) if folder_path else "",
                "metadata": metadata,
                "errors": errors,
            }
        checked = st.session_state.get("kernel_package_check")
        package_key = str(Path(package_path).expanduser().resolve()) if package_path.strip() else ""
        if checked and checked.get("path") == package_key:
            if checked["errors"]:
                for message in checked["errors"]:
                    st.error(message)
            elif checked["metadata"]:
                meta = checked["metadata"]
                st.success(f"Ready: {meta['title']} ({meta['id']})")
                st.caption(f"GPU: {bool(meta.get('enable_gpu'))} · TPU: {bool(meta.get('enable_tpu'))} · Private kernel")
                if st.button("Push and run on Kaggle", type="primary", key="push_kernel"):
                    current_path, current_metadata, current_errors = validate_kernel_package(package_path, folder)
                    if current_errors or not current_path or not current_metadata:
                        st.error("Package validation changed. Check it again before launching.")
                    else:
                        code, output = kaggle_command(["kernels", "push", "-p", str(current_path)], folder, timeout=180)
                        if code == 0:
                            st.success("Notebook submitted to Kaggle. Check its status above; it may wait in the accelerator queue.")
                        else:
                            st.error("Kaggle did not accept the notebook package.")
                        if output:
                            st.code(output)
        st.caption("Launching uploads and runs your package. Review its code and metadata first; accelerator time counts against your Kaggle quota.")

    with st.container(border=True):
        st.subheader("Save notebook outputs locally")
        st.write("Download artifacts and logs after a run finishes so they remain available for offline review.")
        if st.button("Download outputs", key="download_outputs"):
            if not safe_kernel_slug(slug):
                st.error("Enter a notebook as account/notebook-slug first.")
            else:
                destination = output_folder(slug)
                code, output = kaggle_command(["kernels", "output", slug.strip(), "-p", str(destination)], folder, timeout=300)
                if code == 0:
                    st.success(f"Saved output to {destination}")
                    if output:
                        st.code(output)
                else:
                    st.error(output or "Could not download notebook outputs.")


def render_datasets() -> None:
    st.title("Datasets")
    st.write("Track external sources separately from the media stored on this PC.")
    catalog_path = Path(__file__).parent / "datasets" / "catalog.json"
    try:
        catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
        datasets = catalog.get("datasets", [])
    except (OSError, json.JSONDecodeError):
        datasets = []
    if not datasets:
        st.info("No external datasets are registered yet.")
        return
    for item in datasets:
        with st.container(border=True):
            st.subheader(item["name"])
            st.caption(f"{item['provider']} · Stage {item['project_stage']} · {item['status'].replace('_', ' ')}")
            cols = st.columns(3)
            cols[0].metric("Images", f"{item['contents']['image_count']:,}")
            cols[1].metric("Resolution", item["contents"]["image_resolution"])
            local_copy = "Downloaded" if item["downloaded"] else "Not downloaded"
            if item.get("local_archive_size_bytes"):
                local_copy += f" · {item['local_archive_size_bytes'] / 1_000_000_000:.1f} GB"
            cols[2].metric("Local copy", local_copy)
            if item.get("local_path"):
                st.write(f"**Local archive:** `{item['local_path']}`")
                if not item.get("archive_contents_verified", True):
                    st.caption("Recorded from the folder listing; archive contents have not been opened or validated.")
            st.write(f"**Kaggle ID:** `{item['kaggle_slug']}`")
            st.write(f"**License shown on Kaggle:** {item['license']}")
            st.write("**Metadata:** prompts, source model, and seed in `SFHQ_T2I_dataset.csv`.")
            st.write("**Planned use:** " + "; ".join(item["intended_use"]))
            for limit in item["limitations"]:
                st.caption(f"• {limit}")
            st.link_button("Open dataset on Kaggle", item["url"])
    st.info("This entry records the source only. No images or metadata were downloaded into the project.")


def render_local() -> None:
    st.title("Local qualification")
    st.write("A Kaggle result is only a candidate until it runs and meets its quality target on your own machine.")
    hardware = local_hardware()
    for label, value in hardware.items():
        st.write(f"**{label}:** {value}")
    st.subheader("Candidate review checklist")
    checks = [
        "Artifact and base-model revisions are recorded",
        "Required files and checksums are saved locally",
        "Inference succeeds on the local GPU without cloud access",
        "Peak VRAM and generation time are recorded",
        "Held-out quality panel passes the stage gate",
        "Failure cases and known limits are documented",
    ]
    for check in checks:
        st.checkbox(check, key=f"local_gate_{check}")
    st.info("This checklist is a review aid. It does not mark an experiment as accepted yet.")


def render_workflow() -> None:
    st.title("Development workflow")
    st.write("The app preserves a record at each stage and keeps remote compute separate from local acceptance.")
    for index, title in enumerate(STAGES, 1):
        with st.container(border=True):
            st.subheader(f"{index}. {title.split('·', 1)[1].strip()}")
            details = [
                "Create a character profile and prompt baseline, then compare an unadapted model before deciding whether training is needed.",
                "Hold the scene and visual treatment steady while changing character identity.",
                "Use a fixed held-out prompt panel to measure identity and scenario drift.",
                "Record voice rights and references; evaluate speaker identity, intelligibility, and delivery.",
                "Build a short shot plan and qualify the full image, audio, and video handoff locally.",
            ]
            st.write(details[index - 1])
    st.warning("Model-specific training is intentionally not launched yet: choose one task, base model, dataset format, and evaluation gate before spending Kaggle accelerator time.")


if page == "Overview":
    render_overview()
elif page == "Experiments":
    render_experiments()
elif page == "Kaggle compute":
    render_kaggle()
elif page == "Datasets":
    render_datasets()
elif page == "Local qualification":
    render_local()
else:
    render_workflow()
