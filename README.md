# 🤖 gemi

The **simplest** Python library for Google Gemini — no API key, no `asyncio`, just your browser cookies.

This repository contains the `gemi` Python package, which is a consolidated, developer-friendly wrapper around the reverse-engineered Gemini web API.

## 🚀 Quick Start

```python
from gemi import Gemini

g = Gemini()
print(g.ask("What is the capital of France?"))
```

## 📦 Installation

```bash
git clone https://github.com/xlastfire/gemi.git
cd gemi
pip install -e gemi
```

Full documentation and examples are available in the [gemi/ folder](gemi/README.md).

---

## ✨ Features

- **No `asyncio` required** — regular Python scripts just work
- **Zero-config auth** — automatically finds your cookies
- **Multi-turn Chat** — remembers context across messages
- **Deep Research** — browse the web and compile reports in one line
- **Image Generation** — create and save AI images easily
- **Full CLI** — interact with Gemini from your terminal

## 📁 Repository Structure

- `gemi/` — the main library source, documentation, and metadata.
- `assets/` — screenshots and demos.
- `tests/` — unit and integration tests.

For terms of use, see [LICENSE](LICENSE).
