import { useEffect, useState } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import Button from '../components/Button.jsx';
import { LoadingBlock } from '../components/Spinner.jsx';
import { useToast } from '../components/Toast.jsx';
import { PreDeployment, PreDevelopment, Projects } from '../lib/api.js';

const FEATURES = {
  predevelopment: { label: 'Pre-Development', api: PreDevelopment, badge: 'predev', icon: '🧪' },
  predeployment:  { label: 'Pre-Deployment',  api: PreDeployment,  badge: 'predep', icon: '🚦' },
};

export default function ProjectDetailPage() {
  const { id } = useParams();
  const navigate = useNavigate();
  const toast = useToast();

  const [project, setProject] = useState(null);
  const [loadingProject, setLoadingProject] = useState(true);
  const [branches, setBranches] = useState([]);
  const [pulls, setPulls] = useState([]);
  const [loadingRefs, setLoadingRefs] = useState(true);
  const [feature, setFeature] = useState('predevelopment');
  const [targetType, setTargetType] = useState('branch');
  const [targetRef, setTargetRef] = useState('');
  const [useLlm, setUseLlm] = useState(false);
  const [running, setRunning] = useState(false);

  const [analyses, setAnalyses] = useState({ predevelopment: [], predeployment: [] });
  const [loadingAnalyses, setLoadingAnalyses] = useState(true);
  const [deletingId, setDeletingId] = useState(null);

  const loadAnalyses = async () => {
    try {
      setLoadingAnalyses(true);
      const [a1, a2] = await Promise.all([
        PreDevelopment.list(id),
        PreDeployment.list(id),
      ]);
      setAnalyses({ predevelopment: a1, predeployment: a2 });
    } finally {
      setLoadingAnalyses(false);
    }
  };

  useEffect(() => {
    (async () => {
      try { setProject(await Projects.get(id)); }
      catch (e) { toast.error('Failed to load project: ' + (e.response?.data?.detail || e.message)); }
      finally { setLoadingProject(false); }
    })();

    (async () => {
      try {
        setLoadingRefs(true);
        const [b, p] = await Promise.all([
          Projects.branches(id).catch(() => []),
          Projects.pulls(id).catch(() => []),
        ]);
        setBranches(b); setPulls(p);
      } finally { setLoadingRefs(false); }
    })();

    loadAnalyses().catch(() => {});
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [id]);

  const runAnalysis = async () => {
    if (running) return;
    if (!targetRef) { toast.warning('Pick a branch or pull request first'); return; }
    setRunning(true);
    try {
      const api = FEATURES[feature].api;
      const res = await api.analyze(id, {
        target_type: targetType,
        target_ref: String(targetRef),
        use_llm: useLlm,
      });
      toast.success(`${FEATURES[feature].label} complete`);
      await loadAnalyses();
      navigate(`/analyses/${feature}/${res.id}`);
    } catch (e) {
      toast.error(e.response?.data?.detail || e.message);
    } finally {
      setRunning(false);
    }
  };

  const deleteAnalysis = async (f, a) => {
    if (!confirm(`Delete this ${FEATURES[f].label} report?`)) return;
    try {
      setDeletingId(a.id);
      await FEATURES[f].api.remove(a.id);
      toast.success('Report deleted');
      await loadAnalyses();
    } catch (e) {
      toast.error(e.response?.data?.detail || e.message);
    } finally {
      setDeletingId(null);
    }
  };

  if (loadingProject) return <LoadingBlock label="Loading project…" />;
  if (!project) return <p>Project not found.</p>;

  return (
    <>
      <div className="row" style={{ marginBottom: '.5rem' }}>
        <Link to="/" className="muted">← All projects</Link>
      </div>
      <div className="page-header">
        <div>
          <h2 className="page-title">{project.name}</h2>
          <p className="page-subtitle">
            <a href={project.repo_url} target="_blank" rel="noreferrer" className="mono">
              {project.repo_owner}/{project.repo_name}
            </a>
            {' · default branch: '}<span className="mono">{project.default_branch}</span>
          </p>
          {project.description && <p className="muted" style={{ margin: '.4rem 0 0' }}>{project.description}</p>}
        </div>
      </div>

      <div className="card">
        <div className="card-header">
          <h3>▶ Run Analysis</h3>
          <span className="muted">
            {loadingRefs ? 'Loading refs…' : `${branches.length} branches · ${pulls.length} open PRs`}
          </span>
        </div>

        <div className="tabs">
          {Object.entries(FEATURES).map(([key, f]) => (
            <button key={key} className={feature === key ? 'active' : ''} onClick={() => setFeature(key)}>
              {f.icon} {f.label}
            </button>
          ))}
        </div>

        <div className="row" style={{ alignItems: 'flex-start' }}>
          <div style={{ minWidth: 150 }}>
            <label>Target type</label>
            <select value={targetType} onChange={e => { setTargetType(e.target.value); setTargetRef(''); }}>
              <option value="branch">Branch</option>
              <option value="pr">Pull Request</option>
            </select>
          </div>
          <div style={{ flex: 1, minWidth: 260 }}>
            <label>{targetType === 'branch' ? 'Branch' : 'Open PR'}</label>
            <select value={targetRef} onChange={e => setTargetRef(e.target.value)} disabled={loadingRefs}>
              <option value="">— select —</option>
              {targetType === 'branch'
                ? branches.map(b => <option key={b.sha} value={b.name}>{b.name}</option>)
                : pulls.map(p => <option key={p.number} value={p.number}>#{p.number} — {p.title} ({p.head} → {p.base})</option>)}
            </select>
          </div>
        </div>

        <label className="checkbox-row" style={{ maxWidth: 'fit-content' }}>
          <input type="checkbox" checked={useLlm} onChange={e => setUseLlm(e.target.checked)} />
          <span>Enable LLM deep review (optional · requires API key in <code>backend/.env</code>)</span>
        </label>

        <div className="row end" style={{ marginTop: '.75rem' }}>
          <Button onClick={runAnalysis} loading={running} disabled={!targetRef}>
            {running ? 'Analyzing…' : `Run ${FEATURES[feature].label}`}
          </Button>
        </div>

        <p className="muted" style={{ marginTop: '.75rem', marginBottom: 0 }}>
          Deterministic checks (folder-structure %, tech-stack alignment, secret scan, code sanity) always run — no API key needed.
        </p>
      </div>

      {['predevelopment', 'predeployment'].map(f => (
        <div key={f} className="card">
          <div className="card-header">
            <h3>
              <span className={`badge ${FEATURES[f].badge}`}>{FEATURES[f].icon} {FEATURES[f].label}</span>
              <span style={{ marginLeft: '.5rem', color: 'var(--text-dim)', fontWeight: 400, fontSize: '.9rem' }}>
                history
              </span>
            </h3>
            <span className="muted">{analyses[f].length} report{analyses[f].length === 1 ? '' : 's'}</span>
          </div>
          {loadingAnalyses ? (
            <LoadingBlock label="Loading analyses…" />
          ) : analyses[f].length === 0 ? (
            <div className="empty-state">
              <div className="empty-state-icon">📄</div>
              <div>No {FEATURES[f].label} reports yet.</div>
            </div>
          ) : (
            analyses[f].map(a => (
              <div key={a.id} className="analysis-row">
                <span className={`badge ${a.status}`}>
                  <span className="badge-dot" />{a.status}
                </span>
                <span className="target">
                  {a.target_type === 'pr' ? `PR #${a.target_ref}` : `branch ${a.target_ref}`}
                </span>
                {a.score && <span className="score">score: {a.score}</span>}
                <span className="ts">{new Date(a.created_at).toLocaleString()}</span>
                <div className="actions">
                  <Link to={`/analyses/${f}/${a.id}`}>
                    <Button variant="secondary" size="sm">View report</Button>
                  </Link>
                  <Button variant="danger" size="sm"
                    loading={deletingId === a.id}
                    onClick={() => deleteAnalysis(f, a)}>
                    Delete
                  </Button>
                </div>
              </div>
            ))
          )}
        </div>
      ))}
    </>
  );
}
