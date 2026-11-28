#!/usr/bin/env python3
"""Batch scientific PDF extraction using the installed MinerU CLI."""

from __future__ import annotations

import argparse
import hashlib
import json
import logging
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import subprocess
import sys
import tempfile
import time
import zipfile
import yaml
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
INPUT_DIR = ROOT / "input" / "pdfs"
OUTPUT_DIR = ROOT / "output"
TEMP_DIR = ROOT / "temp"
LOG_DIR = ROOT / "logs"
def mineru_executable(root: Path = ROOT, windows: bool | None = None) -> Path:
    """Resolve the MinerU CLI installed in this project's virtual environment."""
    is_windows = os.name == "nt" if windows is None else windows
    scripts_dir = "Scripts" if is_windows else "bin"
    executable = "mineru-kit.exe" if is_windows else "mineru-kit"
    return root / ".venv" / scripts_dir / executable


MINERU = mineru_executable()
IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".bmp", ".tif", ".tiff", ".svg"}
IMAGE_LINK = re.compile(r"(!\[[^\]]*\]\()([^)]+)(\))")


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def append_jsonl(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(payload, ensure_ascii=False) + "\n")


def load_metadata(path: Path) -> dict | None:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None


def document_metadata(pdf: Path, markdown: str) -> dict:
    """Read only metadata present in the PDF or extracted document."""
    try:
        from pypdf import PdfReader

        reader = PdfReader(str(pdf))
        info = reader.metadata
        pages = len(reader.pages)
    except Exception:
        info = None
        pages = None

    def value(key: str) -> str | None:
        raw = getattr(info, key, None) if info else None
        cleaned = str(raw).strip() if raw else ""
        return cleaned or None

    title = value("title")
    if not title:
        heading = re.search(r"^#\s+(.+?)\s*$", markdown, re.MULTILINE)
        title = heading.group(1).strip() if heading else None

    raw_authors = value("author")
    if raw_authors:
        authors = [raw_authors]
    else:
        header = re.split(r"(?im)^#{1,6}\s*(?:abstract|introduction)\b", markdown, maxsplit=1)[0]
        bold_segments = re.findall(r"\*\*([^*]+)\*\*", header)
        authors = [name.strip(" ,") for segment in bold_segments for name in segment.split(",") if name.strip(" ,")]
        if not authors:
            excluded = {"research", "university", "institute", "department", "microsoft", "google", "laboratory", "school", "college", "center", "centre", "team"}
            for line in header.splitlines()[1:]:
                candidate = re.sub(r"<[^>]+>", "", line).strip()
                tokens = candidate.split()
                if not 2 <= len(tokens) <= 4 or any(word.lower() in excluded for word in tokens):
                    continue
                if not all(token[0].isupper() and all(char.isalpha() or char in ".'-’" for char in token) for token in tokens):
                    continue
                if len(tokens) == 4:
                    authors.extend((" ".join(tokens[:2]), " ".join(tokens[2:])))
                else:
                    authors.append(candidate)
    raw_keywords = value("keywords")
    keywords = [item.strip() for item in re.split(r"[;,]", raw_keywords) if item.strip()] if raw_keywords else []
    doi_match = re.search(r"\b10\.\d{4,9}/[-._;()/:A-Z0-9]+", markdown, re.IGNORECASE)
    abstract_match = re.search(
        r"(?is)(?:^|\n)\s*(?:#{1,6}\s*)?abstract\b[^\n]*\n(.*?)(?=\n\s*#{1,6}\s|\n\s*(?:1\.?\s+)?introduction\b|\Z)",
        markdown,
    )
    abstract = abstract_match.group(1).strip() if abstract_match else None
    return {
        "title": title,
        "authors": authors,
        "publication_year": None,
        "journal": None,
        "doi": doi_match.group(0).rstrip(".,;)") if doi_match else None,
        "abstract": abstract or None,
        "keywords": keywords,
        "page_count": pages,
    }


def count_markdown_tables(markdown: str) -> int:
    """Count Markdown table separator rows as a conservative table estimate."""
    return len(re.findall(r"^\|\s*[-:]+\s*\|", markdown, re.MULTILINE))


def count_equations(markdown: str) -> int:
    """Count display-math blocks and common equation environments."""
    return markdown.count("$$") // 2 + len(re.findall(r"\\begin\{(?:aligned|equation|gather)", markdown))


def gpu_snapshot() -> dict | None:
    """Capture system GPU memory and utilization without claiming process ownership."""
    try:
        result = subprocess.run(
            ["nvidia-smi", "--query-gpu=name,memory.used,memory.total,utilization.gpu", "--format=csv,noheader,nounits"],
            text=True, capture_output=True, timeout=5, check=True,
        )
        fields = [part.strip() for part in result.stdout.splitlines()[0].split(",")]
        if len(fields) != 4:
            return None
        return {
            "name": fields[0],
            "memory_used_mb": int(fields[1]),
            "memory_total_mb": int(fields[2]),
            "utilization_percent": int(fields[3]),
        }
    except (OSError, subprocess.SubprocessError, ValueError, IndexError):
        return None


def parse_gpu_process_rows(output: str, target_pid: int) -> list[dict]:
    """Parse the cross-platform CSV output of nvidia-smi compute-process queries."""
    samples: list[dict] = []
    for line in output.splitlines():
        fields = [part.strip() for part in line.split(",", 2)]
        if len(fields) != 3:
            continue
        try:
            pid, memory_mb = int(fields[0]), int(fields[2])
        except ValueError:
            continue
        if pid == target_pid:
            samples.append({
                "pid": pid,
                "process_type": "C",
                "process_name": fields[1],
                "memory_used_mb": memory_mb,
            })
    return samples


def monitor_gpu_process(process: subprocess.Popen, poll_seconds: float = 0.5) -> list[dict]:
    """Record nvidia-smi compute-process rows for the MinerU child while it runs."""
    samples: list[dict] = []
    query = ["nvidia-smi", "--query-compute-apps=pid,process_name,used_memory", "--format=csv,noheader,nounits"]
    while process.poll() is None:
        try:
            result = subprocess.run(query, text=True, capture_output=True, timeout=5, check=True)
            samples.extend(parse_gpu_process_rows(result.stdout, process.pid))
        except (OSError, subprocess.SubprocessError):
            break
        time.sleep(poll_seconds)
    return samples


def terminate_child(process: subprocess.Popen) -> None:
    """Stop a child process and escalate if it does not exit promptly."""
    if process.poll() is not None:
        return
    process.terminate()
    try:
        process.wait(timeout=5)
    except subprocess.TimeoutExpired:
        process.kill()
        process.wait()


def hardware_diagnostics() -> dict:
    """Read MinerU's selected runtimes and discovered GPU names."""
    try:
        result = subprocess.run([str(MINERU), "hardware", "info", "--json"], cwd=ROOT, text=True, capture_output=True, timeout=30, check=True)
        data = json.loads(result.stdout)
        runtimes = {item.get("name"): item for item in data.get("runtimes", [])}
        onnx = runtimes.get("onnx", {}).get("data", {})
        llama_devices = runtimes.get("llama-cpp", {}).get("data", {}).get("devices", [])
        discrete = next((item for item in llama_devices if item.get("kind") == "discrete"), None)
        selected = onnx.get("selected_device") or {}
        backend = onnx.get("backend", "onnx") if selected.get("device") == "gpu" else "cpu"
        requested_vlm_backend = os.environ.get("MINERU_LLAMA_CPP_BACKEND", "auto").lower()
        vlm_backend = "cpu" if requested_vlm_backend == "cpu" else (discrete.get("backend", "llama-cpp") if discrete else "cpu")
        return {
            "inference_backend": f"ONNX/{backend} + llama.cpp/{vlm_backend}",
            "small_model_device": selected.get("device"),
            "vlm_gpu": discrete.get("description") if discrete and requested_vlm_backend != "cpu" else None,
            "gpu_available": bool(selected.get("device") == "gpu" and discrete),
        }
    except (OSError, subprocess.SubprocessError, json.JSONDecodeError, KeyError, TypeError):
        return {"inference_backend": None, "small_model_device": None, "vlm_gpu": None, "gpu_available": None}


def existing_output_valid(output_path: Path, stem: str) -> bool:
    markdown_path = output_path / f"{stem}.md"
    report = load_metadata(output_path / "extraction_report.json")
    if not markdown_path.is_file() or not markdown_path.stat().st_size or not report or report.get("status") != "success":
        return False
    markdown = markdown_path.read_text(encoding="utf-8", errors="replace")
    for match in IMAGE_LINK.finditer(markdown):
        raw = match.group(2).strip().strip("<>")
        if raw.startswith(("http://", "https://", "data:", "file://", "#")):
            continue
        relative = raw.split("#", 1)[0].split("?", 1)[0]
        if relative and not (output_path / relative).is_file():
            return False
    return True


def safe_extract(archive: Path, destination: Path) -> None:
    destination_resolved = destination.resolve()
    with zipfile.ZipFile(archive) as bundle:
        for member in bundle.infolist():
            relative = PurePosixPath(member.filename)
            if relative.is_absolute() or ".." in relative.parts:
                raise ValueError(f"Unsafe path in MinerU archive: {member.filename}")
            target = (destination / Path(*relative.parts)).resolve()
            if not target.is_relative_to(destination_resolved):
                raise ValueError(f"Archive path escapes output directory: {member.filename}")
        bundle.extractall(destination)


def prepare_output(extracted: Path, stage: Path, stem: str) -> tuple[Path, int]:
    markdown_files = sorted(extracted.rglob("*.md"), key=lambda p: p.stat().st_size, reverse=True)
    if not markdown_files:
        raise RuntimeError("MinerU archive did not contain a Markdown document")
    source_markdown = markdown_files[0]
    markdown = source_markdown.read_text(encoding="utf-8", errors="replace")
    if not markdown.strip():
        raise RuntimeError("MinerU produced an empty Markdown document")

    assets_dir = stage / "assets"
    assets_dir.mkdir(parents=True, exist_ok=True)
    image_count = 0
    for image in source_markdown.parent.rglob("*"):
        if not image.is_file() or image.suffix.lower() not in IMAGE_SUFFIXES:
            continue
        relative = image.relative_to(source_markdown.parent)
        if relative.parts and relative.parts[0] == "assets":
            target = stage / relative
            rewritten = relative
        else:
            target = assets_dir / relative
            rewritten = Path("assets") / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(image, target)
        if rewritten != relative:
            markdown = markdown.replace(relative.as_posix(), rewritten.as_posix())
        image_count += 1

    markdown_path = stage / f"{stem}.md"
    markdown_path.write_text(markdown, encoding="utf-8")

    missing_assets: list[str] = []
    for match in IMAGE_LINK.finditer(markdown):
        raw = match.group(2).strip().strip("<>")
        if raw.startswith(("http://", "https://", "data:", "file://", "#")):
            continue
        relative = raw.split("#", 1)[0].split("?", 1)[0]
        if relative and not (stage / relative).is_file():
            missing_assets.append(relative)
    if missing_assets:
        raise RuntimeError("Missing Markdown image assets: " + ", ".join(missing_assets[:8]))
    return markdown_path, image_count


def parse_one(pdf: Path, output_path: Path, tier: str, pages: str | None, force: bool, skip_existing: bool, hardware: dict) -> tuple[bool, str]:
    started = time.monotonic()
    gpu_before = gpu_snapshot()
    file_hash = sha256(pdf)
    metadata_path = output_path / "metadata.json"
    markdown_path = output_path / f"{pdf.stem}.md"
    previous = load_metadata(metadata_path)
    if skip_existing and not force and previous and previous.get("sha256") == file_hash and existing_output_valid(output_path, pdf.stem):
        return True, "unchanged"

    TEMP_DIR.mkdir(parents=True, exist_ok=True)
    stage_parent = Path(tempfile.mkdtemp(prefix=f"{pdf.stem}-", dir=TEMP_DIR))
    stage = stage_parent / "result"
    extracted = stage_parent / "extracted"
    archive = stage_parent / "result.zip"
    stage.mkdir()
    extracted.mkdir()
    try:
        command = [str(MINERU), "parse", str(pdf), "--output", str(archive), "--format", "zip", "--tier", tier]
        if pages:
            command.extend(["--pages", pages])
        environment = os.environ.copy()
        environment["MINERU_CONFIG"] = str(ROOT / "config" / "mineru.yaml")
        stdout_path = stage_parent / "mineru.stdout.log"
        stderr_path = stage_parent / "mineru.stderr.log"
        with stdout_path.open("w", encoding="utf-8") as stdout_file, stderr_path.open("w", encoding="utf-8") as stderr_file:
            process = subprocess.Popen(command, cwd=ROOT, env=environment, text=True, stdout=stdout_file, stderr=stderr_file)
            try:
                gpu_process_samples = monitor_gpu_process(process)
                return_code = process.wait()
            except KeyboardInterrupt:
                terminate_child(process)
                raise
        log_text = stdout_path.read_text(encoding="utf-8", errors="replace") + stderr_path.read_text(encoding="utf-8", errors="replace")
        with (LOG_DIR / "application.log").open("a", encoding="utf-8") as log:
            log.write(f"\n[{utc_now()}] {pdf}\n{log_text}\n")
        if return_code:
            raise RuntimeError(f"MinerU exited with code {return_code}: {log_text[-3000:]}")
        if not archive.is_file() or archive.stat().st_size == 0:
            raise RuntimeError("MinerU did not create a non-empty ZIP result")

        safe_extract(archive, extracted)
        markdown, image_count = prepare_output(extracted, stage, pdf.stem)
        markdown_text = markdown.read_text(encoding="utf-8")
        document_fields = document_metadata(pdf, markdown_text)
        pages_total = document_fields["page_count"]
        gpu_after = gpu_snapshot()
        duration = round(time.monotonic() - started, 3)
        metadata = {
            **document_fields,
            "source_filename": pdf.name,
            "source_path": str(pdf.resolve()),
            "sha256": file_hash,
            "source_size_bytes": pdf.stat().st_size,
            "source_mtime_ns": pdf.stat().st_mtime_ns,
            "page_count": pages_total,
            "extraction_tool": "MinerU",
            "extraction_version": "4.2.3",
            "parsing_tier": tier,
            "inference_backend": (hardware.get("inference_backend") or "").split(" + ")[0] if tier in {"flash", "basic"} else hardware.get("inference_backend"),
            "selected_small_model_device": hardware.get("small_model_device"),
            "selected_vlm_gpu": None if tier in {"flash", "basic"} else hardware.get("vlm_gpu"),
            "processing_date": utc_now(),
        }
        report = {
            "status": "success",
            "pages_processed": pages_total,
            "figures_and_images_extracted": image_count,
            "tables_detected": count_markdown_tables(markdown_text),
            "equations_detected": count_equations(markdown_text),
            "processing_seconds": duration,
            "parsing_tier": tier,
            "gpu_available": hardware.get("gpu_available"),
            "gpu_inference_verified": bool(gpu_process_samples),
            "gpu_process_pid": process.pid,
            "gpu_process_type": gpu_process_samples[0]["process_type"] if gpu_process_samples else None,
            "gpu_process_name": gpu_process_samples[0]["process_name"] if gpu_process_samples else None,
            "gpu_process_memory_peak_mb": max((sample["memory_used_mb"] for sample in gpu_process_samples), default=None),
            "gpu_note": "GPU inference is marked verified only when nvidia-smi lists the MinerU parser process on the RTX 4060 during extraction.",
            "gpu_name": (gpu_after or gpu_before or {}).get("name"),
            "gpu_memory_before_mb": gpu_before.get("memory_used_mb") if gpu_before else None,
            "gpu_memory_after_mb": gpu_after.get("memory_used_mb") if gpu_after else None,
            "gpu_memory_total_mb": (gpu_after or gpu_before or {}).get("memory_total_mb"),
            "gpu_utilization_after_percent": gpu_after.get("utilization_percent") if gpu_after else None,
            "markdown": str(output_path / markdown.name),
            "warnings": [],
        }
        (stage / "metadata.json").write_text(json.dumps(metadata, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        (stage / "extraction_report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        if output_path.exists():
            shutil.rmtree(output_path)
        shutil.move(str(stage), str(output_path))
        append_jsonl(LOG_DIR / "successful_jobs.jsonl", {**metadata, "status": "success", "processing_seconds": duration})
        return True, "processed"
    finally:
        shutil.rmtree(stage_parent, ignore_errors=True)


def load_settings() -> dict:
    path = ROOT / "config" / "settings.yaml"
    try:
        value = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        return value if isinstance(value, dict) else {}
    except (OSError, yaml.YAMLError):
        return {}


def parse_args(settings: dict, argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Process scientific PDFs with the local MinerU installation.")
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--file", type=Path, help="Process one PDF file.")
    source.add_argument("--dir", dest="directory", type=Path, help="Process PDF files in this directory.")
    parser.add_argument("--out", type=Path, default=OUTPUT_DIR, help="Output root directory (default: output/).")
    parser.add_argument("--force", action="store_true", help="Reprocess PDFs even when their source checksum is unchanged.")
    parser.add_argument("--cpu", action="store_true", help="Force CPU inference for ONNX and llama.cpp.")
    default_tier = settings.get("mineru", {}).get("tier", "standard")
    parser.add_argument("--tier", choices=("flash", "basic", "standard", "advanced"), default=default_tier)
    parser.add_argument("--pages", help="Optional page range, e.g. 1-5,8.")
    default_recursive = bool(settings.get("processing", {}).get("recursive", False))
    parser.add_argument("--recursive", action="store_true", default=default_recursive, help="Scan input/pdfs recursively.")
    return parser.parse_args(argv)


def discover_pdfs(directory: Path, recursive: bool = False, exclude: Path | None = None) -> list[Path]:
    """Find PDFs in a directory, optionally excluding an output subtree."""
    pattern = "**/*" if recursive else "*"
    excluded = exclude.resolve() if exclude else None
    return sorted(
        path.resolve()
        for path in directory.glob(pattern)
        if path.is_file()
        and path.suffix.lower() == ".pdf"
        and (excluded is None or not path.resolve().is_relative_to(excluded))
    )


def main() -> int:
    settings = load_settings()
    args = parse_args(settings)
    if not MINERU.is_file():
        print("MinerU is not installed. Run ./scripts/setup.sh first.", file=sys.stderr)
        return 2
    if args.cpu:
        os.environ["MINERU_MODEL_ONNX_DEVICE"] = "cpu"
        os.environ["MINERU_LLAMA_CPP_BACKEND"] = "cpu"
    output_root = args.out.expanduser().resolve()
    if args.file:
        candidate = args.file.expanduser().resolve()
        if not candidate.is_file() or candidate.suffix.lower() != ".pdf":
            print(f"Input file is not a readable PDF: {candidate}", file=sys.stderr)
            return 2
        pdfs = [candidate]
    else:
        input_root = args.directory.expanduser().resolve() if args.directory else INPUT_DIR
        if not input_root.is_dir():
            print(f"Input directory does not exist: {input_root}", file=sys.stderr)
            return 2
        pdfs = discover_pdfs(input_root, args.recursive, output_root)
    if not pdfs:
        location = candidate.parent if args.file else input_root
        print(f"No PDF files found in {location}.")
        return 0

    LOG_DIR.mkdir(parents=True, exist_ok=True)
    output_root.mkdir(parents=True, exist_ok=True)
    (LOG_DIR / "successful_jobs.jsonl").touch(exist_ok=True)
    (LOG_DIR / "failed_jobs.jsonl").touch(exist_ok=True)
    logging.basicConfig(filename=LOG_DIR / "application.log", level=logging.INFO, encoding="utf-8")
    hardware = hardware_diagnostics()
    successes = failures = 0
    seen_outputs: set[Path] = set()
    for pdf in pdfs:
        try:
            digest = sha256(pdf)
            output_path = output_root / pdf.stem
            if output_path in seen_outputs:
                output_path = output_root / f"{pdf.stem}-{digest[:8]}"
            seen_outputs.add(output_path)
            skip_existing = bool(settings.get("processing", {}).get("skip_existing", True))
            ok, status = parse_one(pdf, output_path, args.tier, args.pages, args.force, skip_existing, hardware)
            if ok:
                successes += 1
                print(f"[{status}] {pdf.name} -> {output_path}")
        except Exception as exc:
            failures += 1
            error = {"filename": pdf.name, "source_path": str(pdf), "status": "failed", "error": str(exc), "processing_date": utc_now()}
            append_jsonl(LOG_DIR / "failed_jobs.jsonl", error)
            logging.exception("Failed to process %s", pdf)
            print(f"[failed] {pdf.name}: {exc}", file=sys.stderr)
    print(f"Completed: {successes} succeeded, {failures} failed.")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
