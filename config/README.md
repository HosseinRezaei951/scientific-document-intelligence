# Configuration

- `settings.yaml` controls wrapper defaults: the MinerU parsing tier, recursive PDF discovery, and skipping unchanged successful files.
- `mineru.yaml` configures MinerU's model source, backend, device, and model-cache directory. The launch scripts set `MINERU_HOME` to the project root so model weights stay in this checkout's `models/` folder. For manual MinerU invocation, set `MINERU_HOME` and `MINERU_CONFIG` yourself.
- The wrapper's default folders are `input/pdfs/`, `output/`, `logs/`, and `temp/`. The output directory can be overridden with `--out`; the input directory can be selected with `--dir`.
- MinerU may create `.lock` files beside its configuration while updating settings. These are runtime files and should not be committed.

Keep wrapper behavior defaults in `settings.yaml`; keep model/backend choices in `mineru.yaml`.
