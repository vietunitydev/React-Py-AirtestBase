/**
 * ReportPage — standalone full-screen page for viewing a single Airtest HTML report.
 *
 * Activated when the URL contains ?report=<encoded-path>
 * e.g. http://localhost:5173/?report=core%2Freports%2F2026-04-18%2F09-51-13%2Fsummary.html
 *
 * Layout: thin top bar (path label + close button) + full iframe below.
 * No IDE chrome — avoids the "nested IDE inside iframe" bug.
 */
export default function ReportPage({ reportPath }) {
  const src = `/api/report-html?path=${encodeURIComponent(reportPath)}`;
  const parts = reportPath.split('/');
  // e.g. "core/reports/2026-04-18/09-51-13/summary.html"
  //  → label "2026-04-18 / 09-51-13 / summary.html"
  const label = parts.slice(-3).join(' / ');

  const handleClose = () => {
    // Remove ?report= param and return to IDE
    const url = new URL(window.location.href);
    url.searchParams.delete('report');
    window.location.replace(url.toString());
  };

  return (
    <div style={{
      display: 'flex',
      flexDirection: 'column',
      width: '100vw',
      height: '100vh',
      background: '#1e1e2e',
      fontFamily: 'Inter, sans-serif',
    }}>
      {/* ── Minimal toolbar ─────────────────────────────────── */}
      <div style={{
        display: 'flex',
        alignItems: 'center',
        gap: 12,
        height: 36,
        padding: '0 12px',
        background: '#181825',
        borderBottom: '1px solid #313244',
        flexShrink: 0,
      }}>
        <span style={{ fontSize: 12, color: '#89b4fa', fontWeight: 600 }}>📊</span>
        <span style={{ fontSize: 12, color: '#cdd6f4', flex: 1 }}>{label}</span>
        <a
          href={src}
          target="_blank"
          rel="noreferrer"
          title="Open raw in browser"
          style={{ fontSize: 12, color: '#89b4fa', textDecoration: 'none' }}
        >↗ Open raw</a>
        <button
          onClick={handleClose}
          title="Back to IDE"
          style={{
            background: 'none',
            border: '1px solid #45475a',
            borderRadius: 4,
            color: '#cdd6f4',
            fontSize: 11,
            padding: '2px 8px',
            cursor: 'pointer',
          }}
        >✕ Close</button>
      </div>

      {/* ── Full-viewport iframe ─────────────────────────────── */}
      <iframe
        src={src}
        title={label}
        style={{ flex: 1, width: '100%', border: 'none', background: '#fff' }}
        sandbox="allow-scripts allow-same-origin allow-popups allow-forms allow-top-navigation"
      />
    </div>
  );
}
