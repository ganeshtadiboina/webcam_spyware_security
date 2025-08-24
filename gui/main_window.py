# gui/main_window.py

import tkinter as tk
from tkinter import messagebox, simpledialog, Toplevel, Label, Entry, Button, END, scrolledtext
from logic.camera_control import CameraControl
from logic.password_manager import PasswordManager
from logic.logger import setup_logging, get_logs_content # Import get_logs_content
import os
import sys
import ctypes
import base64
from PIL import Image, ImageTk
import io

# Import the base64 encoded icon
from assets.icon_base64 import APP_ICON_BASE64

logger = setup_logging()

class MainWindow:
    def __init__(self, master):
        """
        Initializes the main application window.

        Args:
            master (tk.Tk): The root Tkinter window.
        """
        self.master = master
        master.title("WebCam Spyware Security")
        master.geometry("500x350")
        master.resizable(False, False) # Make window non-resizable
        master.configure(bg="#2E3440") # Dark background for the main window

        # Center the window on the screen
        self.center_window()

        self.camera_control = CameraControl()
        self.password_manager = PasswordManager()

        # Set the application icon
        self.set_app_icon(master)

        # Check if running as admin (relevant for enabling/disabling)
        self.is_admin_mode = self.check_admin_status()

        # Initialize password (will prompt if not set)
        self.init_password()

        self.create_widgets()
        self.update_camera_status_label()

    def set_app_icon(self, master):
        """
        Sets the application icon from a base64 string.
        """
        try:
            # Decode the base64 string to bytes
            icon_data = base64.b64decode(APP_ICON_BASE64)
            # Use PIL to open the image data
            pil_image = Image.open(io.BytesIO(icon_data))
            # Resize the image for a good icon size (e.g., 64x64 or 32x32)
            pil_image = pil_image.resize((64, 64), Image.Resampling.LANCZOS)
            # Convert PIL Image to PhotoImage
            self.tk_icon = ImageTk.PhotoImage(pil_image)
            # Set the window icon
            master.iconphoto(True, self.tk_icon)
            logger.info("Application icon set successfully.")
        except Exception as e:
            logger.error(f"Failed to set application icon: {e}")
            messagebox.showwarning("Icon Error", "Could not load application icon.")


    def center_window(self):
        """Centers the Tkinter window on the screen."""
        self.master.update_idletasks()
        width = self.master.winfo_width()
        height = self.master.winfo_height()
        x = (self.master.winfo_screenwidth() // 2) - (width // 2)
        y = (self.master.winfo_screenheight() // 2) - (height // 2)
        self.master.geometry(f'{width}x{height}+{x}+{y}')

    def check_admin_status(self):
        """
        Checks if the application is running with administrator privileges.
        Displays a warning if not.
        """
        if sys.platform == "win32":
            is_admin = ctypes.windll.shell32.IsUserAnAdmin()
            if not is_admin:
                messagebox.showwarning("Privileges",
                                       "This application is not running as administrator. "
                                       "Webcam enable/disable features will not work system-wide. "
                                       "Please run 'main.py' as Administrator.")
            return is_admin
        return True # Assume admin on non-Windows for this check's purpose

    def init_password(self):
        """
        Initializes the master password. If no password is set, prompts the user to set one.
        """
        if not self.password_manager.is_password_set():
            logger.info("No master password set. Prompting user to set one.")
            self.set_password()
        else:
            logger.info("Master password is already set.")

    def create_widgets(self):
        """
        Creates and arranges the widgets (buttons, labels) in the main window.
        """
        # Main Frame for better layout management and styling
        main_frame = tk.Frame(self.master, padx=30, pady=30, bg="#3B4252", bd=2, relief="groove")
        main_frame.pack(expand=True, fill='both', padx=20, pady=20)

        # Title Label
        title_label = tk.Label(main_frame, text="Webcam Control Center",
                               font=("Inter", 18, "bold"), fg="#ECEFF4", bg="#3B4252")
        title_label.pack(pady=15)

        # Camera Status Label
        self.status_label = tk.Label(main_frame, text="Camera Status: Unknown",
                                     font=("Inter", 14), fg="#D8DEE9", bg="#3B4252")
        self.status_label.pack(pady=10)

        # Button Frame for webcam control buttons
        button_frame_webcam = tk.Frame(main_frame, bg="#3B4252")
        button_frame_webcam.pack(pady=15)

        self.enable_button = tk.Button(button_frame_webcam, text="Enable Webcam", command=self.enable_webcam,
                                       font=("Inter", 11, "bold"), bg="#8FBCBB", fg="#2E3440", # Nordic color palette
                                       relief="raised", bd=3, padx=15, pady=8,
                                       activebackground="#88C0D0", activeforeground="white")
        self.enable_button.pack(side=tk.LEFT, padx=10)

        self.disable_button = tk.Button(button_frame_webcam, text="Disable Webcam", command=self.disable_webcam,
                                        font=("Inter", 11, "bold"), bg="#BF616A", fg="#ECEFF4", # Nordic color palette
                                        relief="raised", bd=3, padx=15, pady=8,
                                        activebackground="#D08770", activeforeground="white")
        self.disable_button.pack(side=tk.LEFT, padx=10)

        # Separator (visually improved)
        tk.Frame(main_frame, height=2, bd=1, relief=tk.FLAT, bg="#4C566A").pack(fill=tk.X, pady=15, padx=10)

        # Button Frame for other actions
        button_frame_actions = tk.Frame(main_frame, bg="#3B4252")
        button_frame_actions.pack(pady=10)

        self.set_password_button = tk.Button(button_frame_actions, text="Set Master Password", command=self.set_password,
                                             font=("Inter", 10), bg="#5E81AC", fg="white", # Nordic color palette
                                             relief="raised", bd=2, padx=10, pady=6,
                                             activebackground="#81A1C1", activeforeground="white")
        self.set_password_button.pack(side=tk.LEFT, padx=7)

        self.project_info_button = tk.Button(button_frame_actions, text="Project Info", command=self.show_project_info,
                                             font=("Inter", 10), bg="#EBCB8B", fg="#2E3440", # Nordic color palette
                                             relief="raised", bd=2, padx=10, pady=6,
                                             activebackground="#D08770", activeforeground="white")
        self.project_info_button.pack(side=tk.LEFT, padx=7)

        # New "View Logs" button
        self.view_logs_button = tk.Button(button_frame_actions, text="View Logs", command=self.show_logs,
                                          font=("Inter", 10), bg="#B48EAD", fg="#2E3440", # New Nordic color
                                          relief="raised", bd=2, padx=10, pady=6,
                                          activebackground="#D8DEE9", activeforeground="#2E3440")
        self.view_logs_button.pack(side=tk.LEFT, padx=7)


    def update_camera_status_label(self):
        """
        Updates the camera status label based on the current system-wide webcam status.
        """
        status = self.camera_control.get_system_webcam_status()
        if status == "enabled":
            self.status_label.config(text="Camera Status: Enabled ✅", fg="#A3BE8C") # Greenish-Nordic
        elif status == "disabled":
            self.status_label.config(text="Camera Status: Disabled 🚫", fg="#BF616A") # Reddish-Nordic
        else:
            self.status_label.config(text=f"Camera Status: {status} ❓", fg="#EBCB8B") # Yellowish-Nordic
        logger.info(f"Camera status label updated to: {status}")

    def enable_webcam(self):
        """
        Prompts for password, then enables the webcam system-wide if correct.
        """
        if not self.is_admin_mode:
            messagebox.showerror("Permission Denied", "Not running as administrator. Cannot enable webcam.")
            logger.warning("Attempted to enable webcam without admin privileges.")
            return

        if self.authenticate_password():
            if self.camera_control.enable_system_webcam():
                messagebox.showinfo("Success", "Webcam has been enabled system-wide.")
                logger.info("Webcam enabled by user.")
            else:
                messagebox.showerror("Error", "Failed to enable webcam. Check logs for details.")
                logger.error("Failed to enable webcam.")
            self.update_camera_status_label()

    def disable_webcam(self):
        """
        Prompts for password, then disables the webcam system-wide if correct.
        """
        if not self.is_admin_mode:
            messagebox.showerror("Permission Denied", "Not running as administrator. Cannot disable webcam.")
            logger.warning("Attempted to disable webcam without admin privileges.")
            return

        if self.authenticate_password():
            if self.camera_control.disable_system_webcam():
                messagebox.showinfo("Success", "Webcam has been disabled system-wide.")
                logger.info("Webcam disabled by user.")
            else:
                messagebox.showerror("Error", "Failed to disable webcam. Check logs for details.")
                logger.error("Failed to disable webcam.")
            self.update_camera_status_label()

    def set_password(self):
        """
        Prompts the user to set a new master password.
        """
        def set_new_password_action():
            new_pass = new_password_entry.get()
            confirm_pass = confirm_password_entry.get()

            if not new_pass or not confirm_pass:
                messagebox.showerror("Error", "Password fields cannot be empty.")
                return

            if new_pass != confirm_pass:
                messagebox.showerror("Error", "Passwords do not match.")
                return

            if self.password_manager.set_password(new_pass):
                messagebox.showinfo("Success", "Master password set successfully!")
                logger.info("Master password set/updated by user.")
                password_window.destroy()
            else:
                messagebox.showerror("Error", "Failed to set password.")
                logger.error("Failed to set master password.")

        password_window = Toplevel(self.master)
        password_window.title("Set Master Password")
        password_window.geometry("300x180")
        password_window.transient(self.master) # Make it modal
        password_window.grab_set() # Grab all events until window is destroyed
        password_window.resizable(False, False)
        password_window.configure(bg="#2E3440") # Dark background for the dialog

        Label(password_window, text="Enter New Password:", font=("Inter", 10, "bold"), fg="#ECEFF4", bg="#2E3440").pack(pady=5)
        new_password_entry = Entry(password_window, show="*", font=("Inter", 10), bg="#4C566A", fg="#ECEFF4", insertbackground="#ECEFF4", bd=2, relief="flat")
        new_password_entry.pack(pady=2, padx=10, fill=tk.X)

        Label(password_window, text="Confirm New Password:", font=("Inter", 10, "bold"), fg="#ECEFF4", bg="#2E3440").pack(pady=5)
        confirm_password_entry = Entry(password_window, show="*", font=("Inter", 10), bg="#4C566A", fg="#ECEFF4", insertbackground="#ECEFF4", bd=2, relief="flat")
        confirm_password_entry.pack(pady=2, padx=10, fill=tk.X)

        set_button = Button(password_window, text="Set Password", command=set_new_password_action,
                            font=("Inter", 10, "bold"), bg="#A3BE8C", fg="#2E3440",
                            relief="raised", bd=2, padx=10, pady=5,
                            activebackground="#B48EAD", activeforeground="white")
        set_button.pack(pady=10)

        password_window.lift() # Bring to front
        new_password_entry.focus_set() # Set focus to the first entry
        self.master.wait_window(password_window) # Wait for this window to close

    def authenticate_password(self):
        """
        Prompts the user for the master password and verifies it.

        Returns:
            bool: True if the password is correct, False otherwise.
        """
        def verify_password_action():
            entered_pass = password_entry.get()
            if self.password_manager.verify_password(entered_pass):
                self.auth_success = True
                password_window.destroy()
            else:
                messagebox.showerror("Authentication Failed", "Incorrect password.")
                logger.warning("Incorrect password entered for authentication.")
                password_entry.delete(0, END) # Clear the entry field
                self.auth_success = False

        self.auth_success = False
        password_window = Toplevel(self.master)
        password_window.title("Authentication Required")
        password_window.geometry("300x150")
        password_window.transient(self.master) # Make it modal
        password_window.grab_set() # Grab all events until window is destroyed
        password_window.resizable(False, False)
        password_window.configure(bg="#2E3440") # Dark background for the dialog

        Label(password_window, text="Enter Master Password:", font=("Inter", 10, "bold"), fg="#ECEFF4", bg="#2E3440").pack(pady=10)
        password_entry = Entry(password_window, show="*", font=("Inter", 10), bg="#4C566A", fg="#ECEFF4", insertbackground="#ECEFF4", bd=2, relief="flat")
        password_entry.pack(pady=5, padx=10, fill=tk.X)
        password_entry.bind("<Return>", lambda event=None: verify_password_action()) # Bind Enter key

        verify_button = Button(password_window, text="Verify", command=verify_password_action,
                               font=("Inter", 10, "bold"), bg="#5E81AC", fg="white",
                               relief="raised", bd=2, padx=10, pady=5,
                               activebackground="#81A1C1", activeforeground="white")
        verify_button.pack(pady=10)

        password_window.lift() # Bring to front
        password_window.focus_set() # Set focus to this window
        password_entry.focus_set() # Set focus to password entry

        self.master.wait_window(password_window) # Wait for this window to close
        return self.auth_success

    def show_project_info(self):
        """
        Displays a window with project information loaded from a text file.
        """
        try:
            current_dir = os.path.dirname(__file__)
            # Adjust path to go up to project root and then into assets
            info_file_path = os.path.join(current_dir, '..', 'assets', 'project_info.txt')
            with open(info_file_path, 'r', encoding='utf-8') as f:
                info_content = f.read()

            info_window = Toplevel(self.master)
            info_window.title("Project Information")
            info_window.geometry("500x400")
            info_window.transient(self.master)
            info_window.grab_set()
            info_window.resizable(False, False)
            info_window.configure(bg="#2E3440") # Dark background for the dialog

            text_area = tk.Text(info_window, wrap="word", font=("Inter", 10),
                                padx=10, pady=10, bg="#3B4252", fg="#D8DEE9",
                                selectbackground="#5E81AC", selectforeground="#ECEFF4",
                                bd=2, relief="flat")
            text_area.insert(tk.END, info_content)
            text_area.config(state=tk.DISABLED) # Make text read-only
            text_area.pack(expand=True, fill='both', padx=10, pady=10)

            close_button = Button(info_window, text="Close", command=info_window.destroy,
                                  font=("Inter", 10, "bold"), bg="#EBCB8B", fg="#2E3440",
                                  relief="raised", bd=2, padx=10, pady=5,
                                  activebackground="#D08770", activeforeground="white")
            close_button.pack(pady=10)

            logger.info("Project info displayed.")
            info_window.lift() # Bring to front
            self.master.wait_window(info_window)
        except FileNotFoundError:
            messagebox.showerror("Error", "Project info file not found.")
            logger.error("Project info file 'project_info.txt' not found.")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load project info: {e}")
            logger.error(f"Error loading project info: {e}")

    def show_logs(self):
        """
        Displays a new window with the application logs.
        The logs are read from the app.log file.
        """
        logs_content = get_logs_content()

        log_window = Toplevel(self.master)
        log_window.title("Application Logs")
        log_window.geometry("600x400")
        log_window.transient(self.master)
        log_window.grab_set()
        log_window.resizable(True, True) # Allow resizing for logs
        log_window.configure(bg="#2E3440")

        Label(log_window, text="Webcam Security Application Logs",
              font=("Inter", 14, "bold"), fg="#ECEFF4", bg="#2E3440").pack(pady=10)

        log_text_widget = scrolledtext.ScrolledText(log_window, wrap=tk.WORD,
                                                    font=("Consolas", 10),
                                                    bg="#3B4252", fg="#D8DEE9",
                                                    insertbackground="#ECEFF4", bd=2, relief="flat",
                                                    padx=10, pady=10)
        log_text_widget.insert(tk.END, logs_content)
        log_text_widget.config(state=tk.DISABLED) # Make read-only
        log_text_widget.pack(expand=True, fill='both', padx=15, pady=10)

        close_button = Button(log_window, text="Close", command=log_window.destroy,
                              font=("Inter", 10, "bold"), bg="#EBCB8B", fg="#2E3440",
                              relief="raised", bd=2, padx=10, pady=5,
                              activebackground="#D08770", activeforeground="white")
        close_button.pack(pady=10)

        logger.info("Application logs displayed.")
        log_window.lift()
        self.master.wait_window(log_window)

