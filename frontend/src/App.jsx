import { NavLink, Route, Routes } from 'react-router-dom';
import { ToastProvider } from './components/Toast.jsx';
import ProjectsPage from './pages/ProjectsPage.jsx';
import ProjectDetailPage from './pages/ProjectDetailPage.jsx';
import AnalysisPage from './pages/AnalysisPage.jsx';

export default function App() {
  return (
    <ToastProvider>
      <nav className="nav">
        <div className="nav-brand">
          <div className="nav-brand-logo">⍟</div>
          <div>
            <h1>Illuminati Code Reviewer</h1>
            <small>Pre-Development · Pre-Deployment audits for any GitHub repo</small>
          </div>
        </div>
        <div className="nav-links">
          <NavLink to="/" end>Projects</NavLink>
        </div>
        <div className="spacer" />
        <div className="nav-right">
          <a className="btn btn-ghost btn-sm" href="http://localhost:8000/docs" target="_blank" rel="noreferrer">
            API Docs
          </a>
          <a className="btn btn-ghost btn-sm" href="https://github.com" target="_blank" rel="noreferrer">
            GitHub
          </a>
        </div>
      </nav>
      <div className="container">
        <Routes>
          <Route path="/" element={<ProjectsPage />} />
          <Route path="/projects/:id" element={<ProjectDetailPage />} />
          <Route path="/analyses/:feature/:id" element={<AnalysisPage />} />
        </Routes>
      </div>
    </ToastProvider>
  );
}
