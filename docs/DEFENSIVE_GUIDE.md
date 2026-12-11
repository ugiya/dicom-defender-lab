# Thinking Like a Defender: Sources, Sinks, and Assessing Unfamiliar Protocols (DICOM)

*Companion reading guide to [`dicom_defender_lab.ipynb`](../dicom_defender_lab.ipynb) and [`CONCEPT_REFERENCE.md`](CONCEPT_REFERENCE.md).*

You do not need to memorize tools or commands to defend a system you have never seen before. You only need two habits:

1. Knowing how to trace **where outside text enters** (the *source*) and **where it gets acted on** (the *sink*).
2. Having a calm, step-by-step way to inspect an unfamiliar protocol (like DICOM) on a lab machine you control, test it safely with harmless markers, and prove your fix works.

Every exercise below runs safely in a temporary folder on your own computer. The reflection prompts at the end of each section are optional—treat them as food for thought, not a quiz.

---

## Part 1: What are a "Source", a "Trigger", and a "Sink"?

### An everyday analogy: the clinic reception desk

Imagine a clinic where patients fill out a paper intake form:

- **Source** = the blank boxes on the form where a visitor can write anything they want (*Name*, *Clinic*, *Notes*). It is **untrusted input**—text coming from outside.
- **Trigger** = the routine rule at the desk: *"Whenever a new form lands in the inbox, hand it to the assistant to file."* Having a routine rule is normal and useful; by itself, it is not a bug.
- **Sink** = the exact place where someone treats text from the form as **instructions to obey** instead of **plain data to store**.

For example:
- If the assistant writes the clinic name into a spreadsheet cell, it stays **data**. Safe.
- If the assistant blindly reads whatever is written in the *Clinic* box out loud to a voice-activated computer ("Hey computer, ..."), then text written by a stranger just became **instructions**. That handoff point is the **sink**.

```text
[ Outside visitor ]
        │
        ▼  writes text into a field
  ┌───────────┐
  │  SOURCE   │  e.g. InstitutionName field in a file
  └─────┬─────┘
        │
        ▼  arrives at the server → wakes up a routine
  ┌───────────┐
  │  TRIGGER  │  e.g. "on file received, run notification script"
  └─────┬─────┘
        │
        ▼  gets glued directly into a command line?
  ┌───────────┐
  │   SINK    │  e.g. shell evaluates the string as commands
  └───────────┘
```

### The core rule of almost all injection bugs

> **Data** is something a program stores, prints, or passes along.
> **Code / commands / options** tell the computer *what to do*.
> A dangerous **sink** exists whenever untrusted data crosses the line and gets interpreted as commands or options.

This single idea explains many different security bugs at once:
- **Shell command injection:** untrusted text pasted into a `sh -c "..."` string.
- **Argument / flag injection:** untrusted filenames starting with `-` expanded by `*` into program flags (such as in a scheduled `tar` backup job).
- **SQL injection:** untrusted text pasted into a database query string.

Different technologies, exact same root cause.

---

### Safe Local Lab 1: See a Source and a Sink in 4 Lines

Run this on your own machine to watch the exact moment plain text turns into a command—and how one change stops it completely.

```sh
# 1. Pretend this text arrived from outside (the SOURCE):
clinic_name='North Clinic; echo EXTRA_COMMAND_RAN'

# 2. UNSAFE SINK: pasting the variable inside a command string
sh -c "echo Received file from: $clinic_name"

# 3. SAFE VERSION: passing the variable as a separate argument ($1)
sh -c 'echo "Received file from: $1"' _ "$clinic_name"
```

**What to notice:**
- In step 2, `EXTRA_COMMAND_RAN` prints on its own line. The shell saw the `;` inside the string and treated the rest as a second command.
- In step 3, the whole text prints on a single line as plain data. Because `clinic_name` was passed as a separate argument (`$1`) rather than glued into the command text, the shell never parses `;` as a separator.

*Worth wondering about (skip if you like):* In step 3, why is the shell command wrapped in single quotes `'...'` instead of double quotes `"..."`? (Hint: think about *which* shell expands `$1`.)

---

## Part 2: How to Think About an Unfamiliar Protocol (DICOM)

Seeing an unfamiliar protocol—like **DICOM** on port `11112`—often feels intimidating. Defenders run into unfamiliar protocols all the time (medical devices, factory controllers, printers, custom internal apps). You do **not** need prior experience with DICOM to assess it methodically.

Use this 5-step mental model whenever you meet a new service in a lab:

### Step 1: Identify what is *actually* running (don't trust labels)
A network banner is just a name tag, not proof of identity.
- **Standard:** DICOM (the rules for talking and structuring medical files, like HTTP for the web).
- **Library:** DCMTK (e.g. `OFFIS_DCMTK_367`) — reusable code built into many products.
- **Product:** Orthanc — the actual PACS server program running on the host.

On a lab server you administer, always verify ground truth locally:
1. Which process owns the listening port? (`ss -ltnp` and `ps`)
2. Where is its configuration file?
3. What OS user account does it run as?

**Why CVE lookup alone is not enough:** Even if the library version is patched against known CVEs, custom local glue scripts configured around the product never appear in any CVE database.

---

### Step 2: Understand the file shape (it's a labelled envelope)
Before thinking about security, ask: *What does a normal file in this format actually look like?*

A DICOM file is not just a picture. Think of it like a shipping box:
- **Inside the box:** the image pixels (X-ray, MRI).
- **Printed on the outside label:** a structured list of named text fields (called **tags**), each defined in the public DICOM standard dictionary with a number, a name, and a maximum length:
  - `(0010,0010)` `PatientName`
  - `(0010,0020)` `PatientID`
  - `(0008,0080)` `InstitutionName`
  - `(0008,1030)` `StudyDescription`

You never have to guess these fields—tools like `dcmdump` print every tag in a sample DICOM file in plain text, and the DICOM dictionary lists all of them publicly.

---

### Step 3: Map the Sources (where outside input enters)
Once you can see the shape of a message, list the entry points someone sending data can control:
1. **Protocol handshake fields** (like the Calling AE title).
2. **Text metadata fields** (`PatientName`, `InstitutionName`, `StudyDescription`, etc.).
3. **Identifiers used for storage** (like study or instance IDs that might become filenames).

Ask one practical defender question:
> *"If a clinic receives an X-ray over the network, which of these labels would a hospital script probably read, log, or forward?"*

Pixels rarely get handed to shell scripts. Names, IDs, and clinic labels do.

---

### Step 4: Map the Triggers and Sinks (follow the data on the host)
As a defender looking at your own lab machine, trace what happens the moment a file arrives:
1. Read the server config (for example, Orthanc's configuration and Lua/Python callbacks).
2. Find every **trigger** (e.g., *"OnStoredInstance"*, *"when a study completes"*, or a scheduled `cron` job running every few minutes).
3. Inside each triggered script, look for **sinks**:
   - Does it build a shell command string (`sh -c`, `os.system`, `os.execute`)?
   - Does it construct a file path from untrusted text?
   - Does a privileged job (like `root` in `/etc/cron.d/`) run a wildcard (`*`) inside a directory that the service account can write to?

---

### Step 5: Test cleanly — Positive Control First, One Variable at a Time

When verifying whether a sink is reachable or whether a fix worked, two experimental habits prevent hours of wasted time:

1. **Always run a positive control first.**
   Before trusting a quiet log or an empty packet capture, send a **known harmless baseline event** that *must* show up (for example, a normal test log line, or a single `ping` while watching `tcpdump -l`). If your sensor misses the baseline, fix the sensor first—otherwise "nothing happened" proves nothing.

2. **Change only one variable per test.**
   Suppose you want to know which of four metadata fields (`PatientName`, `PatientID`, `InstitutionName`, `StudyDescription`) reaches a logging hook.
   - **Messy test:** send each field to a different network port. If nothing arrives on port 8102, you don't know whether that field is safe *or* whether the firewall simply blocks port 8102.
   - **Clean test:** use **one** verified log file or verified channel, and give each field its own unique harmless tag (like `MARKER_PATIENT`, `MARKER_INSTITUTION`). Now each result has only one meaning.

---

## Part 3: Safe Local Lab 2 — A Tiny Clinic "Tag Receiver"

In this lab you will build a miniature, completely offline version of a clinic's receive hook inside `/tmp/clinic_lab`. Nothing leaves your computer.

Your goal as the defender:
1. Verify your sensor (the audit log) works first.
2. See how a harmless marker reveals which field hits an unsafe sink.
3. Fix the sink and re-run the exact same test to prove the fix works.

### 1. Create the miniature lab
```sh
mkdir -p /tmp/clinic_lab
cd /tmp/clinic_lab
```

Create a harmless notification script `notify.sh` (it writes cleanly to a local log file):
```sh
cat << 'EOF' > notify.sh
#!/bin/sh
echo "$(date +%H:%M:%S) | NOTIFIED clinic=[$1] record=[$2]" >> /tmp/clinic_lab/clinic.log
EOF
chmod +x notify.sh
```

Now create a simulated receiver `receive_unsafe.sh` that mimics a server reading two metadata fields (`PatientName` and `InstitutionName`) and triggering `notify.sh` **unsafely** via `sh -c`:
```sh
cat << 'EOF' > receive_unsafe.sh
#!/bin/sh
# Usage: ./receive_unsafe.sh "<PatientName>" "<InstitutionName>" "<RecordID>"
patient="$1"
institution="$2"
record_id="$3"

# PatientName is logged safely as plain data
printf '%s | STORED patient=[%s] id=[%s]\n' "$(date +%H:%M:%S)" "$patient" "$record_id" >> /tmp/clinic_lab/clinic.log

# UNSAFE SINK: InstitutionName is glued directly into a shell command string
sh -c "/tmp/clinic_lab/notify.sh $institution $record_id"
EOF
chmod +x receive_unsafe.sh
```

### 2. Step A — Positive Control (prove your log works)
Run a completely normal record first:
```sh
./receive_unsafe.sh "Alice" "PineClinic" "REC-001"
cat /tmp/clinic_lab/clinic.log
```
You should see two lines: `STORED` and `NOTIFIED`. Your sensor works.

### 3. Step B — Test each source with a harmless marker (one variable at a time)
Test `PatientName` first with a harmless semicolon marker:
```sh
./receive_unsafe.sh 'Alice; echo MARKER_PATIENT >> /tmp/clinic_lab/clinic.log' "PineClinic" "REC-002"
cat /tmp/clinic_lab/clinic.log
```
Notice `MARKER_PATIENT` did **not** execute as a separate line—it stayed safely inside `patient=[...]`.

Now test `InstitutionName` with its own distinct marker:
```sh
./receive_unsafe.sh "Alice" 'PineClinic; echo MARKER_INSTITUTION >> /tmp/clinic_lab/clinic.log' "REC-003"
cat /tmp/clinic_lab/clinic.log
```
Look at `clinic.log`:
- `NOTIFIED clinic=[PineClinic] record=[]` (the original command was cut in half right at `;`)
- **`MARKER_INSTITUTION REC-003`** appears on its own line (the second half ran as a brand-new command!).

Without guessing or using any harmful action, you have **proven** two exact facts:
- `PatientName` stayed data.
- `InstitutionName` hit an unsafe command sink.

### 4. Step C — Fix the sink and verify
Create `receive_safe.sh` with two defensive improvements:
1. **No `sh -c` string building:** call `notify.sh` directly with quoted arguments.
2. **Input validation:** reject unexpected characters in the clinic name before passing it anywhere.

```sh
cat << 'EOF' > receive_safe.sh
#!/bin/sh
patient="$1"
institution="$2"
record_id="$3"

printf '%s | STORED patient=[%s] id=[%s]\n' "$(date +%H:%M:%S)" "$patient" "$record_id" >> /tmp/clinic_lab/clinic.log

# Defense 1: Reject characters that do not belong in an institution name
case "$institution" in
  *[!A-Za-z0-9._\ -]*)
    printf '%s | REJECTED invalid characters in InstitutionName for id=[%s]\n' "$(date +%H:%M:%S)" "$record_id" >> /tmp/clinic_lab/clinic.log
    exit 1
    ;;
esac

# Defense 2: Pass values as separate quoted arguments, never via sh -c
/tmp/clinic_lab/notify.sh "$institution" "$record_id"
EOF
chmod +x receive_safe.sh
```

Verify **both** normal traffic (still works!) and the marker test (now blocked):
```sh
./receive_safe.sh "Alice" "North Clinic" "REC-004"
./receive_safe.sh "Alice" 'PineClinic; echo MARKER_INSTITUTION >> /tmp/clinic_lab/clinic.log' "REC-005"
cat /tmp/clinic_lab/clinic.log
```
`REC-004` succeeds (even with a space in `"North Clinic"`), while `REC-005` logs `REJECTED` and no extra command runs. Even if you temporarily removed the `case` check, calling `/tmp/clinic_lab/notify.sh "$institution" "$record_id"` directly would still keep the text strictly as data—that is **defense in depth** (two independent layers protecting the same boundary).

### 5. Clean up
```sh
cd / && rm -rf /tmp/clinic_lab
```

*Worth wondering about (skip if you like):* In `receive_safe.sh`, why is fixing the sink (removing `sh -c`) considered stronger than relying only on the character filter?

---

## Part 4: Safe Local Lab 3 — When a Folder Name Becomes a Sink

A second common sink in Linux services is **argument injection** through a shell wildcard (`*`).

Map it with the exact same Source → Trigger → Sink lens:
- **Source:** filenames inside a folder that a lower-privileged service account can create.
- **Trigger:** a scheduled backup job (`cron`) that runs automatically every few minutes as `root`.
- **Sink:** a command using a bare wildcard `*` (like `tar ... *`), because **the shell expands `*` into separate arguments before the program even starts**. Any filename starting with `-` looks identical to a command-line option.

Run this harmless test with `ls` to see the boundary clearly:
```sh
mkdir -p /tmp/glob_lab && cd /tmp/glob_lab
touch scan1.dcm scan2.dcm ./-l

echo "--- Unsafe wildcard expansion ---"
ls *

echo "--- Safe: '--' ends option parsing ---"
ls -- *

echo "--- Safe: './*' prefixes every name with ./ ---"
ls ./*

cd / && rm -rf /tmp/glob_lab
```

**What to notice:**
- In `ls *`, the shell handed `-l` to `ls`, switching it into long-listing mode.
- With `ls -- *` or `ls ./*`, `-l` stays an ordinary filename—data, not an option.
- For a real backup script, the cleanest fix is even simpler: archive the folder **by its path** (e.g., `tar -czf /var/backups/archive.tgz /var/lib/orthanc/archive`) rather than running `cd ... && tar ... *`, and avoid running `root` jobs inside directories owned by service accounts where possible.

---

## Part 5: Defender's Quick-Reference Checklist

Before finishing any lab or hardening a real service, walk down this table:

| Question | What to check in your lab | How you prove the defense works |
|---|---|---|
| **Identity** | Did I check the running process (`ss`, `ps`) instead of trusting the banner? | Confirmed binary path, config file, and OS user |
| **Access control** | Is the service relying only on a shared string (like an AE title)? | Add TLS and IP allow-lists; block unnecessary outbound egress |
| **Sensors** | Did I run a positive control before trusting "no alerts / no traffic"? | Known harmless baseline event appeared immediately in logs/capture |
| **Sources → Sinks** | Does any hook glue outside fields into `sh -c`, SQL, or paths? | Harmless marker string stays literal data or is rejected cleanly |
| **Privilege boundaries** | Does any higher-privilege scheduled job run `*` in a writable folder? | Replaced `*` with explicit path or `--`; re-tested with benign `-` filename |
| **Audit trail** | If someone queried or deleted scans at 2 a.m., would the logs show it? | Access log records source IP, calling AE title, operation, and timestamp |
