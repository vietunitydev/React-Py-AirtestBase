import { useState, useEffect, useRef, useCallback } from 'react';

// ── CodeMirror 6 (pure JS, no wrapper) ────────────────────────────────────────
import { EditorView, keymap, lineNumbers,
         highlightActiveLine, highlightActiveLineGutter,
         drawSelection }          from '@codemirror/view';
import { EditorState }            from '@codemirror/state';
import { defaultKeymap, historyKeymap, history,
         indentWithTab }          from '@codemirror/commands';
import { searchKeymap }           from '@codemirror/search';
import { python }                 from '@codemirror/lang-python';
import { oneDark }                from '@codemirror/theme-one-dark';
import { syntaxHighlighting,
         defaultHighlightStyle }  from '@codemirror/language';

// ─── Helpers ──────────────────────────────────────────────────────────────────
const IMAGE_EXTS = /\.(png|jpe?g|gif|webp|svg|bmp|ico)$/i;
const HTML_EXTS  = /\.html?$/i;

// Convert a filesystem path containing core/reports/... to /reports/... URL
function pathToReportUrl(filePath) {
  const norm  = (filePath || '').replace(/\\/g, '/');
  const marker = 'core/reports/';
  const idx   = norm.indexOf(marker);
  if (idx === -1) return null;
  return '/reports/' + norm.slice(idx + marker.length);
}


function getSymbolAt(docText, lineNumber) {
  const lines = docText.split('\n');
  for (let i = lineNumber - 1; i >= 0; i--) {
    const m = lines[i]?.match(/^[ \t]*(def|class)\s+([A-Za-z_]\w*)/);
    if (m) return `${m[1]} ${m[2]}`;
  }
  return '';
}

// ── CodeMirror theme matching the IDE palette ──────────────────────────────────
const ideTheme = EditorView.theme({
  '&': {
    height: '100%',
    fontSize: '13px',
    background: 'var(--bg-primary)',
  },
  '.cm-scroller': {
    fontFamily: 'var(--font-mono)',
    lineHeight: '1.7',
    overflow: 'auto',
  },
  '.cm-content': {
    padding: '12px 0',
    caretColor: 'var(--accent)',
  },
  '.cm-cursor': {
    borderLeftColor: 'var(--accent)',
  },
  '.cm-gutters': {
    background: 'var(--bg-secondary)',
    borderRight: '1px solid var(--border)',
    color: 'var(--text-muted)',
    minWidth: '52px',
    paddingRight: '4px',
  },
  '.cm-gutterElement': {
    padding: '0 8px 0 4px',
  },
  '.cm-activeLineGutter': {
    background: 'rgba(137, 180, 250, 0.08)',
    color: 'var(--accent)',
    fontWeight: '700',
  },
  '.cm-activeLine': {
    background: 'rgba(137, 180, 250, 0.06)',
  },
  '.cm-selectionBackground, .cm-content ::selection': {
    background: 'rgba(137, 180, 250, 0.30) !important',
  },
  '&.cm-focused .cm-selectionBackground': {
    background: 'rgba(137, 180, 250, 0.30)',
  },
  '.cm-searchMatch': {
    background: 'rgba(249, 226, 175, 0.25)',
    border: '1px solid rgba(249, 226, 175, 0.5)',
    borderRadius: '2px',
  },
  '.cm-searchMatch.cm-searchMatch-selected': {
    background: 'rgba(249, 226, 175, 0.5)',
  },
}, { dark: true });

// ── useCMEditor hook ───────────────────────────────────────────────────────────
// Manages a single EditorView instance.
// `container` is a real DOM node (from useState callback-ref) so the effect
// fires only when the div actually enters the DOM — not at component mount.
function useCMEditor(container, { content, onChangeRef, onSaveRef, onCursorRef }) {
  const viewRef = useRef(null);

  // Create EditorView when container node becomes available in DOM
  useEffect(() => {
    if (!container) return; // still not in DOM yet

    const view = new EditorView({
      parent: container,
      state: EditorState.create({
        doc: content,
        extensions: [
          history(),
          lineNumbers(),
          highlightActiveLine(),
          highlightActiveLineGutter(),
          drawSelection(),
          syntaxHighlighting(defaultHighlightStyle),
          python(),
          oneDark,
          ideTheme,
          keymap.of([
            indentWithTab,
            ...defaultKeymap,
            ...historyKeymap,
            ...searchKeymap,
            {
              key: 'Mod-s',
              run: () => { onSaveRef.current?.(); return true; },
            },
          ]),
          EditorView.updateListener.of((update) => {
            if (update.docChanged) {
              onChangeRef.current?.(update.state.doc.toString());
            }
            const sel  = update.state.selection.main;
            const line = update.state.doc.lineAt(sel.head);
            onCursorRef.current?.({
              line: line.number,
              col:  sel.head - line.from + 1,
            });
          }),
        ],
      }),
    });

    viewRef.current = view;
    return () => {
      view.destroy();
      viewRef.current = null;
    };
  }, [container]); // re-run whenever the container node changes (null → div)

  // Sync document when content changes (tab switch, external load)
  useEffect(() => {
    const view = viewRef.current;
    if (!view) return;
    const current = view.state.doc.toString();
    if (current === content) return;
    view.dispatch({
      changes: { from: 0, to: current.length, insert: content },
      selection: { anchor: 0 },
    });
  }, [content]);

  // Block Ctrl/Meta+wheel browser zoom inside the editor area.
  // Must be non-passive (React wheel events are passive by default).
  useEffect(() => {
    const el = container;
    if (!el) return;
    const handler = (e) => {
      if (e.ctrlKey || e.metaKey) e.preventDefault();
    };
    el.addEventListener('wheel', handler, { passive: false });
    return () => el.removeEventListener('wheel', handler);
  }, [container]);

  return viewRef;
}

// ─── Image Viewer ─────────────────────────────────────────────────────────────
function ImageViewer({ src, filename }) {
  const [zoom,     setZoom]     = useState(1);
  const [offset,   setOffset]   = useState({ x: 0, y: 0 });
  const [dragging, setDragging] = useState(false);
  const [dragStart, setDragStart] = useState(null);
  const [imgSize,  setImgSize]  = useState(null);
  const containerRef = useRef(null);

  const clampZoom = (z) => Math.min(10, Math.max(0.1, z));

  // Native (non-passive) wheel listener so preventDefault() actually works.
  // React's synthetic onWheel is passive in Chrome 73+ → preventDefault() no-op.
  useEffect(() => {
    const el = containerRef.current;
    if (!el) return;
    const handler = (e) => {
      e.preventDefault();
      setZoom(z => clampZoom(z * (e.deltaY < 0 ? 1.15 : 1 / 1.15)));
    };
    el.addEventListener('wheel', handler, { passive: false });
    return () => el.removeEventListener('wheel', handler);
  }, []);

  const onMouseDown = (e) => {
    if (e.button !== 0) return;
    setDragging(true);
    setDragStart({ x: e.clientX - offset.x, y: e.clientY - offset.y });
    e.preventDefault();
  };
  const onMouseMove = (e) => {
    if (!dragging || !dragStart) return;
    setOffset({ x: e.clientX - dragStart.x, y: e.clientY - dragStart.y });
  };
  const onMouseUp  = () => setDragging(false);
  const resetView  = () => { setZoom(1); setOffset({ x: 0, y: 0 }); };
  const zoomIn  = () => setZoom(z => clampZoom(z * 1.25));
  const zoomOut = () => setZoom(z => clampZoom(z / 1.25));

  useEffect(() => { resetView(); }, [src]);

  return (
    <div className="img-viewer-wrap">
      <div className="img-viewer-toolbar">
        <span className="img-viewer-name">{filename}</span>
        {imgSize && <span className="img-viewer-dim">{imgSize.w} × {imgSize.h}px</span>}
        <div style={{ flex: 1 }} />
        <button className="img-zoom-btn" onClick={zoomOut} title="Zoom out">−</button>
        <span className="img-zoom-pct">{Math.round(zoom * 100)}%</span>
        <button className="img-zoom-btn" onClick={zoomIn}  title="Zoom in">+</button>
        <button className="img-zoom-btn" onClick={resetView} title="Reset">⊡</button>
      </div>
      <div
        ref={containerRef}
        className="img-viewer-canvas"
        onMouseDown={onMouseDown}
        onMouseMove={onMouseMove}
        onMouseUp={onMouseUp}
        onMouseLeave={onMouseUp}
        style={{ cursor: dragging ? 'grabbing' : 'grab' }}
      >
        <img
          src={src}
          alt={filename}
          className="img-viewer-img"
          draggable={false}
          onLoad={(e) => setImgSize({ w: e.target.naturalWidth, h: e.target.naturalHeight })}
          style={{
            transform: `translate(${offset.x}px, ${offset.y}px) scale(${zoom})`,
            transformOrigin: 'center center',
          }}
        />
      </div>
    </div>
  );
}

// ─── TextEditor ───────────────────────────────────────────────────────────────
export default function TextEditor({ tabs, activeTab, onTabSelect, onTabClose }) {
  // fileContents: path → { type:'text'|'image', content?, base64?, mime?, saved? }
  const [fileContents, setFileContents] = useState({});
  // 'loading' | 'done' | 'error' per path
  const [loadState,   setLoadState]   = useState({});
  const [saveStatus,  setSaveStatus]  = useState({});
  const [cursor,      setCursor]      = useState({ line: 1, col: 1 });

  // Stable refs for CM callbacks (avoid recreating the EditorView)
  const onChangeRef = useRef(null);
  const onSaveRef   = useRef(null);
  const onCursorRef = useRef(null);

  // useState callback ref: fires when the div actually enters/leaves the DOM.
  // useCMEditor depends on this value — EditorView is created only when node != null.
  const [cmContainer, setCmContainer] = useState(null);

  // ── Load file ─────────────────────────────────────────────────────
  useEffect(() => {
    if (!activeTab) return;
    if (fileContents[activeTab]) return;
    if (loadState[activeTab] === 'loading') return;

    setLoadState(prev => ({ ...prev, [activeTab]: 'loading' }));
    fetch(`/api/file?path=${encodeURIComponent(activeTab)}`)
      .then(r => r.json())
      .then(data => {
        if (data.error) throw new Error(data.error);
        setFileContents(prev => ({
          ...prev,
          [activeTab]: data.type === 'image'
            ? { type: 'image', base64: data.base64, mime: data.mime }
            : { type: 'text', content: data.content || '', saved: data.content || '' },
        }));
        setLoadState(prev => ({ ...prev, [activeTab]: 'done' }));
      })
      .catch(err => {
        setFileContents(prev => ({
          ...prev,
          [activeTab]: {
            type: 'text',
            content: `# Error loading file: ${err.message}`,
            saved: '',
          },
        }));
        setLoadState(prev => ({ ...prev, [activeTab]: 'error' }));
      });
  }, [activeTab]);

  // ── Save ──────────────────────────────────────────────────────────
  const saveFile = useCallback(async (p) => {
    const fc = fileContents[p];
    if (!fc || fc.type === 'image' || fc.content === fc.saved) return;
    setSaveStatus(prev => ({ ...prev, [p]: 'saving' }));
    try {
      const res = await fetch('/api/file', {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ path: p, content: fc.content }),
      });
      if (res.ok) {
        setFileContents(prev => ({ ...prev, [p]: { ...prev[p], saved: prev[p].content } }));
        setSaveStatus(prev => ({ ...prev, [p]: 'saved' }));
        setTimeout(() => setSaveStatus(prev => ({ ...prev, [p]: null })), 1500);
      } else {
        setSaveStatus(prev => ({ ...prev, [p]: 'error' }));
      }
    } catch {
      setSaveStatus(prev => ({ ...prev, [p]: 'error' }));
    }
  }, [fileContents]);

  // ── Derived state ─────────────────────────────────────────────────
  const fc         = fileContents[activeTab];
  const state      = loadState[activeTab];
  const isHtml     = HTML_EXTS.test(activeTab || '');
  const reportUrl  = isHtml ? pathToReportUrl(activeTab || '') : null;
  // HTML files are served via iframe — skip /api/file entirely
  const isLoading  = !isHtml && (state === 'loading' || (!fc && !!activeTab));
  const isImage    = !isHtml && fc?.type === 'image';
  const content    = fc?.content ?? '';
  const isDirty    = fc && fc.type === 'text' && fc.content !== fc.saved;
  const saveStatus_ = saveStatus[activeTab];
  const symbol     = getSymbolAt(content, cursor.line);

  // ── Update CM callbacks each render (no EditorView recreation) ────
  onChangeRef.current = (val) => {
    setFileContents(prev => ({
      ...prev,
      [activeTab]: { ...prev[activeTab], content: val },
    }));
  };
  onSaveRef.current   = () => saveFile(activeTab);
  onCursorRef.current = setCursor;

  // ── CodeMirror instance ───────────────────────────────────────────
  // Pass the DOM node (state) — hook creates EditorView when node appears
  useCMEditor(cmContainer, { content, onChangeRef, onSaveRef, onCursorRef });

  // ── Placeholder ───────────────────────────────────────────────────
  if (tabs.length === 0) {
    return (
      <div className="panel-editor">
        <div className="editor-placeholder">
          <div className="icon">📝</div>
          <div>Select a file to start editing</div>
          <div style={{ fontSize: 11, color: 'var(--text-muted)' }}>Use the Explorer on the left</div>
        </div>
      </div>
    );
  }

  return (
    <div className="panel-editor">
      {/* ── Tabs ────────────────────────────────────────────────────── */}
      <div className="editor-tabs">
        {tabs.map(tab => {
          const tfc   = fileContents[tab.path];
          const dirty = tfc && tfc.type === 'text' && tfc.content !== tfc.saved;
          const icon  = IMAGE_EXTS.test(tab.name) ? '🖼' : tab.name.endsWith('.py') ? '🐍' : '📄';
          return (
            <div
              key={tab.path}
              className={`editor-tab ${tab.path === activeTab ? 'active' : ''}`}
              onClick={() => onTabSelect(tab.path)}
              title={tab.path}
            >
              {dirty && <span className="tab-dirty">●</span>}
              <span className="tab-icon">{icon}</span>
              <span>{tab.name}</span>
              <span
                className="close-btn"
                onClick={e => { e.stopPropagation(); onTabClose(tab.path); }}
              >×</span>
            </div>
          );
        })}
      </div>

      {/* ── Save flash ──────────────────────────────────────────────── */}
      {saveStatus_ && (
        <div className={`editor-save-bar ${saveStatus_}`}>
          {saveStatus_ === 'saving' && '💾 Saving…'}
          {saveStatus_ === 'saved'  && '✓ Saved'}
          {saveStatus_ === 'error'  && '✖ Save failed'}
        </div>
      )}

      {/* ── Body ────────────────────────────────────────────────────── */}
      {isLoading && (
        <div className="editor-loading">
          <div className="editor-spinner" />
          <span>Loading…</span>
        </div>
      )}

      {/* HTML report — iframe pointing to /reports/... served by Node server */}
      {isHtml && reportUrl && (
        <iframe
          key={reportUrl}
          className="report-iframe"
          src={`http://localhost:3001${reportUrl}`}
          title={activeTab?.split('/').pop() || 'Report'}
          sandbox="allow-scripts allow-same-origin"
        />
      )}
      {isHtml && !reportUrl && (
        <div className="editor-loading">
          <span style={{ color: 'var(--red)' }}>⚠ Cannot resolve report URL</span>
        </div>
      )}

      {!isLoading && !isHtml && isImage && (
        <ImageViewer
          src={`data:${fc.mime};base64,${fc.base64}`}
          mime={fc.mime}
          filename={activeTab?.split('/').pop() || ''}
        />
      )}

      {/* LUÔN ở trong DOM — EditorView mount 1 lần, ẩn bằng display:none khi cần.
          ref={setCmContainer}: React gọi setCmContainer(node) khi div vào DOM
          → trigger useEffect([container]) trong useCMEditor → tạo EditorView */}
      <div
        className="editor-cm-wrap"
        ref={setCmContainer}
        style={{ display: isLoading || isImage || isHtml ? 'none' : 'flex' }}
      />

      {/* ── Status bar ──────────────────────────────────────────────── */}
      {activeTab && (
        <div className="editor-status-bar">
          <span className="editor-path" title={activeTab}>{activeTab}</span>
          <span className="editor-status-sep" />
          {symbol && (
            <>
              <span className="editor-symbol">⟨ {symbol} ⟩</span>
              <span className="editor-status-sep" />
            </>
          )}
          <span style={{ flex: 1 }} />
          {!isImage && (
            <>
              <span className="editor-status-stat">
                {content.split('\n').length} lines
              </span>
              <span className="editor-status-sep" />
              <span className="editor-status-stat">Ln {cursor.line}, Col {cursor.col}</span>
              <span className="editor-status-sep" />
              <span
                className="editor-status-stat"
                style={{ color: isDirty ? 'var(--yellow)' : 'var(--green)' }}
              >
                {isDirty ? '● Unsaved' : '✓ Saved'}
              </span>
              <span className="editor-status-sep" />
            </>
          )}
          <span
            className="editor-status-stat"
            style={{ color: isImage ? 'var(--peach)' : 'var(--syn-keyword)' }}
          >
            {isImage ? 'Image' : 'Python'}
          </span>
        </div>
      )}
    </div>
  );
}
