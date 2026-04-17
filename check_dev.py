import os
import datetime
import sys

# Add project root to path for core.* imports
ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from airtest.core.api import connect_device, snapshot
from core.configs.settings import PROJECT_ROOT, DEVICE_URIS


def _get_snapshot_folder() -> str:
    """Tạo folder logs/check-ready/YYYY-MM-DD/Run_X và trả về path."""
    base_dir = os.path.join(PROJECT_ROOT, "logs", "check-ready")
    today_str = datetime.datetime.now().strftime("%Y-%m-%d")
    today_dir = os.path.join(base_dir, today_str)
    os.makedirs(today_dir, exist_ok=True)

    existing_runs = [d for d in os.listdir(today_dir) if os.path.isdir(os.path.join(today_dir, d))]
    run_folder = os.path.join(today_dir, f"Run_{len(existing_runs) + 1}")
    os.makedirs(run_folder, exist_ok=True)
    return run_folder


def run_health_check() -> None:
    """Kết nối từng device trong DEVICE_URIS, lấy display info và chụp screenshot."""
    print(f"🔍 STARTING HEALTH CHECK FOR {len(DEVICE_URIS)} DEVICES...")

    save_folder = _get_snapshot_folder()
    print(f"📁 Snapshot save folder: {save_folder}\n")

    success_count = 0
    fail_count = 0

    for uri in DEVICE_URIS:
        device_name = uri.split("/")[-1].replace(":", "_")
        print(f"Pinging device: [{device_name}]...")

        try:
            dev = connect_device(uri)
            info = dev.get_display_info()
            print(f"  => OK! Display: {info['width']}x{info['height']}")

            img_path = os.path.join(save_folder, f"{device_name}.png")
            snapshot(filename=img_path, msg=f"Health check for device {device_name}")
            print(f"  => Snapshot saved at: {img_path}")
            success_count += 1

        except Exception as e:
            print(f"  => ❌ CONNECTION ERROR: {e}")
            fail_count += 1

        print("-" * 40)

    print(f"\n📊 HEALTH CHECK SUMMARY:")
    print(f"✅ Ready: {success_count} devices")
    print(f"❌ Offline/Error: {fail_count} devices")


if __name__ == "__main__":
    run_health_check()