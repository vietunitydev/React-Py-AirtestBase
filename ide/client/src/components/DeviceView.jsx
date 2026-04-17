import { useState, useEffect, useRef, useCallback } from 'react';

/**
 * DeviceView — panel phải:
 *   - Hiển thị ws-scrcpy trực tiếp trong iframe (full UI của ws-scrcpy)
 *   - ws-scrcpy tự xử lý: device list, player selection, touch/swipe qua WebSocket stream
 *   - Nút Back/Home/Recent dùng ADB bridge riêng (vì ws-scrcpy không expose hardware buttons)
 *
 * Tại sao không auto-stream?
 *   ws-scrcpy cần tham số `ws` (WebSocket proxy URL) được tạo dynamic bên trong SPA,
 *   không thể construct từ bên ngoài. Nên ta nhúng nguyên UI của ws-scrcpy.
 */
export default function DeviceView() {
  const [devices, setDevices] = useState([]);
  const [selectedDevice, setSelectedDevice] = useState(null);
  const [scrcpyUrl, setScrcpyUrl] = useState('');
  const [wsStatus, setWsStatus] = useState('disconnected');
  const [showScrcpy, setShowScrcpy] = useState(false);
  const wsRef = useRef(null);

  // Fetch devices for ADB controls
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

  // Fetch ws-scrcpy URL
  useEffect(() => {
    fetch('/api/scrcpy-url')
      .then((r) => r.json())
      .then((data) => setScrcpyUrl(data.url || ''))
      .catch(() => {});
  }, []);

  // WebSocket connection for ADB hardware buttons
  useEffect(() => {
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    const wsUrl = `${protocol}//${window.location.host}/ws/adb`;

    const connect = () => {
      const ws = new WebSocket(wsUrl);
      ws.onopen = () => {
        setWsStatus('connected');
        console.log('[WS] Connected to ADB bridge');
      };
      ws.onclose = () => {
        setWsStatus('disconnected');
        setTimeout(connect, 3000);
      };
      ws.onerror = () => setWsStatus('error');
      ws.onmessage = (evt) => {
        const msg = JSON.parse(evt.data);
        if (!msg.ok) console.warn('[WS] ADB error:', msg.error);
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

  const handleSelectDevice = (device) => {
    setSelectedDevice(device);
    setShowScrcpy(true);
  };

  return (
    <div className="panel-device">
      <div className="panel-header">Device View</div>

      {/* Device list — dùng cho ADB controls */}
      {devices.length > 0 && (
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
      )}

      {devices.length === 0 && (
        <div style={{ padding: '12px 14px' }}>
          <div className="device-card" style={{ cursor: 'default', opacity: 0.5 }}>
            <div className="status-dot" style={{ background: 'var(--text-muted)' }} />
            <div className="device-info">
              <div className="device-serial" style={{ color: 'var(--text-muted)' }}>
                No devices connected
              </div>
              <div className="device-res">Connect via USB or WiFi</div>
            </div>
          </div>
        </div>
      )}

      {/* 
        ws-scrcpy iframe — load nguyên trang ws-scrcpy 
        User click device → chọn player (Broadway.js / WebCodecs...) trong UI của ws-scrcpy
        ws-scrcpy tự xử lý touch/swipe/pinch qua WebSocket stream
      */}
      <div className="device-screen">
        {showScrcpy && scrcpyUrl ? (
          <div className="device-frame" style={{ width: '100%', height: '100%' }}>
            <iframe
              src={scrcpyUrl}
              title="ws-scrcpy"
              style={{ width: '100%', height: '100%', border: 'none' }}
              allow="autoplay"
            />
          </div>
        ) : (
          <div className="device-placeholder fade-in">
            <div className="icon">📱</div>
            {scrcpyUrl ? (
              <>
                <div>Select a device above</div>
                <div style={{ fontSize: 11, color: 'var(--text-muted)', maxWidth: 220, textAlign: 'center' }}>
                  Then click a player (Broadway.js, WebCodecs...) inside the viewer to start streaming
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

      {/* Hardware buttons — dùng ADB bridge */}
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
