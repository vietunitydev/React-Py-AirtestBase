import { useState, useEffect, useRef } from 'react';

/**
 * ConfigOverlay — movable overlay.
 * Config is stored in ide/config.json via GET /api/config + PUT /api/config.
 */
const SECTIONS = [
  { key: 'devices', label: '📱 Devices URI' },
  { key: 'tests',   label: '🧪 Test Script' },
  { key: 'pipelines', label: '🔗 Pipelines' },
  { key: 'package', label: '📦 App Package' },
  { key: 'paths',   label: '📂 Paths' },
];

export default function ConfigOverlay({ onClose }) {
  const [activeSection, setActiveSection] = useState('devices');
  const [config, setConfig] = useState(null);
  const [saving, setSaving] = useState(false);
  const [saveMsg, setSaveMsg] = useState('');
  const [pos, setPos] = useState({ x: 120, y: 60 });
  const dragging = useRef(false);
  const dragOffset = useRef({ x: 0, y: 0 });
  const overlayRef = useRef(null);

  // ── Load config from server ──────────────────────────────
  useEffect(() => {
    fetch('/api/config')
      .then((r) => r.json())
      .then((data) => setConfig(data))
      .catch(() => setConfig({
        device_uris: [], selected_devices: [],
        test_scripts: [], selected_scripts: [],
        app_package: '', log_path: 'core/logs', report_path: 'core/reports',
        image_save_path: 'core/pages/images',
        pipelines: [],
      }));
  }, []);

  // ── Save config to server → ide/config.json ─────────────
  const saveConfig = async (patch) => {
    const updated = { ...config, ...patch };
    setConfig(updated);
    setSaving(true);
    setSaveMsg('');
    try {
      const res = await fetch('/api/config', {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(updated),
      });
      const data = await res.json();
      if (data.ok) {
        setSaveMsg('✓ Saved');
        setTimeout(() => setSaveMsg(''), 2000);
      } else {
        setSaveMsg('✖ Save failed');
      }
    } catch {
      setSaveMsg('✖ Cannot connect to server');
    } finally {
      setSaving(false);
    }
  };

  // ── Drag logic ───────────────────────────────────────────
  const onMouseDown = (e) => {
    dragging.current = true;
    dragOffset.current = { x: e.clientX - pos.x, y: e.clientY - pos.y };
    e.preventDefault();
  };

  useEffect(() => {
    const onMove = (e) => {
      if (!dragging.current) return;
      setPos({ x: e.clientX - dragOffset.current.x, y: e.clientY - dragOffset.current.y });
    };
    const onUp = () => { dragging.current = false; };
    window.addEventListener('mousemove', onMove);
    window.addEventListener('mouseup', onUp);
    return () => {
      window.removeEventListener('mousemove', onMove);
      window.removeEventListener('mouseup', onUp);
    };
  }, []);

  if (!config) return null;

  return (
    <div className="overlay-backdrop" onClick={onClose}>
      <div
        ref={overlayRef}
        className="config-overlay"
        style={{ left: pos.x, top: pos.y }}
        onClick={(e) => e.stopPropagation()}
      >
        {/* Title bar (drag handle) */}
        <div className="config-titlebar" onMouseDown={onMouseDown}>
          <span>⚙ Config — <code>ide/config.json</code></span>
          <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
            {saveMsg && <span style={{ fontSize: 11, color: saveMsg.startsWith('✓') ? 'var(--green)' : 'var(--red)' }}>{saveMsg}</span>}
            <button className="config-close" onClick={onClose}>×</button>
          </div>
        </div>

        <div className="config-body">
          {/* Sidebar */}
          <div className="config-sidebar">
            {SECTIONS.map((s) => (
              <div
                key={s.key}
                className={`config-sidebar-item ${activeSection === s.key ? 'active' : ''}`}
                onClick={() => setActiveSection(s.key)}
              >
                {s.label}
              </div>
            ))}
          </div>

          {/* Content */}
          <div className="config-content">
            {activeSection === 'devices' && (
              <DevicesSection config={config} onSave={saveConfig} />
            )}
            {activeSection === 'tests' && (
              <TestScriptSection config={config} onSave={saveConfig} />
            )}
            {activeSection === 'pipelines' && (
              <PipelinesSection config={config} onSave={saveConfig} />
            )}
            {activeSection === 'package' && (
              <PackageSection config={config} onSave={saveConfig} />
            )}
            {activeSection === 'paths' && (
              <PathsSection config={config} onSave={saveConfig} />
            )}
          </div>
        </div>
      </div>
    </div>
  );
}

/* ────────────────────────────────────────────────────────────
   Devices URI — live from adb devices, config = selection only
──────────────────────────────────────────────────────────── */
function DevicesSection({ config, onSave }) {
  const [devices, setDevices] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const selected = new Set(config.selected_devices || []);

  const refresh = () => {
    setLoading(true);
    setError('');
    fetch('/api/devices')
      .then(r => r.json())
      .then(data => { setDevices(data.devices || []); setLoading(false); })
      .catch(() => { setError('Cannot connect to ADB'); setLoading(false); });
  };

  useEffect(() => { refresh(); }, []);

  const toggle = (serial) => {
    const next = new Set(selected);
    next.has(serial) ? next.delete(serial) : next.add(serial);
    onSave({ selected_devices: [...next] });
  };

  const toggleAll = (val) => {
    onSave({ selected_devices: val ? devices.map(d => d.serial) : [] });
  };

  return (
    <div className="config-section">
      <div className="config-section-title">
        Devices
        <span>Select which devices to use for automation</span>
      </div>
      <div className="config-toolbar" style={{ marginBottom: 12 }}>
        <button onClick={() => toggleAll(true)}>Select All</button>
        <button onClick={() => toggleAll(false)}>Deselect All</button>
        <button onClick={refresh} style={{ marginLeft: 'auto' }}>⟳ Refresh</button>
      </div>
      {loading && <div className="config-empty">Loading devices from ADB…</div>}
      {error && <div className="config-empty" style={{ color: 'var(--red)' }}>{error}</div>}
      {!loading && !error && devices.length === 0 && (
        <div className="config-empty">No devices detected. Connect a device and click ⟳ Refresh.</div>
      )}
      {!loading && devices.length > 0 && (
        <div className="config-uri-list">
          {devices.map((d) => (
            <div key={d.serial} className="config-uri-row">
              <input type="checkbox" checked={selected.has(d.serial)} onChange={() => toggle(d.serial)} />
              <div style={{ flex: 1 }}>
                <div className="config-uri-text">{d.serial}</div>
                {d.width && d.height && (
                  <div style={{ fontSize: 10, color: 'var(--text-muted)', marginTop: 1 }}>
                    {d.width}×{d.height} px • {d.status}
                  </div>
                )}
              </div>
            </div>
          ))}
        </div>
      )}
      <div style={{ marginTop: 10, fontSize: 11, color: 'var(--text-muted)' }}>
        {selected.size} device(s) selected for automation
      </div>
    </div>
  );
}

/* ────────────────────────────────────────────────────────────
   Test Scripts — select/deselect/search (auto-discovered)
──────────────────────────────────────────────────────────── */
function TestScriptSection({ config, onSave }) {
  const [search, setSearch] = useState('');
  const scripts = config.test_scripts || [];
  const selected = new Set(config.selected_scripts ?? scripts);

  const filtered = scripts.filter((s) =>
    s.toLowerCase().includes(search.toLowerCase())
  );

  const toggleAll = (val) => {
    onSave({ selected_scripts: val ? [...scripts] : [] });
  };

  const toggle = (s) => {
    const next = new Set(selected);
    next.has(s) ? next.delete(s) : next.add(s);
    onSave({ selected_scripts: [...next] });
  };

  return (
    <div className="config-section">
      <div className="config-section-title">
        Test Scripts
        <span>Auto-discovered from tests/ folder</span>
      </div>
      <div className="config-toolbar">
        <button onClick={() => toggleAll(true)}>Select All</button>
        <button onClick={() => toggleAll(false)}>Disable All</button>
        <input
          className="config-search"
          placeholder="Search..."
          value={search}
          onChange={(e) => setSearch(e.target.value)}
        />
      </div>
      {filtered.length === 0 ? (
        <div className="config-empty">No test scripts found in tests/ folder.</div>
      ) : (
        <div className="config-uri-list">
          {filtered.map((s) => (
            <label key={s} className="config-uri-row">
              <input type="checkbox" checked={selected.has(s)} onChange={() => toggle(s)} />
              <span className="config-uri-text">{s}</span>
            </label>
          ))}
        </div>
      )}
      <div style={{ marginTop: 10, fontSize: 11, color: 'var(--text-muted)' }}>
        {selected.size} / {scripts.length} selected
      </div>
    </div>
  );
}

/* ────────────────────────────────────────────────────────────
   Pipelines — group test cases to run sequentially on device
──────────────────────────────────────────────────────────── */
function PipelinesSection({ config, onSave }) {
  const pipelines = config.pipelines || [];
  const scripts = config.test_scripts || [];
  const [devices, setDevices] = useState([]);

  useEffect(() => {
    fetch('/api/devices')
      .then(r => r.json())
      .then(data => setDevices(data.devices || []))
      .catch(() => {});
  }, []);

  const addPipeline = () => {
    const id = `pipe_${Date.now()}`;
    const next = [...pipelines, { id, name: `Pipeline ${pipelines.length + 1}`, scripts: [], device: '' }];
    onSave({ pipelines: next });
  };

  const removePipeline = (id) => {
    onSave({ pipelines: pipelines.filter(p => p.id !== id) });
  };

  const updatePipeline = (id, patch) => {
    onSave({
      pipelines: pipelines.map(p => p.id === id ? { ...p, ...patch } : p),
    });
  };

  const addScriptToPipeline = (pipeId, script) => {
    const pipe = pipelines.find(p => p.id === pipeId);
    if (!pipe || pipe.scripts.includes(script)) return;
    updatePipeline(pipeId, { scripts: [...pipe.scripts, script] });
  };

  const removeScriptFromPipeline = (pipeId, script) => {
    const pipe = pipelines.find(p => p.id === pipeId);
    if (!pipe) return;
    updatePipeline(pipeId, { scripts: pipe.scripts.filter(s => s !== script) });
  };

  const moveScript = (pipeId, idx, dir) => {
    const pipe = pipelines.find(p => p.id === pipeId);
    if (!pipe) return;
    const arr = [...pipe.scripts];
    const newIdx = idx + dir;
    if (newIdx < 0 || newIdx >= arr.length) return;
    [arr[idx], arr[newIdx]] = [arr[newIdx], arr[idx]];
    updatePipeline(pipeId, { scripts: arr });
  };

  return (
    <div className="config-section">
      <div className="config-section-title">
        Test Pipelines
        <span>Group test cases to run sequentially on a specific device</span>
      </div>

      <div className="config-toolbar" style={{ marginBottom: 12 }}>
        <button onClick={addPipeline}>＋ Create Pipeline</button>
      </div>

      {pipelines.length === 0 && (
        <div className="config-empty">
          No pipelines yet. Click "＋ Create Pipeline" to add one.
        </div>
      )}

      {pipelines.map((pipe) => (
        <div key={pipe.id} className="pipeline-card">
          <div className="pipeline-header">
            <input
              className="pipeline-name"
              value={pipe.name}
              onChange={(e) => updatePipeline(pipe.id, { name: e.target.value })}
              onBlur={() => onSave({ pipelines })}
            />
            <select
              className="pipeline-device-select"
              value={pipe.device || ''}
              onChange={(e) => updatePipeline(pipe.id, { device: e.target.value })}
            >
              <option value="">Auto (any device)</option>
              {devices.map(d => (
                <option key={d.serial} value={d.serial}>{d.serial}</option>
              ))}
            </select>
            <button className="pipeline-remove" onClick={() => removePipeline(pipe.id)} title="Delete pipeline">✕</button>
          </div>

          {/* Scripts in this pipeline */}
          <div className="pipeline-scripts">
            {pipe.scripts.length === 0 && (
              <div className="pipeline-empty">No test scripts added. Use + below.</div>
            )}
            {pipe.scripts.map((s, idx) => (
              <div key={s} className="pipeline-script-row">
                <span className="pipeline-script-idx">{idx + 1}.</span>
                <span className="pipeline-script-name">{s.split('/').pop()}</span>
                <div className="pipeline-script-actions">
                  <button onClick={() => moveScript(pipe.id, idx, -1)} disabled={idx === 0} title="Move up">↑</button>
                  <button onClick={() => moveScript(pipe.id, idx, 1)} disabled={idx === pipe.scripts.length - 1} title="Move down">↓</button>
                  <button onClick={() => removeScriptFromPipeline(pipe.id, s)} title="Remove">✕</button>
                </div>
              </div>
            ))}
          </div>

          {/* Add script dropdown */}
          <div className="pipeline-add">
            <select
              defaultValue=""
              onChange={(e) => {
                if (e.target.value) {
                  addScriptToPipeline(pipe.id, e.target.value);
                  e.target.value = '';
                }
              }}
            >
              <option value="" disabled>＋ Add test script…</option>
              {scripts.filter(s => !pipe.scripts.includes(s)).map(s => (
                <option key={s} value={s}>{s}</option>
              ))}
            </select>
          </div>
        </div>
      ))}
    </div>
  );
}

/* ────────────────────────────────────────────────────────────
   App Package
──────────────────────────────────────────────────────────── */
function PackageSection({ config, onSave }) {
  const [val, setVal] = useState(config.app_package || '');
  return (
    <div className="config-section">
      <div className="config-section-title">App Package</div>
      <input
        className="config-text-input"
        placeholder="com.example.app"
        value={val}
        onChange={(e) => setVal(e.target.value)}
        onBlur={() => onSave({ app_package: val })}
      />
      <div style={{ marginTop: 6, fontSize: 11, color: 'var(--text-muted)' }}>
        Changes are saved automatically when you leave the field.
      </div>
    </div>
  );
}

/* ────────────────────────────────────────────────────────────
   Log + Report + Image Paths
──────────────────────────────────────────────────────────── */
function PathsSection({ config, onSave }) {
  const [logPath, setLogPath] = useState(config.log_path || 'core/logs');
  const [reportPath, setReportPath] = useState(config.report_path || 'core/reports');
  const [imagePath, setImagePath] = useState(config.image_save_path || 'core/pages/images');

  return (
    <div className="config-section">
      <div className="config-section-title">Output Paths</div>

      <label style={{ fontSize: 12, color: 'var(--text-muted)', display: 'block', marginBottom: 4 }}>Log Directory</label>
      <input
        className="config-text-input"
        value={logPath}
        onChange={(e) => setLogPath(e.target.value)}
        onBlur={() => onSave({ log_path: logPath })}
        style={{ marginBottom: 14 }}
      />

      <label style={{ fontSize: 12, color: 'var(--text-muted)', display: 'block', marginBottom: 4 }}>Report Directory</label>
      <input
        className="config-text-input"
        value={reportPath}
        onChange={(e) => setReportPath(e.target.value)}
        onBlur={() => onSave({ report_path: reportPath })}
        style={{ marginBottom: 14 }}
      />

      <label style={{ fontSize: 12, color: 'var(--text-muted)', display: 'block', marginBottom: 4 }}>Screenshot Save Path</label>
      <input
        className="config-text-input"
        value={imagePath}
        onChange={(e) => setImagePath(e.target.value)}
        onBlur={() => onSave({ image_save_path: imagePath })}
      />

      <div style={{ marginTop: 10, fontSize: 11, color: 'var(--text-muted)' }}>
        Paths are relative to project root. Saved on blur.
      </div>
    </div>
  );
}
