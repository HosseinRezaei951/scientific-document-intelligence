from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import process_pdfs  # noqa: E402


class ProcessPdfHelpersTests(unittest.TestCase):
    def test_mineru_executable_uses_platform_virtualenv_layout(self) -> None:
        root = Path("project")
        self.assertEqual(process_pdfs.mineru_executable(root, windows=False), root / ".venv" / "bin" / "mineru-kit")
        self.assertEqual(process_pdfs.mineru_executable(root, windows=True), root / ".venv" / "Scripts" / "mineru-kit.exe")

    def test_gpu_process_query_parser_matches_pid_and_memory(self) -> None:
        output = "123, mineru, 512\n456, other.exe, 1024\ninvalid row\n"
        self.assertEqual(process_pdfs.parse_gpu_process_rows(output, 123), [{
            "pid": 123,
            "process_type": "C",
            "process_name": "mineru",
            "memory_used_mb": 512,
        }])

    def test_terminate_child_stops_running_process(self) -> None:
        process = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"])
        process_pdfs.terminate_child(process)
        self.assertIsNotNone(process.poll())

    def test_safe_extract_rejects_path_traversal(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            archive = root / "unsafe.zip"
            with zipfile.ZipFile(archive, "w") as bundle:
                bundle.writestr("../outside.txt", "unsafe")
            with self.assertRaises(ValueError):
                process_pdfs.safe_extract(archive, root / "extracted")
            self.assertFalse((root / "outside.txt").exists())

    def test_prepare_output_rewrites_image_assets(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            archive = root / "result.zip"
            extracted = root / "extracted"
            stage = root / "stage"
            with zipfile.ZipFile(archive, "w") as bundle:
                bundle.writestr("paper.md", "# Paper\n\n![Figure](images/figure.png)\n")
                bundle.writestr("images/figure.png", b"test-image")
            process_pdfs.safe_extract(archive, extracted)
            stage.mkdir()
            markdown_path, image_count = process_pdfs.prepare_output(extracted, stage, "paper")
            self.assertEqual(image_count, 1)
            self.assertTrue((stage / "assets" / "images" / "figure.png").is_file())
            self.assertIn("assets/images/figure.png", markdown_path.read_text(encoding="utf-8"))

    def test_existing_output_requires_report_and_all_assets(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            (output / "assets").mkdir()
            (output / "paper.md").write_text("![Figure](assets/figure.png)\n", encoding="utf-8")
            (output / "assets" / "figure.png").write_bytes(b"image")
            (output / "extraction_report.json").write_text(json.dumps({"status": "success"}), encoding="utf-8")
            self.assertTrue(process_pdfs.existing_output_valid(output, "paper"))
            (output / "assets" / "figure.png").unlink()
            self.assertFalse(process_pdfs.existing_output_valid(output, "paper"))

    def test_document_metadata_uses_pdf_and_markdown_metadata(self) -> None:
        from pypdf import PdfWriter

        with tempfile.TemporaryDirectory() as directory:
            pdf = Path(directory) / "sample.pdf"
            writer = PdfWriter()
            writer.add_blank_page(width=612, height=792)
            writer.add_metadata({"/Title": "Sample Paper", "/Author": "A. Author", "/Keywords": "OCR; science"})
            with pdf.open("wb") as stream:
                writer.write(stream)
            markdown = "# Sample Paper\n\n## Abstract\nA short abstract.\n\n## Introduction\nBody. DOI 10.1234/example.doi.\n"
            result = process_pdfs.document_metadata(pdf, markdown)
            self.assertEqual(result["title"], "Sample Paper")
            self.assertEqual(result["authors"], ["A. Author"])
            self.assertEqual(result["page_count"], 1)
            self.assertEqual(result["keywords"], ["OCR", "science"])
            self.assertEqual(result["doi"], "10.1234/example.doi")
            self.assertEqual(result["abstract"], "A short abstract.")

    def test_document_metadata_falls_back_to_markdown_authors(self) -> None:
        from pypdf import PdfWriter

        with tempfile.TemporaryDirectory() as directory:
            pdf = Path(directory) / "sample.pdf"
            writer = PdfWriter()
            writer.add_blank_page(width=612, height=792)
            with pdf.open("wb") as stream:
                writer.write(stream)
            result = process_pdfs.document_metadata(pdf, "# Sample Paper\n\n**Alice Author**\n\n## Abstract\nText.\n")
            self.assertEqual(result["authors"], ["Alice Author"])

    def test_document_metadata_extracts_plain_author_lines(self) -> None:
        from pypdf import PdfWriter

        with tempfile.TemporaryDirectory() as directory:
            pdf = Path(directory) / "sample.pdf"
            writer = PdfWriter()
            writer.add_blank_page(width=612, height=792)
            with pdf.open("wb") as stream:
                writer.write(stream)
            markdown = (
                "# Deep Residual Learning\n\nKaiming He\n\nXiangyu Zhang\n\n"
                "Shaoqing Ren Jian Sun\n\nMicrosoft Research\n\n## Abstract\nText.\n"
            )
            result = process_pdfs.document_metadata(pdf, markdown)
            self.assertEqual(result["authors"], ["Kaiming He", "Xiangyu Zhang", "Shaoqing Ren", "Jian Sun"])

    def test_document_metadata_stops_author_scan_at_uppercase_abstract(self) -> None:
        from pypdf import PdfWriter

        with tempfile.TemporaryDirectory() as directory:
            pdf = Path(directory) / "sample.pdf"
            writer = PdfWriter()
            writer.add_blank_page(width=612, height=792)
            with pdf.open("wb") as stream:
                writer.write(stream)
            markdown = (
                "# Vision Transformer\n\n**Alice Author**, **Bob Author**\n\n"
                "## ABSTRACT\nText.\n\n**Inductive bias.** More text.\n"
            )
            result = process_pdfs.document_metadata(pdf, markdown)
            self.assertEqual(result["authors"], ["Alice Author", "Bob Author"])

    def test_markdown_table_and_equation_counts(self) -> None:
        markdown = (
            "| A | B |\n| --- | --- |\n| 1 | 2 |\n\n"
            "$$\nx = 1\n$$\n\n$$\ny = 2\n$$\n"
            "\\begin{aligned}z &= 3\\end{aligned}\n"
        )
        self.assertEqual(process_pdfs.count_markdown_tables(markdown), 1)
        self.assertEqual(process_pdfs.count_equations(markdown), 3)

    def test_cli_accepts_file_and_output_paths(self) -> None:
        args = process_pdfs.parse_args({}, [
            "--file", "/tmp/paper.pdf", "--out", "/tmp/results",
        ])
        self.assertEqual(args.file, Path("/tmp/paper.pdf"))
        self.assertEqual(args.out, Path("/tmp/results"))
        self.assertIsNone(args.directory)

    def test_cli_accepts_directory_and_output_paths(self) -> None:
        args = process_pdfs.parse_args({}, [
            "--dir", "/tmp/papers", "--out", "/tmp/results", "--recursive",
        ])
        self.assertEqual(args.directory, Path("/tmp/papers"))
        self.assertEqual(args.out, Path("/tmp/results"))
        self.assertTrue(args.recursive)

    def test_discover_pdfs_scans_and_excludes_output_directory(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            output = root / "output"
            nested = root / "nested"
            output.mkdir()
            nested.mkdir()
            (root / "first.pdf").touch()
            (nested / "second.PDF").touch()
            (output / "generated.pdf").touch()
            direct = process_pdfs.discover_pdfs(root, exclude=output)
            recursive = process_pdfs.discover_pdfs(root, recursive=True, exclude=output)
            self.assertEqual([path.name for path in direct], ["first.pdf"])
            self.assertEqual([path.name for path in recursive], ["first.pdf", "second.PDF"])


if __name__ == "__main__":
    unittest.main()
