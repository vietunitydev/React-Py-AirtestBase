import { useState, useEffect, useRef, useCallback } from 'react';

/**
 * TextEditor — editable, multi-tab, with Ctrl+S save & dirty indicator.
 * Line numbers are synced alongside the textarea.
 */
export default function TextEditor({ tabs, activeTab, onTabSelect, onTabClose }) {
  const [fileContents, setFileContents] = useState({}); // path → { content, saved }
  const [loading, setLoading] = useState(false);
  const [saveStatus, setSaveStatus] = useState({}); // path → 'saving' | 'saved' | 'error'
  const textareaRef = useRef(null);
  const lineNumRef = useRef(null);

  // Fetch content when a new tab is activated
  useEffect(() => {
    if (!activeTab) return;
    if (fileContents[activeTab]) return; // already loaded

    setLoading(true);
    fetch(`/api/file?path=${encodeURIComponent(activeTab)}`)
      .then((r) => r.json())
      .then((data) => {
        setFileContents((prev) => ({
          ...prev,
          [activeTab]: { content: data.content || '', saved: data.content || '' },
        }));
        setLoading(false);
      })
      .catch(() => {
        setFileContents((prev) => ({
          ...prev,
          [activeTab]: { content: '# Error loading file', saved: '# Error loading file' },
        }));
        setLoading(false);
      });
  }, [activeTab]);

  // Sync line numbers scroll with textarea scroll
  const syncScroll = useCallback(() => {
    if (lineNumRef.current && textareaRef.current) {
      lineNumRef.current.scrollTop = textareaRef.current.scrollTop;
    }
  }, []);

  // Save file
  const saveFile = useCallback(async (path) => {
    const fc = fileContents[path];
    if (!fc || fc.content === fc.saved) return; // nothing to save

    setSaveStatus((prev) => ({ ...prev, [path]: 'saving' }));
    try {
      const res = await fetch('/api/file', {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ path, content: fc.content }),
      });
      if (res.ok) {
        setFileContents((prev) => ({
          ...prev,
          [path]: { ...prev[path], saved: prev[path].content },
        }));
        setSaveStatus((prev) => ({ ...prev, [path]: 'saved' }));
        setTimeout(() => setSaveStatus((prev) => ({ ...prev, [path]: null })), 1500);
      } else {
        setSaveStatus((prev) => ({ ...prev, [path]: 'error' }));
      }
    } catch {
      setSaveStatus((prev) => ({ ...prev, [path]: 'error' }));
    }
  }, [fileContents]);

  // Handle Ctrl+S
  const handleKeyDown = useCallback((e) => {
    if ((e.ctrlKey || e.metaKey) && e.key === 's') {
      e.preventDefault();
      if (activeTab) saveFile(activeTab);
    }
  }, [activeTab, saveFile]);

  const handleChange = (e) => {
    const newContent = e.target.value;
    setFileContents((prev) => ({
      ...prev,
      [activeTab]: { ...prev[activeTab], content: newContent },
    }));
  };

  // ── Placeholder ──────────────────────────────────────────────────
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

  const fc = fileContents[activeTab];
  const content = fc?.content ?? '';
  const isDirty = fc && fc.content !== fc.saved;
  const lines = content.split('\n');
  const status = saveStatus[activeTab];

  return (
    <div className="panel-editor" onKeyDown={handleKeyDown}>
      {/* Tabs */}
      <div className="editor-tabs">
        {tabs.map((tab) => {
          const tabFc = fileContents[tab.path];
          const dirty = tabFc && tabFc.content !== tabFc.saved;
          return (
            <div
              key={tab.path}
              className={`editor-tab ${tab.path === activeTab ? 'active' : ''}`}
              onClick={() => onTabSelect(tab.path)}
            >
              {dirty && <span className="tab-dirty">●</span>}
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
          );
        })}
      </div>

      {/* Save status bar */}
      {status && (
        <div className={`editor-save-bar ${status}`}>
          {status === 'saving' && '💾 Saving…'}
          {status === 'saved' && '✓ Saved'}
          {status === 'error' && '✖ Save failed'}
        </div>
      )}

      {/* Editor body */}
      {loading ? (
        <div className="loading" style={{ padding: 20, color: 'var(--text-muted)' }}>
          Loading…
        </div>
      ) : (
        <div className="editor-content editor-content--editable">
          {/* Line numbers */}
          <div className="editor-line-numbers" ref={lineNumRef}>
            {lines.map((_, i) => (
              <div key={i} className="editor-line-num">{i + 1}</div>
            ))}
          </div>

          {/* Editable textarea */}
          <textarea
            ref={textareaRef}
            className="editor-textarea"
            value={content}
            onChange={handleChange}
            onScroll={syncScroll}
            spellCheck={false}
            autoComplete="off"
            autoCorrect="off"
            autoCapitalize="off"
          />
        </div>
      )}

      {/* Bottom bar: path + hint */}
      {activeTab && (
        <div className="editor-bottom-bar">
          <span className="editor-path">{activeTab}</span>
          <span className="editor-hint">
            {isDirty
              ? 'Unsaved changes · Ctrl+S to save'
              : 'Ctrl+S to save'}
          </span>
        </div>
      )}
    </div>
  );
}
