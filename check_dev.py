import os
import datetime
from airtest.core.api import *

# 1. Simulate importing DEVICES from your config file
# In practice, you will use: from configs.settings import PROJECT_ROOT, DEVICES
# Declared here temporarily for illustration:
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
DEVICES = [
    "android://127.0.0.1:5037/192.168.99.71:44087",
    "android://127.0.0.1:5037/192.168.99.74:41885",  # Add other devices here
]

def get_snapshot_folder():
    """
    Automatically creates a folder with the format: logs/check-ready/YYYY-MM-DD/Run_X
    """
    base_dir = os.path.join(PROJECT_ROOT, "logs", "check-ready")
    
    # Get the current date
    today_str = datetime.datetime.now().strftime("%Y-%m-%d")
    today_dir = os.path.join(base_dir, today_str)
    
    # Create the root folder for today if it doesn't exist
    if not os.path.exists(today_dir):
        os.makedirs(today_dir)
    
    # Count existing runs today to increment the sequence (Run_1, Run_2...)
    existing_runs = [d for d in os.listdir(today_dir) if os.path.isdir(os.path.join(today_dir, d))]
    next_run_number = len(existing_runs) + 1
    
    # Final destination folder
    run_folder = os.path.join(today_dir, f"Run_{next_run_number}")
    os.makedirs(run_folder)
    
    return run_folder

def run_health_check():
    print(f"🔍 STARTING HEALTH CHECK FOR {len(DEVICES)} DEVICES...")
    
    # Create a folder to save snapshots for this run
    save_folder = get_snapshot_folder()
    print(f"📁 Snapshot save folder: {save_folder}\n")
    
    success_count = 0
    fail_count = 0

    # 2. Iterate through and check each device
    for uri in DEVICES:
        # Extract device ID/IP for the image filename (e.g., '10.20.21.185_46207')
        device_name = uri.split("/")[-1].replace(":", "_")
        
        print(f"Pinging device: [{device_name}]...")
        
        try:
            # Attempt to connect
            dev = connect_device(uri)
            
            # If successful, retrieve display info to confirm it's responsive
            info = dev.get_display_info()
            print(f"  => OK! Display: {info['width']}x{info['height']}")
            
            # Configure the snapshot file path
            img_path = os.path.join(save_folder, f"{device_name}.png")
            
            # Take a snapshot and save it to the custom directory
            snapshot(filename=img_path, msg=f"Health check for device {device_name}")
            print(f"  => Snapshot saved at: {img_path}")
            
            success_count += 1
            
        except Exception as e:
            # Handle offline or disconnected devices without crashing the loop
            print(f"  => ❌ CONNECTION ERROR: {e}")
            fail_count += 1
            
        print("-" * 40)

    # 3. Final Summary
    print(f"\n📊 HEALTH CHECK SUMMARY:")
    print(f"✅ Ready: {success_count} devices")
    print(f"❌ Offline/Error: {fail_count} devices")

if __name__ == "__main__":
    run_health_check()