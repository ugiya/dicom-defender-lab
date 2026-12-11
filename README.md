# DICOM Defender Lab

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/ugiya/dicom-defender-lab/blob/main/dicom_defender_lab.ipynb)

A hands-on, **100% offline** interactive lab for learning defensive security fundamentals through a realistic medical-imaging (DICOM / PACS) scenario.

Built for learners who want to understand **why** injection and argument-parsing flaws happen—and how to test, verify, and harden unfamiliar protocols calmly from first principles—using harmless local markers instead of offensive payloads.

---

## What You Will Practice

1. **Source → Trigger → Sink:** See the exact line where untrusted **data** crosses into **commands or options** (`shell=True` vs. `shell=False`).
2. **Inside an Unfamiliar Format (DICOM):** Generate and inspect a real minimal DICOM Part 10 (`.dcm`) file in pure Python—seeing labelled metadata tags like `(0008,0080) InstitutionName` alongside pixel data.
3. **Positive Controls & Clean Experiments:** Prove your logging/monitoring sensor detects a normal baseline event before trusting *"nothing happened"*, and test one variable at a time.
4. **Fixing the Sink & Defense-in-Depth:** Compare boundary allow-lists against eliminating shell evaluation altogether, with an interactive toggle to test each layer independently.
5. **Wildcards as a Sink (Argument Injection):** Observe how the shell expands `*` before a command starts (`ls *` vs. `ls -- *`, `ls ./*`, and explicit folder paths).

---

## Quick Start

The lab uses **Python's standard library only**—no third-party packages required.

### Option 1: Open in Google Colab (Zero Setup)
Click the **Open in Colab** badge at the top of this page and run the cells top to bottom (**Shift + Enter**).

### Option 2: Run Locally with `uv`
```sh
git clone https://github.com/ugiya/dicom-defender-lab.git
cd dicom-defender-lab
uvx --from jupyterlab jupyter lab dicom_defender_lab.ipynb
```

### Option 3: Open in VS Code / Cursor / Jupyter
Clone the repo and open `dicom_defender_lab.ipynb` directly in your editor or local Jupyter server (Python 3.10+ on macOS or Linux).

---

## Repository Contents

- [`dicom_defender_lab.ipynb`](dicom_defender_lab.ipynb) — Interactive notebook with 5 self-contained local labs and live experiments.
- [`docs/DEFENSIVE_GUIDE.md`](docs/DEFENSIVE_GUIDE.md) — Step-by-step defensive walkthrough (shell + conceptual version of the lab).
- [`docs/CONCEPT_REFERENCE.md`](docs/CONCEPT_REFERENCE.md) — Six core mental models for defensive assessments (standards vs. libraries vs. products, reading CVEs, triggers vs. sinks, learning unfamiliar formats, positive controls, and shell globbing).

---

## Scope & Safety

Every exercise in this repository is strictly defensive and educational. All examples run offline inside an isolated temporary directory using harmless marker strings and benign local commands (`echo`, `ls`, local log files).

## License

[MIT](LICENSE)
