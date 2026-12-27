# VERITAS 1.0 verification • 27 December 2026

**Disposition** Local research MVP. No scientific validation for automated classification, device attribution, generator identification or forensic certification. These are five engineering review passes by the implementing assistant. No independent external auditor was involved.

## 1. Scientific correctness

**High.** The earlier policy let a single confident model determine a result. Replaced it with explicit abstention and separate C2PA states. Replayed the supplied numbers and declaration strings as policy tests only. The 99.6% / 58.7% camera case is inconclusive. The 95.5% / 66.1% case with a valid, unconfirmed trainedAlgorithmicMedia declaration yields limited AI evidence and no decision. No original user files were available for independent reruns. Constant-field, stripe, Haar energy and correlation tests passed. Separated radial energy sums from annular PSD means. Numerical Gaussian residuals and the legacy display have different rounding, as documented.

**Open.** No validated relation between residuals and sensor identity, no ground-truth localization masks, no measured physical light reconstruction. Literature review targeted primary sources. No full Deep Research report or systematic novelty audit.

## 2. Software and integration

**High.** Narrow images could leave spatial grids unsupported. Added bounded checks and module isolation. An injected spectral failure preserved regional results. An extreme aspect ratio returned insufficient spatial support without losing block diagnostics. Hash, MIME, transform, animated image, manifest and API contract checks were rerun.

**Results.** 22 pytest cases passed under Python 3.12, with one Starlette test-client deprecation warning. Strict TypeScript and Vite build passed with nonfatal Lucide module directives. Ruff isolated E4, E7, E9, F and I checks passed. npm ci succeeded. Tested desktop and mobile Chromium flows, history save/reload/open/delete, exports and chart controls. Docker Compose configurations parsed. The initial container build needed the host CA bundle as a BuildKit secret. Combining copy layers resolved an intermediate disk exhaustion error. The final read-only nonroot image ran without weights and with both read-only weights, reproducing the valley scores with networking disabled. ONNX Runtime emitted a device-ID persistence warning on the read-only filesystem. Telemetry events are disabled in detector setup.

**Open.** No native Windows runtime, hosted CI run or simultaneous high-volume load test. Portable dependencies were checked by pip resolution for 64-bit Windows Python 3.13 on the same pins. The launcher and pinned dependencies derive from the earlier application. Hosted multi-user operation was outside this release.

## 3. Security and privacy

**High.** Rejected incorrect content types, cross-origin browser submissions, unknown hosts, invalid signatures, oversized files, invalid parameters and animation. Tests exercised rate limiting, metadata allowlisting and browser deletion. No uploaded original is saved by the application. Check the [security notes](security.md) before handling sensitive data.

**Medium, open dependency finding.** npm audit found zero issues. pip-audit flagged Pillow CVE-2026-137940 in the 37-package Linux freeze. No fix was listed. The affected ImageMath operators are unused. No general security guarantee follows. No production account isolation, hardened process sandbox or verified secure erasure.

**Credential check.** The official [C.jpg fixture](https://github.com/contentauth/c2pa-rs/blob/main/sdk/tests/fixtures/C.jpg) returned Valid with trust unconfirmed in the API. A byte-appended copy returned Verification failed. Both retained the declared algorithmicMedia action and abstained. This general term is distinct from trainedAlgorithmicMedia. Trusted outcomes have unit coverage with constructed inputs only.

## 4. Machine learning integrity

**High.** Seven original files, four photographs and three synthetic images. Each appears in 12 conditions, giving 84 measurements per run. Two runs with and without the generalized manifest loader matched all condition metrics and all analyzed file digests. The second run measured about 954 ms median total time on originals and 1,308,780 KiB peak process RSS on shared Linux CPU. Timings are environment dependent. See [full results](../benchmarks/results.json).

|Method on originals|Correct|Photos falsely flagged|Generated examples missed|
|---|---:|---:|---:|
|Swin|2/7|2/4|3/3|
|ViT|3/7|4/4|0/3|
|Frequency only|4/7|2/4|1/3|
|Simple concatenation|3/7|2/4|2/3|
|Joint features|3/7|2/4|2/3|

The policy abstained 84/84 times. Selective accuracy, false alarm rate among decided photos and recall among decided AI images are undefined. These results demonstrate no validated benefit from the joint features. The same development sample informed engineering. Grouping, checksum and near-duplicate checks cannot exclude external training overlap. Threshold selection, calibration and a genuine independent unseen-device and generator evaluation remain open.

## 5. Product honesty and usability

**Medium.** Removed the earlier numerical vote threshold from user-facing explanations, kept class scores explicitly uncalibrated, added a module execution record and labeled simulated screenshot processing. Original launch instructions have separate Windows and Linux workflows. Tested wrong-file messages, busy state, saved reports and delete confirmation, mobile widths, no-model mode, region selection, two-file and transformation comparison, JSON and CSV downloads, changing research baselines and browser PDF output. Rendered the print pages and corrected orphan text and split sections. The supplied eight-page example is a real valley analysis. Long metadata and portrait layouts may paginate differently. Browser printing exports the default first patch. Full JSON preserves all patches. No screen-reader or full accessibility certification.
