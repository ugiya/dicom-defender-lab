# Lab 3 (Optional): Real Orthanc PACS in Docker (`127.0.0.1`)

This optional local Docker setup runs a real **Orthanc** medical imaging server (`orthancteam/orthanc:25.12.0`, multi-arch `amd64` + `arm64`), bound **strictly to `127.0.0.1`** (never exposed on your local network).

Use it together with [`../03_orthanc_docker_lab.ipynb`](../03_orthanc_docker_lab.ipynb) to practice the **Defender's Evidence Ladder** on a real Linux service:
1. See the real **`OFFIS_DCMTK_...`** library banner on DICOM port `4242`.
2. Inspect the running process inside the container to prove the product is actually **Orthanc** (`/usr/sbin/Orthanc` or `/usr/local/sbin/Orthanc`).
3. Read the real configuration ([`orthanc.json`](orthanc.json)) and `OnStoredInstance` hook ([`on_stored.py`](on_stored.py)) to locate the **trigger** and **sink**.
4. Reproduce a benign marker test in `unsafe` mode, switch to `safe` mode (`shell=False` + allow-list), and verify the fix over TCP `C-STORE`.
5. Optionally open `http://127.0.0.1:8042` in your browser to view the stored DICOM studies and tags in Orthanc's built-in web interface.

---

## Quick Commands

### Start in safe mode (default)
```sh
cd docker
docker compose up -d
```

### Start in unsafe mode (for the before-fix exercise in Lab 3)
```sh
cd docker
LAB_MODE=unsafe docker compose up -d --force-recreate
```

### Switch back to hardened safe mode (after-fix verification)
```sh
cd docker
LAB_MODE=safe docker compose up -d --force-recreate
```

### Inspect container processes & logs (Defender's Evidence Ladder)
```sh
# 1. Which binary actually owns port 4242?
docker exec clinic-orthanc-lab ps aux

# 2. View the live notification and access logs
docker exec clinic-orthanc-lab cat /tmp/orthanc_lab/notify.log
docker exec clinic-orthanc-lab cat /tmp/orthanc_lab/access.log
```

### Stop and remove the lab container
```sh
cd docker
docker compose down
```

---

## Safety Notes
- Both ports (`4242` DICOM and `8042` HTTP UI) bind strictly to `127.0.0.1`.
- `LAB_MODE` defaults to `safe` (allow-list validation + `shell=False` argument list).
- All marker tests in [`../03_orthanc_docker_lab.ipynb`](../03_orthanc_docker_lab.ipynb) write harmless marker strings only to `/tmp/orthanc_lab/notify.log` inside the disposable container.
