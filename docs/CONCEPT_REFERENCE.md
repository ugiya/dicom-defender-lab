# Six Core Concepts for Defending Unfamiliar Services

*Reference companion to [`dicom_defender_lab.ipynb`](../dicom_defender_lab.ipynb) and [`DEFENSIVE_GUIDE.md`](DEFENSIVE_GUIDE.md).*

Each section isolates one common misconception when assessing an unfamiliar protocol (using medical imaging / DICOM as the running example), why it matters to a defender, and a quick question to reflect on.

---

## 1. Standard, library, and product are three different layers

| Layer | DICOM example | Web analogy |
|---|---|---|
| **Standard** (rules and file format) | DICOM | HTTP |
| **Library** (reusable implementation) | DCMTK (e.g. `OFFIS_DCMTK_367`) | OpenSSL, libcurl |
| **Product** (actual running server) | **Orthanc** (`/usr/sbin/Orthanc`) | nginx, Apache |

A protocol banner like `OFFIS_DCMTK_367` identifies the **library**, not necessarily the server product—Orthanc links against DCMTK, so it advertises that implementation string.

**Rule of thumb:** A banner is a clue, not an identity. On a host you defend, confirm ground truth from the process that owns the port (`ss -ltnp`, then `ps`) and its configuration files.

*Think about:* If a network scan reports "OpenSSL 3.0" on a port, what do you still not know about that server?

---

## 2. Reading a CVE carefully: does it actually apply?

Before assuming a CVE explains a finding (or that a missing CVE means a box is safe), check three things:

1. **Exact version range:** Read the exact wording (*"prior to 3.6.7"* means `3.6.7` is the **fixed** release, not an affected one).
2. **Mechanism:** Does the bug class match? For instance, path traversal writes files outside an intended directory, whereas shell command injection runs commands through an unquoted shell string.
3. **Preconditions:** Which feature, flag, or configuration must be enabled for it to apply?

**Defender takeaway:** A server running fully patched libraries with zero matching CVEs can still be compromised through a single custom integration script or cron job that no CVE database tracks.

---

## 3. Trigger vs. sink: where data becomes a command

- A **trigger** is the event hook (*"when a new scan arrives, run a notification script"*). Triggers are normal operational glue.
- A **sink** is the exact point where untrusted text crosses from **data** into **code or commands**—for example, concatenating a DICOM tag directly into `sh -c "..."`.

**Defender fixes, in order of strength:**
1. **Eliminate the sink:** pass values as separate arguments (`argv` / `shell=False` / `"$1"`), never concatenated into a shell string.
2. **Validate at the boundary:** check fields against an allow-list of expected characters and lengths.
3. **Contain blast radius:** run services as low-privilege accounts, enforce TLS and IP allow-lists (never treat an AE title as authentication), and restrict unnecessary outbound network egress.

*Think about:* Where else do programs accidentally glue untrusted text into instructions? (Hint: SQL queries, HTML templates, shell scripts.)

---

## 4. Approaching an unfamiliar file format without guessing

A DICOM file is not an opaque binary picture—it is a structured list of **labelled metadata tags** defined in a public standard dictionary (each with a fixed tag ID such as `(0008,0080)` for `InstitutionName`), followed by pixel bytes.

**A repeatable 4-step workflow for any unfamiliar format:**
1. Obtain or generate a harmless sample file.
2. Dump its structure into readable text (e.g., `dcmdump sample.dcm`).
3. Consult the public specification or dictionary to learn field names, types, and length limits.
4. Ask: *Which of these fields would an organization's own scripts log, forward, or pass to external tools?*

---

## 5. Positive controls: prove your sensor works before trusting silence

If a packet capture, alert rule, or audit log comes back empty, there are two possibilities:
- Nothing happened, **or**
- Your sensor wasn't recording (for example, buffered `tcpdump` output lost before flushing, a wrong log path, or a broken alert query).

**The rule:** Before believing a negative result, send **one known harmless baseline event** that *must* appear. If your monitor misses the baseline, fix the monitor first.

Likewise, when testing multiple fields, **change only one variable at a time** (for example, distinct harmless markers on one already-verified log or channel, rather than assigning a different network port per field, which mixes field behavior with firewall policy).

---

## 6. Wildcards and argument injection: the shell expands `*`

When a scheduled job runs `tar ... *` inside a folder writable by a lower-privileged service account:
1. **The shell** expands `*` into every filename in that folder **before** `tar` starts.
2. Any filename beginning with `-` arrives at the binary looking identical to a command-line option.
3. Programs with powerful flags can interpret those filenames as options instead of file paths.

**Defender fixes:**
- Archive by explicit directory path instead of using `cd ... && tar ... *`.
- Where globs are unavoidable, terminate option parsing with `--` (`command -- *`) or prefix paths (`./*`).
- Do not run privileged scheduled jobs directly over directories owned by lower-privileged service accounts.

---

## Summary Table

| Concept | One-line takeaway |
|---|---|
| **Banner ≠ product** | A library string is a clue; the running process and config are proof. |
| **CVE fit** | Check version range, mechanism, and preconditions—and remember custom glue scripts have no CVE. |
| **Trigger vs. sink** | The bug is where untrusted text gets glued into a command or query string. |
| **New file format** | Sample → dump → public dictionary → *"which fields do local scripts read?"* |
| **Positive control** | Prove your sensor records a known harmless event before trusting silence. |
| **Wildcards** | The shell expands `*`; filenames starting with `-` become options unless stopped by `--`, `./*`, or explicit paths. |
