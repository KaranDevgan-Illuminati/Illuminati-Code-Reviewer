import { useEffect, useState } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import Button from '../components/Button.jsx';
import MarkdownView from '../components/MarkdownView.jsx';
import { LoadingBlock } from '../components/Spinner.jsx';
import { useToast } from '../components/Toast.jsx';
import { PreDeployment, PreDevelopment } from '../lib/api.js';

const APIS = {
  predevelopment: { api: PreDevelopment, label: 'Pre-Development', badge: 'predev', icon: '🧪' },
  predeployment:  { api: PreDeployment,  label: 'Pre-Deployment',  badge: 'predep', icon: '🚦' },
};

export default function AnalysisPage() {
  const { feature, id } = useParams();
  const navigate = useNavigate();
  const toast = useToast();
  const [analysis, setAnalysis] = useState(null);
  const [loading, setLoading] = useState(true);
  const [deleting, setDeleting] = useState(false);

  const cfg = APIS[feature];

  useEffect(() => {
    if (!cfg) { toast.error('Unknown feature'); return; }
    (async () => {
      try {
        setAnalysis(await cfg.api.get(id));
      } catch (e) {
        toast.error('Failed to load report: ' + (e.response?.data?.detail || e.message));
      } finally {
        setLoading(false);
      }
    })();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [feature, id]);

  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(analysis.report_md || '');
      toast.success('Report copied to clipboard');
    } catch {
      toast.error('Clipboard not available');
    }
  };

  const handleDownload = () => {
    const blob = new Blob([analysis.report_md || ''], { type: 'text/markdown;charset=utf-8' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    const ref = analysis.target_type === 'pr' ? `pr-${analysis.target_ref}` : `branch-${analysis.target_ref}`;
    const ts = new Date(analysis.created_at).toISOString().replace(/[:.]/g, '-');
    a.href = url;
    a.download = `${feature}_${ref}_${ts}.md`;
    document.body.appendChild(a);
    a.click();
    a.remove();
    URL.revokeObjectURL(url);
    toast.success('Markdown downloaded');
  };

  const handleDelete = async () => {
    if (!confirm('Delete this report permanently?')) return;
    try {
      setDeleting(true);
      await cfg.api.remove(id);
      toast.success('Report deleted');
      navigate(`/projects/${analysis.project_id}`);
    } catch (e) {
      toast.error(e.response?.data?.detail || e.message);
      setDeleting(false);
    }
  };

  if (loading) return <LoadingBlock label="Loading report…" />;
  if (!analysis) return <p>Report not found.</p>;

  return (
    <>
      <div className="row" style={{ marginBottom: '.75rem' }}>
        <Link to={`/projects/${analysis.project_id}`} className="muted">← Back to project</Link>
      </div>

      <div className="report-toolbar">
        <div className="meta">
          <span className={`badge ${cfg.badge}`}>{cfg.icon} {cfg.label}</span>
          <span className={`badge ${analysis.status}`}>
            <span className="badge-dot" />{analysis.status}
          </span>
          <span className="mono" style={{ fontSize: '.85rem' }}>
            {analysis.target_type === 'pr' ? `PR #${analysis.target_ref}` : `branch ${analysis.target_ref}`}
          </span>
          {analysis.score && <span className="muted mono">score: {analysis.score}</span>}
          <span className="muted" style={{ fontSize: '.8rem' }}>
            {new Date(analysis.created_at).toLocaleString()}
          </span>
        </div>
        <div className="row" style={{ gap: '.4rem' }}>
          <Button variant="ghost" size="sm" onClick={handleCopy}>📋 Copy</Button>
          <Button variant="secondary" size="sm" onClick={handleDownload}>⬇ Download .md</Button>
          <Button variant="danger" size="sm" loading={deleting} onClick={handleDelete}>🗑 Delete</Button>
        </div>
      </div>

      <MarkdownView>{analysis.report_md}</MarkdownView>
    </>
  );
}
