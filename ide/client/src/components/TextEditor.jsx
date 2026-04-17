import { useState, useEffect } from 'react';

/**
 * TextEditor — panel giữa: hiển thị nội dung file với line numbers
 * Hỗ trợ multi-tab.
 */
export default function TextEditor({ tabs, activeTab, onTabSelect, onTabClose }) {
  const [fileContents, setFileContents] = useState({});
  const [loading, setLoading] = useState(false);

  // Fetch file content khi tab mới được mở
  useEffect(() => {
    if (!activeTab || fileContents[activeTab]) return;

    setLoading(true);
    fetch(`/api/file?path=${encodeURIComponent(activeTab)}`)
      .then((r) => r.json())
      .then((data) => {
        setFileContents((prev) => ({ ...prev, [activeTab]: data.content || '' }));
        setLoading(false);
      })
      .catch(() => {
        setFileContents((prev) => ({ ...prev, [activeTab]: '// Error loading file' }));
        setLoading(false);
      });
  }, [activeTab]);

  const currentContent = fileContents[activeTab] || '';
  const lines = currentContent.split('\n');

  // Simple syntax highlighting hints
  const highlightLine = (line) => {
    return line;
  };

  if (tabs.length === 0) {
    return (
      <div className="panel-editor">
        <div className="editor-placeholder">
          <div className="icon">📝</div>
          <div>Select a file to start editing</div>
          <div style={{ fontSize: 11, color: 'var(--text-muted)' }}>
            Use the Explorer on the left
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="panel-editor">
      {/* Tabs */}
      <div className="editor-tabs">
        {tabs.map((tab) => (
          <div
            key={tab.path}
            className={`editor-tab ${tab.path === activeTab ? 'active' : ''}`}
            onClick={() => onTabSelect(tab.path)}
          >
            <span>{tab.name}</span>
            <span
              className="close-btn"
              onClick={(e) => {
                e.stopPropagation();
                onTabClose(tab.path);
              }}
            >
              ×
            </span>
          </div>
        ))}
      </div>

      {/* Content */}
      <div className="editor-content">
        {loading ? (
          <div className="loading" style={{ padding: 20, color: 'var(--text-muted)' }}>
            Loading...
          </div>
        ) : (
          <pre>
            {lines.map((line, i) => (
              <div className="line" key={i}>
                <span className="line-number">{i + 1}</span>
                <span className="line-content">{highlightLine(line)}</span>
              </div>
            ))}
          </pre>
        )}
      </div>
    </div>
  );
}
