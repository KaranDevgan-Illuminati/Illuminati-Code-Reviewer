import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import Button from '../components/Button.jsx';
import { LoadingBlock } from '../components/Spinner.jsx';
import { useToast } from '../components/Toast.jsx';
import { Projects } from '../lib/api.js';

const EMPTY_FORM = {
  name: '', description: '', repo_url: '',
  default_branch: 'main', github_token: '',
};

export default function ProjectsPage() {
  const toast = useToast();
  const [projects, setProjects] = useState([]);
  const [loading, setLoading] = useState(true);
  const [form, setForm] = useState(EMPTY_FORM);
  const [creating, setCreating] = useState(false);
  const [deletingId, setDeletingId] = useState(null);

  const refresh = async () => {
    try {
      setLoading(true);
      const data = await Projects.list();
      setProjects(data);
    } catch (e) {
      toast.error('Failed to load projects: ' + (e.response?.data?.detail || e.message));
    } finally {
      setLoading(false);
    }
  };
  useEffect(() => { refresh(); }, []);

  const submit = async (e) => {
    e.preventDefault();
    if (creating) return;
    setCreating(true);
    try {
      const p = await Projects.create(form);
      toast.success(`Project "${p.name}" connected to ${p.repo_owner}/${p.repo_name}`);
      setForm(EMPTY_FORM);
      refresh();
    } catch (e) {
      toast.error(e.response?.data?.detail || e.message);
    } finally {
      setCreating(false);
    }
  };

  const remove = async (project) => {
    if (!confirm(`Delete project "${project.name}"? This also removes all its analyses.`)) return;
    try {
      setDeletingId(project.id);
      await Projects.remove(project.id);
      toast.success('Project deleted');
      refresh();
    } catch (e) {
      toast.error(e.response?.data?.detail || e.message);
    } finally {
      setDeletingId(null);
    }
  };

  return (
    <>
      <div className="page-header">
        <div>
          <h2 className="page-title">Projects</h2>
          <p className="page-subtitle">Connect a GitHub repository to run Pre-Development or Pre-Deployment audits.</p>
        </div>
      </div>

      <div className="card">
        <div className="card-header">
          <h3>➕ Create Project</h3>
          <span className="muted">Validates GitHub access on save</span>
        </div>
        <form onSubmit={submit}>
          <div className="row" style={{ alignItems: 'flex-start' }}>
            <div style={{ flex: 1, minWidth: 220 }}>
              <label>Project name</label>
              <input required placeholder="my-service" value={form.name}
                onChange={e => setForm({ ...form, name: e.target.value })} />
            </div>
            <div style={{ flex: 2, minWidth: 260 }}>
              <label>Description (optional)</label>
              <input placeholder="Short summary" value={form.description}
                onChange={e => setForm({ ...form, description: e.target.value })} />
            </div>
          </div>

          <label>GitHub Repo URL</label>
          <input required placeholder="https://github.com/owner/repo" value={form.repo_url}
            onChange={e => setForm({ ...form, repo_url: e.target.value })} />

          <div className="row" style={{ alignItems: 'flex-start' }}>
            <div style={{ flex: 1, minWidth: 180 }}>
              <label>Default branch</label>
              <input value={form.default_branch} placeholder="main"
                onChange={e => setForm({ ...form, default_branch: e.target.value })} />
            </div>
            <div style={{ flex: 2, minWidth: 280 }}>
              <label>GitHub Token (optional, required for private repos)</label>
              <input type="password" placeholder="ghp_..." value={form.github_token}
                onChange={e => setForm({ ...form, github_token: e.target.value })} />
            </div>
          </div>

          <div className="row end">
            <Button type="submit" loading={creating}>
              {creating ? 'Validating & saving…' : 'Create & Connect'}
            </Button>
          </div>
        </form>
      </div>

      <div className="page-header" style={{ marginTop: '1.5rem' }}>
        <h3 style={{ margin: 0 }}>Your projects</h3>
        <span className="muted">{projects.length} total</span>
      </div>

      {loading ? (
        <LoadingBlock label="Loading projects…" />
      ) : projects.length === 0 ? (
        <div className="empty-state">
          <div className="empty-state-icon">📂</div>
          <div>No projects yet — connect one above to get started.</div>
        </div>
      ) : (
        <div className="grid">
          {projects.map(p => (
            <div key={p.id} className="card card-hover">
              <div className="card-header">
                <h3><Link to={`/projects/${p.id}`}>{p.name}</Link></h3>
                <span className="badge pending">
                  <span className="badge-dot" />{p.default_branch}
                </span>
              </div>
              <p className="muted mono" style={{ margin: '0 0 .5rem' }}>
                {p.repo_owner}/{p.repo_name}
              </p>
              <p style={{ color: 'var(--text-dim)', fontSize: '.9rem', minHeight: '2.5em' }}>
                {p.description || <em style={{ color: 'var(--text-muted)' }}>No description</em>}
              </p>
              <div className="row end">
                <Link to={`/projects/${p.id}`}>
                  <Button variant="secondary" size="sm">Open →</Button>
                </Link>
                <Button variant="danger" size="sm"
                  loading={deletingId === p.id}
                  onClick={() => remove(p)}>
                  Delete
                </Button>
              </div>
            </div>
          ))}
        </div>
      )}
    </>
  );
}
