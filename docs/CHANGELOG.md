# Changelog

All notable changes to SafeAI are documented in this file.

---

## Version 0.2.0 - Process Scanner

### Added

- Implemented Process Scanner module.
- Enumerated all running Windows processes.
- Displayed Process ID (PID).
- Displayed Process Name.
- Added CPU usage monitoring for each process.
- Added RAM usage monitoring for each process.
- Implemented exception handling for protected system processes.

### Improved

- Improved terminal output formatting.
- Enhanced readability of process information.

---

## Version 0.1.0 - System Scanner

### Added

- Project repository created.
- Python development environment configured.
- System Information Scanner implemented.
- CPU usage monitoring.
- RAM usage monitoring.
- Disk usage monitoring.
- Battery monitoring.
- Windows operating system detection.

## Version 0.3.0

### Added

- Network Scanner module
- Local IP detection
- Hostname detection

## Version 0.4.0

### Changed

- Refactored Process Scanner into a reusable Process Intelligence Engine.
- Separated data collection from data presentation.
- Added reusable functions.
- Improved project architecture.

## Version 0.4.1

### Added

- Executable path detection
- Improved handling of unknown process names

## Version 0.4.1

### Added

- Executable path detection
- Improved process identification
- Prepared architecture for Risk Assessment Engine
  
# Changelog

## Version 0.5.0 - Process Intelligence Engine Complete

### Added
- Process ID (PID) collection
- Process name collection
- Executable path detection
- CPU usage monitoring
- Memory usage monitoring
- Improved exception handling for protected processes
- Reusable process information architecture

### Improved
- Cleaner process information display
- Better code organization
- Enhanced output formatting

### Notes
- Completed the first version of the Process Intelligence Engine.
- Prepared the module for future integration with the Risk Assessment Engine.

## Version 0.6.0

### Added
- Refactored System Information Engine
- Unified architecture between system and process modules
- Prepared modules for main application integration
  
## Version 0.5.0

### Added

- Implemented initial Risk Assessment Engine
- Added rule-based executable path analysis
- Added explainable risk scoring
- Added security recommendations
  
Version 0.6.0

Added

- Main SafeAI application
- Central execution entry point
- Logging directory
- Output directory
- Configuration directory

## Version 0.5.1

### Changed

- Integrated Process Intelligence Engine with Risk Assessment Engine
- Added risk level and score to scanned processes
- Improved architecture by connecting modules

## Version 0.7.0

### Added

- Firewall check with a one-click fix and undo
- Startup program check with a one-click fix and undo
- Suspicious program check using location, digital signature and name, with a Microsoft Defender scan
- English explanations in `backend/text/en.json`, ready for other languages
- Per-process CPU usage, RAM usage and connection count
- Tests that run on Windows for every pull request

### Changed

- The risk engine returns rule ids, and the wording comes from the text file

### Fixed

- Folders named like "Program Files" or "System32" are no longer trusted unless they are the real ones
- "temp" must be a whole folder name, so "templates" is no longer rated HIGH
- The reasons for a risk rating are no longer lost
- `requirements.txt` now lists psutil

## Version 0.8.0

### Added

- Virus protection check that opens Windows Security when something is wrong
- Windows update check that finds missing updates and waiting restarts
- Remote access check that can turn Remote Desktop off, and undo that
- Search for common remote-control apps, installed or running

## Version 0.9.0

All 10 everyday Windows checks are in place.

### Added

- Disk space check that shows the largest personal folders
- Installed app check for recent apps and apps without a named maker
- Encryption check with steps for keeping the recovery key safe
- Guide to stopping fake virus pop-ups in Chrome, Edge and Firefox

### Fixed

- Microsoft Defender is now found when SafeAI runs on a 32-bit Python
