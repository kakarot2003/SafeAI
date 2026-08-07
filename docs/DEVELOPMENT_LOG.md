# SafeAI Development Log

## Day 1

### Objective

Set up the SafeAI project and build the first working modules.

---

### Completed

#### Project Setup

- Created GitHub repository.
- Configured Visual Studio Code.
- Installed Python.
- Installed required libraries.
- Installed Sysinternals Suite.
- Configured Git and GitHub Desktop.

---

#### Module 1 - System Scanner

Implemented:

- Operating System Detection
- Windows Version Detection
- CPU Usage
- RAM Usage
- Disk Usage
- Battery Information

Technologies Used:

- platform
- psutil

---

#### Module 2 - Process Scanner

Implemented:

- Running Process Enumeration
- Process ID Detection
- Process Name Detection
- CPU Usage
- RAM Usage

Technologies Used:

- psutil.process_iter()

---

### Lessons Learned

- Python modules
- psutil library
- Windows process management
- Exception handling
- Git workflow
- Documentation practices

---

### Current Status

System Scanner ✅

Process Scanner ✅

Next Module:

Network Scanner

## Sprint 4

Refactored Process Scanner.

Introduced reusable architecture.

Implemented:

- get_process_information()

- display_process_information()

- main()

Result:

Scanner can now be reused by future modules including the Risk Engine and AI Engine.

### Sprint 4 - Day 2

Implemented executable path detection.

Improved process identification by displaying the location of each executable.

Prepared the Process Intelligence Engine for the first Risk Engine rules.

## Sprint 5 - Process Intelligence Engine

Date: 08 August 2026

### Objectives
- Enhance process monitoring capabilities
- Collect additional system metrics
- Improve code structure

### Completed
- Added CPU usage monitoring
- Added memory usage monitoring
- Added executable path detection
- Improved exception handling
- Refactored code into reusable functions

### Challenges
- Fixed missing process_list.append()
- Corrected exception handling typo
- Improved output formatting

### Outcome
The Process Intelligence Engine is now capable of collecting detailed information about running processes and is ready to provide data to the upcoming Risk Assessment Engine.

## Sprint 6 - System Information Engine

### Completed
- Refactored system scanner into reusable engine
- Added structured dictionary output
- Implemented display function
- Added main entry point
- Matched architecture with Process Intelligence Engine