import pyautogui
import subprocess
import time

def test_app_launch():
    """Launch the FMS application and confirm window title appears."""
    process = subprocess.Popen(["python", "main.py"])
    time.sleep(5)  # wait for window to open

    # Fetch windows with the app title
    windows = pyautogui.getWindowsWithTitle("FitPro Management System")
    assert len(windows) > 0  # window should be visible

    # Close window after verification
    windows[0].close()
    process.terminate()
