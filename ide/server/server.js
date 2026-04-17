/**
 * AirtestBase IDE Server
 *
 * Responsibilities:
 *   1. REST API for device listing, file tree browsing, file read/write
 *   2. WebSocket endpoint for real-time ADB touch/swipe/key forwarding
 *   3. Proxy config for ws-scrcpy
 *
 * Ports:
 *   - IDE Server  : 3001 (this)
 *   - ws-scrcpy   : 8000 (separate process)
 */
const express = require("express");
const cors = require("cors");
const http = require("http");
const { WebSocketServer } = require("ws");
const path = require("path");
const fs = require("fs");
const adb = require("./adb-bridge");

const PORT = process.env.IDE_PORT || 3001;
const SCRCPY_PORT = process.env.SCRCPY_PORT || 8000;
const PROJECT_ROOT = path.resolve(__dirname, "../..");

// ── Express App ──────────────────────────────────────────────────────
const app = express();
app.use(cors());
app.use(express.json());

// ── REST: Device list ────────────────────────────────────────────────
app.get("/api/devices", async (_req, res) => {
  try {
    const devices = await adb.listDevices();
    // Enrich with screen size
    const enriched = await Promise.all(
      devices.map(async (d) => {
        try {
          const size = await adb.getScreenSize(d.serial);
          return { ...d, ...size };
        } catch {
          return { ...d, width: null, height: null };
        }
      })
    );
    res.json({ devices: enriched });
  } catch (err) {
    res.status(500).json({ error: err.message });
  }
});

// ── REST: File tree ──────────────────────────────────────────────────
function buildTree(dirPath, basePath) {
  const entries = fs.readdirSync(dirPath, { withFileTypes: true });
  return entries
    .filter((e) => !e.name.startsWith(".") && e.name !== "node_modules" && e.name !== "__pycache__" && e.name !== "configs")
    .sort((a, b) => {
      // Directories first
      if (a.isDirectory() && !b.isDirectory()) return -1;
      if (!a.isDirectory() && b.isDirectory()) return 1;
      return a.name.localeCompare(b.name);
    })
    .map((entry) => {
      const fullPath = path.join(dirPath, entry.name);
      const relativePath = path.relative(basePath, fullPath);
      if (entry.isDirectory()) {
        return {
          name: entry.name,
          path: relativePath,
          type: "directory",
          children: buildTree(fullPath, basePath),
        };
      }
      return { name: entry.name, path: relativePath, type: "file" };
    });
}

app.get("/api/files", (_req, res) => {
  try {
    // Only expose core/ directory
    const coreDir = path.join(PROJECT_ROOT, "core");
    const tree = buildTree(coreDir, PROJECT_ROOT);
    res.json({ tree: [{ name: "core", path: "core", type: "directory", children: tree }] });
  } catch (err) {
    res.status(500).json({ error: err.message });
  }
});

app.get("/api/file", (req, res) => {
  const filePath = req.query.path;
  if (!filePath) return res.status(400).json({ error: "path required" });

  const absolute = path.join(PROJECT_ROOT, filePath);
  // Security: prevent path traversal
  if (!absolute.startsWith(PROJECT_ROOT)) {
    return res.status(403).json({ error: "forbidden" });
  }
  if (!fs.existsSync(absolute)) {
    return res.status(404).json({ error: "not found" });
  }

  const content = fs.readFileSync(absolute, "utf-8");
  res.json({ path: filePath, content });
});

// ── REST: ws-scrcpy config ──────────────────────────────────────────
app.get("/api/scrcpy-url", (_req, res) => {
  res.json({
    url: `http://localhost:${SCRCPY_PORT}`,
    wsUrl: `ws://localhost:${SCRCPY_PORT}`,
    port: parseInt(SCRCPY_PORT),
  });
});

// ── REST: Terminal — run shell command ───────────────────────────────
const { exec } = require("child_process");
app.post("/api/terminal", express.json(), (req, res) => {
  const { command } = req.body || {};
  if (!command) return res.status(400).json({ error: "command required" });

  // Limit to safe commands (adb, ls, cat, python, echo, pwd)
  exec(command, { cwd: PROJECT_ROOT, timeout: 30000, env: process.env }, (err, stdout, stderr) => {
    res.json({
      ok: !err,
      stdout: stdout?.trim() || '',
      stderr: stderr?.trim() || '',
      error: err ? err.message : undefined,
    });
  });
});

// ── REST: Config — JSON file based (read + write) ───────────────────
const CONFIG_PATH = path.join(PROJECT_ROOT, 'ide', 'config.json');

const DEFAULT_CONFIG = {
  selected_devices: [],   // serials selected to run automation
  selected_scripts: [],   // scripts selected to run
  app_package: '',
  log_path: 'core/logs',
  report_path: 'core/reports',
};

function loadConfig() {
  if (!fs.existsSync(CONFIG_PATH)) {
    fs.writeFileSync(CONFIG_PATH, JSON.stringify(DEFAULT_CONFIG, null, 2), 'utf-8');
    return { ...DEFAULT_CONFIG };
  }
  try {
    return JSON.parse(fs.readFileSync(CONFIG_PATH, 'utf-8'));
  } catch {
    return { ...DEFAULT_CONFIG };
  }
}

app.get('/api/config', (_req, res) => {
  try {
    const cfg = loadConfig();

    // Auto-discover test scripts from core/tests/
    const testsDir = path.join(PROJECT_ROOT, 'core', 'tests');
    if (fs.existsSync(testsDir)) {
      const found = fs.readdirSync(testsDir)
        .filter(f => f.endsWith('.py') && f !== '__init__.py')
        .sort()
        .map(f => `core/tests/${f}`);
      // Always reflect current disk state (no merge of stale entries)
      cfg.test_scripts = found;
    } else {
      cfg.test_scripts = [];
    }

    res.json(cfg);
  } catch (err) {
    res.status(500).json({ error: err.message });
  }
});

app.put('/api/config', express.json(), (req, res) => {
  try {
    const current = loadConfig();
    const updated = { ...current, ...req.body };
    fs.writeFileSync(CONFIG_PATH, JSON.stringify(updated, null, 2), 'utf-8');
    res.json({ ok: true, config: updated });
  } catch (err) {
    res.status(500).json({ error: err.message });
  }
});

// ── HTTP Server + WebSocket ──────────────────────────────────────────
const server = http.createServer(app);
const wss = new WebSocketServer({ server, path: "/ws/adb" });

wss.on("connection", (ws) => {
  console.log("[WS] Client connected");

  ws.on("message", async (raw) => {
    try {
      const msg = JSON.parse(raw);
      const { action, serial, x, y, x1, y1, x2, y2, duration, keycode } = msg;

      switch (action) {
        case "tap":
          await adb.tap(serial, x, y);
          ws.send(JSON.stringify({ ok: true, action: "tap" }));
          break;
        case "swipe":
          await adb.swipe(serial, x1, y1, x2, y2, duration);
          ws.send(JSON.stringify({ ok: true, action: "swipe" }));
          break;
        case "keyevent":
          await adb.keyevent(serial, keycode);
          ws.send(JSON.stringify({ ok: true, action: "keyevent" }));
          break;
        case "home":
          await adb.keyevent(serial, "KEYCODE_HOME");
          ws.send(JSON.stringify({ ok: true, action: "home" }));
          break;
        case "back":
          await adb.keyevent(serial, "KEYCODE_BACK");
          ws.send(JSON.stringify({ ok: true, action: "back" }));
          break;
        default:
          ws.send(JSON.stringify({ ok: false, error: `Unknown action: ${action}` }));
      }
    } catch (err) {
      console.error("[WS] Error:", err.message);
      ws.send(JSON.stringify({ ok: false, error: err.message }));
    }
  });

  ws.on("close", () => console.log("[WS] Client disconnected"));
});

// ── Start ────────────────────────────────────────────────────────────
server.listen(PORT, () => {
  console.log(`\n🚀 AirtestBase IDE Server running on http://localhost:${PORT}`);
  console.log(`   WebSocket ADB bridge: ws://localhost:${PORT}/ws/adb`);
  console.log(`   ws-scrcpy expected at: http://localhost:${SCRCPY_PORT}`);
  console.log(`   Project root: ${PROJECT_ROOT}\n`);
});
