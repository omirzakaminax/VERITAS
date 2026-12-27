# Dataset and experiments

The [manifest](../dataset.json) binds each of the [seven documented sources](../samples/README.md) to its SHA-256 digest, creator, class, scene, reuse basis and evaluation fold. No new training data was taken from user uploads. Four photographs and three generated images are too few to validate a detector or declare generator coverage. There are no verified hybrid edits, RAW device series, social downloads or controlled dark frames. Two synthetic examples share a creator. Both stay in one fold.

## Reproduce or extend

Install both weights, then run `python -m benchmarks.run` from the project root. The script replaces benchmarks/results.json after all conditions finish. Reload Research to inspect it. The page shows only the bundled experiment and exports the full JSON. Keep private datasets outside the repository. Copy the structure of dataset.json and run `python -m benchmarks.run /path/to/my/manifest.json`. The output is evaluation.json beside that manifest. Keep earlier runs in separate folders. Nothing from this command is sent to a server.

One JSON object per file in an array. Supply file (relative path below the manifest), lowercase sha256, label (AI or photo), source, permission, fold (nonnegative integer), origin, creator, scene and applicable device, family and promptGroup. Use stable shared IDs for related items. The CLI checks both classes in each fold, checks supplied grouping identifiers across folds, verifies checksums and flags candidate duplicates with a 64-bit horizontal difference hash at Hamming distance ≤5. This heuristic misses some crops and can flag distinct images. Inspect and resolve matches before inclusion. Missing grouping fields, mislabeled sources and pretrained overlap cannot be ruled out automatically. Do not add unsupported classes as binary examples.

All variants inherit the original fold. For each condition, Swin and ViT score independently. The arithmetic mean is an evaluation control only. Offline logistic regressions use intercept plus L2 penalty of 0.5 times the sum of squared non-intercept coefficients. Standardize using training-fold statistics only. Fit by L-BFGS-B. Hold each fold out once. No tuning, external test or calibration set. Training and test conditions match within each variant. Changes in refitted regression performance therefore reflect both training and test changes. These regression scores never affect the investigation policy.

|Baseline|Inputs|
|---|---|
|Noise|Floating residual variance and lag 1 correlation|
|Frequency|High frequency share and slope|
|Metadata|Number of selected fields, a shortcut control|
|Local|Three joint patch correlations and residual variance spread|
|Concat|Noise plus frequency|
|Joint|Concat plus local|

Conditions are original, centered 256² JPEG quality 85 (Matched), JPEG quality 40, half-size Lanczos, centered crop retaining about 75% per side, simulated screen with a 1280 × 720 bound and 256-color quantization, stripped RGB PNG, contrast factor 1.25, Pillow SHARPEN, Gaussian radius 1.5, median size 3 and clipped independent additive Gaussian noise with SD 4 and seed 42. Small sides are bounded at 32 when resizing or cropping. All transformed copies start with oriented RGB and discard original tags. No real screenshot or platform round trip was tested.

Each score baseline uses 0.5 with AI positive. Confusion matrix rows are true photo, AI and columns predicted photo, AI. PR and ROC areas use trapezoids across tied thresholds. Calibration bins are five equal widths, ECE weights absolute gaps by count. Brier is mean squared score error. Risk is misclassification among examples retained at each absolute distance from 0.5. Accuracy intervals are descriptive Wilson 95% intervals. Shared training folds, dependence and nonrandom selection violate ideal sampling assumptions. No low-FPR operating points can be estimated credibly. Policy decisions and abstention are recorded separately. Nulls represent undefined metrics. Never pool the 84 rows as independent images.

## Future collections reviewed

- [RAISE](http://loki.disi.unitn.it/RAISE/) lists 8,156 high-resolution photographs and Nikon D7000 flat fields. Relevant for a later linear RAW workflow. Redistribution rights not confirmed.
- [VISION](https://lesc.dinfo.unifi.it/en/datasets) describes 35 devices and flags misplaced media. Verify native/social pair status and usage terms before acquisition.
- [Chameleon](https://github.com/shilinyan99/AIDE) requires a request and restricts usage to academic research. No request was sent.
- [GenImage](https://github.com/GenImage-Dataset/GenImage) provides cross-generator evaluation context. Underlying redistribution rights were not established.
- Dresden and BOSSBase landing pages timed out. Availability, terms and suitable device grouping remain unresolved. None of these external collections is packaged or used for the reported scores.
