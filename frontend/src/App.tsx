import { useEffect, useState } from "react";

import {
  Activity,
  AlertTriangle,
  ArrowDownRight,
  ArrowRight,
  ArrowUpRight,
  Bell,
  CheckCircle2,
  ChevronDown,
  CircleHelp,
  Clock3,
  Cpu,
  Database,
  LayoutDashboard,
  LifeBuoy,
  Network,
  Plus,
  Search,
  Server,
  Settings,
  ShieldCheck,
  Sparkles,
  Terminal,
  Zap,
} from "lucide-react";
import "./App.css";

function getGreeting(): string {
  const hour = new Date().getHours();

  if (hour >= 5 && hour < 12) return "Good morning";
  if (hour >= 12 && hour < 17) return "Good afternoon";
  if (hour >= 17 && hour < 21) return "Good evening";
  return "Good night";
}

interface Incident {
  id: string;
  title: string;
  severity: "low" | "medium" | "high" | "critical";
  affected_system: string;
  created_at: string;
}

interface DiagnosisResult {
  incident: {
    title: string;
    severity: string;
    affected_system: string;
  };
  assessment: string;
  possible_causes: string[];
  recommended_checks: string[];
  escalation: string;
  automation_performed: boolean;
}


function formatCreatedAt(value: string): string {
  const date = new Date(value);
  return Number.isNaN(date.getTime())
    ? value
    : date.toLocaleString();
}

const navigation = [
  { label: "Overview", icon: LayoutDashboard },
  { label: "Incidents", icon: AlertTriangle, count: "4" },
  { label: "AI Diagnosis", icon: Sparkles },
  { label: "Infrastructure", icon: Server },
  { label: "Audit history", icon: ShieldCheck },
];

function App() {
  const [incidents, setIncidents] = useState<Incident[]>([]);
  const [incidentsLoading, setIncidentsLoading] = useState(true);
  const [incidentsError, setIncidentsError] = useState<string | null>(null);
  const [refreshKey, setRefreshKey] = useState(0);
  const [showCreateForm, setShowCreateForm] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [formError, setFormError] = useState<string | null>(null);
  const [showDiagnosis, setShowDiagnosis] = useState(false);
  const [diagnosisTitle, setDiagnosisTitle] = useState("");
  const [diagnosisSeverity, setDiagnosisSeverity] =
    useState<"low" | "medium" | "high" | "critical">("medium");
  const [diagnosisSystem, setDiagnosisSystem] = useState("");
  const [diagnosisSymptoms, setDiagnosisSymptoms] = useState("");
  const [diagnosisLoading, setDiagnosisLoading] = useState(false);
  const [diagnosisError, setDiagnosisError] = useState<string | null>(null);
  const [diagnosisResult, setDiagnosisResult] =
    useState<DiagnosisResult | null>(null);

  const [title, setTitle] = useState("");
  const [severity, setSeverity] = useState<"low" | "medium" | "high" | "critical">("medium");
  const [affectedSystem, setAffectedSystem] = useState("");
  const [symptomsText, setSymptomsText] = useState("");

  useEffect(() => {
    let cancelled = false;

    async function loadIncidents() {
      try {
        const response = await fetch("/api/v1/incidents?limit=5");

        if (!response.ok) {
          throw new Error(`API request failed (${response.status})`);
        }

        const data: unknown = await response.json();

        if (!Array.isArray(data)) {
          throw new Error("Unexpected incident history response");
        }

        if (!cancelled) {
          setIncidents(data as Incident[]);
          setIncidentsError(null);
        }
      } catch (error) {
        if (!cancelled) {
          setIncidentsError(
            error instanceof Error
              ? error.message
              : "Unable to load incident history"
          );
        }
      } finally {
        if (!cancelled) {
          setIncidentsLoading(false);
        }
      }
    }

    loadIncidents();

    return () => {
      cancelled = true;
    };
  }, [refreshKey]);

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <a className="brand" href="#">
          <div className="brand-mark"><Activity size={23} /></div>
          <div>
            <strong>NOC<span>Mate</span></strong>
            <small>INTELLIGENCE PLATFORM</small>
          </div>
        </a>

        <div className="workspace-label">WORKSPACE</div>
        <button className="workspace-select">
          <span className="workspace-dot" />
          Production Ops
          <ChevronDown size={15} />
        </button>

        <div className="nav-label">MONITORING</div>
        <nav className="navigation">
          {navigation.map(({ label, icon: Icon, count }) => (
            <a
              key={label}
              href="#"
              className={`nav-item ${label === "Overview" ? "active" : ""}`}
            >
              <Icon size={18} strokeWidth={1.8} />
              <span>{label}</span>
              {count && <span className="nav-count">{label === "Incidents" ? incidents.length : count}</span>}
            </a>
          ))}
        </nav>

        <div className="nav-label tools-label">TOOLS</div>
        <nav className="navigation">
          <a href="#" className="nav-item">
            <Terminal size={18} /><span>Runbooks</span>
          </a>
          <a href="#" className="nav-item">
            <Settings size={18} /><span>Settings</span>
          </a>
        </nav>

        <div className="sidebar-bottom">
          <div className="agent-card">
            <div className="agent-card-icon"><Sparkles size={17} /></div>
            <strong>AI copilot</strong>
            <span className="agent-status"><i /> Integration pending</span>
            <p>Diagnosis workspace ready for future AI integration.</p>
          </div>
          <div className="profile">
            <div className="avatar">NO</div>
            <div className="profile-info">
              <strong>NOC Operator</strong>
              <span>Operations team</span>
            </div>
            <ChevronDown size={16} />
          </div>
        </div>
      </aside>

      <main className="main-content">
        <header className="topbar">
          <div className="breadcrumbs">
            <span>Workspace</span><span className="crumb-slash">/</span>
            <strong>Overview</strong>
          </div>
          <div className="topbar-actions">
            <div className="environment"><i /> Demo environment</div>
            <button className="icon-button" aria-label="Search"><Search size={19} /></button>
            <button className="icon-button notification-button" aria-label="Notifications">
              <Bell size={19} /><i />
            </button>
            <div className="top-avatar">NO</div>
          </div>
        </header>

        <div className="page-content">
          <section className="welcome-row">
            <div>
              <div className="eyebrow"><span /> OPERATIONS CENTER</div>
              <h1>{getGreeting()}, Operator <span>✳</span></h1>
              <p className="subtitle">Here's what's happening across your infrastructure.</p>
            </div>
            <button className="primary-button" onClick={() => { setFormError(null); setShowCreateForm(true); }}>
              <Plus size={18} /> Create incident
            </button>
          </section>

          <section className="system-banner">
            <div className="banner-icon"><Activity size={21} /></div>
            <div className="banner-copy">
              <strong>Monitoring overview</strong>
              <span>Demo metrics are displayed below. Live API data is not connected yet.</span>
            </div>
            <span className="demo-tag">DEMO DATA</span>
          </section>


          <section className="stats-grid">
            <article className="stat-card">
              <div className="stat-top"><span>Total incidents</span><div className="stat-icon purple"><AlertTriangle size={19} /></div></div>
              <div className="stat-value">24</div>
              <div className="stat-foot"><span className="trend negative"><ArrowUpRight size={14} /> 12%</span><span>vs. previous period</span></div>
              <div className="mini-bars bars-purple"><i /><i /><i /><i /><i /><i /><i /><i /><i /><i /><i /><i /></div>
            </article>
            <article className="stat-card">
              <div className="stat-top"><span>Critical incidents</span><div className="stat-icon red"><Zap size={19} /></div></div>
              <div className="stat-value">03</div>
              <div className="stat-foot"><span className="trend negative"><ArrowUpRight size={14} /> 2 new</span><span>require attention</span></div>
              <div className="mini-bars bars-red"><i /><i /><i /><i /><i /><i /><i /><i /><i /><i /><i /><i /></div>
            </article>
            <article className="stat-card">
              <div className="stat-top"><span>Resolved incidents</span><div className="stat-icon green"><CheckCircle2 size={19} /></div></div>
              <div className="stat-value">18</div>
              <div className="stat-foot"><span className="trend positive"><ArrowUpRight size={14} /> 8%</span><span>resolution rate improving</span></div>
              <div className="mini-bars bars-green"><i /><i /><i /><i /><i /><i /><i /><i /><i /><i /><i /><i /></div>
            </article>
            <article className="stat-card">
              <div className="stat-top"><span>Avg. resolution time</span><div className="stat-icon blue"><Clock3 size={19} /></div></div>
              <div className="stat-value">28<span className="value-unit"> min</span></div>
              <div className="stat-foot"><span className="trend positive"><ArrowDownRight size={14} /> 6%</span><span>faster than last period</span></div>
              <div className="mini-bars bars-blue"><i /><i /><i /><i /><i /><i /><i /><i /><i /><i /><i /><i /></div>
            </article>
          </section>

<section className="content-grid">
            <article className="panel incidents-panel">
              <div className="panel-header">
                <div><h2>Recent incidents</h2><p>Latest events across your systems</p></div>
                <button className="text-button" onClick={() => window.alert("Incident listing will be connected to the API in the next stage.")}>View all <ArrowRight size={15} /></button>
              </div>
              <div className="incident-table-wrap">
                <table className="incident-table">
                  <thead><tr><th>INCIDENT</th><th>SEVERITY</th><th>STATUS</th><th>CREATED</th></tr></thead>
                  <tbody>
                    {incidentsLoading ? (
                      <tr><td colSpan={4}>Loading incident history...</td></tr>
                    ) : incidentsError ? (
                      <tr><td colSpan={4}>Could not load incidents: {incidentsError}</td></tr>
                    ) : incidents.length === 0 ? (
                      <tr><td colSpan={4}>No incidents have been recorded yet.</td></tr>
                    ) : (
                      incidents.map((incident) => (
                        <tr key={incident.id}>
                          <td>
                            <div className="incident-title">{incident.title}</div>
                            <div className="incident-meta">
                              {incident.id} <span>·</span> {incident.affected_system}
                            </div>
                          </td>
                          <td>
                            <span className={`severity severity-${incident.severity.toLowerCase()}`}>
                              <i />{incident.severity.charAt(0).toUpperCase() + incident.severity.slice(1)}
                            </span>
                          </td>
                          <td><span className="status">Recorded</span></td>
                          <td className="time-cell">{formatCreatedAt(incident.created_at)}</td>
                        </tr>
                      ))
                    )}
                  </tbody>
                </table>
              </div>
              <div className="panel-footer"><span>{incidentsLoading ? "Loading incident history..." : incidentsError ? "Incident history unavailable" : `Showing ${incidents.length} API incident${incidents.length === 1 ? "" : "s"}`}</span><button className="text-button">Incident queue <ArrowRight size={14} /></button></div>
            </article>

            <article className="panel infrastructure-panel">
              <div className="panel-header">
                <div><h2>Infrastructure health</h2><p>Service availability snapshot</p></div>
                <button className="icon-button small" aria-label="Infrastructure help"><CircleHelp size={17} /></button>
              </div>
              <div className="health-summary">
                <div className="health-ring"><div><strong>96.8<span>%</span></strong><small>Availability</small></div></div>
                <div className="health-legend">
                  <div><i className="legend-green" /><span>Healthy</span><strong>12</strong></div>
                  <div><i className="legend-yellow" /><span>Degraded</span><strong>2</strong></div>
                  <div><i className="legend-red" /><span>Critical</span><strong>1</strong></div>
                </div>
              </div>
              <div className="service-list">
                <div className="service-row"><div className="service-icon"><Database size={16} /></div><div className="service-info"><strong>Database cluster</strong><span>5 nodes</span></div><span className="service-pill degraded">Degraded</span></div>
                <div className="service-row"><div className="service-icon"><Network size={16} /></div><div className="service-info"><strong>Network fabric</strong><span>8 devices</span></div><span className="service-pill healthy">Healthy</span></div>
                <div className="service-row"><div className="service-icon"><Cpu size={16} /></div><div className="service-info"><strong>Compute layer</strong><span>12 nodes</span></div><span className="service-pill healthy">Healthy</span></div>
              </div>
            </article>
          </section>

          <section className="ai-panel">
            <div className="ai-orb"><Sparkles size={23} /></div>
            <div className="ai-copy">
              <div className="ai-title-row"><h2>AI diagnosis workspace</h2><span className="coming-tag">READY FOR INTEGRATION</span></div>
              <p>Prepare incident context, review rule-based hypotheses, and connect an AI provider when you're ready.</p>
              <div className="ai-features"><span><CheckCircle2 size={14} /> Evidence-aware workflow</span><span><CheckCircle2 size={14} /> Human-reviewed recommendations</span><span><CheckCircle2 size={14} /> Audit-friendly design</span></div>
            </div>
            <button className="secondary-button" onClick={() => { setDiagnosisError(null); setDiagnosisResult(null); setShowDiagnosis(true); }}>Explore workspace <ArrowRight size={16} /></button>
          </section>

          {showCreateForm && (
            <div className="modal-backdrop">
              <section className="incident-modal" role="dialog" aria-modal="true" aria-labelledby="create-incident-title">
                <div className="modal-heading">
                  <div>
                    <span className="eyebrow">INCIDENT MANAGEMENT</span>
                    <h2 id="create-incident-title">Create incident</h2>
                    <p>Record the issue for diagnosis and audit history.</p>
                  </div>
                  <button type="button" className="modal-close" aria-label="Close form" onClick={() => setShowCreateForm(false)}>×</button>
                </div>

                <form onSubmit={async (event) => {
                  event.preventDefault();
                  setSubmitting(true);
                  setFormError(null);

                  const symptoms = symptomsText
                    .split(/[,\\n]/)
                    .map((item) => item.trim())
                    .filter(Boolean);

                  if (symptoms.length === 0) {
                    setFormError("Enter at least one symptom.");
                    setSubmitting(false);
                    return;
                  }

                  try {
                    const response = await fetch("/api/v1/incidents", {
                      method: "POST",
                      headers: { "Content-Type": "application/json" },
                      body: JSON.stringify({
                        title: title.trim(),
                        severity,
                        affected_system: affectedSystem.trim(),
                        symptoms,
                      }),
                    });

                    if (!response.ok) {
                      const details = await response.text();
                      throw new Error(`Could not create incident (${response.status}): ${details}`);
                    }

                    const data = await response.json();

                    // Display the diagnosis returned when the incident is created.
                    setDiagnosisTitle(data.title);
                    setDiagnosisSeverity(data.severity);
                    setDiagnosisSystem(data.affected_system);
                    setDiagnosisSymptoms(data.symptoms.join("\n"));
                    setDiagnosisError(null);
                    setDiagnosisResult({
                      incident: {
                        title: data.title,
                        severity: data.severity,
                        affected_system: data.affected_system,
                      },
                      assessment: data.assessment,
                      possible_causes: data.possible_causes,
                      recommended_checks: data.recommended_checks,
                      escalation: data.escalation,
                      automation_performed: data.automation_performed,
                    });

                    setTitle("");
                    setSeverity("medium");
                    setAffectedSystem("");
                    setSymptomsText("");
                    setShowCreateForm(false);
                    setShowDiagnosis(true);
                    setRefreshKey((value) => value + 1);
                  } catch (error) {
                    setFormError(error instanceof Error ? error.message : "An unexpected error occurred.");
                  } finally {
                    setSubmitting(false);
                  }
                }}>
                  <label className="form-field">
                    <span>Incident title</span>
                    <input value={title} onChange={(event) => setTitle(event.target.value)} minLength={3} maxLength={200} required placeholder="e.g. High disk latency on database" />
                  </label>

                  <div className="form-two-columns">
                    <label className="form-field">
                      <span>Severity</span>
                      <select value={severity} onChange={(event) => setSeverity(event.target.value as typeof severity)} required>
                        <option value="low">Low</option>
                        <option value="medium">Medium</option>
                        <option value="high">High</option>
                        <option value="critical">Critical</option>
                      </select>
                    </label>
                    <label className="form-field">
                      <span>Affected system</span>
                      <input value={affectedSystem} onChange={(event) => setAffectedSystem(event.target.value)} maxLength={200} required placeholder="e.g. prod-db-01" />
                    </label>
                  </div>

                  <label className="form-field">
                    <span>Symptoms</span>
                    <textarea value={symptomsText} onChange={(event) => setSymptomsText(event.target.value)} required placeholder={"Enter symptoms separated by commas or new lines"} rows={4} />
                    <small>Enter 1–20 symptoms, separated by commas or new lines.</small>
                  </label>

                  {formError && <p className="form-error" role="alert">{formError}</p>}

                  <div className="modal-actions">
                    <button type="button" className="secondary-button" disabled={submitting} onClick={() => setShowCreateForm(false)}>Cancel</button>
                    <button type="submit" className="primary-button" disabled={submitting}>
                      {submitting ? "Saving..." : "Save incident"}
                    </button>
                  </div>
                </form>
              </section>
            </div>
          )}

          {showDiagnosis && (
            <div className="modal-backdrop">
              <section className="incident-modal diagnosis-modal" role="dialog" aria-modal="true" aria-labelledby="diagnosis-title">
                <div className="modal-heading">
                  <div>
                    <span className="eyebrow">RULE-BASED ANALYSIS</span>
                    <h2 id="diagnosis-title">AI diagnosis workspace</h2>
                    <p>Generate initial hypotheses and recommended checks. Findings are not confirmed root causes.</p>
                  </div>
                  <button type="button" className="modal-close" aria-label="Close diagnosis" onClick={() => setShowDiagnosis(false)}>×</button>
                </div>

                <form onSubmit={async (event) => {
                  event.preventDefault();
                  setDiagnosisLoading(true);
                  setDiagnosisError(null);
                  setDiagnosisResult(null);

                  const symptoms = diagnosisSymptoms
                    .split(/[,\\n]/)
                    .map((item) => item.trim())
                    .filter(Boolean);

                  if (symptoms.length === 0 || symptoms.length > 20) {
                    setDiagnosisError("Enter between 1 and 20 symptoms.");
                    setDiagnosisLoading(false);
                    return;
                  }

                  try {
                    const response = await fetch("/api/v1/incidents/diagnose", {
                      method: "POST",
                      headers: { "Content-Type": "application/json" },
                      body: JSON.stringify({
                        title: diagnosisTitle.trim(),
                        severity: diagnosisSeverity,
                        affected_system: diagnosisSystem.trim(),
                        symptoms,
                      }),
                    });

                    if (!response.ok) {
                      const details = await response.text();
                      throw new Error(`Diagnosis request failed (${response.status}): ${details}`);
                    }

                    const data: DiagnosisResult = await response.json();
                    setDiagnosisResult(data);
                  } catch (error) {
                    setDiagnosisError(
                      error instanceof Error ? error.message : "Could not run diagnosis."
                    );
                  } finally {
                    setDiagnosisLoading(false);
                  }
                }}>
                  <label className="form-field">
                    <span>Incident title</span>
                    <input value={diagnosisTitle} onChange={(event) => setDiagnosisTitle(event.target.value)} minLength={3} maxLength={200} required placeholder="e.g. High network latency" />
                  </label>

                  <div className="form-two-columns">
                    <label className="form-field">
                      <span>Severity</span>
                      <select value={diagnosisSeverity} onChange={(event) => setDiagnosisSeverity(event.target.value as typeof diagnosisSeverity)}>
                        <option value="low">Low</option>
                        <option value="medium">Medium</option>
                        <option value="high">High</option>
                        <option value="critical">Critical</option>
                      </select>
                    </label>
                    <label className="form-field">
                      <span>Affected system</span>
                      <input value={diagnosisSystem} onChange={(event) => setDiagnosisSystem(event.target.value)} maxLength={200} required placeholder="e.g. test-network-01" />
                    </label>
                  </div>

                  <label className="form-field">
                    <span>Symptoms</span>
                    <textarea value={diagnosisSymptoms} onChange={(event) => setDiagnosisSymptoms(event.target.value)} required rows={3} placeholder="Separate symptoms with commas or new lines" />
                  </label>

                  {diagnosisError && <p className="form-error" role="alert">{diagnosisError}</p>}

                  <div className="modal-actions">
                    <button type="submit" className="primary-button" disabled={diagnosisLoading}>
                      {diagnosisLoading ? "Analyzing..." : "Run diagnosis"}
                    </button>
                  </div>
                </form>

                {diagnosisResult && (
                  <div className="diagnosis-results" aria-live="polite">
                    <div className="diagnosis-result-heading">
                      <h3>Diagnosis results</h3>
                      <span className="demo-tag">RULE-BASED</span>
                    </div>

                    <p><strong>Assessment</strong></p>
                    <p>{diagnosisResult.assessment}</p>

                    <p><strong>Possible causes</strong></p>
                    <ul>
                      {diagnosisResult.possible_causes.map((cause, index) => <li key={index}>{cause}</li>)}
                    </ul>

                    <p><strong>Recommended checks</strong></p>
                    <ul>
                      {diagnosisResult.recommended_checks.map((check, index) => <li key={index}>{check}</li>)}
                    </ul>

                    <p><strong>Escalation guidance</strong></p>
                    <p>{diagnosisResult.escalation}</p>

                    <p className="diagnosis-safety-note">
                      Automation performed: {diagnosisResult.automation_performed ? "Yes" : "No"}.
                      Validate recommendations against your approved runbooks before taking action.
                    </p>
                  </div>
                )}
              </section>
            </div>
          )}

          <footer className="page-footer">
            <span><span className="footer-dot" /> NOCMate AI <span className="footer-divider">/</span> Frontend preview</span>
            <span><LifeBuoy size={14} /> Built for infrastructure operations</span>
          </footer>
        </div>
      </main>
    </div>
  );
}

export default App;
