import { useState, useRef, useEffect } from "react";
import { createRoot } from "react-dom/client";
import {
  ScanLine,
  BookOpen,
  LockKeyhole,
  Upload,
  ArrowRight,
  X,
  Download,
  ImagePlus,
  Layers,
  Activity,
  ScanSearch,
  FlaskConical,
  ShieldCheck,
  LoaderCircle,
  Info,
  FileSearch,
  ArrowLeft,
  ChartNoAxesCombined,
  ChevronRight,
} from "lucide-react";
import "@fontsource-variable/inter";
import "./style.css";
import {
  FileInfo,
  Signals,
  Regions,
  Research,
  db,
  csv,
  Facts,
  type Extra,
} from "./tools";
import {
  History,
  Settings,
  Database,
  Printer,
  Archive,
  Table2,
} from "lucide-react";
export type Report = Extra & {
  title: string;
  why: string;
  image: string;
  format: string;
  bytes: number;
  size: number[];
  compression: string;
  ms: number;
  vit: Report["detector"];
  detector: {
    score?: number;
    model: string;
    label?: string;
    logits?: number[];
    ms?: number;
    revision: string;
  };
  metadata: {
    warnings: string[];
    tables: Record<string, number[]>;
    signature: string;
    mime: string;
    native: number[];
    fields: Record<string, string>;
    status: string;
  };
  provenance: {
    claimTools?: string[];
    codes?: Record<string, string[]>;
    status: string;
    actions: string[];
  };
  forensic: {
    spectrum: string;
    noise: string;
    map: string;
    low: number | null;
    high: number | null;
    rms: number;
    variation: number;
    radial: number[];
    means: number[];
    size: number[];
    tiles: number[][];
  };
  evidence: {
    source: string;
    category: string;
    observation: string;
    limitations: string;
    status: string;
  }[];
};
const samples = [
  ["valley.webp", "Sunset valley"],
  ["chelsea.png", "Tabby cat"],
  ["rider.webp", "Lunar rider"],
  ["coffee.png", "Morning coffee"],
  ["rocket.png", "Rocket launch"],
  ["avocado.png", "Talking avocado"],
  ["moon.jpg", "Moon"],
];
const methods: Record<string, string> = {
  Matched: "Matched · 256 px JPEG",
  Blur: "Gaussian blur",
  Denoise: "Median filter",
  Sharpen: "Sharpen",
  Contrast: "Contrast +25%",
  Noise: "Synthetic Gaussian noise",
  JPEG: "JPEG compression · quality 40",
  Resize: "Resize · half dimensions",
  Crop: "Center crop · 75%",
  "Re-encode": "Simulated screenshot · 720p, 256 colors",
  Compare: "Compare another file",
  Strip: "Strip metadata · RGB PNG",
};
function Waves() {
  const ref = useRef<HTMLCanvasElement>(null);
  useEffect(() => {
    const c = ref.current!,
      ctx = c.getContext("2d")!;
    ctx.scale(2, 2);
    for (let j = 0; j < 1500; j++) {
      const x = 500 + 500 * Math.sin(j * 17.239),
        y = 170 + 170 * Math.sin(j * 1.349);
      ctx.fillStyle =
        "rgba(90,165,255," + (0.12 + (0.32 * Math.abs(x - 500)) / 500) + ")";
      ctx.fillRect(x, y, j % 7 ? 0.7 : 1.4, 1);
    }
    for (let j = 0; j < 54; j++) {
      ctx.beginPath();
      for (let x = 0; x <= 1000; x += 2) {
        const t = j / 54;
        const y =
          224 +
          t * 94 +
          48 * Math.sin(x * 0.011 + 3.5 * t - 1.8) +
          22 * Math.cos(x * 0.019 - 2 * t) -
          73 * Math.exp(-(((x - 120 - 70 * t) / 97) ** 2)) -
          90 * Math.exp(-(((x - 890 + 40 * t) / 95) ** 2));
        ctx.lineTo(x, y);
      }
      ctx.strokeStyle = "rgba(62,142,255," + (0.62 - j * 0.008) + ")";
      ctx.lineWidth = 0.69;
      ctx.stroke();
    }
  }, []);
  return <canvas ref={ref} width="2000" height="680" aria-hidden />;
}
function Score({ r }: { r: Report }) {
  return (
    <>
      {[r.detector, r.vit].map((d, i) => {
        const s = d.score;
        return (
          <div key={i}>
            <div className="row">
              {i ? "ViT · FAKE score" : "Swin · artificial score"}{" "}
              <strong>
                {s == null ? "Unavailable" : (100 * s).toFixed(1) + "%"}
              </strong>
            </div>
            <div className="track">
              <div style={{ width: (s || 0) * 100 + "%" }} />
            </div>
          </div>
        );
      })}
    </>
  );
}
function Photo({ r }: { r: Report }) {
  return (
    <>
      <img className="photo" src={r.image} alt="Analyzed image" />
      <small>
        {r.format} · {r.size.join(" × ")} · {Math.round(r.bytes / 1024)} KB ·{" "}
        {r.ms} ms
      </small>
    </>
  );
}
function Method() {
  const [text, setText] = useState("Loading references…");
  useEffect(() => {
    fetch("/api/v1/methodology")
      .then((x) => x.json())
      .then((d) => setText(d.text))
      .catch(() => setText("Research notes unavailable."));
  }, []);
  return (
    <article className="panel method">
      <h2>How evidence changes the result</h2>
      <p>
        Identical pixels can come from different processes. The two models are
        uncalibrated baselines. Their labels use a 0.5 cutoff and never
        establish origin, even in agreement. Conflicts require review. Missing
        fields are neutral.
      </p>
      <p>
        A valid AI creation assertion with unconfirmed trust provides limited
        evidence. Only an uncontested, trusted creation assertion supports a
        strong AI or camera declaration. No result can verify the depicted
        event. A camera capture may include AI edits.
      </p>
      <h2>What is measured</h2>
      <p>
        On an oriented RGB thumbnail, variance and neighboring correlations
        summarize texture. Gaussian residuals subtract a smoothed image. Fourier
        power is squared transform magnitude. Regional overlays compare each
        patch with the median at its scale. These are descriptive or exploratory
        measurements.
      </p>
      {text
        .split("\n")
        .filter((line) => line && !line.startsWith("|"))
        .map((line, i) => (
          <p key={i}>
            {line
              .replace(/^#+ /, "")
              .split(/(https:\/\/[^)\s]+)/g)
              .map((part, j) =>
                part.startsWith("https://") ? (
                  <a key={j} href={part}>
                    {part}
                  </a>
                ) : (
                  part
                ),
              )}
          </p>
        ))}
    </article>
  );
}
function PrintReport({ r }: { r: Report }) {
  return (
    <div className="print">
      <h1>VERITAS · Investigation report</h1>
      <p>Research output only. No legal certification or expert testimony.</p>
      <Summary r={r} />
      <div className="paper-section">
        <FileInfo r={r} />
      </div>
      <div className="paper-section">
        <h2>Frequency and residual analysis</h2>
        <Lab r={r} />
      </div>
      <div className="paper-section">
        <Signals r={r} />
      </div>
      <div className="paper-section">
        <Regions r={r} />
      </div>
      <div className="paper-section">
        <h2>Reproducibility and references</h2>
        {[r.detector, r.vit].map((d) => (
          <div key={d.model}>
            <h3>{d.model}</h3>
            <Facts
              data={{
                Revision: d.revision,
                Logits: d.logits,
                "Inference ms": d.ms,
              }}
            />
          </div>
        ))}
        <p>
          The displayed patch is the default first patch. The regional map is
          descriptive. Only JSON contains the full patch table. Double-check the
          source before acting on any score.
        </p>
        <h3>References</h3>
        {r.references.map((url, i) => (
          <p key={i}>
            [{i + 1}] {url}
          </p>
        ))}
      </div>
    </div>
  );
}
function Summary({ r }: { r: Report }) {
  return (
    <>
      <div className="grid">
        <section className="panel">
          <Photo r={r} />
        </section>
        <section className="panel">
          <b className="eyebrow">
            <ScanSearch size={17} />
            ASSESSMENT
          </b>
          <h2>{r.title}</h2>
          <p>{r.why}</p>
          {r.conflicts
            .filter((c) => !r.why.includes(c))
            .map((c) => (
              <small className="warn" key={c}>
                {c}
              </small>
            ))}
          <Score r={r} />
          <small>
            Uncalibrated model output ·{" "}
            {
              r.modules.filter((m) =>
                ["Completed", "Experimental"].includes(m.status),
              ).length
            }
            /{r.modules.length} modules ran
          </small>
        </section>
      </div>
      <h3>Evidence breakdown</h3>
      <section className="panel">
        {r.evidence.map((e, i) => {
          const d = i ? r.vit : r.detector;
          return (
            <div key={e.source} className="item">
              <div>
                <b>{e.source}</b>
                <small>{e.category}</small>
              </div>
              <div>
                <b>{e.observation}</b>
                <p>{e.limitations}</p>
                {i < 2 && (
                  <details>
                    <summary>
                      {d.model} · {d.ms ?? "—"} ms
                    </summary>
                    <small>
                      Revision {d.revision} · logits{" "}
                      {i ? "[REAL, FAKE]" : "[artificial, human]"}{" "}
                      {d.logits?.join(", ") ?? "unavailable"}
                    </small>
                  </details>
                )}
                {i === 2 &&
                  Object.entries(r.metadata.fields).map(([k, v]) => (
                    <small key={k}>
                      {k} · {v}
                    </small>
                  ))}
                {i === 3 &&
                  r.provenance.actions.map((a, j) => (
                    <small key={j}>{a}</small>
                  ))}
              </div>
            </div>
          );
        })}
      </section>
      <p>
        Before sharing, request the original, check the creator’s history and
        corroborate the scene independently.
      </p>
    </>
  );
}
function Lab({ r }: { r: Report }) {
  const f = r.forensic;
  if (!f.size) return <p>Spatial analysis unavailable.</p>;
  return (
    <>
      <div className="grid">
        {[
          [r.image, "Original preview"],
          [f.spectrum, "Fourier spectrum · log power"],
          [f.noise, "Absolute residual · Gaussian blur"],
          [f.map, "Residual energy · 8 × 8 regions"],
        ].map(([src, label]) => (
          <section key={label} className="panel">
            <img className="photo" src={src} alt={label} />
            <b>{label}</b>
          </section>
        ))}
      </div>
      <section className="panel">
        <h3>Radial energy distribution</h3>
        <div className="bars">
          {f.radial.map((n, i) => (
            <i
              key={i}
              title={(n * 100).toFixed(3) + "%"}
              style={{
                height:
                  100 * Math.sqrt(n / Math.max(...f.radial, 0.00001)) + "%",
              }}
            />
          ))}
        </div>
        <div className="row">
          <small>0 cycles/pixel</small>
          <small>0.71 cycles/pixel</small>
        </div>
        <p>
          Low (&lt;0.1) {percent(f.low)} · High (≥0.3) {percent(f.high)}. Bar
          heights use square roots to expose weaker bands. The center of the
          spectrum shows slow changes in brightness.
        </p>
        <p>
          {r.compression} · Working grid {f.size.join(" × ")} · RGB means{" "}
          {f.means.join(" / ")} · Residual RMS {f.rms} · Regional energy SD{" "}
          {f.variation}
        </p>
        <p>
          Brighter regions have more squared difference from a 1.2 px Gaussian
          blur. Edges and compression contribute too. These maps cannot
          establish manipulation or sensor identity.
        </p>
      </section>
    </>
  );
}
function percent(v?: number | null) {
  return v == null ? "—" : v.toFixed(2) + "%";
}
function App() {
  const [view, setView] = useState("Analysis"),
    [history, setHistory] = useState<Report[]>([]),
    [search, setSearch] = useState(""),
    [msg, setMsg] = useState(""),
    [models, setModels] = useState("both"),
    [patch, setPatch] = useState("64"),
    [theme, setTheme] = useState("Dark"),
    [retain, setRetain] = useState(false);
  const controller = useRef<AbortController | null>(null);
  async function storage(
    action: "list" | "delete" | "put" | "clear",
    record?: Report,
  ) {
    try {
      const list = await db(action, record);
      setHistory(list);
      setMsg(
        action === "put"
          ? "Report saved on this browser."
          : action === "list"
            ? ""
            : "History updated.",
      );
    } catch {
      setMsg(
        "Browser storage unavailable or full. Export JSON to keep your report.",
      );
    }
  }
  function navigate(page: string) {
    setMsg("");
    setView(page);
    if (page === "History" || page === "Settings") storage("list");
    window.scrollTo(0, 0);
  }
  const [busy, setBusy] = useState(false);
  const config = (
    <div className="row config">
      <label>
        Models{" "}
        <select
          disabled={busy}
          value={models}
          onChange={(e) => setModels(e.target.value)}
        >
          <option value="both">Swin + ViT</option>
          <option value="swin">Swin</option>
          <option value="vit">ViT</option>
          <option value="none">Pixels and tags only</option>
        </select>
      </label>
      <label>
        Patch size{" "}
        <select
          disabled={busy}
          value={patch}
          onChange={(e) => setPatch(e.target.value)}
        >
          {["32", "64", "128"].map((k) => (
            <option value={k} key={k}>
              {k} px
            </option>
          ))}
        </select>
      </label>
    </div>
  );
  const [file, setFile] = useState<File>(),
    [url, setUrl] = useState(""),
    [r, setR] = useState<Report>(),
    [t, setT] = useState<Report>(),
    [kind, setKind] = useState("JPEG"),
    [tab, setTab] = useState(0),
    [error, setError] = useState(""),
    [drag, setDrag] = useState(false),
    [more, setMore] = useState(false),
    [cap, setCap] = useState<{
      detector: boolean;
      vit: boolean;
      maxBytes: number;
    }>();
  const otherFile = useRef<HTMLInputElement>(null);
  const input = useRef<HTMLInputElement>(null);
  useEffect(() => {
    fetch("/api/capabilities")
      .then((x) => x.json())
      .then(setCap)
      .catch(() => setError("Analysis service unavailable."));
  }, []);
  useEffect(() => {
    if (!file) {
      setUrl("");
      return;
    }
    const u = URL.createObjectURL(file);
    setUrl(u);
    return () => URL.revokeObjectURL(u);
  }, [file]);
  function choose(f?: File) {
    if (busy) return;
    setError("");
    setMsg("");
    setR(undefined);
    setT(undefined);
    setTab(0);
    setFile(undefined);
    if (f && f.size > (cap?.maxBytes ?? 10485760))
      return setError("File exceeds upload limit.");
    if (f && !["image/jpeg", "image/webp", "image/png"].includes(f.type))
      return setError("Choose a JPEG, PNG or WebP file.");
    setFile(f);
  }
  async function sample(name: string) {
    setBusy(true);
    try {
      const res = await fetch("/samples/" + name);
      if (!res.ok) throw Error();
      const b = await res.blob();
      choose(new File([b], name, { type: b.type }));
    } catch {
      setError("Sample unavailable.");
    } finally {
      controller.current = null;
      setBusy(false);
    }
  }
  async function run(change = false, other?: File) {
    setBusy(true);
    setError("");
    try {
      const query = new URLSearchParams({
        models: change && r ? r.configuration.models : models,
        patch: change && r ? String(r.configuration.patch) : patch,
      });
      if (change && !other) query.set("kind", kind);
      else
        query.set(
          "ext",
          (other ?? file)?.name.split(".").pop()?.slice(-12) ?? "",
        );
      controller.current = new AbortController();
      const res = await fetch(
        (change && !other ? "/api/v1/transform?" : "/api/v1/analyses?") + query,
        {
          method: "POST",
          body: other ?? file,
          signal: AbortSignal.any([
            controller.current.signal,
            AbortSignal.timeout(40000),
          ]),
        },
      );
      const data = await res.json();
      if (!res.ok) throw Error(data.detail || "Unable to analyze file.");
      if (change) setT(data);
      else {
        setR(data);
        if (retain) storage("put", data);
        window.scrollTo(0, 0);
      }
    } catch (e) {
      setError(
        controller.current?.signal.aborted
          ? "Stopped waiting. A running server task may still finish."
          : e instanceof Error
            ? e.message
            : "Unable to reach server.",
      );
    } finally {
      controller.current = null;
      setBusy(false);
    }
  }
  function download() {
    const a = document.createElement("a");
    a.href = URL.createObjectURL(
      new Blob(
        [
          JSON.stringify(
            { original: r, comparison: t && { kind, result: t } },
            null,
            2,
          ),
        ],
        { type: "application/json" },
      ),
    );
    a.download = "veritas-report.json";
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 1000);
  }
  const spinner = <LoaderCircle className="spin" />;
  return (
    <>
      <header>
        <div className="wrap">
          <button
            className="logo"
            onClick={() => {
              navigate("Analysis");
              choose();
            }}
          >
            <svg width="36" height="34" viewBox="0 0 36 34">
              <path fill="#4789ff" d="M0 3h9l10 18-4 8z" />
              <path fill="#83ccff" d="M13 3h8l2 4-4 8z" />
              <path fill="#558eff" d="M27 3h9L20 32h-5l-2-4z" />
            </svg>
            VERITAS
          </button>
          <nav>
            {["Analysis", "Research", "History", "Methodology", "Settings"].map(
              (name, i) => (
                <button
                  key={name}
                  className={view === name ? "active" : ""}
                  onClick={() => navigate(name)}
                >
                  {
                    [
                      <ScanLine />,
                      <FlaskConical />,
                      <History />,
                      <BookOpen />,
                      <Settings />,
                    ][i]
                  }
                  {name}
                </button>
              ),
            )}
          </nav>
          <small className="status">
            <i className={cap?.detector && cap.vit ? "online" : ""} />
            {cap?.detector && cap.vit
              ? "Detectors online"
              : cap?.vit || cap?.detector
                ? "One detector online"
                : cap
                  ? "Detectors unavailable"
                  : "Connecting"}
          </small>
        </div>
      </header>
      <main className="wrap">
        {msg && <p role="status">{msg}</p>}
        {view === "Research" ? (
          <Research />
        ) : view === "History" ? (
          <>
            <h1>Analysis history</h1>
            <p>
              Saved in this browser only. Search by date, assessment, format,
              model revision or file hash.
            </p>
            <input
              className="search"
              type="search"
              placeholder="Filter saved investigations"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
            />
            {!history.length && <p>No saved investigations.</p>}
            {history
              .filter((h) =>
                [
                  h.timestamp,
                  h.format,
                  h.sha256,
                  h.title,
                  h.detector.revision,
                  h.vit.revision,
                ]
                  .join(" ")
                  .toLowerCase()
                  .includes(search.toLowerCase()),
              )
              .map((h) => (
                <section key={h.id} className="panel row history">
                  <img src={h.image} alt="Saved preview" width="96" />
                  <div>
                    {h.title}
                    <small>
                      {h.timestamp} · {h.format} · {h.sha256.slice(0, 12)} · v
                      {h.version}
                    </small>
                  </div>
                  <button
                    disabled={busy}
                    onClick={() => {
                      choose();
                      setR(h);
                      navigate("Analysis");
                    }}
                  >
                    Open report
                  </button>
                  <button
                    onClick={() => {
                      if (confirm("Delete this saved report?")) {
                        if (r?.id === h.id) choose();
                        storage("delete", h);
                      }
                    }}
                  >
                    Delete
                  </button>
                </section>
              ))}
          </>
        ) : view === "Settings" ? (
          <>
            <h1>Settings and privacy</h1>
            <article className="panel method">
              <h2>Investigation defaults</h2>
              {config}
              <small>
                Session settings apply to new investigations. Comparisons reuse
                the original configuration.
              </small>
              <p>
                <label>
                  Theme{" "}
                  <select
                    value={theme}
                    onChange={(e) => {
                      setTheme(e.target.value);
                      document.documentElement.dataset.theme = e.target.value;
                    }}
                  >
                    <option>Dark</option>
                    <option>High contrast</option>
                  </select>
                </label>
              </p>
              <h2>Report retention</h2>
              <p>
                Files go to the local VERITAS server for in-memory analysis. No
                third-party upload or training. Browser history includes
                previews, tags and maps until you delete them. Other users of
                this browser profile can read these reports.
              </p>
              <label>
                <input
                  type="checkbox"
                  checked={retain}
                  onChange={(e) => setRetain(e.target.checked)}
                />{" "}
                Automatically save primary reports for this session
              </label>
              <p>
                {history.length} saved reports. Clearing history leaves exported
                files and the current workspace intact.
              </p>
              <button
                disabled={!history.length}
                onClick={() => {
                  if (confirm("Permanently clear all saved reports?"))
                    storage("clear");
                }}
              >
                Clear saved history
              </button>
            </article>
          </>
        ) : view === "Methodology" ? (
          <>
            <h1>Methodology</h1>
            <Method />
          </>
        ) : (
          <>
            {busy && (
              <div className="row">
                <p role="status">Processing request…</p>
                {controller.current && (
                  <button onClick={() => controller.current?.abort()}>
                    Cancel wait
                  </button>
                )}
              </div>
            )}
            {error && <p role="alert">{error}</p>}
            {!r ? (
              <>
                <h1>Image investigation</h1>
                <p className="intro">
                  Examine pixel patterns, model predictions and signed
                  provenance before drawing a conclusion.
                </p>
                <section
                  className={"drop " + (drag ? "drag" : "")}
                  onDragOver={(e) => {
                    e.preventDefault();
                    setDrag(true);
                  }}
                  onDragLeave={() => setDrag(false)}
                  onDrop={(e) => {
                    e.preventDefault();
                    setDrag(false);
                    choose(e.dataTransfer.files[0]);
                  }}
                >
                  <Waves />
                  <input
                    hidden
                    ref={input}
                    type="file"
                    accept="image/png,image/jpeg,image/webp"
                    onChange={(e) => {
                      choose(e.target.files?.[0]);
                      e.target.value = "";
                    }}
                  />
                  {file ? (
                    <>
                      <img
                        className="selected"
                        src={url || undefined}
                        alt="Selected preview"
                        onError={() => {
                          choose();
                          setError("Cannot preview this image.");
                        }}
                      />
                      <b>
                        {file.name} · {Math.ceil(file.size / 1024)} KB
                      </b>
                      <div className="actions">
                        <button disabled={busy} onClick={() => choose()}>
                          <X />
                          Remove
                        </button>
                        <button
                          className="primary"
                          disabled={busy}
                          onClick={() => run()}
                        >
                          {busy ? (
                            <>Analyzing…{spinner}</>
                          ) : (
                            <>
                              Analyze image
                              <ArrowRight />
                            </>
                          )}
                        </button>
                      </div>
                    </>
                  ) : (
                    <>
                      <div className="upload">
                        <Upload size={31} />
                      </div>
                      <h2>Drop an image here</h2>
                      <small>
                        JPEG, PNG or WebP &nbsp;·&nbsp; Up to{" "}
                        {(cap?.maxBytes ?? 10485760) / 1048576} MB
                      </small>
                      <button
                        disabled={busy}
                        className="primary"
                        onClick={() => input.current?.click()}
                      >
                        <ImagePlus />
                        Choose image
                      </button>
                    </>
                  )}
                </section>
                {file && config}
                <div className="privacy">
                  <LockKeyhole />
                  The local server processes images in memory.{" "}
                  {retain
                    ? "Report history is enabled."
                    : "History is off by default."}
                </div>
                <div className="row samplesTitle">
                  <h3>Try a sample</h3>
                  <button onClick={() => setMore(!more)}>
                    {more ? "Show fewer" : "View all samples"}
                    <ChevronRight />
                  </button>
                </div>
                <div className="samples">
                  {samples.slice(0, more ? 7 : 5).map(([name, label]) => (
                    <button
                      key={name}
                      disabled={busy}
                      onClick={() => sample(name)}
                    >
                      <img alt="" src={"/samples/" + name} />
                      <span>{label}</span>
                    </button>
                  ))}
                </div>
                <div className="note">
                  <Info />
                  Assessments reflect available evidence and can be
                  inconclusive. No single check proves authenticity.
                  <button onClick={() => navigate("Methodology")}>
                    Research notes
                  </button>
                </div>
              </>
            ) : (
              <>
                <div className="row toolbar">
                  <button onClick={() => storage("put", r)}>
                    <Archive />
                    Save report
                  </button>
                  <button onClick={() => csv(r)}>
                    <Table2 />
                    CSV
                  </button>
                  <button onClick={() => window.print()}>
                    <Printer />
                    Print / PDF
                  </button>
                  <button onClick={() => choose()} disabled={busy}>
                    <ArrowLeft />
                    New analysis
                  </button>
                  <button onClick={download}>
                    <Download />
                    Export JSON
                  </button>
                </div>
                <h1>Investigation report</h1>
                <p>
                  {file?.name ?? "Saved report"} · {r.timestamp.slice(0, 19)}{" "}
                  UTC · SHA-256 {r.sha256.slice(0, 16)}…
                </p>
                <div className="tabs">
                  {[
                    <FileSearch />,
                    <Activity />,
                    <Database />,
                    <Layers />,
                    <FlaskConical />,
                  ].map((icon, i) => (
                    <button
                      key={i}
                      onClick={() => setTab(i)}
                      className={i === tab ? "active" : ""}
                    >
                      {icon}
                      {
                        [
                          "Overview",
                          "Forensics",
                          "File & provenance",
                          "Regions",
                          "Compare",
                        ][i]
                      }
                    </button>
                  ))}
                </div>
                {tab === 0 ? (
                  <Summary r={r} />
                ) : tab === 1 ? (
                  <>
                    <Lab r={r} />
                    <Signals r={r} />
                  </>
                ) : tab === 2 ? (
                  <FileInfo r={r} />
                ) : tab === 3 ? (
                  <Regions r={r} />
                ) : !file ? (
                  <p>
                    Reopen the original file to run transformations. Saved
                    reports exclude the original bytes.
                  </p>
                ) : (
                  <>
                    <input
                      hidden
                      ref={otherFile}
                      type="file"
                      accept="image/png,image/jpeg,image/webp"
                      onChange={(e) => {
                        const f = e.target.files?.[0];
                        e.target.value = "";
                        if (f) {
                          setT(undefined);
                          run(true, f);
                        }
                      }}
                    />
                    <div className="row controls">
                      <select
                        aria-label="Transformation"
                        disabled={busy}
                        value={kind}
                        onChange={(e) => {
                          setKind(e.target.value);
                          setT(undefined);
                        }}
                      >
                        {Object.entries(methods).map(([k, v]) => (
                          <option key={k} value={k}>
                            {v}
                          </option>
                        ))}
                      </select>
                      <button
                        disabled={busy}
                        className="primary"
                        onClick={() =>
                          kind === "Compare"
                            ? otherFile.current?.click()
                            : run(true)
                        }
                      >
                        {busy ? spinner : <ChartNoAxesCombined />}
                        {kind === "Compare"
                          ? "Select second image"
                          : "Run comparison"}
                      </button>
                    </div>
                    <div className="grid">
                      {[r, t].map((v, i) => (
                        <section className="panel" key={i}>
                          <h3>{i ? methods[kind] : "Original"}</h3>
                          {v ? (
                            <>
                              <Photo r={v} />
                              <Score r={v} />
                              <div className="grid">
                                {[v.forensic.noise, v.forensic.spectrum].map(
                                  (src, j) =>
                                    src && (
                                      <div key={j}>
                                        <img
                                          className="mini"
                                          src={src}
                                          alt={j ? "Spectrum" : "Residual"}
                                        />
                                        <small>
                                          {j ? "Spectrum" : "Residual"}
                                        </small>
                                      </div>
                                    ),
                                )}
                              </div>
                              <Facts
                                data={{
                                  Variance: v.statistics.variance,
                                  "Peak deviation": v.regions.peak,
                                  ...v.metadata.fields,
                                }}
                              />
                              <b>{v.title}</b>
                              <p>
                                {v.metadata.status} · {v.provenance.status}
                              </p>
                              <small>
                                High frequency {percent(v.forensic.high)} ·
                                Residual RMS {v.forensic.rms}
                              </small>
                            </>
                          ) : (
                            <p>
                              {kind === "Compare"
                                ? "Select a second image to run the same checks."
                                : "Run the comparison to analyze a transformed copy."}
                            </p>
                          )}
                        </section>
                      ))}
                    </div>
                    <p>
                      {t?.detector.score != null &&
                        r.detector.score != null && (
                          <b>
                            Swin score change{" "}
                            {(
                              (t.detector.score - r.detector.score) *
                              100
                            ).toFixed(2)}{" "}
                            percentage points.{" "}
                          </b>
                        )}
                      {t?.vit.score != null && r.vit.score != null && (
                        <b>
                          ViT change{" "}
                          {((t.vit.score - r.vit.score) * 100).toFixed(2)}{" "}
                          points.{" "}
                        </b>
                      )}
                      {kind === "Compare"
                        ? "Each file is assessed independently. Differences do not establish a relationship between files."
                        : "Changes indicate sensitivity. They cannot show which prediction is correct. All variants remove original tags. Re-encoding simulates a screenshot."}
                    </p>
                  </>
                )}
              </>
            )}
          </>
        )}
      </main>
      {r && view === "Analysis" && <PrintReport r={r} />}
    </>
  );
}
createRoot(document.getElementById("root")!).render(<App />);
