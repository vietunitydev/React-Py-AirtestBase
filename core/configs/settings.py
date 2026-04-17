"""
Dynamic settings — reads live values from ide/config.json so that
changes made in the IDE Config UI are immediately picked up by the runner.
"""
import json
import os
import re

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
IDE_CONFIG_PATH = os.path.join(PROJECT_ROOT, "ide", "config.json")

# ---------------------------------------------------------------------------
# Load ide/config.json (graceful fallback to defaults)
# ---------------------------------------------------------------------------
def _load_ide_config() -> dict:
    try:
        with open(IDE_CONFIG_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}

_cfg = _load_ide_config()

# ---------------------------------------------------------------------------
# Device URI helpers
# ---------------------------------------------------------------------------
_IP_PORT_RE = re.compile(r"^(\d{1,3}(?:\.\d{1,3}){3}):(\d+)$")

def _to_airtest_uri(raw: str) -> str:
    """
    Convert any device string to a valid Airtest android:// URI.

    Accepted input formats:
      • android://127.0.0.1:5037/SERIAL        → returned as-is
      • 192.168.1.1:5555                         → android://127.0.0.1:5037/192.168.1.1:5555
      • SERIAL                                   → android://127.0.0.1:5037/SERIAL
    """
    raw = raw.strip()
    if raw.startswith("android://"):
        return raw
    # IP:PORT — use ADB default port 5037 on localhost, target is the IP:PORT
    m = _IP_PORT_RE.match(raw)
    if m:
        return f"android://127.0.0.1:5037/{raw}"
    # Plain serial
    return f"android://127.0.0.1:5037/{raw}"


def _extract_adb_target(uri: str) -> str:
    """Return the part after the last slash (serial or IP:PORT for adb connect)."""
    return uri.split("/")[-1]


# ---------------------------------------------------------------------------
# Device configuration — from config.json > fallback hardcoded
# ---------------------------------------------------------------------------
_raw_devices = _cfg.get("selected_devices") or ["android://127.0.0.1:5037/RFCTA13VXXT"]
DEVICE_URIS: list[str] = [_to_airtest_uri(d) for d in _raw_devices]

# ---------------------------------------------------------------------------
# Test scripts — from config.json > fallback
# ---------------------------------------------------------------------------
TEST_SCRIPTS: list[str] = (
    _cfg.get("selected_scripts")
    or _cfg.get("test_scripts")
    or ["core/tests/test_login.py"]
)

# ---------------------------------------------------------------------------
# App under test
# ---------------------------------------------------------------------------
TEST_APP_PACKAGE: str = _cfg.get("app_package") or "com.aiavatar.nemrecall"
TEST_APP_ACTIVITY = None

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
_log_rel  = _cfg.get("log_path",    "core/logs")
_rep_rel  = _cfg.get("report_path", "core/reports")
LOG_DIR    = os.path.join(PROJECT_ROOT, _log_rel)
REPORT_DIR = os.path.join(PROJECT_ROOT, _rep_rel)

# ---------------------------------------------------------------------------
# Image matching
# ---------------------------------------------------------------------------
DEFAULT_THRESHOLD = 0.8
TIMEOUT = 20

# ---------------------------------------------------------------------------
# Scheduler and execution controls
# ---------------------------------------------------------------------------
DEVICE_QUEUE_POLL_INTERVAL_SECONDS = 2
MAX_TEST_DURATION = 900
MAX_RETRIES = 2

# ---------------------------------------------------------------------------
# App isolation between test scripts
# ---------------------------------------------------------------------------
APP_RESTART_WAIT_SECONDS = 2

# ---------------------------------------------------------------------------
# Shared UI interaction constants
# ---------------------------------------------------------------------------
CLEAR_TEXT_KEYEVENT_COUNT = 15
CLEAR_INPUT_PRE_TYPE_DELAY_SECONDS = 0.5


# ---------------------------------------------------------------------------
# Pipeline helpers — load from config.json on demand
# ---------------------------------------------------------------------------
def load_pipelines(pipeline_ids: list[str] | None = None) -> list[dict]:
    """
    Load pipeline definitions from ide/config.json.
    Each pipeline: { id, name, scripts: [...paths], device: "serial" | "" }

    If pipeline_ids is given, filters to only those IDs.
    """
    cfg = _load_ide_config()
    all_pipes = cfg.get("pipelines") or []
    if pipeline_ids:
        return [p for p in all_pipes if p.get("id") in pipeline_ids]
    return all_pipes


def reload_config():
    """Reload configuration from ide/config.json (call at runner start)."""
    global _cfg, DEVICE_URIS, TEST_SCRIPTS, TEST_APP_PACKAGE, LOG_DIR, REPORT_DIR
    _cfg = _load_ide_config()
    _raw = _cfg.get("selected_devices") or ["android://127.0.0.1:5037/RFCTA13VXXT"]
    DEVICE_URIS = [_to_airtest_uri(d) for d in _raw]
    TEST_SCRIPTS = (
        _cfg.get("selected_scripts")
        or _cfg.get("test_scripts")
        or ["core/tests/test_login.py"]
    )
    TEST_APP_PACKAGE = _cfg.get("app_package") or "com.aiavatar.nemrecall"
    _log_rel = _cfg.get("log_path", "core/logs")
    _rep_rel = _cfg.get("report_path", "core/reports")
    LOG_DIR = os.path.join(PROJECT_ROOT, _log_rel)
    REPORT_DIR = os.path.join(PROJECT_ROOT, _rep_rel)
