/**
 * AirtestBase IDE Server
 *
 * Responsibilities:
 *   1. REST API for device listing, file tree browsing, file read/write
 *   2. WebSocket endpoint for real-time ADB touch/swipe/key forwarding
 *   3. Proxy config for ws-scrcpy
 *   4. SSE endpoint for streaming test run output
 *   5. Reports listing API + static serving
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
const { exec, spawn } = require("child_process");
const adb = require("./adb-bridge");

const PORT = process.env.IDE_PORT || 3001;
const SCRCPY_PORT = process.env.SCRCPY_PORT || 8000;
const PROJECT_ROOT = path.resolve(__dirname, "../..");

// ── Express App ──────────────────────────────────────────────────────
const app = express();
app.use(cors());
app.use(express.json({ limit: "50mb" }));

// ADB binary path — must be declared before any route that uses it
const ADB = (() => {
  const macPath = path.join(require("os").homedir(), "Library/Android/sdk/platform-tools/adb");
  if (fs.existsSync(macPath)) return macPath;
  return process.env.ADB_PATH || "adb";
})();

// Python binary — prefer the one that has PIL/airtest installed
const PYTHON = (() => {
  const { execSync } = require("child_process");
  const candidates = [
    process.env.PYTHON_PATH,
    "/Library/Frameworks/Python.framework/Versions/3.11/bin/python3",
    "/Library/Frameworks/Python.framework/Versions/3.12/bin/python3",
    "/Library/Frameworks/Python.framework/Versions/Current/bin/python3",
    "/usr/local/bin/python3",
    "/opt/homebrew/bin/python3",
    "python3",
  ].filter(Boolean);

  for (const py of candidates) {
    try {
      execSync(`"${py}" -c "from PIL import Image"`, { timeout: 3000, stdio: 'pipe' });
      console.log(`[server] Python with PIL: ${py}`);
      return py;
    } catch (_) {}
  }
  console.warn("[server] WARNING: No Python with PIL found, falling back to python3");
  return "python3";
})();

// ── Helper: Inject <base target> & scripts into Airtest HTML ─────────────────
function serveReportHtml(html, baseHref) {
  const baseTag = `<base href="${baseHref}">`;
  if (/<head[^>]*>/i.test(html)) {
    html = html.replace(/<head([^>]*)>/i, `<head$1>${baseTag}`);
  } else {
    html = baseTag + html;
  }
  const guard = `<script>
  document.addEventListener('click', function(e) {
    var a = e.target.closest('a[href]');
    if (!a) return;
    var href = a.getAttribute('href');
    if (href && !href.startsWith('http') && !href.startsWith('#') && href.endsWith('.html')) {
      e.preventDefault();
      // Gửi message lên parent (ReportViewer) thay vì navigate/tab mới
      window.parent.postMessage({ type: 'report-navigate', href: a.href }, '*');
    }
  }, true);
  </script>`;
  return html.includes('</body>')
    ? html.replace('</body>', guard + '</body>')
    : html + guard;
}

// ── Intercept raw HTML inside /reports/ to inject ────────────────────────────
app.get('/reports/*', (req, res, next) => {
  if (!req.path.endsWith('.html')) return next();
  const relPath = req.params[0];
  const filePath = path.join(PROJECT_ROOT, 'core', 'reports', relPath);
  if (!filePath.startsWith(path.join(PROJECT_ROOT, 'core', 'reports'))) {
    return res.status(403).send('Forbidden');
  }
  try {
    let html = fs.readFileSync(filePath, 'utf-8');
    const dirRel = path.dirname(relPath).replace(/\\/g, '/');
    html = serveReportHtml(html, `/reports/${dirRel}/`);
    res.setHeader('Content-Type', 'text/html; charset=utf-8');
    res.send(html);
  } catch { next(); }
});

app.use("/reports", express.static(path.join(PROJECT_ROOT, "core", "reports")));


// ── Static: serve Airtest package assets ─────────────────────────────
// The generated HTML uses absolute filesystem paths like:
//   /Library/Frameworks/Python.framework/Versions/3.11/...airtest/report/css/report.css
// We detect the airtest report dir at startup and expose it under the same URL path.
(function mountAirtestStatic() {
  const { execSync } = require("child_process");
  let airtestReportDir = null;
  try {
    // Ask Python where airtest is installed
    const out = execSync(
      "python3 -c \"import airtest.report, os; print(os.path.dirname(airtest.report.__file__))\"",
      { encoding: "utf-8", timeout: 5000 }
    ).trim();
    if (out && fs.existsSync(out)) {
      airtestReportDir = out;
      console.log("[server] Airtest report dir:", airtestReportDir);
    }
  } catch (e) {
    console.warn("[server] Could not locate airtest package:", e.message);
  }

  if (airtestReportDir) {
    // Mount the FULL absolute path so requests like
    //   GET /Library/Frameworks/.../airtest/report/css/report.css
    // are served from airtestReportDir/css/report.css
    //
    // Express can't mount at "/Library/..." with app.use because it
    // uses path.join internally. We handle it with a raw middleware:
    app.use((req, res, next) => {
      // Match: /Library/Frameworks/Python.framework/...airtest/report/<rest>
      //     OR anything ending in /airtest/report/<rest>   (version-agnostic)
      const AIRTEST_MARKER = "/airtest/report/";
      const idx = req.path.indexOf(AIRTEST_MARKER);
      if (idx !== -1) {
        const relativePath = req.path.slice(idx + AIRTEST_MARKER.length);
        const filePath = path.join(airtestReportDir, relativePath);
        if (fs.existsSync(filePath) && fs.statSync(filePath).isFile()) {
          return res.sendFile(filePath);
        }
      }
      next();
    });
  }

  // Serve project-root images (template PNGs absolute paths in HTML)
  // e.g. src="/Users/sakai/VIET_Working/.../pages/images/tpl123.png"
  app.use((req, res, next) => {
    const PROJECT_MARKER = PROJECT_ROOT;
    if (req.path.startsWith(PROJECT_MARKER)) {
      const relPath = req.path.slice(PROJECT_MARKER.length);
      const filePath = path.join(PROJECT_ROOT, relPath);
      if (fs.existsSync(filePath) && fs.statSync(filePath).isFile()) {
        return res.sendFile(filePath);
      }
    }
    // Also handle absolute paths that start with /Users/ or /home/
    if (req.path.startsWith("/Users/") || req.path.startsWith("/home/")) {
      const filePath = req.path; // already an absolute path
      if (fs.existsSync(filePath) && fs.statSync(filePath).isFile()) {
        return res.sendFile(filePath);
      }
    }
    next();
  });
})();


// ── REST: Device list ────────────────────────────────────────────────
app.get("/api/devices", async (_req, res) => {
  try {
    const devices = await adb.listDevices();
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

// ── REST: Screenshot — capture device screen via ADB ─────────────────
app.post("/api/screenshot", async (req, res) => {
  const { serial } = req.body;
  if (!serial) return res.status(400).json({ error: "serial required" });

  const os   = require("os");
  const { execFile } = require("child_process");
  const { promisify } = require("util");
  const execFileAsync = promisify(execFile);
  const adbBin = ADB || "adb";

  // Temp file for pull-based screencap (avoids \r corruption on exec-out)
  const tmpOut = path.join(os.tmpdir(), `.adb_screen_${Date.now()}.png`);

  try {
    // 1. Capture on device
    await execFileAsync(adbBin, ["-s", serial, "shell", "screencap", "-p", "/sdcard/.tmp_screen.png"],
      { timeout: 10000 });

    // 2. Pull to local temp file
    await execFileAsync(adbBin, ["-s", serial, "pull", "/sdcard/.tmp_screen.png", tmpOut],
      { timeout: 15000, maxBuffer: 50 * 1024 * 1024 });

    // 3. Read & validate PNG magic bytes
    const pngBuf = fs.readFileSync(tmpOut);
    const PNG_MAGIC = Buffer.from([0x89, 0x50, 0x4e, 0x47]); // \x89PNG
    if (!pngBuf.slice(0, 4).equals(PNG_MAGIC)) {
      throw new Error(`ADB returned invalid PNG data (first bytes: ${pngBuf.slice(0,4).toString('hex')})`);
    }

    // 4. Clean up device temp file (don't await — best-effort)
    execFileAsync(adbBin, ["-s", serial, "shell", "rm", "/sdcard/.tmp_screen.png"]).catch(() => {});

    res.json({ ok: true, image: pngBuf.toString("base64"), mimeType: "image/png" });
  } catch (err) {
    res.status(500).json({ error: err.message });
  } finally {
    // Clean up local temp file
    try { fs.unlinkSync(tmpOut); } catch (_) {}
  }
});


// ── REST: Crop image — use Python/Pillow to crop & save ────────────
app.post("/api/crop-image", (req, res) => {
  const { imageBase64, x, y, width, height, filename, savePath } = req.body;
  if (!imageBase64 || width == null || height == null || !filename) {
    return res.status(400).json({ error: "imageBase64, x, y, width, height, filename required" });
  }

  const targetDir = path.join(PROJECT_ROOT, savePath || "core/pages/images");
  fs.mkdirSync(targetDir, { recursive: true });

  const outFile = path.join(targetDir, filename.endsWith(".png") ? filename : `${filename}.png`);

  // Write base64 PNG to temp input file (avoids shell injection via -c)
  const tmpInput  = path.join(PROJECT_ROOT, ".tmp_screenshot.png");
  const tmpScript = path.join(PROJECT_ROOT, ".tmp_crop.py");

  fs.writeFileSync(tmpInput, Buffer.from(imageBase64, "base64"));

  // Build a self-contained Python script file — no shell quoting issues
  const inPath  = tmpInput.replace(/\\/g, "/");
  const outPath = outFile.replace(/\\/g, "/");
  const pyCode  = [
    "from PIL import Image",
    `img = Image.open(${JSON.stringify(inPath)})`,
    `cropped = img.crop((${x}, ${y}, ${x + width}, ${y + height}))`,
    `cropped.save(${JSON.stringify(outPath)})`,
    `print('OK')`,
  ].join("\n");

  fs.writeFileSync(tmpScript, pyCode, "utf-8");

  const { execFile } = require("child_process");
  execFile(PYTHON, [tmpScript], { cwd: PROJECT_ROOT, timeout: 15000 }, (err, _stdout, stderr) => {
    // Always clean up temp files
    try { fs.unlinkSync(tmpInput);  } catch (_) {}
    try { fs.unlinkSync(tmpScript); } catch (_) {}

    if (err) {
      return res.status(500).json({ error: (stderr || err.message).trim() });
    }
    // Return the relative path for the user
    const relPath = path.relative(PROJECT_ROOT, outFile);
    res.json({ ok: true, path: relPath, absolutePath: outFile });
  });
});

// ── REST: File tree ──────────────────────────────────────────────────
function buildTree(dirPath, basePath) {
  const entries = fs.readdirSync(dirPath, { withFileTypes: true });
  return entries
    .filter(
      (e) =>
        !e.name.startsWith(".") &&
        e.name !== "node_modules" &&
        e.name !== "__pycache__" &&
        e.name !== "configs"
    )
    .sort((a, b) => {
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
    const coreDir = path.join(PROJECT_ROOT, "core");
    const tree = buildTree(coreDir, PROJECT_ROOT);
    res.json({
      tree: [{ name: "core", path: "core", type: "directory", children: tree }],
    });
  } catch (err) {
    res.status(500).json({ error: err.message });
  }
});

// ── REST: Read file ──────────────────────────────────────────────────
app.get("/api/file", (req, res) => {
  const filePath = req.query.path;
  if (!filePath) return res.status(400).json({ error: "path required" });

  const absolute = path.join(PROJECT_ROOT, filePath);
  if (!absolute.startsWith(PROJECT_ROOT))
    return res.status(403).json({ error: "forbidden" });
  if (!fs.existsSync(absolute))
    return res.status(404).json({ error: "not found" });

  // Detect image files → return base64 instead of text
  const ext = path.extname(filePath).toLowerCase();
  const imageMimes = {
    '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg',
    '.gif': 'image/gif', '.webp': 'image/webp', '.svg': 'image/svg+xml',
    '.bmp': 'image/bmp', '.ico': 'image/x-icon',
  };
  if (imageMimes[ext]) {
    const buf = fs.readFileSync(absolute);
    return res.json({
      path: filePath, type: 'image',
      mime: imageMimes[ext],
      base64: buf.toString('base64'),
    });
  }

  try {
    const content = fs.readFileSync(absolute, "utf-8");
    res.json({ path: filePath, type: 'text', content });
  } catch (err) {
    // Binary but not recognised image — return placeholder
    res.json({ path: filePath, type: 'text', content: `# Binary file: ${filePath}\n# Cannot display.` });
  }
});


// ── REST: Save file ──────────────────────────────────────────────────
app.put("/api/file", (req, res) => {
  const { path: filePath, content } = req.body;
  if (!filePath) return res.status(400).json({ error: "path required" });
  if (content === undefined) return res.status(400).json({ error: "content required" });

  const absolute = path.join(PROJECT_ROOT, filePath);
  if (!absolute.startsWith(PROJECT_ROOT))
    return res.status(403).json({ error: "forbidden" });

  try {
    fs.writeFileSync(absolute, content, "utf-8");
    res.json({ ok: true, path: filePath });
  } catch (err) {
    res.status(500).json({ error: err.message });
  }
});

// ── REST: ws-scrcpy config ──────────────────────────────────────────
app.get("/api/scrcpy-url", (_req, res) => {
  res.json({
    url: `http://localhost:${SCRCPY_PORT}`,
    wsUrl: `ws://localhost:${SCRCPY_PORT}`,
    port: parseInt(SCRCPY_PORT),
  });
});

// ── REST: Terminal — run shell command with cwd tracking ─────────────
app.post("/api/terminal", (req, res) => {
  const { command, cwd: reqCwd } = req.body || {};
  if (!command) return res.status(400).json({ error: "command required" });

  // Resolve working directory (relative to PROJECT_ROOT)
  let workDir = PROJECT_ROOT;
  if (reqCwd) {
    const candidate = path.isAbsolute(reqCwd)
      ? reqCwd
      : path.join(PROJECT_ROOT, reqCwd);
    if (fs.existsSync(candidate)) workDir = candidate;
  }

  // Wrap command to capture updated cwd after execution
  const wrapped = `${command}; echo "\\x00CWD\\x00$(pwd)"`;

  exec(
    wrapped,
    { cwd: workDir, timeout: 30000, env: process.env, shell: "/bin/bash" },
    (err, stdout, stderr) => {
      // Extract new cwd
      const cwdMatch = stdout.match(/\x00CWD\x00(.+)/);
      const newCwd = cwdMatch ? cwdMatch[1].trim() : workDir;
      const cleanStdout = stdout.replace(/\x00CWD\x00.+/, "").trimEnd();

      res.json({
        ok: !err,
        stdout: cleanStdout,
        stderr: stderr?.trim() || "",
        error: err ? err.message : undefined,
        cwd: newCwd,
      });
    }
  );
});

// ── REST: Run Tests — SSE streaming ─────────────────────────────────
app.get("/api/run-tests", (req, res) => {
  const script = req.query.script || "core/runner.py";
  const mode = req.query.mode || "all";           // "all" | "pipeline"
  const pipelines = req.query.pipelines || "";     // comma-separated pipeline IDs

  res.setHeader("Content-Type", "text/event-stream");
  res.setHeader("Cache-Control", "no-cache");
  res.setHeader("Connection", "keep-alive");
  res.setHeader("Access-Control-Allow-Origin", "*");
  res.flushHeaders();

  const send = (type, data) => {
    try {
      res.write(`data: ${JSON.stringify({ type, data })}\n\n`);
    } catch (_) {}
  };

  // Resolve absolute script path
  const scriptAbs = path.isAbsolute(script)
    ? script
    : path.join(PROJECT_ROOT, script);

  // Build args
  const args = [scriptAbs];
  if (mode === "pipeline" && pipelines) {
    args.push("--mode", "pipeline", "--pipelines", pipelines);
  }

  const modeLabel = mode === "pipeline" ? `Pipeline [${pipelines}]` : "All Tests";
  send("start", `▶ Running: ${PYTHON} ${script} (${modeLabel})`);
  send("start", `   Working dir: ${PROJECT_ROOT}`);
  send("start", "─────────────────────────────────────────");

  const child = spawn(PYTHON, args, {
    cwd: PROJECT_ROOT,
    env: { ...process.env, PYTHONUNBUFFERED: "1" },
  });

  child.stdout.on("data", (d) => {
    d.toString().split("\n").forEach((line) => {
      if (line !== "") send("stdout", line);
    });
  });

  child.stderr.on("data", (d) => {
    d.toString().split("\n").forEach((line) => {
      if (line !== "") send("stderr", line);
    });
  });

  child.on("close", (code) => {
    send("exit", `─────────────────────────────────────────`);
    send(
      "exit",
      `${code === 0 ? "✅" : "❌"} Process exited with code ${code}`
    );
    res.end();
  });

  child.on("error", (err) => {
    send("error", `✖ Failed to start: ${err.message}`);
    res.end();
  });

  req.on("close", () => {
    try {
      child.kill("SIGTERM");
    } catch (_) {}
  });
});

// ── REST: Reports listing ────────────────────────────────────────────
app.get("/api/reports", (_req, res) => {
  try {
    const reportsDir = path.join(PROJECT_ROOT, "core", "reports");
    if (!fs.existsSync(reportsDir)) return res.json({ dates: [] });

    const dates = fs
      .readdirSync(reportsDir, { withFileTypes: true })
      .filter((e) => e.isDirectory() && !e.name.startsWith("."))
      .sort((a, b) => b.name.localeCompare(a.name)) // newest first
      .map((dateEntry) => {
        const datePath = path.join(reportsDir, dateEntry.name);
        const times = fs
          .readdirSync(datePath, { withFileTypes: true })
          .filter((e) => e.isDirectory())
          .sort((a, b) => b.name.localeCompare(a.name)) // newest first
          .map((timeEntry) => {
            const timePath = path.join(datePath, timeEntry.name);

            // 1. Look for summary.html directly in the time folder
            let summaryAbs = null;
            const directSummary = path.join(timePath, "summary.html");
            if (fs.existsSync(directSummary)) {
              summaryAbs = directSummary;
            } else {
              // 2. Look inside device subfolders for summary.html
              try {
                const subs = fs.readdirSync(timePath, { withFileTypes: true })
                  .filter((e) => e.isDirectory());
                for (const sub of subs) {
                  const candidate = path.join(timePath, sub.name, "summary.html");
                  if (fs.existsSync(candidate)) { summaryAbs = candidate; break; }
                }
                // 3. Fallback: any .html file recursively
                if (!summaryAbs) {
                  const findHtml = (dir) => {
                    for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
                      const fp = path.join(dir, e.name);
                      if (e.isDirectory()) { const r = findHtml(fp); if (r) return r; }
                      else if (e.name.endsWith(".html")) return fp;
                    }
                    return null;
                  };
                  summaryAbs = findHtml(timePath);
                }
              } catch (_) {}
            }

            const summaryUrl = summaryAbs
              ? "/reports/" +
                path.relative(reportsDir, summaryAbs).replace(/\\/g, "/")
              : null;

            // Collect all HTML report files (for detail listing)
            const reportFiles = [];
            try {
              const subs = fs.readdirSync(timePath, { withFileTypes: true })
                .filter((e) => e.isDirectory());
              for (const sub of subs) {
                const subPath = path.join(timePath, sub.name);
                fs.readdirSync(subPath)
                  .filter((f) => f.endsWith(".html"))
                  .forEach((f) => {
                    reportFiles.push({
                      name: f,
                      device: sub.name,
                      url: `/reports/${dateEntry.name}/${timeEntry.name}/${sub.name}/${f}`,
                    });
                  });
              }
            } catch (_) {}

            return {
              name: timeEntry.name,
              path: `core/reports/${dateEntry.name}/${timeEntry.name}`,
              summaryUrl,
              // Relative path from PROJECT_ROOT to the summary HTML file
              summaryPath: summaryAbs
                ? path.relative(PROJECT_ROOT, summaryAbs).replace(/\\/g, '/')
                : null,
              reportFiles,
              status: "unknown",
            };
          });

        return { name: dateEntry.name, times };
      });

    res.json({ dates });
  } catch (err) {
    res.status(500).json({ error: err.message });
  }
});

// ── REST: Report HTML with injected <base> tag ────────────────────────
// Airtest HTML reports use relative paths for images/CSS.
// Injecting <base href> lets the browser resolve them correctly regardless
// of which URL the iframe is loaded from.
app.get('/api/report-html', (req, res) => {
  if (!req.query.path) return res.status(400).send('Missing path parameter');
  const filePath = path.resolve(PROJECT_ROOT, req.query.path);
  // Security: must stay inside PROJECT_ROOT
  if (!filePath.startsWith(PROJECT_ROOT + path.sep) && filePath !== PROJECT_ROOT) {
    return res.status(403).send('Forbidden');
  }
  try {
    let html = fs.readFileSync(filePath, 'utf-8');
    const dir = path.dirname(req.query.path).replace(/\\/g, '/');
    html = serveReportHtml(html, `/${dir}/`);
    res.setHeader('Content-Type', 'text/html; charset=utf-8');
    res.send(html);
  } catch (e) {
    res.status(404).send('Not found: ' + e.message);
  }
});

// ── REST: Log listing ────────────────────────────────────────────────
// Structure: core/logs/{date}/{time}/{device}/log.txt
app.get("/api/logs", (_req, res) => {
  try {
    const logsDir = path.join(PROJECT_ROOT, "core", "logs");
    if (!fs.existsSync(logsDir)) return res.json({ dates: [] });

    const dates = fs
      .readdirSync(logsDir, { withFileTypes: true })
      .filter((e) => e.isDirectory() && !e.name.startsWith("."))
      .sort((a, b) => b.name.localeCompare(a.name))
      .map((dateEntry) => {
        const datePath = path.join(logsDir, dateEntry.name);
        const times = fs
          .readdirSync(datePath, { withFileTypes: true })
          .filter((e) => e.isDirectory())
          .sort((a, b) => b.name.localeCompare(a.name))
          .map((timeEntry) => {
            const timePath = path.join(datePath, timeEntry.name);

            // Collect device folders and their log.txt + images
            const devices = [];
            try {
              fs.readdirSync(timePath, { withFileTypes: true })
                .filter((e) => e.isDirectory())
                .forEach((devEntry) => {
                  const devPath = path.join(timePath, devEntry.name);
                  const logFile = path.join(devPath, "log.txt");
                  const hasLog = fs.existsSync(logFile);
                  const images = [];
                  try {
                    fs.readdirSync(devPath)
                      .filter((f) => /\.(png|jpg|jpeg|gif|webp)$/i.test(f))
                      .forEach((img) => images.push(`/logs/${dateEntry.name}/${timeEntry.name}/${devEntry.name}/${img}`));
                  } catch (_) {}
                  devices.push({
                    device: devEntry.name,
                    logPath: hasLog ? `core/logs/${dateEntry.name}/${timeEntry.name}/${devEntry.name}/log.txt` : null,
                    images,
                  });
                });
            } catch (_) {}

            return {
              name: timeEntry.name,
              devices,
            };
          });

        return { name: dateEntry.name, times };
      });

    res.json({ dates });
  } catch (err) {
    res.status(500).json({ error: err.message });
  }
});

// Log file content (plain text)
app.get("/api/log-content", (req, res) => {
  const filePath = req.query.path;
  if (!filePath) return res.status(400).json({ error: "path required" });
  const absolute = path.join(PROJECT_ROOT, filePath);
  if (!absolute.startsWith(PROJECT_ROOT))
    return res.status(403).json({ error: "forbidden" });
  if (!fs.existsSync(absolute))
    return res.status(404).json({ error: "not found" });
  const content = fs.readFileSync(absolute, "utf-8");
  res.json({ content });
});

// Static serve core/logs (images, txt, etc.)
app.use("/logs", express.static(path.join(PROJECT_ROOT, "core", "logs")));


// ── REST: Config ─────────────────────────────────────────────────────
const CONFIG_PATH = path.join(PROJECT_ROOT, "ide", "config.json");

const DEFAULT_CONFIG = {
  selected_devices: [],
  selected_scripts: [],
  app_package: "",
  log_path: "core/logs",
  report_path: "core/reports",
  image_save_path: "core/pages/images",
  pipelines: [],
};

function loadConfig() {
  if (!fs.existsSync(CONFIG_PATH)) {
    fs.writeFileSync(CONFIG_PATH, JSON.stringify(DEFAULT_CONFIG, null, 2), "utf-8");
    return { ...DEFAULT_CONFIG };
  }
  try {
    return JSON.parse(fs.readFileSync(CONFIG_PATH, "utf-8"));
  } catch {
    return { ...DEFAULT_CONFIG };
  }
}

app.get("/api/config", (_req, res) => {
  try {
    const cfg = loadConfig();
    const testsDir = path.join(PROJECT_ROOT, "core", "tests");
    if (fs.existsSync(testsDir)) {
      cfg.test_scripts = fs
        .readdirSync(testsDir)
        .filter((f) => f.endsWith(".py") && f !== "__init__.py")
        .sort()
        .map((f) => `core/tests/${f}`);
    } else {
      cfg.test_scripts = [];
    }
    res.json(cfg);
  } catch (err) {
    res.status(500).json({ error: err.message });
  }
});

app.put("/api/config", express.json(), (req, res) => {
  try {
    const current = loadConfig();
    const updated = { ...current, ...req.body };
    fs.writeFileSync(CONFIG_PATH, JSON.stringify(updated, null, 2), "utf-8");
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
