# DICOM Defender Lab

Hands-on, **100% offline** interactive labs for learning defensive security fundamentals through a medical-imaging (DICOM / PACS) scenario.

Built for learners who want to understand **why** injection and argument-parsing flaws happen—and how to test, verify, and harden unfamiliar protocols calmly from first principles—using harmless local markers instead of offensive payloads.

| Lab | Environment | Focus | Launch |
|---|---|---|---|
| **Lab 1:** [`dicom_defender_lab.ipynb`](dicom_defender_lab.ipynb) | Python stdlib only (zero installs) | **Fundamentals:** Source → Trigger → Sink, real `.dcm` file anatomy, positive controls, defense-in-depth, and wildcard argument injection (`ls *` vs. `ls -- *`) | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/ugiya/dicom-defender-lab/blob/main/dicom_defender_lab.ipynb) |
| **Lab 2:** [`02_dicom_network_lab.ipynb`](02_dicom_network_lab.ipynb) | Python + `pynetdicom` (`127.0.0.1`) | **Live Loopback DICOM:** Real DICOM server (SCP) & client (SCU) — `C-ECHO` AE-title checks, library banners, `C-FIND` refusal, `C-STORE` over TCP, live hook hardening, and access-log auditing | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/ugiya/dicom-defender-lab/blob/main/02_dicom_network_lab.ipynb) |
| **Lab 3 (Optional):** [`03_orthanc_docker_lab.ipynb`](03_orthanc_docker_lab.ipynb) + [`docker/`](docker/) | Local Docker (`127.0.0.1:4242` & `8042`) | **Real Orthanc PACS:** See the real `OFFIS_DCMTK_*` banner vs. the actual non-root `Orthanc` process (`ps aux`), read `orthanc.json`, test `OnStoredInstance` over TCP `C-STORE`, and verify `LAB_MODE=safe` | Local Docker (see [Quick Start](#option-3-optional-lab-3--real-orthanc-in-docker-local-only)) |

---

## Suggested Learning Path

1. **Start with Lab 1 ([`dicom_defender_lab.ipynb`](dicom_defender_lab.ipynb))** — Pure Python standard library (zero setup). Focuses on the core mental models: separating **data** from **commands/options**, inspecting a real minimal `.dcm` binary file, proving sensors work with positive controls, and understanding shell `*` expansion.
2. **Continue with Lab 2 ([`02_dicom_network_lab.ipynb`](02_dicom_network_lab.ipynb))** — Runs a real local DICOM SCP in a background thread on `127.0.0.1` so you can practice `C-ECHO`, `C-FIND` vs. `C-STORE`, real TCP uploads to an `EVT_C_STORE` receive hook, defense-in-depth verification, and defender audit logging.
3. **Optional Lab 3 ([`03_orthanc_docker_lab.ipynb`](03_orthanc_docker_lab.ipynb))** — Runs a real **Orthanc** PACS server in Docker (multi-arch `amd64` + `arm64`, bound strictly to `127.0.0.1`) to practice the full **Defender's Evidence Ladder**: banner (`OFFIS_DCMTK_*`) → running process (`Orthanc` as non-root `orthanc`) → config (`orthanc.json`) → hook (`on_stored.py`) → before/after hardening verification.

---

## Quick Start

### Option 1: Open Labs 1 & 2 in Google Colab (Zero Local Setup)
Click either **Open in Colab** badge in the table above and run cells top to bottom (**Shift + Enter**). Lab 2 automatically installs `pynetdicom` and `pydicom` inside the Colab runtime.

### Option 2: Run Labs 1 & 2 Locally with `uv`
```sh
git clone https://github.com/ugiya/dicom-defender-lab.git
cd dicom-defender-lab

# Lab 1 (standard library only):
uvx --from jupyterlab jupyter lab dicom_defender_lab.ipynb

# Lab 2 (live local DICOM SCP & SCU over 127.0.0.1):
uvx --from jupyterlab --with pynetdicom --with pydicom jupyter lab 02_dicom_network_lab.ipynb
```

### Option 3: Optional Lab 3 — Real Orthanc in Docker (Local Only)
Requires Docker Desktop / Docker Engine running locally. Both ports (`4242` DICOM and `8042` Orthanc web UI) bind strictly to `127.0.0.1`.

```sh
git clone https://github.com/ugiya/dicom-defender-lab.git
cd dicom-defender-lab

# Open Lab 3 notebook (starts, tests, hardens, and stops the Orthanc container for you):
uvx --from jupyterlab --with pynetdicom --with pydicom jupyter lab 03_orthanc_docker_lab.ipynb
```

Or run the container manually from [`docker/`](docker/) (defaults to hardened `LAB_MODE=safe`—see [`docker/README.md`](docker/README.md) for all commands):
```sh
cd docker
docker compose up -d            # safe mode (default)
docker exec clinic-orthanc-lab ps aux
docker compose down
```

### Option 4: Open in VS Code / Cursor / Jupyter
Clone the repo and open any notebook directly in your editor (Python 3.10+ on macOS or Linux).

---

## Repository Contents

- [`dicom_defender_lab.ipynb`](dicom_defender_lab.ipynb) — **Lab 1:** Zero-dependency fundamentals notebook.
- [`02_dicom_network_lab.ipynb`](02_dicom_network_lab.ipynb) — **Lab 2:** Live loopback (`127.0.0.1`) DICOM SCP/SCU notebook (`pynetdicom`).
- [`03_orthanc_docker_lab.ipynb`](03_orthanc_docker_lab.ipynb) — **Lab 3 (Optional):** Real Orthanc Docker PACS evidence-ladder & hardening notebook.
- [`docker/`](docker/) — Optional Orthanc Docker Compose setup ([`docker-compose.yml`](docker/docker-compose.yml), [`orthanc.json`](docker/orthanc.json), [`on_stored.py`](docker/on_stored.py), [`notify.sh`](docker/notify.sh), [`README.md`](docker/README.md)).
- [`docs/DEFENSIVE_GUIDE.md`](docs/DEFENSIVE_GUIDE.md) — Step-by-step defensive reading & shell walkthrough.
- [`docs/CONCEPT_REFERENCE.md`](docs/CONCEPT_REFERENCE.md) — Six core mental models for defending unfamiliar services.

---

## Motivation & Attribution

This lab was created as a **spoiler-free defensive companion** inspired by the TryHackMe Advent of Cyber Side Quest room **[SQ3: Doctors Orders](https://tryhackme.com/room/sq3-doctors-orders-4dtbmvsp)**:

> **SQ3: Doctors Orders**  
> *Help Sheriff Hashley find out what's wrong with Dr. Will.*

Rather than providing a CTF walkthrough or flags, these notebooks isolate the underlying defensive concepts raised by that scenario—how to reason about an unfamiliar protocol (DICOM / Orthanc), distinguish **sources**, **triggers**, and **sinks**, validate monitoring with positive controls, and verify fixes safely offline.

---

## Scope & Safety

Every exercise in this repository is strictly defensive and educational. All labs run offline inside an isolated temporary directory (and strictly on `127.0.0.1` loopback for Labs 2 & 3) using harmless marker strings and benign local commands. The Docker Orthanc service runs as the non-root `orthanc` user and defaults to `LAB_MODE=safe`.

## License

[MIT](LICENSE)
