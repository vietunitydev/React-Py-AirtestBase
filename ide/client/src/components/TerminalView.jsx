import { useEffect, useRef, useState } from 'react';

const WELCOME = `AirtestBase IDE Terminal
Type ADB or shell commands. Press Enter to run.
─────────────────────────────────────────
$ `;

export default function TerminalView({ style }) {
  const [lines, setLines] = useState([WELCOME]);
  const [input, setInput] = useState('');
  const [history, setHistory] = useState([]);
  const [histIndex, setHistIndex] = useState(-1);
  const bottomRef = useRef(null);
  const inputRef = useRef(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [lines]);

  const appendLine = (text) => {
    setLines((prev) => [...prev, text]);
  };

  const runCommand = async (cmd) => {
    const trimmed = cmd.trim();
    if (!trimmed) return;

    setHistory((prev) => [trimmed, ...prev]);
    setHistIndex(-1);
    appendLine(`$ ${trimmed}`);

    try {
      const res = await fetch('/api/terminal', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ command: trimmed }),
      });
      const data = await res.json();
      if (data.stdout) appendLine(data.stdout);
      if (data.stderr) appendLine(`⚠ ${data.stderr}`);
      if (data.error) appendLine(`✖ ${data.error}`);
    } catch {
      appendLine('✖ Cannot connect to IDE server');
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter') {
      runCommand(input);
      setInput('');
    } else if (e.key === 'ArrowUp') {
      e.preventDefault();
      const next = Math.min(histIndex + 1, history.length - 1);
      setHistIndex(next);
      if (history[next]) setInput(history[next]);
    } else if (e.key === 'ArrowDown') {
      e.preventDefault();
      const next = Math.max(histIndex - 1, -1);
      setHistIndex(next);
      setInput(next === -1 ? '' : history[next]);
    }
  };

  return (
    <div className="terminal-panel" style={style} onClick={() => inputRef.current?.focus()}>
      <div className="terminal-header">
        <span>Terminal</span>
        <button className="terminal-clear" onClick={() => setLines([WELCOME])}>Clear</button>
      </div>
      <div className="terminal-body">
        {lines.map((line, i) => (
          <div key={i} className="terminal-line">{line}</div>
        ))}
        <div className="terminal-input-row">
          <span className="terminal-prompt">$</span>
          <input
            ref={inputRef}
            className="terminal-input"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={handleKeyDown}
            autoFocus
            spellCheck={false}
          />
        </div>
        <div ref={bottomRef} />
      </div>
    </div>
  );
}
