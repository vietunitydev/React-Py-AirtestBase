import { useState, useEffect, useRef, useCallback } from 'react';
import ScreenshotOverlay from './ScreenshotOverlay';

const PLAYER_OPTIONS = [
  { value: 'broadway', label: 'Broadway.js' },
  { value: 'mse', label: 'H264 Converter' },
  { value: 'tinyh264', label: 'Tiny H264' },
  { value: 'webcodecs', label: 'WebCodecs' },
];

const SCRCPY_SERVER_PORT = 8886;

export default function DeviceView({ style }) {
  const [devices, setDevices] = useState([]);
  const [selectedSerial, setSelectedSerial] = useState('');
  const [scrcpyConfig, setScrcpyConfig] = useState(null);
  const [player, setPlayer] = useState('broadway');
  const [iframeKey, setIframeKey] = useState(0);
  const wsRef = useRef(null);

  // Screenshot state
  const [screenshotData, setScreenshotData] = useState(null);
  const [capturing, setCapturing] = useState(false);
  const [imageSavePath, setImageSavePath] = useState('core/pages/images');

  // Derived selected device object
  const selectedDevice = devices.find(d => d.serial === selectedSerial) || null;

  // Load image_save_path from config
  useEffect(() => {
    fetch('/api/config')
      .then(r => r.json())
      .then(data => { if (data.image_save_path) setImageSavePath(data.image_save_path); })
      .catch(() => {});
  }, []);

  // ── Fetch devices ─────────────────────────────────────────────────
  const refreshDevices = useCallback(() => {
    fetch('/api/devices')
      .then(r => r.json())
      .then(data => {
        const list = data.devices || [];
        setDevices(list);
        // Auto-select first device if none selected
        setSelectedSerial(prev => {
          if (!prev && list.length > 0) return list[0].serial;
          const still = list.find(d => d.serial === prev);
          return still ? prev : (list[0]?.serial || '');
        });
      })
      .catch(() => setDevices([]));
  }, []);

  useEffect(() => {
    refreshDevices();
    const interval = setInterval(refreshDevices, 5000);
    return () => clearInterval(interval);
  }, [refreshDevices]);

  // ── Fetch ws-scrcpy config ────────────────────────────────────────
  useEffect(() => {
    fetch('/api/scrcpy-url')
      .then(r => r.json())
      .then(data => setScrcpyConfig(data))
      .catch(() => {});
  }, []);

  // ── ADB WebSocket ──────────────────────────────────────────────────
  useEffect(() => {
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    const wsUrl = `${protocol}//${window.location.host}/ws/adb`;
    const connect = () => {
      const ws = new WebSocket(wsUrl);
      ws.onclose = () => setTimeout(connect, 3000);
      ws.onmessage = (evt) => {
        try { const m = JSON.parse(evt.data); if (!m.ok) console.warn('[ADB]', m.error); } catch {}
      };
      wsRef.current = ws;
    };
    connect();
    return () => wsRef.current?.close();
  }, []);

  const sendAdb = (cmd) => {
    if (wsRef.current?.readyState === WebSocket.OPEN)
      wsRef.current.send(JSON.stringify({ ...cmd, serial: selectedSerial }));
  };

  // ── Stream URL ───────────────────────────────────────────────────
  const buildStreamUrl = (serial) => {
    if (!scrcpyConfig || !serial) return '';
    const { url: baseUrl, port } = scrcpyConfig;
    const hostname = new URL(baseUrl).hostname;
    const ws = `ws://${hostname}:${port}/?action=proxy-adb&remote=tcp:${SCRCPY_SERVER_PORT}&udid=${serial}`;
    const params = new URLSearchParams({ action: 'stream', udid: serial, player, ws });
    return `${baseUrl}/#!${params.toString()}`;
  };

  const handleDeviceChange = (e) => {
    setSelectedSerial(e.target.value);
    setIframeKey(k => k + 1);
  };

  const handlePlayerChange = (e) => {
    setPlayer(e.target.value);
    setIframeKey(k => k + 1);
  };

  // ── Screenshot ───────────────────────────────────────────────────
  const handleScreenshot = async () => {
    if (!selectedSerial) return;
    setCapturing(true);
    try {
      const res = await fetch('/api/screenshot', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ serial: selectedSerial }),
      });
      const data = await res.json();
      if (data.ok) {
        setScreenshotData({
          image: data.image,
          w: selectedDevice?.width || 1080,
          h: selectedDevice?.height || 2400,
        });
      } else {
        alert(`Screenshot failed: ${data.error}`);
      }
    } catch (err) {
      alert(`Screenshot error: ${err.message}`);
    } finally {
      setCapturing(false);
    }
  };

  const streamUrl = buildStreamUrl(selectedSerial);

  return (
    <div className="panel-device" style={style}>
      {/* ── Header ──────────────────────────────────────────────── */}
      <div className="panel-header">
        Device View
        {selectedSerial && (
          <button
            className="screenshot-btn"
            onClick={handleScreenshot}
            disabled={capturing}
            title="Capture screenshot & crop"
          >
            {capturing ? '⏳' : '📸'}
          </button>
        )}
      </div>

      {/* ── Device + Player row ──────────────────────────────────── */}
      <div className="device-control-row">
        <select
          className="device-select-dropdown"
          value={selectedSerial}
          onChange={handleDeviceChange}
        >
          {devices.length === 0 ? (
            <option value="">No devices</option>
          ) : (
            devices.map(d => (
              <option key={d.serial} value={d.serial}>
                {d.serial}{d.width && d.height ? ` (${d.width}×${d.height})` : ''}
              </option>
            ))
          )}
        </select>

        <select
          className="player-select-dropdown"
          value={player}
          onChange={handlePlayerChange}
        >
          {PLAYER_OPTIONS.map(p => (
            <option key={p.value} value={p.value}>{p.label}</option>
          ))}
        </select>

        <button className="device-refresh-btn" onClick={refreshDevices} title="Refresh devices">⟳</button>
      </div>

      {/* ── Stream area (2:1 width:height ratio) ─────────────────── */}
      <div className="device-screen-2to1">
        {selectedSerial && streamUrl ? (
          <iframe
            key={iframeKey}
            src={streamUrl}
            title="Device Stream"
            style={{ width: '100%', height: '100%', border: 'none' }}
            allow="autoplay"
          />
        ) : (
          <div className="device-placeholder fade-in">
            <div className="icon">📱</div>
            {scrcpyConfig ? (
              <div>Select a device above</div>
            ) : (
              <>
                <div>ws-scrcpy not running</div>
                <div style={{ fontSize: 10, color: 'var(--peach)', fontFamily: 'var(--font-mono)' }}>
                  cd ws-scrcpy && npm start
                </div>
              </>
            )}
          </div>
        )}
      </div>

      {/* ── ADB buttons ─────────────────────────────────────────── */}
      {selectedSerial && (
        <div className="device-controls">
          <button onClick={() => sendAdb({ action: 'back' })}>◀ Back</button>
          <button onClick={() => sendAdb({ action: 'home' })}>● Home</button>
          <button onClick={() => sendAdb({ action: 'keyevent', keycode: 'KEYCODE_APP_SWITCH' })}>▣ Recent</button>
        </div>
      )}

      {/* ── Screenshot overlay ──────────────────────────────────── */}
      {screenshotData && (
        <ScreenshotOverlay
          imageBase64={screenshotData.image}
          nativeWidth={screenshotData.w}
          nativeHeight={screenshotData.h}
          savePath={imageSavePath}
          onClose={() => setScreenshotData(null)}
          onSaved={(data) => console.log('Saved:', data.path)}
        />
      )}
    </div>
  );
}
