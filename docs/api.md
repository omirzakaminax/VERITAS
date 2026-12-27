# API v1

Interactive schema at /docs and JSON at /openapi.json on the local server. The production frontend is served from the same origin. Local deployment only. No credentials required.

|Route|Contract|
|---|---|
|GET /api/v1/health|Process status and booleans detector (Swin) and vit|
|GET /api/v1/models|Availability, immutable model revisions, formats and maxBytes|
|GET /api/samples|Static fixture filenames served at /samples/{filename}|
|POST /api/v1/analyses|One raw JPEG, PNG or WebP body. Optional ext, models and patch query parameters|
|POST /api/v1/transform|Same raw body. Required kind, optional models and patch. Original digest and derivative report|
|GET /api/v1/experiments|Recorded public fixture experiment or an empty object if absent|
|GET /api/v1/methodology|Research map text|

Use models=both, swin, vit or none. The default is both. Options for patch are 32, 64 or 128 with 64 as default. Pass just the extension, e.g. ext=jpg. Available transformations are JPEG, Resize, Crop, Strip, Re-encode, Matched, Blur, Denoise, Sharpen, Contrast and Noise. The comparison interface calls the same endpoints twice. Only the client retains results. No URL upload or multipart form is accepted.

```sh
curl -f http://127.0.0.1:3000/api/v1/health
curl -f -H 'Content-Type: image/webp' --data-binary @samples/valley.webp 'http://127.0.0.1:3000/api/v1/analyses?ext=webp&models=both&patch=64' -o report.json
curl -f -H 'Content-Type: image/webp' --data-binary @samples/valley.webp 'http://127.0.0.1:3000/api/v1/transform?kind=Crop' -o crop.json
```

Report includes id, UTC timestamp, version, configuration, raw and analyzed SHA-256, encoded bytes, display size, PNG preview, structured outcomes and module descriptors. Each module's measurements field points to the top-level object of the same name. The visualizations array lists fields within it. Inspect status before reading values. Empty diagnostic objects indicate missing results. A null decision is an abstention even when a limited evidence statement appears. Raw logits and score are omitted on unavailable predictions.

POST errors have detail as a string or a FastAPI field-validation array. HTTP 403 covers blocked origins, 413 oversized bodies, 415 inconsistent MIME, 422 decode/limits/parameters, 429 rate limit, 503 busy and 504 deadline. Invalid hosts may be rejected before routing. File-content errors never require returning raw tags or original bytes. Request identifiers are not links to server storage.
