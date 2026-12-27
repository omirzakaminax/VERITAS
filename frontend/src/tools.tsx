import { useEffect, useState } from "react";
import type { Report } from "./main";

export type Patch = {
  x: number;
  y: number;
  k: number;
  entropy: number;
  variance: number;
  energy: number;
  mean: number;
  detail: number;
  gradient: number;
  deviation: number;
};
export type Extra = {
  id: string;
  sha256: string;
  originalSha256: string;
  version: string;
  timestamp: string;
  references: string[];
  conflicts: string[];
  configuration: { models: string; patch: number; transform: string };
  modules: {
    id: string;
    version: string;
    status: string;
    quality: string;
    limitations: string;
    reference: string;
  }[];
  statistics: {
    histograms: number[][];
    gradient: string;
    residualHistogram: number[];
    variance: number;
    skew: number;
    kurtosis: number;
    lags: number[];
    edgeDensity: number;
    brightnessVariance: (number | null)[];
    residualLag: number;
    residualVariance: number;
    correlations: number[];
    residualCorrelations: number[];
  };
  spectral: {
    slope: number;
    anisotropy: number;
    psd: number[];
    wavelet: string[];
    detailEnergy: number[];
  };
  block: {
    boundaryExcess: number[];
    acRms: number;
    acHistogram: number[];
    grid: number[];
    dct: string;
  };
  regions: {
    patches: Patch[];
    maps: Record<string, string>;
    overlay: string;
    peak: number;
    joint: Record<string, number>;
  };
};
function fmt(n: number | null | undefined) {
  return n == null ? "—" : Number(n.toFixed(4)).toString();
}
export function save(name: string, content: string, type = "application/json") {
  const a = document.createElement("a");
  a.download = name;
  a.href = URL.createObjectURL(new Blob([content], { type }));
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
}
export function csv(r: Report) {
  const rows = ["measurement,value"];
  function walk(path: string, x: unknown) {
    if (typeof x === "number") rows.push(path + "," + x);
    else if (x && typeof x === "object")
      Object.entries(x).forEach(([k, v]) =>
        walk(path + "." + k.replace(/[^a-zA-Z0-9_]/g, ""), v),
      );
  }
  walk("report", r);
  save(r.id + ".csv", rows.join("\r\n"), "text/csv");
}
export function Facts({ data }: { data: Record<string, unknown> }) {
  return (
    <dl>
      {Object.entries(data).map(([k, v]) => (
        <div key={k}>
          <dt>{k}</dt>
          <dd>
            {Array.isArray(v)
              ? v
                  .map((x) => (typeof x === "number" ? fmt(x) : (x ?? "—")))
                  .join(" · ")
              : typeof v === "number"
                ? fmt(v)
                : String(v ?? "—")}
          </dd>
        </div>
      ))}
    </dl>
  );
}
export function FileInfo({ r }: { r: Report }) {
  return (
    <>
      <section className="panel">
        <h3>File integrity</h3>
        <Facts
          data={{
            Investigation: r.id,
            "Analyzed (UTC)": r.timestamp,
            "SHA-256": r.sha256,
            "File bytes": r.bytes,
            "Signature · hex": r.metadata.signature,
            "Encoded size": r.metadata.native,
            "MIME type": r.metadata.mime,
            VERITAS: r.version,
            Configuration: Object.values(r.configuration),
          }}
        />
        {r.metadata.warnings.map((w) => (
          <p key={w} className="warn">
            {w}
          </p>
        ))}
        <h3>Metadata inspector</h3>
        <Facts data={r.metadata.fields} />
        <p>
          {r.metadata.status}. Editable tags provide context. A camera model
          cannot establish device identity.
        </p>
        {Object.entries(r.metadata.tables).map(([k, v]) => (
          <details key={k}>
            <summary>JPEG quantization table {k}</summary>
            <code>{v.join(" ")}</code>
          </details>
        ))}
      </section>
      <section className="panel">
        <h3>Content Credentials</h3>
        <b>{r.provenance.status}</b>
        <p>
          Embedded C2PA assertions describe a file’s history. Unconfirmed signer
          trust leaves the creator’s identity unresolved. A valid signature
          cannot establish scene truth.
        </p>
        <Facts
          data={{
            "Declared tools": r.provenance.claimTools?.join(", ") || "Unknown",
            "Creation and editing":
              r.provenance.actions.join(" → ") || "No actions available",
            ...r.provenance.codes,
          }}
        />
        <small>
          SDK validation codes include signature and asset binding checks when
          available. Network lookups are disabled. No proprietary watermark
          tests.
        </small>
      </section>
      <section className="panel execution">
        <h3>Execution record</h3>
        {r.modules.map((m) => (
          <div className="item" key={m.id}>
            <b>
              {m.id} <small>v{m.version}</small>
            </b>
            <div>
              {m.status} · {m.quality}
              <small>{m.limitations}</small>
            </div>
          </div>
        ))}
      </section>
    </>
  );
}
function Bars({
  data,
  label,
  color,
}: {
  data: (number | null)[];
  label: string;
  color?: string;
}) {
  const max = Math.max(1e-12, ...data.map((n) => Math.abs(n ?? 0)));
  return (
    <div className="chart">
      <small>{label}</small>
      <div className="bars">
        {data.map((n, i) => (
          <i
            key={i}
            title={i + " · " + fmt(n)}
            style={{
              height: (100 * Math.abs(n ?? 0)) / max + "%",
              background: n == null ? "transparent" : n < 0 ? "#f6b345" : color,
            }}
          />
        ))}
      </div>
    </div>
  );
}
export function Signals({ r }: { r: Report }) {
  const s = r.statistics,
    f = r.spectral,
    b = r.block;
  return (
    <>
      {s.histograms && (
        <section className="panel">
          <h3>Pixel statistics</h3>
          <div className="grid">
            <div>
              {s.histograms.map((h, i) => (
                <Bars
                  key={i}
                  data={h}
                  label={["Red", "Green", "Blue"][i] + " · intensity 0–255"}
                  color={["#ee8991", "#51cdad", "#63afff"][i]}
                />
              ))}
            </div>
            <div>
              <img
                className="photo"
                src={s.gradient}
                alt="Gradient magnitude"
              />
              Gradient magnitude
            </div>
          </div>
          <Facts
            data={{
              Variance: s.variance,
              Skewness: s.skew,
              Kurtosis: s.kurtosis,
              "Edge fraction (>20)": s.edgeDensity,
              "RGB correlations · RG RB GB": s.correlations,
              "Residual correlations": s.residualCorrelations,
              "Residual variance": s.residualVariance,
              "Residual lag 1": s.residualLag,
            }}
          />
          <div className="grid">
            <Bars
              data={s.residualHistogram}
              label="Signed residual · −256 to 256"
            />
            <Bars
              data={s.brightnessVariance}
              label="Residual variance · dark to bright"
            />
            <Bars data={s.lags} label="Horizontal correlation · lags 1–8" />
          </div>
          <small>
            Series scale to their own peak. Amber marks negative values. Hover
            for bin and value. Gaussian residuals contain scene content.
            Processed RGB cannot isolate sensor noise or identify a device.
          </small>
        </section>
      )}
      {f.psd && (
        <section className="panel">
          <h3>Spectral detail</h3>
          <Bars data={f.psd} label="Mean power · 0–0.71 cycles per pixel" />
          <Facts
            data={{
              "Log spectral slope": f.slope,
              "Directional anisotropy": f.anisotropy,
              "Haar detail energy by level": f.detailEnergy,
            }}
          />
          <div className="grid">
            {f.wavelet.map((src, i) => (
              <div key={i}>
                <img
                  className="photo"
                  src={src}
                  alt="Absolute Haar coefficients"
                />
                Haar · {["x", "y", "diagonal"][i]} detail
              </div>
            ))}
          </div>
        </section>
      )}
      {b.dct && (
        <section className="panel">
          <h3>Block and compression diagnostics</h3>
          <div className="grid">
            <img
              className="photo"
              src={b.dct}
              alt="Mean absolute block DCT, log scale"
            />
            <div>
              Mean absolute 8 × 8 DCT · log scale
              <Facts
                data={{
                  "Native crop": b.grid,
                  "Boundary excess · x and y": b.boundaryExcess,
                  "AC RMS": b.acRms,
                }}
              />
              <Bars
                data={b.acHistogram}
                label="AC coefficient counts · −1024 to 1024"
              />
            </div>
          </div>
          <p>
            Measured on decoded pixels. Scene edges also affect block
            boundaries. Double compression and edits cannot be confirmed here.
          </p>
        </section>
      )}
    </>
  );
}
export function Regions({ r }: { r: Report }) {
  const [opacity, setOpacity] = useState(0.85),
    [zoom, setZoom] = useState(1),
    [idx, setIdx] = useState(0);
  const { patches, overlay, joint } = r.regions;
  if (!patches || !r.forensic.size)
    return <p>Regional measurements unavailable for this raster.</p>;
  const p = patches[idx] ?? patches[0],
    [w, h] = r.forensic.size;
  return (
    <section className="panel">
      <h3>Regional forensic anomalies</h3>
      <p>
        Amber marks patches with unusually different texture, residual variance,
        gradient or Haar detail within this image. Natural edges can stand out.
        These regions do not establish editing.
      </p>
      <div className="controls row">
        <label>
          Opacity{" "}
          <input
            type="range"
            min="0"
            max="1"
            step=".05"
            value={opacity}
            onChange={(e) => setOpacity(+e.target.value)}
          />
        </label>
        <label>
          Zoom{" "}
          <input
            type="range"
            min="1"
            max="4"
            step=".25"
            value={zoom}
            onChange={(e) => setZoom(+e.target.value)}
          />
        </label>
        <label>
          Patch{" "}
          <select value={idx} onChange={(e) => setIdx(+e.target.value)}>
            {patches.map((a, i) => (
              <option key={i} value={i}>
                {i + 1} · {a.k}px · {a.x},{a.y}
              </option>
            ))}
          </select>
        </label>
      </div>
      <div className="viewport">
        <div
          className="stage"
          style={{ width: 100 * zoom + "%" }}
          onClick={(e) => {
            const rect = e.currentTarget.getBoundingClientRect(),
              x = (w * (e.clientX - rect.left)) / rect.width,
              y = (h * (e.clientY - rect.top)) / rect.height;
            const distances = patches.map((a) =>
              a.k === p.k
                ? Math.hypot(a.x + a.k / 2 - x, a.y + a.k / 2 - y)
                : Infinity,
            );
            setIdx(distances.indexOf(Math.min(...distances)));
          }}
        >
          <img src={r.image} alt="Select a patch" />
          <img
            className="layer"
            src={overlay}
            style={{ opacity }}
            alt="Deviation overlay"
          />
          <div
            className="box"
            style={{
              left: (100 * p.x) / w + "%",
              top: (100 * p.y) / h + "%",
              width: (100 * p.k) / w + "%",
              height: (100 * p.k) / h + "%",
            }}
          />
        </div>
      </div>
      <p>
        Click the image to inspect a patch. Scroll to pan after zooming.
        Coordinates use the {w} × {h} working grid.
      </p>
      <div className="grid">
        <div>
          <h3>Selected patch</h3>
          <Facts
            data={{
              Position: [p.x, p.y],
              "Patch width": p.k,
              Mean: p.mean,
              "Local variance": p.variance,
              "Entropy (bits)": p.entropy,
              "Residual variance": p.energy,
              Gradient: p.gradient,
              "Diagonal Haar energy": p.detail,
              "Deviation index": p.deviation,
            }}
          />
        </div>
        <div>
          <h3>Joint consistency · experimental</h3>
          <Facts data={joint} />
          <small>
            Three patch correlations and the spread of local residual variance.
            Overlap makes observations dependent. No calibrated interpretation.
          </small>
        </div>
      </div>
      <div className="grid">
        {Object.entries(r.regions.maps).map(([k, src], i) => (
          <div key={k}>
            <img className="mini" src={src} alt={k} />
            <small>
              {
                [
                  "Local entropy",
                  "Residual variance",
                  "Gradient strength",
                  "Local intensity variance",
                ][i]
              }{" "}
              · relative scale
            </small>
          </div>
        ))}
      </div>
    </section>
  );
}
export function db(
  action: "list" | "put" | "delete" | "clear",
  r?: Report,
): Promise<Report[]> {
  return new Promise((resolve, reject) => {
    const open = indexedDB.open("veritas", 1);
    open.onupgradeneeded = () =>
      open.result
        .createObjectStore("reports", { keyPath: "id" })
        .createIndex("timestamp", "timestamp");
    open.onerror = () => reject(open.error);
    open.onsuccess = () => {
      const store = open.result,
        tx = store.transaction("reports", "readwrite"),
        table = tx.objectStore("reports");
      if (action === "put") table.put(r);
      if (action === "delete") table.delete(r!.id);
      if (action === "clear") table.clear();
      const query = table.index("timestamp").getAll();
      tx.oncomplete = () => {
        store.close();
        resolve(query.result.reverse());
      };
      tx.onabort = () => {
        store.close();
        reject(tx.error);
      };
    };
  });
}
type Metric = {
  accuracy: number;
  balanced: number;
  auc: number;
  prAuc: number;
  fpr: number;
  fnr: number;
  ece: number;
  brier: number;
  interval: number[];
  confusion: number[][];
  roc: number[][];
  pr: number[][];
  risk: number[][];
  calibration: number[][];
};
type Run = {
  metrics: Record<string, Metric>;
  rows: ({ truth: string; file: string; source: string } & Record<
    string,
    number | string
  >)[];
  medianMs: number;
  abstention: number;
};
function Curve({ pairs, title }: { pairs: number[][]; title: string }) {
  return (
    <div>
      <b>{title}</b>
      <svg className="plot" viewBox="0 0 240 138" role="img" aria-label={title}>
        <path
          stroke="#41516a"
          fill="none"
          d="M18 6V118H232M18 62H232M125 6V118"
        />
        <polyline
          fill="none"
          stroke="#51bfff"
          strokeWidth="2"
          points={pairs
            .map(([x, y]) => 18 + 214 * x + "," + (118 - 112 * y))
            .join(" ")}
        />
        {pairs.map(([x, y], i) => (
          <circle
            key={i}
            cx={18 + 214 * x}
            cy={118 - 112 * y}
            r={3}
            fill="#51bfff"
          >
            <title>
              {fmt(x)}, {fmt(y)}
            </title>
          </circle>
        ))}
        <g fill="currentColor" fontSize="10">
          <text x="4" y="12">
            1
          </text>
          <text x="6" y="130">
            0
          </text>
          <text x="226" y="130">
            1
          </text>
        </g>
      </svg>
    </div>
  );
}
export function Research() {
  const [data, setData] = useState<{
      completed: string;
      runs: Record<string, Run>;
    }>(),
    [kind, setKind] = useState("Original"),
    [name, setName] = useState("swin"),
    [error, setError] = useState("");
  useEffect(() => {
    fetch("/api/v1/experiments")
      .then((r) => r.json())
      .then(setData)
      .catch(() => setError("Experiment data unavailable."));
  }, []);
  if (!data?.runs)
    return (
      <p>
        {error || (data ? "No experiments recorded." : "Loading experiments…")}
      </p>
    );
  const run = data.runs[kind],
    m = run.metrics[name];
  return (
    <>
      <h1>Research laboratory</h1>
      <p>
        Seven sources · four photographs and three generated works. Only paired
        variants of these originals. No independent validation or generalization
        claim.
      </p>
      <div className="row controls">
        <select
          aria-label="Condition"
          value={kind}
          onChange={(e) => setKind(e.target.value)}
        >
          {Object.keys(data.runs).map((k) => (
            <option key={k}>{k}</option>
          ))}
        </select>
        <select
          aria-label="Baseline"
          value={name}
          onChange={(e) => setName(e.target.value)}
        >
          {Object.keys(run.metrics).map((k) => (
            <option key={k}>{k}</option>
          ))}
        </select>
        <button onClick={() => save("experiment.json", JSON.stringify(data))}>
          Export experiment
        </button>
      </div>
      <section className="panel">
        <h3>
          {kind} · {name}
        </h3>
        <small>
          {data.completed} · {fmt(run.medianMs)} ms median pipeline ·{" "}
          {fmt(100 * run.abstention)}% policy abstention
        </small>
        <div className="grid">
          <Facts
            data={{
              Accuracy: m.accuracy,
              "Wilson 95% · descriptive": m.interval,
              Balanced: m.balanced,
              "False positive rate": m.fpr,
              "False negative rate": m.fnr,
              "ROC AUC": m.auc,
              "PR AUC": m.prAuc,
              Brier: m.brier,
              ECE: m.ece,
              "Photo → photo / AI": m.confusion[0],
              "AI → photo / AI": m.confusion[1],
            }}
          />
          <div>
            {run.rows.map((row) => (
              <div className="row" key={row.file}>
                <b>{row.file}</b>
                <small>{row.source}</small>
                <strong
                  className={
                    +row[name] >= 0.5 !== (row.truth === "AI") ? "warn" : ""
                  }
                >
                  {fmt(+row[name])}
                </strong>
              </div>
            ))}
            <p>
              Amber indicates a wrong prediction at 0.5. These scores belong to
              the selected baseline. The report policy is separate.
            </p>
          </div>
        </div>
      </section>
      <section className="panel grid">
        <Curve pairs={m.roc} title="ROC · FPR / TPR" />
        <Curve pairs={m.pr} title="Recall / Precision" />
        <Curve pairs={m.risk} title="Coverage / Error" />
        <Curve pairs={m.calibration} title="Score / Observed AI fraction" />
      </section>
      <p>
        Mean is a comparison baseline only. Noise, frequency, metadata, local,
        concat and joint use two-fold grouped logistic regression. The tiny
        folds, repeated sources and possible pretrained overlap prevent reliable
        model ranking or calibration.
      </p>
    </>
  );
}
