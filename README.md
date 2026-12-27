# VERITAS
**Image Forensics & Digital Authenticity Intelligence** · Local research MVP 1.0

**ForgeHacks December 2026 · AI + Cybersecurity**

A landlord asks for a deposit today. Can you trust the photo in the listing? VERITAS helps renters and moderators inspect the file locally, check signed provenance and see whether a routine edit changes an AI detector's answer. A photo alone cannot verify a seller or property.

**Try the demo** — Choose **Sunset valley**, select **Analyze image**, then open **Compare** and run the center crop. The two models disagree on the original. One changes by about seven percentage points after cropping. The report stays inconclusive. Check the listing independently before paying.

![Workspace](docs/workspace.png)

## Windows quick start

1. Choose **Code → Download ZIP** on GitHub and use **Extract All**. Open the folder containing **Start-VERITAS.cmd**. Install Node.js 24 with npm so the launcher can build the frontend on the first run. Do not launch from inside the ZIP. Use a writable folder.
2. Double-click **Start-VERITAS.cmd**. Use 64-bit Python 3.13 or 3.12, available as python. If you have the separate prebuilt VERITAS-Windows.zip bundle, you can skip Node.js. The launcher creates .venv in the project folder and installs dependencies. First run needs internet access, roughly 697 MB for both weights plus dependencies, 3 GB of disk and at least 4 GB free RAM. Review the noncommercial Swin terms below.
3. Wait until Uvicorn reports that it is running. Open [127.0.0.1:3000](http://127.0.0.1:3000) and keep the window open. Press Ctrl+C to stop. Close other apps using port 3000, including the previous VERITY launcher.

If you already downloaded VERITY’s two model files, **copy** model.onnx and model.safetensors into this new veritas folder before starting. The launcher checks the digests and skips the downloads. Keep the original installation in its own folder. Do not copy its virtual environment.

For Command Prompt, type cmd in File Explorer’s address bar while inside the extracted veritas folder. Run this one command.

```cmd
python start_veritas.py
```

If the Python command is unavailable, install Python with its PATH option. For DLL errors check the Microsoft Visual C++ x64 runtime. The Windows dependency resolution was checked, but native Windows execution remains untested. A Linux checkout with Python 3.12 and Node 24 was used for verification.

## Start from source

From the root containing backend, frontend and samples, install Python 3.12 and Node 24. On Linux use the following commands.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r backend/requirements-linux.lock
(cd frontend && npm ci && npm run build)
python backend/detector.py
python backend/vit.py
python -m uvicorn backend.main:app --host 127.0.0.1 --port 3000
```

Use backend/requirements.txt for the portable top-level pins. Skip both weight installers for a measurement-only server. Check [health](http://127.0.0.1:3000/api/v1/health) for model availability and [OpenAPI](http://127.0.0.1:3000/docs) for schemas. Installers validate publisher file digests. Move a corrupt file aside before retrying, then restart the server. No user file goes to an inference provider.

## First investigation

Choose **Sunset valley**, a documented FLUX image. Analyze it and open File & provenance, Forensics and Regions. Both models can be wrong. For the fixture, Swin gives its artificial class about 0.3% and ViT gives FAKE about 96.9%. The report flags disagreement. Compare a center crop and inspect the separate changes.

![Report](docs/report.png)
![Overlapping regional measurements](docs/regions.png)

- SHA-256, content and MIME checks, selected EXIF, XMP hints, IPTC count, ICC size, JPEG tables and experimental C2PA verification.
- RGB and residual measurements, radial FFT, directional energy, Haar sub-bands, block DCT, overlapping patches, zoom, opacity and region inspection. No device fingerprinting or confirmed edit localization.
- Print / PDF uses the browser's Save as PDF with A4 print styles. JSON includes the full primary report and any live comparison. CSV flattens primary numerical measurements. Print and CSV target the primary file. Exported previews and metadata may be sensitive.
- Investigations stay in memory unless saved. History is stored in the same browser profile and origin. Settings controls session autosave, default models, patch width, contrast and history cleanup. Reopen the original file for further transformations.
- Research shows the recorded experiment and its failures. See [dataset instructions](docs/datasets.md) to run your own local manifest.

## Measured limitations

The seven development originals consist of four photos and three generated images. Swin got 2/7 correct and ViT 3/7. The offline joint-feature logistic regression got 3/7, the same as simple concatenation. Frequency alone got 4/7. The report policy abstained on every original and every variant. There were **no decided cases** for estimating selective accuracy. This is an inspection and research tool. Do not use it to accuse someone, moderate automatically or certify evidence.

[Raw experiment results](benchmarks/results.json) · [Verification report](docs/verification.md) · [Research view](docs/research.png)

## Tests and reproduction

Use both models for these tests. Run the web server first in another terminal for the browser flow. The browser check refreshes screenshots. The benchmark rewrites the recorded results. The CI workflow is manual because it downloads licensed weights.

```bash
python -m pytest -q
python -m benchmarks.run
python -m pip install playwright
python -m playwright install chromium
python frontend/e2e.py
cd frontend
npm test
npm audit
```

From the root on Windows, use .venv\\Scripts\\python.exe in place of python after the launcher creates the environment. The script scripts/package.py produces both release archives from the Git checkout after building the frontend.

## Docker

Build frontend/dist first with npm ci and npm run build inside frontend, or use the prebuilt Windows ZIP. From the root run the first command for a measurement-only container. For both detectors, use the second command instead after downloading both weights. The nonroot container needs read permission on the two mounted files.

```bash
docker compose up --build
docker compose -f compose.yaml -f compose.models.yaml up --build
```

For a managed proxy requiring a private CA, supply your trusted bundle at build time with `docker build --secret id=ca,src=/etc/ssl/certs/ca-certificates.crt -t veritas:release .`. Keep TLS verification enabled. Use a single-user loopback deployment. There is no public authentication layer.

## Technical and scientific documentation

- [Architecture and browser database schema](docs/architecture.md) · [API](docs/api.md) · [Security and privacy](docs/security.md)
- [Methodology](docs/methodology.md) · [Research map and bibliography](docs/research-map.md) · [Model cards](docs/model-cards.md)
- [Data and experiments](docs/datasets.md) · [Sample credits](samples/README.md) · [20-week proposal](docs/research-proposal.md)
- [Limits and roadmap](docs/limitations.md) · [Five review passes](docs/verification.md)

## License

Original code uses the [MIT license](LICENSE). Models, fonts, icons and fixtures retain their own terms. The [Organika model](https://huggingface.co/Organika/sdxl-detector) is CC BY-NC 3.0. Keep the two-model installation noncommercial. [dima806](https://huggingface.co/dima806/ai_vs_real_image_detection) declares Apache 2.0. Neither model is bundled. VERITAS is a provisional name.
