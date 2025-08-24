
import subprocess
import sys
import os
from logic.logger import setup_logging

logger = setup_logging()

class CameraControl:
    """
    Manages system-wide webcam control for Windows using registry commands.
    Requires administrator privileges.
    """
    def __init__(self):
        # The registry key for webcam privacy settings in CapabilityAccessManager
        self.webcam_reg_key = r"HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Windows\CurrentVersion\CapabilityAccessManager\ConsentStore\webcam"
        # A value name we will use to explicitly deny access
        self.deny_value_name = "Value"

    def _execute_reg_command(self, command_args):
        """
        Executes a Windows 'reg' command using subprocess.

        Args:
            command_args (list): A list of strings representing the 'reg' command
                                 and its arguments (e.g., ["reg", "add", ...]).

        Returns:
            bool: True if the command executed successfully (return code 0), False otherwise.
        """
        if sys.platform != "win32":
            logger.error("Registry operations are only supported on Windows.")
            return False

        try:
            # Use shell=True for simpler command execution, but be cautious with untrusted input
            # Here, commands are hardcoded, so it's generally safe.
            result = subprocess.run(command_args, capture_output=True, text=True, shell=True)

            if result.returncode == 0:
                logger.info(f"Registry command successful: {' '.join(command_args)}")
                logger.debug(f"stdout: {result.stdout.strip()}")
                return True
            else:
                logger.error(f"Registry command failed: {' '.join(command_args)}")
                logger.error(f"Return Code: {result.returncode}")
                logger.error(f"stderr: {result.stderr.strip()}")
                return False
        except FileNotFoundError:
            logger.error("The 'reg' command was not found. Is it in your system PATH?")
            return False
        except Exception as e:
            logger.error(f"An unexpected error occurred during registry operation: {e}")
            return False

    def enable_system_webcam(self):
        """
        Enables the webcam system-wide by removing the explicit deny value from the registry.
        Requires administrator privileges.

        Returns:
            bool: True if successful, False otherwise.
        """
        logger.info("Attempting to enable system webcam...")
        # To enable, we delete the specific "Deny" value.
        # If it doesn't exist, the command will still return 0 (success) which is fine.
        command = [
            "reg", "delete", self.webcam_reg_key, "/v", self.deny_value_name, "/f"
        ]
        if self._execute_reg_command(command):
            logger.info("System webcam enabled successfully.")
            return True
        else:
            logger.error("Failed to enable system webcam.")
            return False

    def disable_system_webcam(self):
        """
        Disables the webcam system-wide by adding an explicit deny value to the registry.
        Requires administrator privileges.

        Returns:
            bool: True if successful, False otherwise.
        """
        logger.info("Attempting to disable system webcam...")
        # First, ensure any existing deny value is cleared (it might have been set differently)
        # This is a precaution, though the 'add' with /f will overwrite.
        self.enable_system_webcam() # This effectively clears any existing 'Value'

        # Then, add the explicit deny value.
        command = [
            "reg", "add", self.webcam_reg_key, "/v", self.deny_value_name,
            "/t", "REG_SZ", "/d", "Deny", "/f"
        ]
        if self._execute_reg_command(command):
            logger.info("System webcam disabled successfully.")
            return True
        else:
            logger.error("Failed to disable system webcam.")
            return False

    def get_system_webcam_status(self):
        """
        Attempts to determine the current system-wide webcam status based on the registry.

        Returns:
            str: "enabled", "disabled", or "unknown".
        """
        if sys.platform != "win32":
            return "Not Applicable (Non-Windows)"

        logger.info("Checking system webcam status...")
        try:
            # Query the specific value we set for disabling.
            command_args = [
                "reg", "query", self.webcam_reg_key, "/v", self.deny_value_name
            ]
            result = subprocess.run(command_args, capture_output=True, text=True, shell=True)

            if result.returncode == 0:
                # Command succeeded, meaning the value exists. Check its data.
                if "Deny" in result.stdout:
                    logger.info("System webcam status: Disabled (explicit deny value found).")
                    return "disabled"
                else:
                    logger.info("System webcam status: Enabled (deny value not 'Deny' or has other data).")
                    # This path might be hit if the key exists but with different data.
                    # For our specific implementation, if the value exists but is not "Deny",
                    # we treat it as effectively enabled, or at least not explicitly denied by our mechanism.
                    return "enabled"
            elif result.returncode == 1:
                # Error code 1 usually means the key or value was not found.
                # If our deny_value_name is not found, it implies the webcam is enabled.
                logger.info("System webcam status: Enabled (explicit deny value not found).")
                return "enabled"
            else:
                logger.warning(f"Failed to query webcam status. Return Code: {result.returncode}, Stderr: {result.stderr.strip()}")
                return "unknown"
        except Exception as e:
            logger.error(f"Error checking system webcam status: {e}")
            return "unknown"
