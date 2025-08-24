import json
import hashlib
import os
import secrets # For generating salt
from logic.logger import setup_logging

logger = setup_logging()

class PasswordManager:
    """
    Manages setting and verifying a master password using PBKDF2 hashing.
    Stores the hashed password and salt in a configuration file.
    """
    def __init__(self, config_file='config.json'):
        self.config_file = config_file
        self.config_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', config_file)
        self.load_config()

    def load_config(self):
        """Loads the configuration from the JSON file."""
        if os.path.exists(self.config_path):
            try:
                with open(self.config_path, 'r', encoding='utf-8') as f:
                    self.config = json.load(f)
                logger.info(f"Configuration loaded from {self.config_path}")
            except json.JSONDecodeError as e:
                logger.error(f"Error decoding config file {self.config_path}: {e}. Initializing with empty config.")
                self.config = {}
            except Exception as e:
                logger.error(f"Error loading config file {self.config_path}: {e}. Initializing with empty config.")
                self.config = {}
        else:
            logger.info(f"Config file {self.config_path} not found. Initializing with empty config.")
            self.config = {}

    def save_config(self):
        """Saves the current configuration to the JSON file."""
        try:
            # Ensure the directory for config.json exists
            os.makedirs(os.path.dirname(self.config_path), exist_ok=True)
            with open(self.config_path, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=4)
            logger.info(f"Configuration saved to {self.config_path}")
            return True
        except Exception as e:
            logger.error(f"Failed to save config to {self.config_path}: {e}")
            return False

    def is_password_set(self):
        """
        Checks if a master password has already been set in the configuration.
        Returns:
            bool: True if password_hash and salt are present, False otherwise.
        """
        return "password_hash" in self.config and "salt" in self.config

    def set_password(self, password):
        """
        Sets a new master password by hashing it and storing the hash and salt.

        Args:
            password (str): The plain-text password to set.

        Returns:
            bool: True if the password was set successfully, False otherwise.
        """
        salt = secrets.token_hex(16) # Generate a random salt
        hashed_password = hashlib.pbkdf2_hmac(
            'sha256', password.encode('utf-8'), salt.encode('utf-8'), 100000
        ).hex()

        self.config["password_hash"] = hashed_password
        self.config["salt"] = salt
        return self.save_config()

    def verify_password(self, password):
        """
        Verifies a given plain-text password against the stored hash.

        Args:
            password (str): The plain-text password to verify.

        Returns:
            bool: True if the password matches, False otherwise.
        """
        if not self.is_password_set():
            logger.warning("No master password set. Cannot verify.")
            return False

        stored_hash = self.config.get("password_hash")
        salt = self.config.get("salt")

        if not stored_hash or not salt:
            logger.error("Corrupted config: Missing password hash or salt.")
            return False

        try:
            # Re-hash the provided password with the stored salt
            hashed_input_password = hashlib.pbkdf2_hmac(
                'sha256', password.encode('utf-8'), salt.encode('utf-8'), 100000
            ).hex()
            return hashed_input_password == stored_hash
        except Exception as e:
            logger.error(f"Error during password verification: {e}")
            return False
