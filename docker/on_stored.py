"""Orthanc OnStoredInstance hook for the local DICOM Defender Lab.

Runs strictly inside the local Docker container. Supports two modes via
the LAB_MODE environment variable:
  - safe   (default): allow-list validation + shell=False argument list
  - unsafe          : educational reproduction of an unquoted sh -c sink
                      using harmless local marker strings
"""

import datetime
import json
import os
import re
import subprocess
from pathlib import Path

import orthanc

LOG_DIR = Path("/tmp/orthanc_lab")
ACCESS_LOG = LOG_DIR / "access.log"
NOTIFY_LOG = LOG_DIR / "notify.log"
NOTIFY_SCRIPT = "/etc/orthanc/notify.sh"

SAFE_CLINIC_RE = re.compile(r"^[A-Za-z0-9._ -]{1,64}$")


def _ensure_logs():
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    ACCESS_LOG.touch(exist_ok=True)
    NOTIFY_LOG.touch(exist_ok=True)


def _now() -> str:
    return datetime.datetime.now().strftime("%H:%M:%S")


def _append(path: Path, line: str):
    _ensure_logs()
    with path.open("a", encoding="utf-8") as f:
        f.write(f"{_now()} | {line}\n")


def on_stored_instance(dicom, instance_id):
    _ensure_logs()
    mode = os.environ.get("LAB_MODE", "safe").strip().lower()
    enable_allowlist = os.environ.get("ENABLE_ALLOWLIST", "true").strip().lower() == "true"

    tags = json.loads(orthanc.RestApiGet(f"/instances/{instance_id}/simplified-tags"))
    meta = json.loads(orthanc.RestApiGet(f"/instances/{instance_id}/metadata?expand"))

    patient = str(tags.get("PatientName", ""))
    record_id = str(tags.get("PatientID", ""))
    institution = str(tags.get("InstitutionName", ""))
    study = str(tags.get("StudyDescription", ""))
    calling_ae = str(meta.get("RemoteAET", "unknown"))
    remote_ip = str(meta.get("RemoteIP", "unknown"))

    _append(
        ACCESS_LOG,
        f"C-STORE    from={remote_ip} calling_ae={calling_ae} "
        f"id={record_id} institution={institution!r} mode={mode}",
    )
    _append(
        NOTIFY_LOG,
        f"STORED patient=[{patient}] study=[{study}] id=[{record_id}]",
    )

    if mode == "unsafe":
        # UNSAFE SINK (for controlled loopback demo only):
        # InstitutionName is interpolated directly into a shell command string.
        cmd = f"{NOTIFY_SCRIPT} {institution} {record_id}"
        subprocess.run(cmd, shell=True)
        return

    # SAFE MODE (default): Layer 1 (allow-list) + Layer 2 (shell=False)
    if enable_allowlist and not SAFE_CLINIC_RE.match(institution):
        _append(
            ACCESS_LOG,
            f"ALERT      REJECTED invalid InstitutionName from={remote_ip} "
            f"calling_ae={calling_ae} id={record_id}",
        )
        _append(
            NOTIFY_LOG,
            f"REJECTED invalid InstitutionName for id=[{record_id}]",
        )
        return

    subprocess.run([NOTIFY_SCRIPT, institution, record_id], shell=False)


_ensure_logs()
orthanc.RegisterOnStoredInstanceCallback(on_stored_instance)
orthanc.LogWarning(
    f"DICOM Defender Lab hook loaded (LAB_MODE={os.environ.get('LAB_MODE', 'safe')})"
)
