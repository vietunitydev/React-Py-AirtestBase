import { useState, useCallback } from 'react';
import FileTree from './components/FileTree';
import TextEditor from './components/TextEditor';
import DeviceView from './components/DeviceView';

/**
 * App — 3-panel layout:
 *   Left   : FileTree (project explorer)
 *   Center : TextEditor (code viewer with tabs)
 *   Right  : DeviceView (device list + ws-scrcpy + ADB controls)
 */
export default function App() {
  const [tabs, setTabs] = useState([]);
  const [activeTab, setActiveTab] = useState(null);

  const handleFileSelect = useCallback((path, name) => {
    // Add tab if not already open
    setTabs((prev) => {
      if (prev.some((t) => t.path === path)) return prev;
      return [...prev, { path, name }];
    });
    setActiveTab(path);
  }, []);

  const handleTabSelect = useCallback((path) => {
    setActiveTab(path);
  }, []);

  const handleTabClose = useCallback((path) => {
    setTabs((prev) => {
      const next = prev.filter((t) => t.path !== path);
      // If closing the active tab, switch to the last remaining
      if (path === activeTab && next.length > 0) {
        setActiveTab(next[next.length - 1].path);
      } else if (next.length === 0) {
        setActiveTab(null);
      }
      return next;
    });
  }, [activeTab]);

  return (
    <div className="app">
      {/* Top bar */}
      <div className="topbar">
        <span className="topbar-title">⚡ AirtestBase IDE</span>
        <div className="topbar-menu">
          <button>File</button>
          <button>Run</button>
          <button>Window</button>
        </div>
        <div style={{ flex: 1 }} />
        <div style={{ fontSize: 11, color: 'var(--text-muted)' }}>v1.0.0</div>
      </div>

      {/* 3-panel content */}
      <div className="main-content">
        <FileTree onFileSelect={handleFileSelect} activeFile={activeTab} />
        <TextEditor
          tabs={tabs}
          activeTab={activeTab}
          onTabSelect={handleTabSelect}
          onTabClose={handleTabClose}
        />
        <DeviceView />
      </div>

      {/* Status bar */}
      <div className="status-bar">
        <div className="status-item">
          <span className="status-dot-sm online" /> IDE Server
        </div>
        <div className="status-item">
          {tabs.length > 0 ? `${tabs.length} file(s) open` : 'No files open'}
        </div>
        <div style={{ flex: 1 }} />
        <div className="status-item">Python • AirtestBase</div>
      </div>
    </div>
  );
}
