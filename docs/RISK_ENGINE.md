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

# Version 0.7.0

A score starts from the program's location and changes with its signature.

| Location | Score |
|----------|-------|
| Windows folder | 5 |
| Program Files | 10 |
| Any other folder | 50 |
| Location not shared by Windows | 55 |
| Downloads folder | 60 |
| Temp folder, including Windows\Temp | 85 |

| Signature or name | Change |
|-------------------|--------|
| Valid signature | -30 |
| Not signed, or could not be verified | +10 |
| Changed after it was signed | At least 90 |
| Copies a Windows program's name outside the Windows folder | At least 95 |

LOW is below 40, MEDIUM is 40 to 74, and HIGH is 75 or more.
