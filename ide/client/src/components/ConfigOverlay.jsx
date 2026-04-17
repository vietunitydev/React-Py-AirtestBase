import { useState, useEffect, useRef } from 'react';

/**
 * ConfigOverlay — movable overlay.
 * Config is stored in ide/config.json via GET /api/config + PUT /api/config.
 */
const SECTIONS = [
  { key: 'devices', label: '📱 Devices URI' },
  { key: 'tests',   label: '🧪 Test Script' },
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
   Devices URI — add/remove/enable/disable
──────────────────────────────────────────────────────────── */
function DevicesSection({ config, onSave }) {
  const [newUri, setNewUri] = useState('');
  const uris = config.device_uris || [];
  const selected = new Set(config.selected_devices || uris);

  const toggle = (uri) => {
    const next = new Set(selected);
    next.has(uri) ? next.delete(uri) : next.add(uri);
    onSave({ selected_devices: [...next] });
  };

  const addUri = () => {
    const trim = newUri.trim();
    if (!trim || uris.includes(trim)) return;
    const next = [...uris, trim];
    onSave({ device_uris: next, selected_devices: [...new Set([...selected, trim])] });
    setNewUri('');
  };

  const removeUri = (uri) => {
    const nextUris = uris.filter((u) => u !== uri);
    const nextSel = [...selected].filter((u) => u !== uri);
    onSave({ device_uris: nextUris, selected_devices: nextSel });
  };

  return (
    <div className="config-section">
      <div className="config-section-title">
        Devices URI
        <span>Select which devices to use for automation</span>
      </div>

      {/* Add new URI */}
      <div className="config-add-row">
        <input
          className="config-text-input"
          style={{ flex: 1 }}
          placeholder="android://127.0.0.1:5037/SERIAL?cap_method=javacap"
          value={newUri}
          onChange={(e) => setNewUri(e.target.value)}
          onKeyDown={(e) => e.key === 'Enter' && addUri()}
        />
        <button className="config-btn-add" onClick={addUri}>+ Add</button>
      </div>

      {uris.length === 0 ? (
        <div className="config-empty">No devices yet. Add a URI above.</div>
      ) : (
        <div className="config-uri-list">
          {uris.map((uri) => (
            <div key={uri} className="config-uri-row">
              <input
                type="checkbox"
                checked={selected.has(uri)}
                onChange={() => toggle(uri)}
              />
              <span className="config-uri-text">{uri}</span>
              <button className="config-btn-remove" onClick={() => removeUri(uri)}>✕</button>
            </div>
          ))}
        </div>
      )}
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
              <input
                type="checkbox"
                checked={selected.has(s)}
                onChange={() => toggle(s)}
              />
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
   Log + Report Paths
──────────────────────────────────────────────────────────── */
function PathsSection({ config, onSave }) {
  const [logPath, setLogPath] = useState(config.log_path || 'core/logs');
  const [reportPath, setReportPath] = useState(config.report_path || 'core/reports');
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
      />

      <div style={{ marginTop: 10, fontSize: 11, color: 'var(--text-muted)' }}>
        Paths are relative to project root. Saved on blur.
      </div>
    </div>
  );
}
