# main.py

import sys
import os
import ctypes
from tkinter import messagebox, Tk
from gui.main_window import MainWindow
from logic.logger import setup_logging
from assets.icon_base64 import APP_ICON_BASE64
import base64
import io
from PIL import Image, ImageTk

# Setup logging for the entire application
logger = setup_logging()

def is_admin():
    """
    Checks if the script is running with administrator privileges on Windows.
    Returns True if running as admin, False otherwise.
    """
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except:
        return False

def run_as_admin_relaunch():
    """
    Relaunches the current script with administrator privileges.
    This function is Windows-specific.
    """
    if sys.platform == "win32":
        try:
            script = os.path.abspath(sys.argv[0])
            params = ' '.join([f'"{arg}"' for arg in sys.argv[1:]])
            ctypes.windll.shell32.ShellExecuteW(
                None, "runas", sys.executable, script, params, 1
            )
        except Exception as e:
            messagebox.showerror("Error", f"Failed to relaunch as administrator: {e}")
        sys.exit(0) # Exit the current non-admin process
    else:
        messagebox.showwarning("Warning", "Administrator re-launch is only supported on Windows.")

def main():
    """
    Main function to initialize and run the application.
    Checks for administrator privileges and relaunches if necessary.
    """
    logger.info("Application started.")

    # Check for administrator privileges on Windows
    if sys.platform == "win32" and not is_admin():
        logger.warning("Application not running with administrator privileges. Attempting to relaunch.")
        messagebox.showinfo("Privileges Required",
                            "This application requires administrator privileges to enable/disable the webcam system-wide. "
                            "It will now attempt to relaunch with elevated permissions.")
        run_as_admin_relaunch()
        # The script will exit here if relaunch is successful
        # If relaunch fails, the error message is shown by run_as_admin_relaunch and then it exits.
    else:
        if sys.platform == "win32":
            logger.info("Application running with administrator privileges.")
        else:
            logger.info("Running on non-Windows platform, admin check skipped.")

    # Initialize the main Tkinter window
    root = Tk()

    # Set application icon from base64 string
    try:
        icon_data = base64.b64decode(APP_ICON_BASE64)
        icon_image = Image.open(io.BytesIO(icon_data))
        # Resize if necessary, Tkinter PhotoImage might have size limitations directly
        # For simplicity, we'll use it directly, assuming it's suitable.
        # If issues arise, consider resizing icon_image to a small size like (32,32)
        photo = ImageTk.PhotoImage(icon_image)
        root.wm_iconphoto(True, photo)
        logger.info("Application icon set successfully.")
    except Exception as e:
        logger.error(f"Failed to set application icon: {e}")
        messagebox.showwarning("Icon Error", "Could not load application icon.")

    app = MainWindow(root)
    root.mainloop()
    logger.info("Application closed.")

if __name__ == "__main__":
    main()