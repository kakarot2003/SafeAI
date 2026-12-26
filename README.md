# 🛡️ SafeAI

> **AI-Powered Cybersecurity Assistant for Personal Device Protection**

![Version](https://img.shields.io/badge/version-v0.3.0-blue)
![Python](https://img.shields.io/badge/Python-3.14-yellow)
![License](https://img.shields.io/badge/License-MIT-green)
![Status](https://img.shields.io/badge/Status-Active%20Development-orange)

---

# 📖 Overview

SafeAI is an AI-powered cybersecurity assistant designed to help everyday users understand, monitor, and improve the security of their computers.

Unlike traditional antivirus software, SafeAI focuses on **visibility**, **analysis**, and **intelligent recommendations**, allowing users to understand what is happening inside their systems and networks.

The long-term vision is to combine system monitoring, process analysis, network visibility, threat intelligence, and AI-driven explanations into one unified cybersecurity platform.

---

# 🎯 Vision

> **Making cybersecurity understandable, proactive, and accessible for everyone.**

---

# 🚀 Current Development Status

Current Version

```
v0.3.0
```

Project Status

```
🟢 Active Development
```

---

# ✅ Implemented Features

## 🖥️ System Scanner

Collects system information including:

- Operating System
- Windows Version
- CPU Usage
- RAM Usage
- Disk Usage
- Battery Information
- Charging Status

---

## ⚙️ Process Scanner

Monitors active processes.

Current Features

- Running Process Enumeration
- Process ID (PID)
- Process Name
- CPU Usage
- RAM Usage
- Exception Handling
- Connection Count
- Risk Rating with Reasons

---

## 🩺 Everyday Security Checks (Windows)

| Check | What SafeAI can do |
|-------|--------------------|
| Virus protection | Open Windows Security when protection is off or out of date |
| Firewall | Turn it on, and undo that |
| Remote access | Turn Remote Desktop off, and undo that. Find common remote-control apps |
| Windows updates | Find missing updates and open Windows Update |
| Disk space | Show what uses the most space and open storage settings |
| Installed apps | List recent apps and apps without a named maker |
| Encryption | Explain how to turn on encryption and keep the recovery key |
| Fake virus pop-ups | Explain how to block them in Chrome, Edge and Firefox |
| Startup programs | Stop a program from opening at startup, and undo that |
| Suspicious programs | Rate programs by location, signature and name, and offer a Microsoft Defender scan |

Each check explains what it found in plain English. Nothing changes until the user says yes, and SafeAI never deletes a program.

---

## 🌐 Network Scanner (In Progress)

Current Features

- Hostname Detection
- Local IP Address Detection

Upcoming

- MAC Address
- Gateway
- DNS
- Active Connections
- Listening Ports

---

# 📂 Project Structure

```
SafeAI
│
├── backend
│   ├── app.py
│   ├── antivirus_check.py
│   ├── app_check.py
│   ├── disk_check.py
│   ├── encryption_check.py
│   ├── firewall_check.py
│   ├── remote_access_check.py
│   ├── update_check.py
│   ├── startup_check.py
│   ├── program_check.py
│   ├── risk_engine.py
│   ├── process_scanner.py
│   ├── system_info.py
│   ├── network_scanner.py
│   ├── windows_tools.py
│   ├── change_log.py
│   ├── installed_apps.py
│   ├── messages.py
│   ├── text
│   │   └── en.json
│   └── requirements.txt
│
├── docs
├── tests
│
├── README.md
├── LICENSE
└── .gitignore
```

---

# 🛠 Technology Stack

### Backend

- Python
- FastAPI
- psutil
- WMI

### Development

- Git
- GitHub
- Visual Studio Code

### Operating System

- Windows 11

---

# 📌 Development Roadmap

## ✅ Phase 1 — Foundation

- Repository Setup
- Documentation
- Development Environment
- System Scanner

Status

```
Completed
```

---

## 🚧 Phase 2 — Core Monitoring

Completed

- Process Scanner

In Progress

- Network Scanner

Upcoming

- Startup Scanner
- Installed Software Scanner

---

## 🔒 Phase 3 — Security Engine

Planned

- Risk Engine (first version done)
- Security Score
- Threat Detection
- File Integrity Monitoring

---

## 🤖 Phase 4 — AI Engine

Planned

- AI Security Assistant
- Intelligent Recommendations
- Threat Explanation
- Incident Analysis

---

## 🖥️ Phase 5 — Desktop Application

Planned

- Electron Desktop Application
- Dashboard
- Settings
- Reports

---

# 🎯 Long-Term Goals

SafeAI aims to provide:

- Process Monitoring
- Network Monitoring
- Browser Security Analysis
- Startup Program Analysis
- Firewall Analysis
- Threat Intelligence
- AI Security Recommendations
- Security Score Dashboard
- PDF Security Reports

---

# 📚 Documentation

Project documentation is available inside the **docs/** directory.

Included documentation:

- Project Overview
- Roadmap
- Changelog
- Development Log
- Architecture
- Sprint Reports
- Engineering Decisions
- Known Issues
- Feature Requests

---

# 📈 Current Progress

| Module | Status |
|---------|--------|
| Repository | ✅ |
| Documentation | ✅ |
| System Scanner | ✅ |
| Process Scanner | ✅ |
| Network Scanner | 🚧 |
| Startup Check | ✅ |
| Firewall Check | ✅ |
| Virus Protection Check | ✅ |
| Windows Update Check | ✅ |
| Remote Access Check | ✅ |
| Installed App Check | ✅ |
| Disk Space Check | ✅ |
| Encryption Check | ✅ |
| Fake Pop-up Guide | ✅ |
| Risk Engine | 🚧 |
| Threat Engine | ⏳ |
| AI Engine | ⏳ |
| Desktop UI | ⏳ |

---

# 🚀 Getting Started

Clone the repository

```bash
git clone https://github.com/kakarot2003/SafeAI.git
```

Move into the project

```bash
cd SafeAI
```

Install dependencies

```bash
pip install -r backend/requirements.txt
```

Check this computer (Windows)

```bash
python backend/app.py
```

Add `--scan-only` to see the results without fixes, or `--undo` to undo a change.

Run the tests

```bash
python -m unittest
```

Run the System Scanner

```bash
python backend/system_info.py
```

Run the Process Scanner

```bash
python backend/process_scanner.py
```

Run the Network Scanner

```bash
python backend/network_scanner.py
```

---

# 🤝 Contributing

SafeAI is currently under active development.

Contributions, suggestions, and feature requests are welcome after the initial MVP is completed.

---

# 👨‍💻 Developer

**Ankit Raj**

Computer Science Engineer

Cybersecurity Enthusiast

---

# 🤖 Technical Partner

**CG**

Architecture

Cybersecurity

AI Engineering

Code Reviews

Documentation

Project Planning

---

# 📜 License

This project is licensed under the MIT License.

---

# ⭐ Future Vision

SafeAI is being developed with the goal of becoming an intelligent cybersecurity platform that helps users:

- Understand their system
- Detect suspicious behavior
- Monitor network activity
- Analyze security risks
- Receive AI-powered security recommendations

---

## "Security is not just about detecting threats.

## It's about helping people understand them."

---

**Project Status**

🚀 **Building the MVP**