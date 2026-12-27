# Threat model and privacy

This release is for one operator on a trusted local computer. Standard startup binds only 127.0.0.1. Use a dedicated browser profile. Do not publish the raw API, forward the port to a public network or run this as a shared service. There is no account system or server-side authorization. Another local process can call the server. Server-side histories, user tables, SQL, bearer credentials and externally accessible report IDs do not exist.

## Controls in use

- Accept only single-frame JPEG, PNG and WebP. Check signatures, declared image type when supplied and decoder support. Generic binary uploads use content inspection. The extension becomes a warning only. No user paths are opened. Bodies are streamed into bounded memory, with a 10 MiB default, 32–10,000 pixels per side and at most 16 MP. The browser makes its own preview before server validation. Use an updated browser.
- Two in-flight jobs and a process-wide rolling 60 POST requests per minute. The server waits up to 35 seconds. Cancelling in the browser stops waiting. A running native task can finish after disconnect or timeout, retaining its slot. No hard per-job memory kill. Re-encoded derivatives may exceed the original input byte limit internally.
- Host restriction, same-origin browser POST checks, no permissive CORS, frame denial, MIME sniffing disabled and a restrictive application CSP. JSON errors and React text escaping keep metadata out of HTML injection paths. Restrict metadata to selected fields and bound displayed strings. Numerical CSV uses generated field paths and numeric values only. Sandbox untrusted content at the OS level when practical.
- Uploads stay in process memory. The original and its digest are distinct from decoded previews. No remote inference, model training or upload archive. The C2PA reader disables online manifest fetching and OCSP. Weight setup contacts Hugging Face and validates SHA-256. Model code loads a fixed ONNX graph or safetensors. No uploaded executable model is accepted.
- History is off by default. Manual saves or session opt-in retain reports, hashes, maps, previews and selected metadata in IndexedDB until removed. Delete under History or clear saved history under Settings. Also close the active investigation, delete exports separately and clear site data on shared devices. Browser storage is not encrypted by this app. These operations do not guarantee forensic erasure.
- Container configuration uses a nonroot process, loopback publishing, dropped capabilities, a read-only root filesystem, temporary /tmp and no-new-privileges. No isolation between individual analyses within the process. Use OS memory/CPU limits and network isolation for a higher-risk lab.

## Dependency review

December 27, 2026. npm audit reported zero known issues for this lockfile. pip-audit on the fresh Linux freeze reported [CVE-2026-137940](https://github.com/advisories/GHSA-rr9w-vmjp-9cg9) in Pillow 13.0.0. The advisory listed no fixed version in the scan. The affected ImageMath integer operations are not used and TIFF is excluded. Exposure through these specific operations was not identified. The dependency remains flagged. Recheck before each deployment. Scan results are not a penetration test or a security certification.

## Before shared use

Add authenticated users, per-record ownership enforcement, per-user quotas, isolated workers with hard limits, TLS, maintenance of trust anchors and revocation policy, encrypted retention with deletion guarantees, static asset integrity controls, structured minimal logs and an independent privacy review. Audit all native libraries, codecs and model licenses. Do not use untrusted inputs for operational decisions.
