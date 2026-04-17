import { useState, useEffect } from 'react';

/**
 * ReportViewer
 * Report tab: Date → Time tree · Right panel: summary.html in full iframe
 * Log tab:    Date → Time → Device tree · Right panel: log.txt content
 */
export default function ReportViewer() {
  const [mode, setMode] = useState('report');

  // ── Report state
  const [dates, setDates] = useState([]);
  const [expandedDates, setExpandedDates] = useState(new Set());
  const [selectedRun, setSelectedRun] = useState(null);
  const [loadingReports, setLoadingReports] = useState(true);

  // ── Log state
  const [logDates, setLogDates] = useState([]);
  const [expandedLogDates, setExpandedLogDates] = useState(new Set());
  const [expandedLogTimes, setExpandedLogTimes] = useState(new Set());
  const [selectedDevice, setSelectedDevice] = useState(null);
  const [logContent, setLogContent] = useState('');
  const [logImages, setLogImages] = useState([]);

  // ─── Fetch reports ────────────────────────────────────────────────
  const fetchReports = () => {
    setLoadingReports(true);
    fetch('/api/reports')
      .then((r) => r.json())
      .then((data) => {
        const d = data.dates || [];
        setDates(d);
        // Auto-expand all dates; select the latest run
        setExpandedDates(new Set(d.map((x) => x.name)));
        if (d.length > 0 && d[0].times?.length > 0) {
          setSelectedRun({ date: d[0].name, ...d[0].times[0] });
        }
        setLoadingReports(false);
      })
      .catch(() => setLoadingReports(false));
  };

  // ─── Fetch logs ───────────────────────────────────────────────────
  const fetchLogs = () => {
    fetch('/api/logs')
      .then((r) => r.json())
      .then((data) => {
        const d = data.dates || [];
        setLogDates(d);
        setExpandedLogDates(new Set(d.map((x) => x.name)));
      })
      .catch(() => {});
  };

  useEffect(() => { if (mode === 'report') fetchReports(); }, [mode]);
  useEffect(() => { if (mode === 'log') fetchLogs(); }, [mode]);

  // Load log content when device selected
  useEffect(() => {
    if (!selectedDevice?.logPath) { setLogContent(''); setLogImages([]); return; }
    setLogContent('Loading…');
    setLogImages(selectedDevice.images || []);
    fetch(`/api/log-content?path=${encodeURIComponent(selectedDevice.logPath)}`)
      .then((r) => r.json())
      .then((d) => setLogContent(d.content || '(empty)'))
      .catch(() => setLogContent('Error loading log.'));
  }, [selectedDevice]);

  // ─── Tree toggles
  const toggleExpandSet = (set, setSet, key) => {
    setSet((prev) => {
      const next = new Set(prev);
      next.has(key) ? next.delete(key) : next.add(key);
      return next;
    });
  };

  return (
    <div className="rv-root">
      {/* ── Mode tabs ─────────────────────────────────────────────── */}
      <div className="rv-topbar">
        <button className={`rv-mode-btn ${mode === 'report' ? 'active' : ''}`} onClick={() => setMode('report')}>
          Report
        </button>
        <button className={`rv-mode-btn ${mode === 'log' ? 'active' : ''}`} onClick={() => setMode('log')}>
          Log
        </button>
        <div style={{ flex: 1 }} />
        <button className="rv-refresh-btn"
          onClick={() => mode === 'report' ? fetchReports() : fetchLogs()}
          title="Refresh">↻ Refresh</button>
      </div>

      {/* ── Body ─────────────────────────────────────────────────── */}
      <div className="rv-body">

        {/* ── Left sidebar ─────────────────────────────────────── */}
        <div className="rv-sidebar">
          {mode === 'report' && (
            <>
              {loadingReports && <div className="rv-empty">Loading…</div>}
              {!loadingReports && dates.length === 0 && (
                <div className="rv-empty">No reports found<br /><small>core/reports/</small></div>
              )}
              {dates.map((dateEntry) => {
                const open = expandedDates.has(dateEntry.name);
                return (
                  <div key={dateEntry.name}>
                    <div className="rv-date-row"
                      onClick={() => toggleExpandSet(expandedDates, setExpandedDates, dateEntry.name)}>
                      <span className="rv-chevron">{open ? '▾' : '▸'}</span>
                      {dateEntry.name}
                    </div>
                    {open && dateEntry.times.map((run) => {
                      const sel = selectedRun?.date === dateEntry.name && selectedRun?.name === run.name;
                      return (
                        <div key={run.name}
                          className={`rv-time-row ${sel ? 'selected' : ''}`}
                          onClick={() => setSelectedRun({ date: dateEntry.name, ...run })}>
                          {run.name}
                        </div>
                      );
                    })}
                  </div>
                );
              })}
            </>
          )}

          {mode === 'log' && (
            <>
              {logDates.length === 0 && (
                <div className="rv-empty">No logs found<br /><small>core/logs/</small></div>
              )}
              {logDates.map((dateEntry) => {
                const dateOpen = expandedLogDates.has(dateEntry.name);
                return (
                  <div key={dateEntry.name}>
                    <div className="rv-date-row"
                      onClick={() => toggleExpandSet(expandedLogDates, setExpandedLogDates, dateEntry.name)}>
                      <span className="rv-chevron">{dateOpen ? '▾' : '▸'}</span>
                      {dateEntry.name}
                    </div>
                    {dateOpen && dateEntry.times.map((timeEntry) => {
                      const timeKey = `${dateEntry.name}/${timeEntry.name}`;
                      const timeOpen = expandedLogTimes.has(timeKey);
                      return (
                        <div key={timeEntry.name}>
                          <div className="rv-time-row rv-time-parent"
                            onClick={() => toggleExpandSet(expandedLogTimes, setExpandedLogTimes, timeKey)}>
                            <span style={{ marginRight: 4 }}>{timeOpen ? '▾' : '▸'}</span>
                            {timeEntry.name}
                          </div>
                          {timeOpen && timeEntry.devices.map((dev) => {
                            const devKey = `${timeKey}/${dev.device}`;
                            const sel = selectedDevice?.logPath === dev.logPath;
                            return (
                              <div key={dev.device}
                                className={`rv-device-row ${sel ? 'selected' : ''}`}
                                onClick={() => setSelectedDevice(dev)}>
                                📱 {dev.device}
                              </div>
                            );
                          })}
                        </div>
                      );
                    })}
                  </div>
                );
              })}
            </>
          )}
        </div>

        {/* ── Right preview ─────────────────────────────────────── */}
        <div className="rv-preview">
          {mode === 'report' && (
            !selectedRun ? (
              <div className="rv-preview-empty">
                <div className="rv-preview-empty-icon">📊</div>
                <div>Select a test run to view the report</div>
              </div>
            ) : (
              <>
                {/* Header bar */}
                <div className="rv-preview-header">
                  <span className="rv-preview-run-label">{selectedRun.date} / {selectedRun.name}</span>
                  {selectedRun.summaryUrl && (
                    <span className="rv-preview-file-label">summary.html</span>
                  )}
                  {/* Links to individual test reports */}
                  {selectedRun.reportFiles?.map((f) => (
                    <a key={f.url} href={f.url} target="_blank" rel="noreferrer" className="rv-file-chip">
                      {f.device}/{f.name}
                    </a>
                  ))}
                  {selectedRun.summaryUrl && (
                    <a className="rv-open-btn" href={selectedRun.summaryUrl}
                      target="_blank" rel="noreferrer" title="Open in new tab">↗</a>
                  )}
                </div>

                {/* Summary iframe — full height */}
                {selectedRun.summaryUrl ? (
                  <iframe
                    key={selectedRun.summaryUrl}
                    className="rv-iframe"
                    src={selectedRun.summaryUrl}
                    title="Test Report Summary"
                    sandbox="allow-scripts allow-same-origin allow-popups allow-forms"
                  />
                ) : (
                  <div className="rv-preview-empty">
                    <div className="rv-preview-empty-icon">🗂️</div>
                    <div>No summary.html found</div>
                    <small style={{ color: '#888', marginTop: 6 }}>
                      core/reports/{selectedRun.date}/{selectedRun.name}/summary.html
                    </small>
                  </div>
                )}
              </>
            )
          )}

          {mode === 'log' && (
            !selectedDevice ? (
              <div className="rv-preview-empty">
                <div className="rv-preview-empty-icon">📄</div>
                <div>Select a device log to view</div>
              </div>
            ) : (
              <>
                <div className="rv-preview-header">
                  <span className="rv-preview-run-label">{selectedDevice.device}</span>
                  <span className="rv-preview-file-label">log.txt</span>
                  {logImages.length > 0 && (
                    <span style={{ marginLeft: 8, fontSize: 11, color: '#888' }}>
                      + {logImages.length} image(s)
                    </span>
                  )}
                </div>

                {/* Log content */}
                <pre className="rv-log-content">{logContent}</pre>

                {/* Thumbnails */}
                {logImages.length > 0 && (
                  <div className="rv-image-strip">
                    {logImages.map((src) => (
                      <a key={src} href={src} target="_blank" rel="noreferrer">
                        <img className="rv-thumb" src={src} alt="" />
                      </a>
                    ))}
                  </div>
                )}
              </>
            )
          )}
        </div>
      </div>
    </div>
  );
}
