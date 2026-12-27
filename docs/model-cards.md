# Model cards • CPU inference

These models are uncalibrated external baselines. Neither is approved for generator attribution, adverse decisions or commercial certification. The small local sample is part of development and has no independence guarantee from training. For exact hashes see the two installer scripts. No weights are bundled.

|Property|Swin|ViT|
|---|---|---|
|Publisher|[Organika/sdxl-detector](https://huggingface.co/Organika/sdxl-detector)|[dima806/ai_vs_real_image_detection](https://huggingface.co/dima806/ai_vs_real_image_detection)|
|Revision|b37fede8562cb72b89ec201c0987f96ba21b518a|5d647683672ffd0080441f4e8b4345934c44cc61|
|Runtime|ONNX Runtime CPU, three intra-op threads|NumPy and SciPy, weights loaded via safetensors, two BLAS threads|
|Training context|umm-maybe detector adapted on Wikimedia and SDXL pairs|Publisher links to CIFAKE training and warns of concept drift|
|Input|RGB 224² bicubic stretch, divide by 255, means 0.485/0.456/0.406 and SDs 0.229/0.224/0.225, NCHW|RGB 224² bilinear stretch, divide by 127.5 and subtract 1, 16² patches in channel-first order|
|Output|Artificial logit 0, human 1|REAL logit 0, FAKE 1|
|License|[CC BY-NC 3.0](https://creativecommons.org/licenses/by-nc/3.0/), noncommercial only|[Apache 2.0](https://www.apache.org/licenses/LICENSE-2.0) per publisher|
|Publisher-reported accuracy|98.13% on its validation task|98.25% on the model card’s 48,000 examples|
|Local originals|2/7 correct. Two false alarms, all three generated examples missed.|3/7 correct. All four photographs flagged.|
|Coverage|No supported generator claim. Tested on one FLUX, one SD 3.5 and one DALL·E 3 file.|Same exploratory examples. No demonstrated unseen-generator performance.|

Raw output is softmaxed separately. The NumPy ViT port implements a class token, position embeddings, 12 pre-normalized layers with 12 attention heads, GELU and a final normalized classifier. Numerical parity against PyTorch has not been established. A passed digest check establishes which weights ran. It cannot validate the model's science. The app does not train on user uploads. Benchmark average scores are an ablation only.
