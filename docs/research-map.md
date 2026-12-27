# Evidence and implementation map • 27 December 2026

Only the development prompts were supplied. No separate Deep Research report was available. The following maps a targeted review of original texts to decisions. See the numbered bibliography below. The cited editions are arXiv versions unless explicitly indicated. Conference DOIs, complete literature coverage and implementation licenses for unintegrated papers remain unverified. No external research code was copied.

|Method and basis|Input → output|Effort and maturity|Boundary and validation|
|---|---|---|---|
|Byte digest, Pillow tags, C2PA [1]|Raw bytes → SHA-256, tags, embedded manifest state and actions|Medium, standard digest, experimental trust integration|Test different bytes, stripped tags and signed assets. Validate against maintained trust lists before deployment.|
|FFT and DCT [2,3]|Working luminance → radial PSD, spectral slope and block AC distribution|Medium, established transforms|Azimuthal aggregation loses direction. Earlier GAN and JPEG settings do not cover new models. Check constant, stripe and energy fixtures.|
|Residual and patch context [4,5]|RGB working copy → Gaussian residual, patch variance, entropy, gradients and Haar bands|Medium, exploratory|AIDE uses selected DCT patches and learned features. Our overlapping regions are descriptive only. Check flat fields and controlled signals, require masks for localization claims.|
|Cross-generator tests [6,7,8]|Grouped originals and variants → baseline errors|High, exploratory|GenImage tests unseen families and degradation. Wang et al. trained on ProGAN. Ojha et al. use frozen embeddings. No transfer guarantee. Require independent device, time and generator splits.|
|Reconstruction methods [9,10,11]|Diffusion inversion or reconstruction → residual features|High, deferred|DIRE uses diffusion reconstruction, FakeInversion uses text-conditioned inversion. Bae and Yoo report sensitivity to residual scale on newer generators. A simple blur residual cannot substitute for these models.|
|Joint Imaging Pipeline Consistency Analysis|Processed patches → feature vector and cross-domain correlations|Medium, experimental hypothesis|Content leakage and codec confounds. Compare separate families, joint features and ablations on held-out sources. No calibrated vote.|
|Camera reference matching|Aligned reference captures → fingerprint comparison|High, deferred|No known device sets or validated thresholds. No PRNU attribution.|
|Classifier inference [12,13]|RGB → separate raw logits and scores|Medium, research baselines|Recheck transforms, indices and weight hashes. Measure false alarms separately. No licensed production ensemble.|

## Sources

[1] C2PA, [Content Credentials Technical Specification, v2.2](https://spec.c2pa.org/specifications/specifications/2.2/specs/C2PA_Specification.html), and [SDK](https://github.com/contentauth/c2pa-python).

[2] T. Dzanic, K. Shah and F. Witherden, [Fourier Spectrum Discrepancies in Deep Network Generated Images](https://arxiv.org/abs/1911.06465), arXiv v3, 2020.

[3] J. Frank, T. Eisenhofer, L. Schönherr, A. Fischer, D. Kolossa and T. Holz, [Leveraging Frequency Analysis for Deep Fake Image Recognition](https://arxiv.org/abs/2003.08685), arXiv v3, 2020.

[4] S. Yan et al., [A Sanity Check for AI-generated Image Detection](https://arxiv.org/abs/2406.19435), ICLR 2025. Nine detectors on Chameleon, DCT patch selection, semantic features and degradation tests.

[5] L. Chai, D. Bau, S.-N. Lim and P. Isola, [What makes fake images detectable? Understanding properties that generalize](https://arxiv.org/abs/2008.10588), arXiv, 2020.

[6] M. Zhu et al., [GenImage: A Million-Scale Benchmark for Detecting AI-Generated Image](https://arxiv.org/abs/2306.08571), arXiv v2, 2023.

[7] S.-Y. Wang, O. Wang, R. Zhang, A. Owens and A. A. Efros, [CNN-generated images are surprisingly easy to spot... for now](https://arxiv.org/abs/1912.11035), arXiv v2, 2020.

[8] U. Ojha, Y. Li and Y. J. Lee, [Towards Universal Fake Image Detectors that Generalize Across Generative Models](https://arxiv.org/abs/2302.10174), arXiv, 2023.

[9] Z. Wang et al., [DIRE for Diffusion-Generated Image Detection](https://arxiv.org/abs/2303.09295), arXiv, 2023.

[10] G. Cazenavette, A. Sud, T. Leung and B. Usman, [FakeInversion: Learning to Detect Images from Unseen Text-to-Image Models by Inverting Stable Diffusion](https://arxiv.org/abs/2406.08603), arXiv, 2024.

[11] G. Bae and Y. Yoo, [Residual Family Augmentation for Detecting Images from High-Fidelity Autoencoders](https://arxiv.org/abs/2612.38249), arXiv preprint, Dec. 23, 2026. Findings are author-reported.

[12] Organika, [SDXL detector](https://huggingface.co/Organika/sdxl-detector).

[13] dima806, [AI vs Real](https://huggingface.co/dima806/ai_vs_real_image_detection).

### Publisher record checks

Crossref title and author matches confirm [5] ECCV 2020, [10.1007/978-3-030-58574-7_7](https://doi.org/10.1007/978-3-030-58574-7_7), [7] CVPR June 2020, [10.1109/CVPR42600.2020.00872](https://doi.org/10.1109/CVPR42600.2020.00872), and [9] ICCV October 2023, [10.1109/ICCV51070.2023.02051](https://doi.org/10.1109/ICCV51070.2023.02051). Other DOI records were not independently confirmed. Follow the linked original texts for the exact evaluated datasets.
