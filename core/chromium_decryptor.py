import os
import json
import sqlite3
import shutil
import tempfile
import base64
import sys
from typing import List, Optional, Tuple
from core.models import Cookie

# Windows specific imports
try:
    if sys.platform == "win32":
        import win32crypt
    else:
        win32crypt = None
except ImportError:
    win32crypt = None

try:
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
except ImportError:
    AESGCM = None

class ChromiumDecryptor:
    def __init__(self, browser_name: str, user_data_path: str):
        self.browser_name = browser_name
        self.user_data_path = user_data_path
        self.master_key = None

    def _get_master_key(self) -> Optional[bytes]:
        """
        Extracts and decrypts the master key from the 'Local State' file.
        """
        local_state_path = os.path.join(self.user_data_path, "Local State")
        if not os.path.exists(local_state_path):
            return None

        with open(local_state_path, "r", encoding="utf-8") as f:
            local_state = json.load(f)

        encrypted_key = base64.b64decode(local_state["os_crypt"]["encrypted_key"])
        
        # Remove 'DPAPI' prefix (first 5 bytes)
        encrypted_key = encrypted_key[5:]
        
        try:
            # Decrypt the key using DPAPI
            if win32crypt is not None:
                decrypted_key = win32crypt.CryptUnprotectData(encrypted_key, None, None, None, 0)[1]
                return decrypted_key
            else:
                print(f"Decryption of master key is currently only supported on Windows.")
                return None
        except Exception as e:
            print(f"Failed to decrypt master key for {self.browser_name}: {e}")
            return None

    def decrypt_value(self, encrypted_value: bytes, master_key: bytes) -> Optional[str]:
        """
        Decrypts a cookie value using AES-GCM.
        """
        try:
            # Check for modern encryption prefix 'v10' or 'v11'
            if encrypted_value[:3] in [b'v10', b'v11']:
                nonce = encrypted_value[3:15]
                ciphertext = encrypted_value[15:]
                
                aesgcm = AESGCM(master_key)
                decrypted = aesgcm.decrypt(nonce, ciphertext, None)
                return decrypted.decode('utf-8')
            else:
                # Legacy DPAPI (unlikely for newer versions but good for fallback)
                if win32crypt is not None:
                    return win32crypt.CryptUnprotectData(encrypted_value, None, None, None, 0)[1].decode('utf-8')
                else:
                    return None
        except Exception as e:
            # This is where App-Bound encryption might cause failure
            # Standard plan is to skip with warning
            return None

    def get_cookies(self, profile: str = "Default") -> List[Cookie]:
        """
        Extracts cookies from a specific browser profile.
        """
        # Try different possible paths for the cookies database
        possible_paths = [
            os.path.join(self.user_data_path, profile, "Network", "Cookies"),
            os.path.join(self.user_data_path, profile, "Cookies"),
            os.path.join(self.user_data_path, "Cookies"), # Some older versions or Opera
        ]
        
        cookies_db_path = None
        for path in possible_paths:
            if os.path.exists(path):
                cookies_db_path = path
                break

        if not cookies_db_path:
            # If specified profile fails, try to list all directories and look for Network\Cookies
            for root, dirs, files in os.walk(self.user_data_path):
                if "Cookies" in files and ("Network" in root or root.endswith("Default") or "Profile" in root):
                    cookies_db_path = os.path.join(root, "Cookies")
                    break
        
        if not cookies_db_path:
            print(f"Cookies database not found for {self.browser_name} in {self.user_data_path}")
            return []

        # Step 1: Get master key
        if not self.master_key:
            self.master_key = self._get_master_key()
        
        if not self.master_key:
            print(f"Could not retrieve master key for {self.browser_name}")
            return []

        # Step 2: Copy DB to temp to avoid lock
        temp_dir = tempfile.gettempdir()
        temp_db_path = os.path.join(temp_dir, f"{self.browser_name}_cookies.db")
        try:
            shutil.copy2(cookies_db_path, temp_db_path)
        except PermissionError:
            print(f"Error: Could not access {self.browser_name} cookies. Please close the browser and try again.")
            return []
        except Exception as e:
            print(f"Error copying {self.browser_name} cookies: {e}")
            return []

        cookies = []
        try:
            conn = sqlite3.connect(temp_db_path)
            cursor = conn.cursor()
            
            # Chromium table structure: creation_utc, host_key, name, value, path, expires_utc, is_secure, is_httponly, last_access_utc, has_expires, is_persistent, priority, samesite, source_scheme, encrypted_value, last_update_utc, source_port, is_same_party
            query = "SELECT host_key, name, path, expires_utc, is_secure, is_httponly, encrypted_value FROM cookies"
            cursor.execute(query)
            
            for row in cursor.fetchall():
                host, name, path, expires_utc, is_secure, is_httponly, encrypted_value = row
                
                decrypted_val = self.decrypt_value(encrypted_value, self.master_key)
                
                if decrypted_val is not None:
                    # ... (rest of logic)
                    expires = (expires_utc / 1000000) - 11644473600 if expires_utc > 0 else None
                    
                    cookie = Cookie(
                        name=name,
                        value=decrypted_val,
                        domain=host,
                        path=path,
                        expires=expires,
                        secure=bool(is_secure),
                        http_only=bool(is_httponly),
                        browser=self.browser_name
                    )
                    cookies.append(cookie)
                else:
                    # This is likely App-Bound encryption or another decryption failure
                    pass
            
            if cookies:
                print(f"Successfully extracted {len(cookies)} cookies from {self.browser_name}")
            else:
                # Check if we actually found any rows in the DB
                cursor.execute("SELECT count(*) FROM cookies")
                count = cursor.fetchone()[0]
                if count > 0:
                    print(f"Warning: Found {count} cookies in {self.browser_name} but could not decrypt any. This is likely due to App-Bound Encryption.")
                else:
                    print(f"No cookies found in {self.browser_name} database.")

            conn.close()
        except Exception as e:
            print(f"Error reading cookies from {self.browser_name}: {e}")
        finally:
            if os.path.exists(temp_db_path):
                os.remove(temp_db_path)
                
        return cookies
