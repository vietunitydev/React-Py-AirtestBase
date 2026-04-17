import { useState, useEffect, useRef, useCallback } from 'react';

/**
 * DeviceView — panel phải: nhúng ws-scrcpy stream trực tiếp vào React UI.
 *
 * ws-scrcpy URL format (hash-based routing):
 *   http://host:8000/#!action=stream&udid=SERIAL&player=broadway&ws=WS_PROXY_URL
 *
 * Trong đó WS_PROXY_URL = ws://host:8000/?action=proxy-adb&remote=tcp:8886&udid=SERIAL
 * (8886 = scrcpy server port trên device)
 *
 * Khi stream chạy, ws-scrcpy tự xử lý touch/swipe qua WebSocket.
 * Các nút hardware (Back/Home/Recent) dùng ADB bridge riêng.
 */

const PLAYER_OPTIONS = [
  { value: 'broadway', label: 'Broadway.js' },
  { value: 'mse', label: 'H264 Converter' },
  { value: 'tinyh264', label: 'Tiny H264' },
  { value: 'webcodecs', label: 'WebCodecs' },
];

// scrcpy server port on device (matches ws-scrcpy Constants.ts: SERVER_PORT = 8886)
const SCRCPY_SERVER_PORT = 8886;

export default function DeviceView({ style }) {
  const [devices, setDevices] = useState([]);
  const [selectedDevice, setSelectedDevice] = useState(null);
  const [scrcpyConfig, setScrcpyConfig] = useState(null);
  const [player, setPlayer] = useState('broadway');
  const [wsStatus, setWsStatus] = useState('disconnected');
  const [iframeKey, setIframeKey] = useState(0);
  const wsRef = useRef(null);

  // ── Fetch devices ─────────────────────────────────────────────────
  const refreshDevices = useCallback(() => {
    fetch('/api/devices')
      .then((r) => r.json())
      .then((data) => setDevices(data.devices || []))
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
      .then((r) => r.json())
      .then((data) => setScrcpyConfig(data))
      .catch(() => {});
  }, []);

  // ── ADB WebSocket (for hardware buttons) ──────────────────────────
  useEffect(() => {
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    const wsUrl = `${protocol}//${window.location.host}/ws/adb`;

    const connect = () => {
      const ws = new WebSocket(wsUrl);
      ws.onopen = () => setWsStatus('connected');
      ws.onclose = () => {
        setWsStatus('disconnected');
        setTimeout(connect, 3000);
      };
      ws.onerror = () => setWsStatus('error');
      ws.onmessage = (evt) => {
        try {
          const msg = JSON.parse(evt.data);
          if (!msg.ok) console.warn('[ADB]', msg.error);
        } catch {}
      };
      wsRef.current = ws;
    };

    connect();
    return () => wsRef.current?.close();
  }, []);

  const sendAdbCommand = (command) => {
    if (wsRef.current?.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify({ ...command, serial: selectedDevice?.serial }));
    }
  };

  // ── Build ws-scrcpy stream URL ────────────────────────────────────
  const buildStreamUrl = (serial) => {
    if (!scrcpyConfig) return '';

    const { url: baseUrl, port: scrcpyPort } = scrcpyConfig;
    const hostname = new URL(baseUrl).hostname;

    // WebSocket proxy URL: ws://host:port/?action=proxy-adb&remote=tcp:8886&udid=SERIAL
    const wsProxyUrl = `ws://${hostname}:${scrcpyPort}/?action=proxy-adb&remote=tcp:${SCRCPY_SERVER_PORT}&udid=${serial}`;

    // Build hash params
    const params = new URLSearchParams({
      action: 'stream',
      udid: serial,
      player: player,
      ws: wsProxyUrl,
    });

    return `${baseUrl}/#!${params.toString()}`;
  };

  const handleSelectDevice = (device) => {
    setSelectedDevice(device);
    setIframeKey((k) => k + 1);
  };

  const handlePlayerChange = (e) => {
    setPlayer(e.target.value);
    setIframeKey((k) => k + 1);
  };

  const streamUrl = selectedDevice ? buildStreamUrl(selectedDevice.serial) : '';

  return (
    <div className="panel-device" style={style}>
      <div className="panel-header">Device View</div>

      {/* Device list */}
      {devices.length > 0 ? (
        <div className="device-list">
          {devices.map((d) => (
            <div
              key={d.serial}
              className={`device-card ${selectedDevice?.serial === d.serial ? 'selected' : ''}`}
              onClick={() => handleSelectDevice(d)}
            >
              <div className="status-dot" />
              <div className="device-info">
                <div className="device-serial">{d.serial}</div>
                <div className="device-res">
                  {d.width && d.height ? `${d.width}×${d.height}` : 'ADB connected'}
                </div>
              </div>
            </div>
          ))}
        </div>
      ) : (
        <div style={{ padding: '12px 14px' }}>
          <div className="device-card" style={{ cursor: 'default', opacity: 0.5 }}>
            <div className="status-dot" style={{ background: 'var(--text-muted)' }} />
            <div className="device-info">
              <div className="device-serial" style={{ color: 'var(--text-muted)' }}>No devices connected</div>
              <div className="device-res">Connect via USB or WiFi</div>
            </div>
          </div>
        </div>
      )}

      {/* Player selector */}
      {selectedDevice && scrcpyConfig && (
        <div className="device-selector">
          <select value={player} onChange={handlePlayerChange}>
            {PLAYER_OPTIONS.map((p) => (
              <option key={p.value} value={p.value}>{p.label}</option>
            ))}
          </select>
        </div>
      )}

      {/* ws-scrcpy stream iframe — stream loads directly, no device tracker page */}
      <div className="device-screen">
        {selectedDevice && streamUrl ? (
          <div className="device-frame" style={{ width: '100%', height: '100%' }}>
            <iframe
              key={iframeKey}
              src={streamUrl}
              title="Device Stream"
              style={{ width: '100%', height: '100%', border: 'none' }}
              allow="autoplay"
            />
          </div>
        ) : (
          <div className="device-placeholder fade-in">
            <div className="icon">📱</div>
            {scrcpyConfig ? (
              <>
                <div>Select a device</div>
                <div style={{ fontSize: 11, color: 'var(--text-muted)' }}>
                  Choose from the list above to start streaming
                </div>
              </>
            ) : (
              <>
                <div>ws-scrcpy not available</div>
                <div style={{ fontSize: 11, color: 'var(--text-muted)', maxWidth: 220, textAlign: 'center' }}>
                  Start ws-scrcpy server first
                </div>
                <div style={{ fontSize: 10, color: 'var(--peach)', fontFamily: 'var(--font-mono)' }}>
                  cd ws-scrcpy && npm start
                </div>
              </>
            )}
          </div>
        )}
      </div>

      {/* Hardware buttons */}
      {selectedDevice && (
        <div className="device-controls">
          <button onClick={() => sendAdbCommand({ action: 'back' })} title="Back">
            ◀ Back
          </button>
          <button onClick={() => sendAdbCommand({ action: 'home' })} title="Home">
            ● Home
          </button>
          <button onClick={() => sendAdbCommand({ action: 'keyevent', keycode: 'KEYCODE_APP_SWITCH' })} title="Recent">
            ▣ Recent
          </button>
          <button onClick={refreshDevices} title="Refresh">
            ↻
          </button>
        </div>
      )}
    </div>
  );
}
