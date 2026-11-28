<div align="center">

# 🔬 Scientific Document Intelligence

### Turn scientific PDFs into structured, research-ready content — locally.

Extract paper text, figures, metadata, and diagnostics with **MinerU**, using a repeatable workflow designed for research collections and batch processing.

[Quick Start](#-quick-start) · [Features](#-what-it-does) · [Sample extraction examples](#-sample-extraction-examples) · [Usage](#-usage) · [Troubleshooting](#-troubleshooting) · [Contributing](CONTRIBUTING.md)

[![Python 3.12](https://img.shields.io/badge/Python-3.12-blue?logo=python)](https://www.python.org/)
[![Powered by MinerU](https://img.shields.io/badge/Powered%20by-MinerU-6f42c1)](https://github.com/opendatalab/MinerU)
[![Platforms](https://img.shields.io/badge/Platforms-Linux%20%7C%20macOS%20%7C%20Windows-lightgrey)](#1-requirements)
[![CI](https://github.com/HosseinRezaei951/scientific-document-intelligence/actions/workflows/tests.yml/badge.svg)](https://github.com/HosseinRezaei951/scientific-document-intelligence/actions/workflows/tests.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

**If this project helps your research workflow, please ⭐ star the repository.** Stars help other researchers discover it!

</div>

![Scientific Document Intelligence workflow](assets/workflow.svg)

---

## 📖 Table of Contents

- [Why this project?](#why-this-project)
- [What it does](#-what-it-does)
- [Example output](#-example-output)
- [Sample extraction examples](#-sample-extraction-examples)
- [Quick Start](#-quick-start)
  - [Requirements](#1-requirements)
  - [Install](#2-install)
  - [Extract your first paper](#3-extract-your-first-paper)
- [Usage](#-usage)
- [Optional graphical interface](#-optional-graphical-interface)
- [Maintenance and diagnostics](#-maintenance-and-diagnostics)
- [Configuration](#-configuration)
- [Tests](#-tests)
- [Privacy and limitations](#-privacy-and-limitations)
- [Troubleshooting](#-troubleshooting)
- [Roadmap](#-roadmap)
- [Contributing](#-contributing)
- [Acknowledgements](#-acknowledgements)
- [License](#-license)

## Why this project?

Scientific papers are more than plain text. They contain multi-column layouts, equations, tables, figures, captions, references, and formatting that ordinary PDF text extraction often loses or scrambles. Manually processing a growing literature collection is tedious, and downstream AI tools work better when documents are extracted into consistent, usable formats.

**Scientific Document Intelligence** wraps [MinerU](https://github.com/opendatalab/MinerU) in a local workflow for extracting papers, organizing the results, and keeping track of which files have already been processed. It is intended for researchers, students, literature-review workflows, and developers building document-aware AI applications.

> Your PDFs are processed on your own machine. The project does not upload your papers to a hosted extraction service.

## ✨ What it does

- **PDF to Markdown:** convert scientific papers into readable Markdown.
- **Figure and image extraction:** save extracted assets alongside the Markdown and rewrite image references to local paths.
- **Batch processing:** process a single paper or a directory of papers; optionally include subdirectories.
- **Research metadata:** collect available title, author information, DOI, abstract, keywords, page count, and source checksum.
- **Processing reports:** create per-document reports with status, processing time, image counts, estimated tables/equations, and diagnostics.
- **Skip already processed papers:** use source SHA-256 checksums to avoid repeating successful extraction when the input has not changed.
- **Flexible runs:** choose MinerU processing tiers, page ranges, or force a re-run.
- **GPU or CPU:** use supported GPU inference, or force CPU mode for compatibility and troubleshooting.
- **Local WebUI:** launch MinerU's interface locally if you prefer a graphical workflow.
- **Reproducible setup:** scripts install dependencies, download/check models, inspect the environment, and run tests.

## 👀 Example output

A processed paper is organized into a folder that is easy to browse or pass to another research tool:

```text
output/
└── paper-title/
    ├── paper-title.md          # Extracted content
    ├── assets/                # Figures and image assets
    │   ├── figure-1.png
    │   └── ...
    ├── metadata.json           # Bibliographic and source information
    └── extraction_report.json  # Run details and diagnostics
```

The Markdown file contains the extracted document and references to its local figures. Metadata fields depend on what is available in the original PDF and what MinerU extracts; they are not guaranteed to be complete or correct. Table and equation counts in the report are estimates.

### Preview a sample

The repository includes a small, **fictional, hand-authored example** so you can see the Markdown, image reference, metadata, and report format without downloading a paper. It is illustrative—not a real MinerU extraction or an accuracy benchmark.

![Illustrative extracted figure](examples/demo-output/assets/workflow.svg)

- [Open the sample Markdown](examples/demo-output/demo-paper.md)
- [View sample metadata](examples/demo-output/metadata.json)
- [View sample extraction report](examples/demo-output/extraction_report.json)
- [Browse the complete sample output folder](examples/demo-output/)

<details>
<summary>Example metadata</summary>

```json
{
  "title": "Example Research Paper",
  "authors": ["Author One", "Author Two"],
  "doi": "10.xxxx/example",
  "page_count": 12,
  "sha256": "...",
  "extraction_tool": "MinerU",
  "extraction_version": "4.2.3",
  "parsing_tier": "standard"
}
```

</details>

### Real paper extraction

The repository also includes a real extraction generated by running this project on **Mamba: Linear-Time Sequence Modeling with Selective State Spaces** (Albert Gu and Tri Dao, arXiv:2312.00752v2, 31 May 2024). The original paper is licensed CC BY 4.0; attribution and extraction/modification details are included with the example.

- [Read the extracted Markdown](output/mamba-v2/mamba-v2.md)
- [Browse the extracted assets](output/mamba-v2/assets/images/)
- [Example metadata](output/mamba-v2/metadata.json)
- [Extraction report](output/mamba-v2/extraction_report.json)
- [Attribution and license notes](output/mamba-v2/README.md)
- [Original arXiv version](https://arxiv.org/abs/2312.00752v2) · [PDF](https://arxiv.org/pdf/2312.00752v2) · [HTML](https://arxiv.org/html/2312.00752v2)

**Run summary:** 36 pages processed in 40.972 seconds using MinerU 4.2.3 (standard tier); 46 image assets extracted, 24 tables and 13 equations estimated, with GPU inference observed. The Markdown references 17 images inline; other extracted crops are retained in the assets folder. These are pipeline outputs, not an extraction-accuracy benchmark—inspect equation/table fidelity and reading order before relying on the content.

![Mamba paper overview figure](output/mamba-v2/assets/images/page_2_image_1.jpg)

Figure reproduced from Gu and Dao, *Mamba: Linear-Time Sequence Modeling with Selective State Spaces*, arXiv:2312.00752v2, CC BY 4.0; extracted from the paper PDF by MinerU.


## 🧾 Sample extraction examples

The following public papers are useful examples of challenging scientific layouts. Their source PDFs are **not redistributed** in this repository; use the links to access the papers and run the project locally. These notes describe the types of content observed in the extraction examples, not a benchmark or guarantee of accuracy.

| Paper / page | Layout feature | What the extraction workflow demonstrates |
|---|---|---|
| [Attention Is All You Need — page 3](https://arxiv.org/abs/1706.03762) | Architecture figure, caption, two-column text | Figure and caption extraction, image references in Markdown, reading order |
| [Deep Residual Learning — page 2](https://arxiv.org/abs/1512.03385) | Residual-block illustration and equation | Equation preservation and nearby explanatory text; an example residual expression is \(y=F(x)+x\) |
| [Vision Transformer — page 5](https://arxiv.org/abs/2010.11929) | Dense model-comparison table | Table recognition, row/column structure, and Markdown table output |

For a real result, process a PDF you have permission to use and inspect its generated Markdown and `assets/` directory. Please do not upload copyrighted PDFs or full extracted pages to public issues without permission.

---

## 🚀 Quick Start

### 1. Requirements

| Requirement | Details |
|---|---|
| OS | Linux, macOS, and Windows 10/11 (PowerShell scripts provided for Windows) |
| Python | 3.12 (installed by the setup script if needed) |
| Installer | [`uv`](https://docs.astral.sh/uv/) |
| GPU | Optional; MinerU chooses a compatible runtime where available. GPU backends vary by OS and hardware. |
| CPU | CPU inference is available; processing may be significantly slower |
| Storage | Several GB for Python packages and model weights; additional space for PDFs and extracted output |
| Internet | Needed for initial package and model downloads |

**Platform notes:** Install [`uv`](https://docs.astral.sh/uv/getting-started/installation/) first; it manages the project Python environment. Linux and macOS use the Bash scripts under `scripts/`; Windows uses the `.ps1` PowerShell scripts. MinerU provides platform-dependent runtimes, so the same GPU backend is not available on every OS. If native Windows installation or inference is problematic, use Windows Subsystem for Linux 2 (WSL 2) with a supported Linux setup. macOS users can use CPU inference or supported Apple hardware runtimes.

The full extraction workflow has been tested on Ubuntu 26.04, Python 3.12, MinerU 4.2.3, and an NVIDIA RTX 4060 Laptop GPU. The wrapper unit tests run in the GitHub Actions matrix on Linux, Windows, and macOS; native model-download and full-paper inference have not yet been validated on all three platforms.

### 2. Install

**Linux and macOS (Bash):**

```bash
git clone https://github.com/HosseinRezaei951/scientific-document-intelligence.git
cd scientific-document-intelligence
./scripts/setup.sh
```



**Windows (PowerShell):**

```powershell
git clone https://github.com/HosseinRezaei951/scientific-document-intelligence.git
cd scientific-document-intelligence
Set-ExecutionPolicy -Scope Process Bypass
.\scripts\setup.ps1
```



The setup script creates a local Python 3.12 environment, installs MinerU and wrapper dependencies, applies the version-checked compatibility adjustment, downloads the Standard model set, verifies model files, and checks the environment. The first setup may take a while and download several GB. The direct dependency pins are documented in `pyproject.toml`; installers resolve platform-compatible wheels for the current OS rather than relying on a machine-specific frozen package list.

### 3. Extract your first paper

**Linux and macOS:**

```bash
./scripts/run.sh --file /path/to/your-paper.pdf
```

**Windows:**

```powershell
.\scripts\run.ps1 --file "C:\path\to\your-paper.pdf"
```

Your results will be saved in `output/your-paper/`. Open the generated `.md` file with any Markdown editor to read the extracted paper and figures.

**That's it — you're ready to process your research papers.** 🎉

## 📚 Usage

The Bash examples below work on Linux/macOS. On Windows, replace `./scripts/run.sh` with `.\scripts\run.ps1` and use PowerShell path syntax.

### Process one PDF

```bash
./scripts/run.sh --file /path/to/paper.pdf --out ./results
```

### Process a folder

```bash
./scripts/run.sh --dir /path/to/papers --out ./results
```

### Include nested folders

```bash
./scripts/run.sh --dir /path/to/papers --recursive --out ./results
```

### Use the default input folder

Place PDFs in `input/pdfs/` and run the wrapper without an input argument:

```bash
mkdir -p input/pdfs
cp /path/to/papers/*.pdf input/pdfs/
./scripts/run.sh
```

PowerShell equivalent:

```powershell
New-Item -ItemType Directory -Force input/pdfs | Out-Null
Copy-Item "C:\papers\*.pdf" input/pdfs/
.\scripts\run.ps1
```

### Process selected pages

```bash
./scripts/run.sh --file paper.pdf --pages 1-5,8
```

### Reprocess a document

Successful unchanged files are skipped. To extract again:

```bash
./scripts/run.sh --file paper.pdf --force
```

### CPU-only mode

```bash
./scripts/run.sh --file paper.pdf --cpu
```

### Options

| Option | Description |
|---|---|
| `--file PATH` | Process a single PDF |
| `--dir PATH` | Process PDFs in a directory |
| `--out PATH` | Output directory (default: `output/`) |
| `--recursive` | Include nested directories |
| `--force` | Reprocess even if a successful output exists for the same source checksum |
| `--tier {flash,basic,standard,advanced}` | Select MinerU parsing tier (default: `standard`) |
| `--pages RANGE` | Limit pages, e.g. `1-5,8` |
| `--cpu` | Force CPU inference |

Run `./scripts/run.sh --help` (Linux/macOS) or `./scripts/run.ps1 --help` (Windows) to see the current command-line options.

## 🖥️ Optional graphical interface

The project includes a launcher for the MinerU WebUI:

```bash
./scripts/start_webui.sh
```

Windows PowerShell:

```powershell
.\scripts\start_webui.ps1
```

Then open **http://127.0.0.1:7860** in your browser. It listens on localhost by default and processes one document at a time. Configure the address/port with `MINERU_WEBUI_HOST` and `MINERU_WEBUI_PORT`.

For CPU mode on Linux/macOS:

```bash
MINERU_MODEL_ONNX_DEVICE=cpu MINERU_LLAMA_CPP_BACKEND=cpu ./scripts/start_webui.sh
```

For CPU mode on Windows PowerShell:

```powershell
$env:MINERU_MODEL_ONNX_DEVICE = 'cpu'
$env:MINERU_LLAMA_CPP_BACKEND = 'cpu'
.\scripts\start_webui.ps1
```

## 🧰 Maintenance and diagnostics

| Task | Linux/macOS | Windows PowerShell |
|---|---|---|
| Environment diagnostics | `./scripts/check_environment.sh` | `./scripts/check_environment.ps1` |
| GPU/runtime check | `./scripts/check_gpu.sh` | `./scripts/check_gpu.ps1` |
| Download/verify models | `./scripts/download_models.sh` | `./scripts/download_models.ps1` |
| Clean temporary files | `./scripts/clean_temp.sh` | `./scripts/clean_temp.ps1` |
| Run tests | `./scripts/test.sh` | `./scripts/test.ps1` |

The optional global `mineru` helper can be installed on Linux/macOS with `./scripts/install_command.sh`. The installer does not overwrite an existing unrelated command.

## ⚙️ Configuration

- `config/settings.yaml` — default parsing tier, recursive discovery, and skip-existing behavior.
- `config/mineru.yaml` — MinerU model source, backend, device, and model-cache settings.

The ONNX device is set to `auto` so MinerU can select a compatible accelerator or fall back to CPU on different platforms. Input/output folders use the documented defaults (`input/pdfs/` and `output/`); use `--dir` or `--out` to override them. Launch scripts set `MINERU_HOME` to the repository directory, so models are kept in `models/`. Configuration changes to model/backend settings may require downloading or verifying models again.

## 🧪 Tests

The wrapper's tests use Python's `unittest` framework and cover PDF discovery and argument handling, metadata extraction, output validation, image-path rewriting, table/equation estimates, ZIP extraction safety, and child-process cleanup.

```bash
./scripts/test.sh
```

Windows PowerShell:

```powershell
.\scripts\test.ps1
```

GitHub Actions runs these lightweight tests on Linux, Windows, and macOS. They validate the wrapper logic and launcher-path handling, but do not replace a real extraction test using downloaded MinerU models.

## 🔒 Privacy and limitations

- PDFs are processed locally by the installed MinerU stack; the project does not intentionally send uploaded documents to a remote extraction service.
- Local logs and metadata may include filenames and source paths. Treat generated outputs and logs as private if your documents are sensitive.
- Extraction quality depends on PDF quality, layout, language, selected models, and MinerU. Always check important tables, equations, citations, and metadata against the original paper.
- Some metadata is inferred from extracted content and may be missing or inaccurate.
- This repository does not redistribute MinerU model weights or paper PDFs. Respect the copyright and license of documents and dependencies.

## 🩺 Troubleshooting

### Setup or model downloads fail

Check your internet connection, available disk space, and whether the model-hosting services are reachable. Run the platform's `check_environment` script to collect system information. If you use a proxy, configure the proxy environment variables supported by your package/model downloader before setup; this project no longer assumes a Linux-only local proxy detector.

### GPU is not detected or inference fails

On Linux/macOS, run `./scripts/check_gpu.sh`; on Windows PowerShell, run `./scripts/check_gpu.ps1`. If available, `nvidia-smi` can also inspect the NVIDIA driver and GPU. You can try a CPU run to determine whether the problem is GPU/backend-specific:

```bash
./scripts/run.sh --file paper.pdf --cpu
```

CPU extraction can be much slower. Consult MinerU's upstream installation and backend documentation for GPU-specific requirements.

### An existing output is skipped

The wrapper skips an already-successful extraction when the input file checksum matches. Add `--force` to run it again.

### Extraction is incomplete or incorrect

PDF layout, scans, embedded fonts, language, and table complexity can affect results. Try another supported parsing tier or selected page range, then compare the generated Markdown and figures with the original PDF. Please report reproducible issues with sanitized logs and environment details.

## 🗺️ Roadmap

Ideas for future improvements:

- [ ] Add a short extraction demo/GIF and more before/after examples.
- [ ] Add a configurable output format and extraction profile.
- [ ] Improve metadata validation and export for literature-management workflows.
- [ ] Add optional machine-readable collection summaries for batch runs.
- [ ] Add more platform testing and troubleshooting recipes.

Have an idea? [Review the feature-request template](.github/ISSUE_TEMPLATE/feature_request.md) or contribute it!

## 🤝 Contributing

Contributions, bug reports, documentation improvements, and real-world extraction examples are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md) for the lightweight development workflow.

If you use this project, please consider:

- ⭐ **Starring the repository** to help other researchers find it.
- 🐛 Reporting a bug when a paper does not extract as expected (include logs with private paths and paper content removed).
- 💡 Suggesting a feature that would improve your workflow.
- 🔀 Contributing a fix, documentation improvement, or test.

## 🙏 Acknowledgements

This project is powered by **[MinerU](https://github.com/opendatalab/MinerU)**. We gratefully acknowledge the MinerU team and contributors for the document-parsing models and tools that perform the core extraction. Visit the upstream repository for its documentation, releases, and license.

## 📄 License

This project is licensed under the **MIT License**. See [LICENSE](LICENSE). This license applies to this repository's original code and documentation; third-party models, dependencies, papers, and other referenced material remain subject to their own terms.

---

<div align="center">

### Found it useful?

**Give it a ⭐ star — it helps researchers and developers discover this project.**

Have a question or an idea? Use the [issue tracker](https://github.com/HosseinRezaei951/scientific-document-intelligence/issues), and let's improve it together.

</div>
