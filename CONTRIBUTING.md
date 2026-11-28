# Contributing

Thank you for helping improve Scientific Document Intelligence! Contributions of code, documentation, bug reports, and reproducible extraction examples are welcome.

## Before opening an issue

- Check whether a similar issue already exists.
- For extraction failures, include the command, operating system, Python/MinerU versions, selected tier, and relevant sanitized logs.
- Do not upload copyrighted papers, private PDFs, credentials, full local paths, or personally identifying information without permission.

## Development setup

1. Clone the repository and run `./scripts/setup.sh` to create the local environment.
2. Make a focused change with a clear reason.
3. Run `./scripts/test.sh` and `git diff --check`.
4. Update documentation when behavior or command options change.

## Pull requests

- Keep changes focused and explain the problem and expected behavior.
- Add or update tests for meaningful logic changes.
- Include environment and verification details for extraction-related changes.
- Do not commit PDFs, model files, generated output, logs, temporary files, or secrets.

## Reporting extraction quality

When possible, report a reproducible case with the paper's public title/DOI, page number(s), selected MinerU tier, and a brief description of the issue. Screenshots or small synthetic PDFs are preferred over copyrighted full documents.
