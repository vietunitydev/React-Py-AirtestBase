import { useState, useCallback, useRef, useEffect } from 'react';
import FileTree from './components/FileTree';
import TextEditor from './components/TextEditor';
import DeviceView from './components/DeviceView';
import TerminalView from './components/TerminalView';
import ConfigOverlay from './components/ConfigOverlay';
import ReportViewer from './components/ReportViewer';

export default function App() {
  const [tabs, setTabs] = useState([]);
  const [activeTab, setActiveTab] = useState(null);
  const [showTerminal, setShowTerminal] = useState(true);
  const [showSidebar, setShowSidebar] = useState(true);
  const [showConfig, setShowConfig] = useState(false);
  const [openMenu, setOpenMenu] = useState(null);
  const [mainView, setMainView] = useState('ide'); // 'ide' | 'report'

  // Pipeline run dialog
  const [showPipelineDialog, setShowPipelineDialog] = useState(false);

  // Resize states
  const [sidebarWidth, setSidebarWidth] = useState(250);
  const [deviceWidth, setDeviceWidth] = useState(320);
  const [terminalHeight, setTerminalHeight] = useState(200);

  // Ref to terminal — for opening run-tests tab
  const terminalRef = useRef(null);

  // ── Resize ────────────────────────────────────────────────────────
  const startResize = (type) => (e) => {
    e.preventDefault();
    const startX = e.clientX;
    const startY = e.clientY;
    const startWidthSidebar = sidebarWidth;
    const startWidthDevice = deviceWidth;
    const startHeightTerminal = terminalHeight;

    const onMouseMove = (moveEvent) => {
      if (type === 'sidebar') {
        setSidebarWidth(Math.max(150, Math.min(600, startWidthSidebar + (moveEvent.clientX - startX))));
      } else if (type === 'device') {
        setDeviceWidth(Math.max(200, Math.min(800, startWidthDevice - (moveEvent.clientX - startX))));
      } else if (type === 'terminal') {
        setTerminalHeight(Math.max(100, Math.min(600, startHeightTerminal - (moveEvent.clientY - startY))));
      }
    };

    const onMouseUp = () => {
      document.removeEventListener('mousemove', onMouseMove);
      document.removeEventListener('mouseup', onMouseUp);
    };

    document.addEventListener('mousemove', onMouseMove);
    document.addEventListener('mouseup', onMouseUp);
  };

  // ── Tab management ────────────────────────────────────────────────
  const handleFileSelect = useCallback((path, name) => {
    setTabs((prev) => {
      if (prev.some((t) => t.path === path)) return prev;
      return [...prev, { path, name }];
    });
    setActiveTab(path);
  }, []);

  const handleTabSelect = useCallback((path) => setActiveTab(path), []);

  const handleTabClose = useCallback((path) => {
    setTabs((prev) => {
      const next = prev.filter((t) => t.path !== path);
      if (path === activeTab && next.length > 0) setActiveTab(next[next.length - 1].path);
      else if (next.length === 0) setActiveTab(null);
      return next;
    });
  }, [activeTab]);

  // ── Run Tests ────────────────────────────────────────────────────
  const handleRunTests = useCallback(() => {
    setShowTerminal(true);
    setTimeout(() => {
      terminalRef.current?.openRunTests('core/runner.py');
    }, 80);
    closeMenu();
  }, []);

  const handleRunPipeline = useCallback(() => {
    setShowPipelineDialog(true);
    closeMenu();
  }, []);

  // ── Menu ──────────────────────────────────────────────────────────
  const toggleMenu = (name) => setOpenMenu((prev) => (prev === name ? null : name));
  const closeMenu = () => setOpenMenu(null);

  return (
    <div className="app" onClick={closeMenu}>
      {/* ── Topbar ───────────────────────────────────────────────── */}
      <div className="topbar">
        <span
          className="topbar-title"
          onClick={() => setMainView('ide')}
          style={{ cursor: mainView === 'report' ? 'pointer' : 'default' }}
          title={mainView === 'report' ? 'Back to IDE' : ''}
        >⚡ AirtestBase IDE</span>

        <div className="topbar-menu">
          {/* FILE */}
          <div className="menu-root" onClick={(e) => { e.stopPropagation(); toggleMenu('file'); }}>
            <button className={openMenu === 'file' ? 'active' : ''}>File</button>
            {openMenu === 'file' && (
              <div className="dropdown">
                <div className="dropdown-item" onClick={closeMenu}>New File</div>
                <div className="dropdown-seperator" />
                <div className="dropdown-item" onClick={closeMenu}>Open Folder</div>
              </div>
            )}
          </div>

          {/* RUN */}
          <div className="menu-root" onClick={(e) => { e.stopPropagation(); toggleMenu('run'); }}>
            <button className={openMenu === 'run' ? 'active' : ''}>Run</button>
            {openMenu === 'run' && (
              <div className="dropdown">
                <div className="dropdown-item" onClick={handleRunTests}>
                  ▶ Run All Tests
                </div>
                <div className="dropdown-item" onClick={handleRunPipeline}>
                  🔗 Run Pipeline
                </div>
                <div className="dropdown-seperator" />
                <div className="dropdown-item" onClick={closeMenu}>⏹ Stop</div>
              </div>
            )}
          </div>

          {/* WINDOW */}
          <div className="menu-root" onClick={(e) => { e.stopPropagation(); toggleMenu('window'); }}>
            <button className={openMenu === 'window' ? 'active' : ''}>Window</button>
            {openMenu === 'window' && (
              <div className="dropdown">
                <div className="dropdown-item" onClick={() => { setShowSidebar(v => !v); closeMenu(); }}>
                  {showSidebar ? '✓' : '○'} Thư mục dự án
                </div>
                <div className="dropdown-item" onClick={() => { setShowTerminal(v => !v); closeMenu(); }}>
                  {showTerminal ? '✓' : '○'} Terminal
                </div>
              </div>
            )}
          </div>

          {/* CONFIG */}
          <div className="menu-root" onClick={(e) => { e.stopPropagation(); toggleMenu('config'); }}>
            <button className={openMenu === 'config' ? 'active' : ''}>Config</button>
            {openMenu === 'config' && (
              <div className="dropdown">
                <div className="dropdown-item" onClick={() => { setShowConfig(true); closeMenu(); }}>
                  ⚙ Open Config
                </div>
              </div>
            )}
          </div>

          {/* REPORT / LOG */}
          <div
            className="menu-root"
            onClick={(e) => {
              e.stopPropagation();
              setMainView((v) => (v === 'report' ? 'ide' : 'report'));
              closeMenu();
            }}
          >
            <button className={mainView === 'report' ? 'active' : ''}>
              Report / Log
            </button>
          </div>
        </div>

        <div style={{ flex: 1 }} />
        <div style={{ fontSize: 11, color: 'var(--text-muted)' }}>v1.0.0</div>
      </div>

      {/* ── Report View ───────────────────────────────────────────── */}
      {mainView === 'report' && (
        <div className="main-content">
          <ReportViewer />
        </div>
      )}

      {/* ── IDE View ──────────────────────────────────────────────── */}
      {mainView === 'ide' && (
        <div className="main-content">
          {/* Left: file tree */}
          {showSidebar && (
            <>
              <FileTree
                onFileSelect={handleFileSelect}
                activeFile={activeTab}
                style={{ width: sidebarWidth, flexShrink: 0 }}
              />
              <div className="resize-handle" onMouseDown={startResize('sidebar')} />
            </>
          )}

          {/* Center: editor + terminal */}
          <div className="center-column">
            <TextEditor
              tabs={tabs}
              activeTab={activeTab}
              onTabSelect={handleTabSelect}
              onTabClose={handleTabClose}
            />
            {showTerminal && (
              <>
                <div
                  className="resize-handle-v"
                  style={{
                    height: '4px', cursor: 'row-resize',
                    background: 'transparent', transition: 'background 0.15s', flexShrink: 0,
                  }}
                  onMouseDown={startResize('terminal')}
                  onMouseEnter={(e) => e.target.style.background = 'var(--accent)'}
                  onMouseLeave={(e) => e.target.style.background = 'transparent'}
                />
                <TerminalView
                  ref={terminalRef}
                  style={{ height: terminalHeight, flexShrink: 0 }}
                />
              </>
            )}
          </div>

          {/* Right: device */}
          <div className="resize-handle" onMouseDown={startResize('device')} />
          <DeviceView style={{ width: deviceWidth, flexShrink: 0 }} />
        </div>
      )}

      {/* ── Status bar ────────────────────────────────────────────── */}
      <div className="status-bar">
        <div className="status-item">
          <span className="status-dot-sm online" /> IDE Server
        </div>
        <div className="status-item">
          {mainView === 'report'
            ? '📊 Report Viewer'
            : tabs.length > 0
              ? `${tabs.length} file(s) open`
              : 'No files open'}
        </div>
        <div style={{ flex: 1 }} />
        <div className="status-item">Python • AirtestBase</div>
      </div>

      {/* ── Config overlay ────────────────────────────────────────── */}
      {showConfig && <ConfigOverlay onClose={() => setShowConfig(false)} />}

      {/* ── Pipeline Run Dialog ───────────────────────────────────── */}
      {showPipelineDialog && (
        <PipelineRunDialog
          onClose={() => setShowPipelineDialog(false)}
          onRun={(pipelineIds) => {
            setShowPipelineDialog(false);
            setShowTerminal(true);
            setTimeout(() => {
              terminalRef.current?.openRunTests(
                'core/runner.py',
                `mode=pipeline&pipelines=${pipelineIds.join(',')}`
              );
            }, 80);
          }}
        />
      )}
    </div>
  );
}

/* ────────────────────────────────────────────────────────────
   Pipeline Run Dialog — select pipelines + device assignment
──────────────────────────────────────────────────────────── */
function PipelineRunDialog({ onClose, onRun }) {
  const [config, setConfig] = useState(null);
  const [selected, setSelected] = useState(new Set());
  const [devices, setDevices] = useState([]);

  useEffect(() => {
    fetch('/api/config').then(r => r.json()).then(setConfig).catch(() => {});
    fetch('/api/devices').then(r => r.json()).then(d => setDevices(d.devices || [])).catch(() => {});
  }, []);

  if (!config) return null;

  const pipelines = config.pipelines || [];

  const toggle = (id) => {
    const next = new Set(selected);
    next.has(id) ? next.delete(id) : next.add(id);
    setSelected(next);
  };

  const handleSubmit = () => {
    if (selected.size === 0) return;
    onRun([...selected]);
  };

  return (
    <div className="overlay-backdrop" onClick={onClose}>
      <div className="pipeline-dialog" onClick={e => e.stopPropagation()}>
        <div className="pipeline-dialog-title">🔗 Config Run Pipeline</div>

        {pipelines.length === 0 ? (
          <div className="config-empty" style={{ padding: 20 }}>
            No pipelines configured. Go to Config → Pipelines to create one.
          </div>
        ) : (
          <div className="pipeline-dialog-list">
            {pipelines.map((pipe) => (
              <div key={pipe.id} className="pipeline-dialog-row">
                <input
                  type="checkbox"
                  checked={selected.has(pipe.id)}
                  onChange={() => toggle(pipe.id)}
                />
                <span className="pipeline-dialog-name">{pipe.name}</span>
                <span className="pipeline-dialog-info">
                  {pipe.scripts.length} test(s)
                </span>
                <span className="pipeline-dialog-device">
                  {pipe.device || 'Auto'}
                </span>
              </div>
            ))}
          </div>
        )}

        <div className="pipeline-dialog-actions">
          <button className="pipeline-dialog-cancel" onClick={onClose}>Cancel</button>
          <button
            className="pipeline-dialog-submit"
            onClick={handleSubmit}
            disabled={selected.size === 0}
          >
            ▶ Submit ({selected.size})
          </button>
        </div>
      </div>
    </div>
  );
}
