# Contributing Guide

Thank you for your interest in improving this project! Contributions, bug reports, and feature suggestions are always welcome.

## How to Contribute

1. **Fork the repository** and create a new branch from `main`:
   ```bash
   git checkout -b feat/BillMcneil7/
   ```
2. **Keep dependencies minimal:** This project is designed to run on standard Python 3.8+ and native PowerShell without external packages.
3. **Test your changes** across both CLI output and exit codes before submitting.
4. **Open a Pull Request** with a clear description of the problem solved and sample terminal output.

## Code Style

- Follow standard PEP 8 conventions for Python files (`4` spaces indentation, type hints on functions).
- Ensure all error messages write to `stderr` and return non-zero exit codes on failure.
- Update `README.md` and `CHANGELOG.md` if you introduce new CLI flags.

## Reporting Bugs

Before opening a new issue, please check existing issues to avoid duplicates. Use our **Bug Report** template and include your OS version, runtime version, and exact command executed.
