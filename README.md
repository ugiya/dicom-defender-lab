# DICOM Defender Lab

Two hands-on, **100% offline** interactive labs for learning defensive security fundamentals through a medical-imaging (DICOM / PACS) scenario.

Built for learners who want to understand **why** injection and argument-parsing flaws happen—and how to test, verify, and harden unfamiliar protocols calmly from first principles—using harmless local markers instead of offensive payloads.

| Lab | Focus | Launch in Colab |
|---|---|---|
| **Lab 1:** [`dicom_defender_lab.ipynb`](dicom_defender_lab.ipynb) | **Fundamentals (zero installs):** Source → Trigger → Sink, real `.dcm` file anatomy, positive controls, defense-in-depth, and wildcard argument injection (`ls *` vs. `ls -- *`) | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/ugiya/dicom-defender-lab/blob/main/dicom_defender_lab.ipynb) |
| **Lab 2:** [`02_dicom_network_lab.ipynb`](02_dicom_network_lab.ipynb) | **Live Loopback DICOM (`127.0.0.1`):** Real DICOM server (SCP) & client (SCU) with `pynetdicom` — `C-ECHO` AE-title checks, library banners, `C-FIND` refusal, `C-STORE` over TCP, live hook hardening, and access-log auditing | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/ugiya/dicom-defender-lab/blob/main/02_dicom_network_lab.ipynb) |

---

## Suggested Learning Path

1. **Start with Lab 1 ([`dicom_defender_lab.ipynb`](dicom_defender_lab.ipynb))** — Pure Python standard library (zero setup). Focuses on the core mental models: separating **data** from **commands/options**, inspecting a real minimal `.dcm` binary file, proving sensors work with positive controls, and understanding shell `*` expansion.
2. **Continue with Lab 2 ([`02_dicom_network_lab.ipynb`](02_dicom_network_lab.ipynb))** — Runs a real local DICOM SCP in a background thread on `127.0.0.1` so you can practice `C-ECHO`, `C-FIND` vs. `C-STORE`, real TCP uploads to an `EVT_C_STORE` receive hook, defense-in-depth verification, and defender audit logging.

---

## Quick Start

### Option 1: Open in Google Colab (Zero Local Setup)
Click either **Open in Colab** badge in the table above and run cells top to bottom (**Shift + Enter**). Lab 2 automatically installs `pynetdicom` and `pydicom` inside the Colab runtime.

### Option 2: Run Locally with `uv`
```sh
git clone https://github.com/ugiya/dicom-defender-lab.git
cd dicom-defender-lab

# Lab 1 (standard library only):
uvx --from jupyterlab jupyter lab dicom_defender_lab.ipynb

# Lab 2 (live local DICOM SCP & SCU over 127.0.0.1):
uvx --from jupyterlab --with pynetdicom --with pydicom jupyter lab 02_dicom_network_lab.ipynb
```

### Option 3: Open in VS Code / Cursor / Jupyter
Clone the repo and open either notebook directly in your editor (Python 3.10+ on macOS or Linux).

---

## Repository Contents

- [`dicom_defender_lab.ipynb`](dicom_defender_lab.ipynb) — **Lab 1:** Zero-dependency fundamentals notebook (Source → Sink, minimal `.dcm` builder/dumper, positive controls, safe argument passing, wildcard globbing).
- [`02_dicom_network_lab.ipynb`](02_dicom_network_lab.ipynb) — **Lab 2:** Live loopback (`127.0.0.1`) DICOM SCP/SCU lab (`C-ECHO`, AE titles, `C-FIND` refusal, `C-STORE` receive hook hardening, defender access log).
- [`docs/DEFENSIVE_GUIDE.md`](docs/DEFENSIVE_GUIDE.md) — Step-by-step defensive reading & shell walkthrough.
- [`docs/CONCEPT_REFERENCE.md`](docs/CONCEPT_REFERENCE.md) — Six core mental models for defending unfamiliar services.

---

## Scope & Safety

Every exercise in this repository is strictly defensive and educational. All labs run offline inside an isolated temporary directory (and strictly on `127.0.0.1` loopback for Lab 2) using harmless marker strings and benign local commands.

## License

[MIT](LICENSE)
