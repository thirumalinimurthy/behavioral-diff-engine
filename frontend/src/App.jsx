import { useEffect, useMemo, useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import {
  Activity, ArrowRight, ArrowUpRight, BrainCircuit, CheckCircle2,
  CircleAlert, Code2, GitBranch, Play, RefreshCw, Shield,
  SlidersHorizontal, Sparkles, Terminal, Zap
} from "lucide-react";
import "./App.css";

const API = "http://127.0.0.1:8000";

const fallbackScenarios = [
  { id: "discount", title: "Discount Anomaly", category: "Financial Logic", description: "A discount rate changes from 10% to 20%.", parameter: "price", default_input: 100, min_input: 0, max_input: 10000, impact: "Customers may receive a different discount." },
  { id: "shipping", title: "Shipping Threshold", category: "Business Logic", description: "Free shipping now starts at a higher purchase amount.", parameter: "amount", default_input: 750, min_input: 0, max_input: 5000, impact: "Customers near the threshold may pay unexpected shipping fees." },
  { id: "rounding", title: "Rounding Anomaly", category: "Numerical Logic", description: "The precision of a calculated total changes.", parameter: "amount", default_input: 12.75, min_input: 0, max_input: 10000, impact: "Small numerical changes can affect calculated totals." },
  { id: "boundary", title: "Boundary Condition", category: "Validation Logic", description: "A score is now capped at 100.", parameter: "score", default_input: 105, min_input: 0, max_input: 200, impact: "Values above the boundary may now be treated differently." },
];

function pretty(value) {
  if (value === undefined) return "No output returned";
  if (value === null) return "null";
  if (typeof value === "object") return JSON.stringify(value, null, 2);
  return String(value);
}

function OutputPanel({ label, result, changed, variant }) {
  const failed = result?.status === "error";
  return (
    <div className={`output-panel ${variant}`}>
      <div className="output-heading">
        <span className="output-dot" />
        <span>{label}</span>
        <span className="output-state">{failed ? "ERROR" : "EXECUTED"}</span>
      </div>
      <pre>{failed ? result.error : pretty(result?.output)}</pre>
      <div className="output-foot">
        {failed ? "Execution raised an exception" : "Function completed"}
      </div>
    </div>
  );
}

export default function App() {
  const [scenarios, setScenarios] = useState(fallbackScenarios);
  const [selectedId, setSelectedId] = useState("discount");
  const [inputValue, setInputValue] = useState(100);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [apiOnline, setApiOnline] = useState(false);
  const [error, setError] = useState("");
  const [runs, setRuns] = useState(0);

  const selected = useMemo(
    () => scenarios.find((s) => s.id === selectedId) || scenarios[0],
    [scenarios, selectedId]
  );

  useEffect(() => {
    let active = true;
    fetch(`${API}/api/scenarios`)
      .then((r) => {
        if (!r.ok) throw new Error("Scenario API unavailable");
        return r.json();
      })
      .then((data) => {
        if (!active) return;
        const items = Array.isArray(data) ? data : data.scenarios || data.items || [];
        if (items.length) {
          setScenarios(items);
          setSelectedId(items[0].id);
          setInputValue(Number(items[0].default_input ?? 100));
        }
        setApiOnline(true);
      })
      .catch(() => {
        if (active) {
          setApiOnline(false);
          setError("Backend is offline. Start the Python API in Terminal to run real experiments.");
        }
      });
    return () => { active = false; };
  }, []);

  useEffect(() => {
    if (!selected) return;
    setInputValue(Number(selected.default_input ?? 0));
    setResult(null);
    setError("");
  }, [selectedId]);

  async function runExperiment() {
    if (!selected) return;
    setLoading(true);
    setError("");
    setResult(null);
    try {
      const response = await fetch(`${API}/api/scenarios/${selected.id}/run`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ input_value: Number(inputValue) }),
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || data.message || "Experiment failed");
      const payload = data.result || data;
      setResult(payload);
      setRuns((n) => n + 1);
    } catch (err) {
      setError(`${err.message}. Check that the backend is running at ${API}.`);
    } finally {
      setLoading(false);
    }
  }

  const changed = result?.behavior_changed;
  const oldResult = result?.old_result;
  const newResult = result?.new_result;

  return (
    <main className="arena-shell">
      <div className="ambient ambient-one" />
      <div className="ambient ambient-two" />
      <header className="topbar">
        <a className="brand" href="#top">
          <span className="brand-mark"><BrainCircuit size={19} /></span>
          <span>BD<span className="brand-accent">.</span>ENGINE</span>
        </a>
        <div className="top-status">
          <span className={`status-light ${apiOnline ? "online" : ""}`} />
          {apiOnline ? "PYTHON ENGINE CONNECTED" : "WAITING FOR PYTHON ENGINE"}
        </div>
        <div className="top-version">SYSTEM PROTOTYPE / 2026</div>
      </header>

      <section className="hero" id="top">
        <div className="eyebrow"><span /> BEHAVIOURAL INTELLIGENCE SYSTEM</div>
        <h1>Same code.<br /><span>Different</span> behaviour.</h1>
        <p className="hero-copy">
          A behavioural change detector that executes two versions of a function,
          compares their outputs, and reveals where a code change alters real-world outcomes.
        </p>
        <div className="hero-meta">
          <span><Shield size={13} /> DIFFERENTIAL ANALYSIS</span>
          <span><GitBranch size={13} /> IMPACT-AWARE</span>
          <span><Zap size={13} /> LIVE EXECUTION</span>
        </div>
      </section>

      <section className="workspace">
        <div className="section-heading">
          <div>
            <div className="eyebrow"><span /> EXPERIMENT ENVIRONMENT</div>
            <h2>Scenario <em>Arena</em></h2>
          </div>
          <div className="run-counter"><Activity size={15} /> {runs.toString().padStart(2, "0")} RUNS THIS SESSION</div>
        </div>

        <div className="scenario-grid">
          {scenarios.map((scenario, index) => (
            <motion.button
              key={scenario.id}
              className={`scenario-card ${selectedId === scenario.id ? "selected" : ""}`}
              onClick={() => setSelectedId(scenario.id)}
              whileHover={{ y: -4 }}
              whileTap={{ scale: 0.985 }}
            >
              <div className="scenario-card-top">
                <span className="scenario-index">0{index + 1}</span>
                {selectedId === scenario.id && <span className="selected-mark"><CheckCircle2 size={15} /></span>}
              </div>
              <span className="scenario-category">{scenario.category || "CODE BEHAVIOUR"}</span>
              <strong>{scenario.title}</strong>
              <span className="scenario-description">{scenario.description}</span>
              <span className="scenario-open">LOAD EXPERIMENT <ArrowUpRight size={13} /></span>
            </motion.button>
          ))}
        </div>

        {selected && (
          <motion.div className="experiment-panel" key={selected.id} initial={{ opacity: 0, y: 14 }} animate={{ opacity: 1, y: 0 }}>
            <div className="experiment-top">
              <div>
                <div className="eyebrow"><span /> ACTIVE EXPERIMENT</div>
                <h3>{selected.title}</h3>
                <p>{selected.description}</p>
              </div>
              <div className="experiment-id">EXP / {selected.id?.toUpperCase()}</div>
            </div>

            <div className="control-area">
              <div className="control-label">
                <span><SlidersHorizontal size={14} /> INPUT CONTROL</span>
                <span className="input-name">{selected.parameter || "input"}</span>
              </div>
              <div className="slider-line">
                <input
                  type="range"
                  min={selected.min_input ?? 0}
                  max={selected.max_input ?? 1000}
                  step={selected.id === "rounding" ? 0.05 : 1}
                  value={inputValue}
                  onChange={(e) => setInputValue(Number(e.target.value))}
                />
                <input
                  className="number-input"
                  type="number"
                  min={selected.min_input ?? 0}
                  max={selected.max_input ?? 1000}
                  value={inputValue}
                  onChange={(e) => setInputValue(e.target.value)}
                />
              </div>
              <div className="range-labels">
                <span>MIN {selected.min_input ?? 0}</span>
                <span>MAX {selected.max_input ?? 1000}</span>
              </div>
              <button className="execute-button" onClick={runExperiment} disabled={loading || !apiOnline}>
                {loading ? <><RefreshCw className="spin" size={16} /> EXECUTING BOTH VERSIONS...</> : <><Play size={15} fill="currentColor" /> RUN BEHAVIOURAL ANALYSIS <ArrowRight size={16} /></>}
              </button>
              {!apiOnline && <p className="connection-hint">Start the backend API to enable live execution.</p>}
            </div>

            <div className="code-comparison">
              <div className="code-column">
                <div className="code-label"><span className="code-indicator old" /> VERSION A <small>BASELINE</small></div>
                <div className="code-placeholder"><Terminal size={14} /> Original implementation</div>
              </div>
              <div className="code-arrow"><ArrowRight size={17} /></div>
              <div className="code-column">
                <div className="code-label"><span className="code-indicator new" /> VERSION B <small>MODIFIED</small></div>
                <div className="code-placeholder"><Code2 size={14} /> Changed implementation</div>
              </div>
            </div>

            {error && <div className="error-banner"><CircleAlert size={16} /> {error}</div>}

            <AnimatePresence>
              {result && (
                <motion.div className="results-area" initial={{ opacity: 0, height: 0 }} animate={{ opacity: 1, height: "auto" }} exit={{ opacity: 0 }}>
                  <div className="result-title">
                    <div><div className="eyebrow"><span /> EXECUTION EVIDENCE</div><h3>Behavioural <em>diff</em></h3></div>
                    <span className={`verdict ${changed ? "changed" : "same"}`}>
                      {changed ? <><CircleAlert size={14} /> BEHAVIOUR CHANGED</> : <><CheckCircle2 size={14} /> NO CHANGE DETECTED</>}
                    </span>
                  </div>
                  <div className="output-grid">
                    <OutputPanel label="VERSION A / OLD" result={oldResult} variant="old-output" />
                    <OutputPanel label="VERSION B / NEW" result={newResult} variant="new-output" />
                  </div>
                  <div className="evidence-summary">
                    <Sparkles size={17} />
                    <div>
                      <strong>{changed ? "A behavioural difference was detected." : "Both versions produced matching results."}</strong>
                      <p>{result.assessment || selected.impact || "Compare the outputs to understand the effect of this code change."}</p>
                    </div>
                  </div>
                  {result.evidence && (
                    <details className="raw-evidence">
                      <summary>INSPECT RAW EVIDENCE <ArrowUpRight size={13} /></summary>
                      <pre>{pretty(result.evidence)}</pre>
                    </details>
                  )}
                </motion.div>
              )}
            </AnimatePresence>
          </motion.div>
        )}
      </section>

      <footer className="arena-footer">
        <div className="brand"><span className="brand-mark"><BrainCircuit size={16} /></span> BD.ENGINE</div>
        <span>BEHAVIOURAL CHANGE DETECTION / RESEARCH PROTOTYPE</span>
        <span>BUILT TO QUESTION THE UNEXPECTED.</span>
      </footer>
    </main>
  );
}
