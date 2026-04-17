/**
 * ADB Bridge — executes ADB commands against connected devices.
 *
 * Provides:
 *   - listDevices()      → [{ serial, status }]
 *   - tap(serial, x, y)  → sends input tap via adb shell
 *   - swipe(serial, x1, y1, x2, y2, durationMs)
 *   - keyevent(serial, keycode)
 *   - getScreenSize(serial) → { width, height }
 */
const { execFile } = require("child_process");
const { promisify } = require("util");

const fs = require("fs");
const os = require("os");

const execFileAsync = promisify(execFile);

// Thử tự động tìm adb nếu không có trong PATH
let ADB = process.env.ADB_PATH || "adb";
if (ADB === "adb") {
  const macPath = require("path").join(os.homedir(), "Library/Android/sdk/platform-tools/adb");
  if (fs.existsSync(macPath)) {
    ADB = macPath;
  }
}

/**
 * List connected ADB devices.
 * @returns {Promise<Array<{serial: string, status: string}>>}
 */
async function listDevices() {
  const { stdout } = await execFileAsync(ADB, ["devices"]);
  const lines = stdout.trim().split("\n").slice(1); // skip header
  return lines
    .map((line) => {
      const parts = line.trim().split(/\s+/);
      if (parts.length >= 2) {
        return { serial: parts[0], status: parts[1] };
      }
      return null;
    })
    .filter((d) => d && d.status === "device");
}

/**
 * Send touch tap to device.
 */
async function tap(serial, x, y) {
  const rx = Math.round(x);
  const ry = Math.round(y);
  console.log(`[ADB] tap ${serial} → (${rx}, ${ry})`);
  return execFileAsync(ADB, ["-s", serial, "shell", "input", "tap", String(rx), String(ry)]);
}

/**
 * Send swipe gesture to device.
 */
async function swipe(serial, x1, y1, x2, y2, durationMs = 300) {
  console.log(`[ADB] swipe ${serial} → (${x1},${y1})→(${x2},${y2}) ${durationMs}ms`);
  return execFileAsync(ADB, [
    "-s", serial, "shell", "input", "swipe",
    String(Math.round(x1)), String(Math.round(y1)),
    String(Math.round(x2)), String(Math.round(y2)),
    String(durationMs),
  ]);
}

/**
 * Send key event to device.
 */
async function keyevent(serial, keycode) {
  console.log(`[ADB] keyevent ${serial} → ${keycode}`);
  return execFileAsync(ADB, ["-s", serial, "shell", "input", "keyevent", String(keycode)]);
}

/**
 * Get device screen resolution.
 * @returns {Promise<{width: number, height: number}>}
 */
async function getScreenSize(serial) {
  const { stdout } = await execFileAsync(ADB, ["-s", serial, "shell", "wm", "size"]);
  // Output: "Physical size: 1080x2400"
  const match = stdout.match(/(\d+)x(\d+)/);
  if (!match) throw new Error(`Cannot parse screen size for ${serial}: ${stdout}`);
  return { width: parseInt(match[1], 10), height: parseInt(match[2], 10) };
}

module.exports = { listDevices, tap, swipe, keyevent, getScreenSize };
