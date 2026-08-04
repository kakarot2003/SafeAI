# SafeAI Engineering Decision Log

This document records important technical and architectural decisions made during the development of SafeAI.

---

## Decision 001

**Date:** 04 August 2026

### Title

Programming Language Selection

### Decision

Python was selected as the primary backend language.

### Reason

- Easy to learn and maintain
- Excellent cybersecurity ecosystem
- Strong AI and Machine Learning support
- Large open-source community
- Fast prototyping

### Alternatives Considered

- Java
- C++
- Go

### Status

Approved

---

## Decision 002

### Title

System Monitoring Library

### Decision

Use psutil.

### Reason

- Cross-platform support
- Lightweight
- Stable
- Provides CPU, RAM, Disk and Process APIs

### Alternatives

- WMI
- Windows API
- pywin32

### Status

Approved

---

## Decision 003

### Title

Version Control

### Decision

Git + GitHub

### Reason

- Industry standard
- Easy collaboration
- CI/CD ready

### Status

Approved

---

## Decision 004

### Title

Project Architecture

### Decision

Modular architecture.

### Reason

Instead of one huge Python file, every feature will have its own module.

Examples

- System Scanner
- Process Scanner
- Network Scanner
- Browser Scanner

### Status

Approved

---

## Decision 005

### Title

Development Strategy

### Decision

Build the MVP first.

### Reason

Avoid spending months building features users may not need.

Focus on a working prototype.

### Status

Approved 