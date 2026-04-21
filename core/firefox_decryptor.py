import os
import sqlite3
import shutil
import tempfile
from typing import List
from core.models import Cookie

class FirefoxDecryptor:
    def __init__(self, profile_name: str, profile_path: str):
        self.profile_name = profile_name
        self.profile_path = profile_path

    def get_cookies(self) -> List[Cookie]:
        """
        Extracts cookies from the Firefox profile.
        """
        cookies_db_path = os.path.join(self.profile_path, "cookies.sqlite")
        
        if not os.path.exists(cookies_db_path):
            print(f"Firefox cookies database not found at {cookies_db_path}")
            return []

        # Copy DB to temp to avoid lock
        temp_dir = tempfile.gettempdir()
        temp_db_path = os.path.join(temp_dir, f"firefox_{self.profile_name}_cookies.db")
        try:
            shutil.copy2(cookies_db_path, temp_db_path)
        except PermissionError:
            print(f"Error: Could not access Firefox ({self.profile_name}) cookies. Please close the browser and try again.")
            return []
        except Exception as e:
            print(f"Error copying Firefox cookies: {e}")
            return []

        cookies = []
        try:
            conn = sqlite3.connect(temp_db_path)
            cursor = conn.cursor()
            
            # Firefox table structure: name, value, host, path, expiry, isSecure, isHttpOnly
            query = "SELECT name, value, host, path, expiry, isSecure, isHttpOnly FROM moz_cookies"
            cursor.execute(query)
            
            for row in cursor.fetchall():
                name, value, host, path, expiry, is_secure, is_httponly = row
                
                cookie = Cookie(
                    name=name,
                    value=value,
                    domain=host,
                    path=path,
                    expires=float(expiry) if expiry else None,
                    secure=bool(is_secure),
                    http_only=bool(is_httponly),
                    browser=f"Firefox ({self.profile_name})"
                )
                cookies.append(cookie)
            
            conn.close()
        except Exception as e:
            print(f"Error reading cookies from Firefox ({self.profile_name}): {e}")
        finally:
            if os.path.exists(temp_db_path):
                os.remove(temp_db_path)
                
        return cookies
