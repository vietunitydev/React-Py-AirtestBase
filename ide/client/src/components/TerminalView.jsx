import { useEffect, useRef, useState, useCallback, forwardRef, useImperativeHandle } from 'react';

let _tabId = 0;
const nextId = () => ++_tabId;

function makeTab(name, isRunner = false) {
  const id = nextId();
  return {
    id,
    name: name || `Terminal ${id}`,
    isRunner,
    lines: [],          // { text, type }
    input: '',
    history: [],
    histIndex: -1,
    cwd: null,          // absolute path, fetched on first use
    running: false,     // true while SSE stream is active
    eventSource: null,  // active SSE connection
  };
}

// Resolve display path: show relative to project root or home
function displayCwd(cwd) {
  if (!cwd) return '~';
  // Try to shorten common prefixes
  const home = cwd.match(/^\/Users\/[^/]+/) || cwd.match(/^\/home\/[^/]+/);
  if (home) return cwd.replace(home[0], '~');
  return cwd;
}

// ── Single terminal instance ─────────────────────────────────────────
function TerminalTab({ tab, onUpdate }) {
  const bodyRef = useRef(null);
  const inputRef = useRef(null);

  // Auto-scroll on new lines
  useEffect(() => {
    bodyRef.current?.scrollTo({ top: bodyRef.current.scrollHeight, behavior: 'smooth' });
  }, [tab.lines]);

  // Fetch initial cwd once
  useEffect(() => {
    if (tab.cwd !== null || tab.isRunner) return;
    fetch('/api/terminal', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ command: 'pwd' }),
    })
      .then((r) => r.json())
      .then((d) => onUpdate(tab.id, { cwd: d.cwd || process.cwd?.() || '~' }))
      .catch(() => onUpdate(tab.id, { cwd: '~' }));
  }, []);

  const pushLine = useCallback((text, type = 'output') => {
    onUpdate(tab.id, (prev) => ({
      lines: [...prev.lines, { text, type }],
    }));
  }, [tab.id, onUpdate]);

  const runCommand = async (cmd) => {
    const trimmed = cmd.trim();
    if (!trimmed) return;

    onUpdate(tab.id, (prev) => ({
      history: [trimmed, ...prev.history],
      histIndex: -1,
      lines: [...prev.lines, { text: `${displayCwd(prev.cwd)} $ ${trimmed}`, type: 'prompt' }],
    }));

    try {
      const res = await fetch('/api/terminal', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ command: trimmed, cwd: tab.cwd }),
      });
      const data = await res.json();

      onUpdate(tab.id, (prev) => {
        const newLines = [...prev.lines];
        if (data.stdout) newLines.push({ text: data.stdout, type: 'output' });
        if (data.stderr) newLines.push({ text: data.stderr, type: 'error' });
        if (data.error) newLines.push({ text: `✖ ${data.error}`, type: 'error' });
        return { lines: newLines, cwd: data.cwd || prev.cwd };
      });
    } catch {
      onUpdate(tab.id, (prev) => ({
        lines: [...prev.lines, { text: '✖ Cannot connect to IDE server', type: 'error' }],
      }));
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter') {
      runCommand(tab.input);
      onUpdate(tab.id, { input: '' });
    } else if (e.key === 'ArrowUp') {
      e.preventDefault();
      const next = Math.min(tab.histIndex + 1, tab.history.length - 1);
      onUpdate(tab.id, { histIndex: next, input: tab.history[next] || '' });
    } else if (e.key === 'ArrowDown') {
      e.preventDefault();
      const next = Math.max(tab.histIndex - 1, -1);
      onUpdate(tab.id, { histIndex: next, input: next === -1 ? '' : tab.history[next] });
    }
  };

  const lineColor = (type) => {
    switch (type) {
      case 'prompt': return 'var(--green)';
      case 'error': return 'var(--red)';
      case 'warn': return 'var(--yellow)';
      case 'info': return 'var(--accent)';
      case 'exit-ok': return 'var(--green)';
      case 'exit-fail': return 'var(--red)';
      default: return 'var(--text-primary)';
    }
  };

  const cwdDisplay = displayCwd(tab.cwd);

  return (
    <div className="terminal-body" ref={bodyRef} onClick={() => inputRef.current?.focus()}>
      {tab.lines.map((line, i) => (
        <div key={i} className="terminal-line" style={{ color: lineColor(line.type) }}>
          {line.text}
        </div>
      ))}

      {/* Input row — hidden during SSE stream */}
      {!tab.running && (
        <div className="terminal-input-row">
          <span className="terminal-prompt">{cwdDisplay}&nbsp;$</span>
          <input
            ref={inputRef}
            className="terminal-input"
            value={tab.input}
            onChange={(e) => onUpdate(tab.id, { input: e.target.value })}
            onKeyDown={handleKeyDown}
            spellCheck={false}
            autoFocus
          />
        </div>
      )}

      {tab.running && (
        <div className="terminal-running-indicator">
          <span className="terminal-spinner">⣾</span> Running…
          <button
            className="terminal-kill-btn"
            onClick={() => {
              tab.eventSource?.close();
              onUpdate(tab.id, (prev) => ({
                running: false,
                eventSource: null,
                lines: [...prev.lines, { text: '⏹ Stopped by user', type: 'warn' }],
              }));
            }}
          >
            ■ Stop
          </button>
        </div>
      )}
    </div>
  );
}

// ── Main TerminalView ────────────────────────────────────────────────
const TerminalView = forwardRef(function TerminalView({ style }, ref) {
  const [tabs, setTabs] = useState(() => {
    const t = makeTab('Terminal 1');
    return [t];
  });
  const [activeId, setActiveId] = useState(() => tabs[0].id);

  // Expose method to parent (App.jsx) to open a runner tab
  useImperativeHandle(ref, () => ({
    openRunTests(script = 'core/runner.py', extraParams = '') {
      const label = extraParams.includes('pipeline') ? '🔗 Pipeline' : '▶ Tests';
      const t = makeTab(label, true);
      setTabs((prev) => [...prev, t]);
      setActiveId(t.id);

      // Start SSE after state update — defer slightly
      setTimeout(() => startSSE(t.id, script, extraParams), 50);
    },
  }));

  const startSSE = (tabId, script, extraParams = '') => {
    let url = `/api/run-tests?script=${encodeURIComponent(script)}`;
    if (extraParams) url += `&${extraParams}`;
    const es = new EventSource(url);

    setTabs((prev) =>
      prev.map((t) =>
        t.id === tabId ? { ...t, running: true, eventSource: es, lines: [] } : t
      )
    );

    es.onmessage = (e) => {
      const msg = JSON.parse(e.data);
      const type =
        msg.type === 'stderr' ? 'error'
        : msg.type === 'start' ? 'info'
        : msg.type === 'exit'
          ? msg.data.includes('✅') ? 'exit-ok' : 'exit-fail'
        : 'output';

      setTabs((prev) =>
        prev.map((t) =>
          t.id === tabId
            ? { ...t, lines: [...t.lines, { text: msg.data, type }] }
            : t
        )
      );
    };

    es.onerror = () => {
      es.close();
      setTabs((prev) =>
        prev.map((t) =>
          t.id === tabId ? { ...t, running: false, eventSource: null } : t
        )
      );
    };
  };

  const updateTab = useCallback((id, patch) => {
    setTabs((prev) =>
      prev.map((t) => {
        if (t.id !== id) return t;
        const updates = typeof patch === 'function' ? patch(t) : patch;
        return { ...t, ...updates };
      })
    );
  }, []);

  const addTab = () => {
    const t = makeTab();
    setTabs((prev) => [...prev, t]);
    setActiveId(t.id);
  };

  const closeTab = (id) => {
    setTabs((prev) => {
      const tab = prev.find((t) => t.id === id);
      tab?.eventSource?.close();
      const next = prev.filter((t) => t.id !== id);
      if (id === activeId && next.length > 0)
        setActiveId(next[next.length - 1].id);
      return next;
    });
  };

  const clearTab = () => {
    updateTab(activeId, { lines: [] });
  };

  const activeTab = tabs.find((t) => t.id === activeId);

  return (
    <div className="terminal-panel" style={style}>
      {/* Header with tabs */}
      <div className="terminal-header">
        <div className="terminal-tabs">
          {tabs.map((t) => (
            <div
              key={t.id}
              className={`terminal-tab-item ${t.id === activeId ? 'active' : ''} ${t.running ? 'running' : ''}`}
              onClick={() => setActiveId(t.id)}
            >
              <span>{t.name}</span>
              {t.running && <span className="t-spinner">●</span>}
              {tabs.length > 1 && (
                <span
                  className="t-close"
                  onClick={(e) => { e.stopPropagation(); closeTab(t.id); }}
                >
                  ×
                </span>
              )}
            </div>
          ))}
          <button className="terminal-new-tab" onClick={addTab} title="New Terminal">+</button>
        </div>

        <div className="terminal-header-actions">
          <button className="terminal-clear" onClick={clearTab}>Clear</button>
        </div>
      </div>

      {/* Body */}
      {activeTab && (
        <TerminalTab
          key={activeTab.id}
          tab={activeTab}
          onUpdate={updateTab}
        />
      )}
    </div>
  );
});

export default TerminalView;
