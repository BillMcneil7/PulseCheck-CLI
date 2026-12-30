<div align="center">

  <h1>⚡ PulseCheck CLI</h1>
  <p><strong>Fast, zero-dependency CLI utility for monitoring HTTP uptime, response latency, and SSL certificate expiration.</strong></p>

  <p>
    <a href="https://github.com/BillMcneil7/PulseCheck-CLI/releases/download/v1.0.0/pulse-check.ps1">
      <img src="https://shields.io" alt="Download PS1" />
    </a>
    &nbsp;
    <a href="https://github.com/BillMcneil7/PulseCheck-CLI/releases/download/v1.0.0/pulse-check.msi">
      <img src="https://shields.io" alt="Download MSI" />
    </a>
  </p>

</div>

---

## ✨ Features

- 🚀 **Zero External Dependencies** — Runs purely on the Python 3.8+ standard library (`urllib`, `ssl`, `socket`).
- ⏱️ **Precision Latency Tracking** — Measures exact HTTP/HTTPS response times in milliseconds (`ms`).
- 🔒 **SSL Expiration Alerts** — Automatically inspects TLS certificates and warns before they expire.
- 📋 **JSON Configuration** — Manage dozens of endpoints cleanly in a single `targets.json` file.
- 🤖 **CI/CD Pipeline Ready** — Returns standard exit codes (`0` on success, `1` on failure) for GitHub Actions & GitLab CI.

---

## 📦 Installation

Download the **PS1** script or **MSI** installer from the buttons above, or clone the repository to run directly via Python:

```bash
git clone https://github.com
cd pulse-check-cli
python3 pulse.py --help
```

---

## 🚀 Quick Start

**1. Create a `targets.json` file with your endpoints:**

```json
[
  "https://github.com/BillMcneil7/PulseCheck-CLI/releases/"
]
```

**2. Run the health check:**

```bash
python3 pulse.py --config targets.json --ssl-warn-days 14
```

**3. Terminal Output:**

```text
[OK]   https://github.com                  | Status: 200 | Latency: 94ms  | SSL: 112 days left
[OK]   https://gitlab.com                  | Status: 200 | Latency: 128ms | SSL: 76 days left
[WARN] https://example.com                 | Status: 200 | Latency: 210ms | SSL: 9 days left
```

---

## ⚙️ CLI Options

| Flag | Default | Type | Description |
| :--- | :---: | :---: | :--- |
| `--config` | `targets.json` | `string` | Path to the JSON file containing target URLs |
| `--timeout` | `10` | `int` | Maximum wait time for HTTP & SSL connections (seconds) |
| `--ssl-warn-days` | `14` | `int` | Threshold in days to trigger an SSL expiration warning |

---

## 🔄 CI/CD Integration

> [!TIP]
> You can schedule **PulseCheck CLI** via GitHub Actions to monitor your production services every hour for free.

```yaml
name: Uptime Monitor
on:
  schedule:
    - cron: '0 * * * *'

jobs:
  healthcheck:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: '3.12'
      - name: Run PulseCheck
        run: python3 pulse.py --config targets.json --ssl-warn-days 14
```

---

## 📄 License

Distributed under the **MIT License**. See [`LICENSE`](LICENSE) for more information.

<div align="center">
  <sub>Built with ❤️ for reliable infrastructure and clean DevOps workflows.</sub>
</div>
