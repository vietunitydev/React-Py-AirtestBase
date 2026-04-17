import { useState, useRef, useCallback } from 'react';

/**
 * ScreenshotOverlay
 *
 * Coordinate system — guaranteed correct:
 *   All mouse coords are measured as (clientX - img.getBoundingClientRect().left)
 *   at event time. This is always the pixel offset relative to the ACTUAL
 *   displayed image, regardless of CSS layout, padding, or flexbox centering.
 *
 *   The selection div is position:absolute inside a wrapper that is
 *   display:inline-block, so its left/top are wrapper-local = image-local.
 *
 *   toNative() calls getBoundingClientRect() fresh each time → never stale.
 */
export default function ScreenshotOverlay({
  imageBase64,
  nativeWidth  = 1080,
  nativeHeight = 2400,
  savePath,
  onClose,
  onSaved,
}) {
  const imgRef     = useRef(null);
  const wrapperRef = useRef(null);

  const [sel,      setSel]     = useState(null);    // { x, y, w, h } in img-local CSS px
  const [dragging, setDragging] = useState(false);
  const [startPt,  setStartPt] = useState(null);

  const [filename, setFilename] = useState(() => `tpl${Date.now()}`);
  const [saving,   setSaving]   = useState(false);
  const [saveMsg,  setSaveMsg]  = useState('');

  // ─── Coordinate helpers ──────────────────────────────────────────
  /** Get mouse position relative to the displayed image (img-local CSS px). */
  const toImgLocal = (e) => {
    const r = imgRef.current?.getBoundingClientRect();
    if (!r || r.width === 0) return null;
    return {
      x: Math.max(0, Math.min(e.clientX - r.left, r.width)),
      y: Math.max(0, Math.min(e.clientY - r.top,  r.height)),
    };
  };

  /** Scale img-local CSS px → native device px. Uses a fresh BoundingClientRect.
   *  Prefers naturalWidth/naturalHeight (actual pixels in the PNG file) over
   *  the nativeWidth/nativeHeight props, which may not match if the server
   *  screencap resolution differs from wm size output. */
  const toNative = useCallback((selection) => {
    const r   = imgRef.current?.getBoundingClientRect();
    const img = imgRef.current;
    if (!selection || !r || r.width === 0 || selection.w < 2 || selection.h < 2) return null;
    // naturalWidth/Height = true pixel dimensions of the loaded PNG
    const natW = (img?.naturalWidth  > 0 ? img.naturalWidth  : nativeWidth);
    const natH = (img?.naturalHeight > 0 ? img.naturalHeight : nativeHeight);
    return {
      x:      Math.round(selection.x * natW / r.width),
      y:      Math.round(selection.y * natH / r.height),
      width:  Math.round(selection.w * natW / r.width),
      height: Math.round(selection.h * natH / r.height),
    };
  }, [nativeWidth, nativeHeight]);

  // ─── Mouse handlers ──────────────────────────────────────────────
  const onMouseDown = (e) => {
    // Only start when over the image
    const r = imgRef.current?.getBoundingClientRect();
    if (!r) return;
    if (e.clientX < r.left || e.clientX > r.right ||
        e.clientY < r.top  || e.clientY > r.bottom) return;

    const pt = toImgLocal(e);
    if (!pt) return;
    setStartPt(pt);
    setSel(null);
    setDragging(true);
    setSaveMsg('');
    setFilename(`tpl${Date.now()}`);
    e.preventDefault();
  };

  const onMouseMove = (e) => {
    if (!dragging || !startPt) return;
    const pt = toImgLocal(e);
    if (!pt) return;
    setSel({
      x: Math.min(startPt.x, pt.x),
      y: Math.min(startPt.y, pt.y),
      w: Math.abs(pt.x - startPt.x),
      h: Math.abs(pt.y - startPt.y),
    });
  };

  const onMouseUp = () => setDragging(false);

  // ─── Save ────────────────────────────────────────────────────────
  const handleSave = async () => {
    if (!sel || sel.w < 5 || sel.h < 5) { setSaveMsg('⚠ Selection too small'); return; }
    if (!filename.trim())                { setSaveMsg('⚠ Enter a filename');    return; }
    const native = toNative(sel);
    if (!native) { setSaveMsg('⚠ Could not compute coordinates'); return; }

    setSaving(true); setSaveMsg('');
    try {
      const res = await fetch('/api/crop-image', {
        method:  'POST',
        headers: { 'Content-Type': 'application/json' },
        body:    JSON.stringify({
          imageBase64,
          ...native,
          filename: filename.trim(),
          savePath: savePath || 'core/pages/images',
        }),
      });
      const data = await res.json();
      if (data.ok) { setSaveMsg(`✓ Saved: ${data.path}`); onSaved?.(data); }
      else          setSaveMsg(`✖ ${data.error}`);
    } catch (err) {
      setSaveMsg(`✖ ${err.message}`);
    } finally {
      setSaving(false);
    }
  };

  const nativeSel = toNative(sel);

  return (
    <div
      className="screenshot-overlay"
      onMouseMove={onMouseMove}
      onMouseUp={onMouseUp}
    >
      {/* ── Toolbar ─────────────────────────────────────────────── */}
      <div className="screenshot-toolbar">
        <span style={{ fontWeight: 600 }}>📸 Drag to select crop region</span>
        <div style={{ display: 'flex', gap: 8, alignItems: 'center', flexWrap: 'wrap' }}>
          {nativeSel && (
            <span className="screenshot-coords">
              {nativeSel.width}×{nativeSel.height} @ ({nativeSel.x},{nativeSel.y})
            </span>
          )}
          <input
            className="screenshot-filename"
            placeholder="filename"
            value={filename}
            onChange={(e) => setFilename(e.target.value)}
            onKeyDown={(e) => e.key === 'Enter' && handleSave()}
          />
          <button
            className="screenshot-save-btn"
            onClick={handleSave}
            disabled={saving || !sel}
          >
            {saving ? '⏳ Saving...' : '💾 Save Crop'}
          </button>
          {saveMsg && (
            <span style={{ fontSize: 11, color: saveMsg.startsWith('✓') ? 'var(--green)' : 'var(--red)' }}>
              {saveMsg}
            </span>
          )}
          <button className="screenshot-close-btn" onClick={onClose}>✕ Close</button>
        </div>
      </div>

      {/* ── Image area ──────────────────────────────────────────── */}
      <div className="screenshot-canvas" onMouseDown={onMouseDown}>
        {/*
          .screenshot-img-wrapper is display:inline-block so it shrink-wraps
          the image exactly. The selection div is absolute inside it, so
          left/top values are in image-local CSS pixels — perfectly aligned.
        */}
        <div ref={wrapperRef} className="screenshot-img-wrapper">
          <img
            ref={imgRef}
            src={`data:image/png;base64,${imageBase64}`}
            alt="Device screenshot"
            className="screenshot-img"
            draggable={false}
            style={{ display: 'block', objectFit: 'fill' }}
          />

          {/* Selection box in image-local coords */}
          {sel && sel.w > 2 && sel.h > 2 && (
            <div
              className="screenshot-selection"
              style={{ left: sel.x, top: sel.y, width: sel.w, height: sel.h }}
            />
          )}
        </div>
      </div>
    </div>
  );
}
