# SafeAI Risk Engine

## Version

0.1

---

## Philosophy

Never label software as malware without evidence.

Instead assign:

- LOW
- MEDIUM
- HIGH

based on observable behavior.

---

## Current Rules

Rule 1

Executable inside Windows folders

Risk

LOW

---

Rule 2

Executable inside Program Files

Risk

LOW

---

Rule 3

Executable inside Temp folder

Risk

HIGH

---

Rule 4

Executable inside Downloads

Risk

MEDIUM

---

Rule 5

Unknown path

Risk

MEDIUM

---

Future Rules

- Unsigned executable
- High CPU usage
- High RAM usage
- Unknown Publisher
- VirusTotal Detection

# Version 0.5.0

## Initial Implementation

### Features

- Rule-based risk assessment
- Executable path analysis
- Risk scoring
- Explainable reasons
- User recommendations

### Risk Levels

- LOW
- MEDIUM
- HIGH

### Current Rules

| Condition | Risk |
|-----------|------|
| Windows/System32 | LOW |
| Program Files | LOW |
| Temp Folder | HIGH |
| Downloads Folder | MEDIUM |
| Unknown Path | MEDIUM |

### Future Improvements

- Digital Signature Verification
- SHA-256 Hash Analysis
- VirusTotal Integration
- Parent Process Analysis
- CPU Usage Analysis
- RAM Usage Analysis