export default function Spinner({ size = 'sm', label }) {
  return (
    <span style={{ display: 'inline-flex', alignItems: 'center', gap: '.5rem' }}>
      <span className={size === 'lg' ? 'spinner spinner-lg' : 'spinner'} />
      {label && <span className="muted">{label}</span>}
    </span>
  );
}

export function LoadingBlock({ label = 'Loading…' }) {
  return (
    <div className="loading-wrap">
      <Spinner size="lg" />
      <span>{label}</span>
    </div>
  );
}
