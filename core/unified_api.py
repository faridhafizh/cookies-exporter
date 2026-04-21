from typing import List, Optional
from core.browser_detector import get_all_browsers
from core.chromium_decryptor import ChromiumDecryptor
from core.firefox_decryptor import FirefoxDecryptor
from core.models import Cookie

def get_cookies_from_all_browsers() -> List[Cookie]:
    """
    Detects all browsers and extracts cookies from them.
    """
    detected_browsers = get_all_browsers()
    all_cookies = []
    
    for browser in detected_browsers:
        if browser["type"] == "chromium":
            decryptor = ChromiumDecryptor(browser["name"], browser["path"])
            # In a real app, we might want to iterate over profiles. 
            # For now, we'll try 'Default' and handle failures gracefully.
            # Some browsers like Opera don't have 'Default' subfolder.
            cookies = decryptor.get_cookies("Default")
            if not cookies:
                # Try empty profile (for Opera/Opera GX)
                cookies = decryptor.get_cookies("")
            all_cookies.extend(cookies)
            
        elif browser["type"] == "firefox":
            decryptor = FirefoxDecryptor(browser["name"], browser["path"])
            all_cookies.extend(decryptor.get_cookies())
            
    return all_cookies

def filter_cookies(cookies: List[Cookie], domain: Optional[str] = None, name: Optional[str] = None) -> List[Cookie]:
    filtered = cookies
    if domain:
        filtered = [c for c in filtered if domain.lower() in c.domain.lower()]
    if name:
        filtered = [c for c in filtered if name.lower() in c.name.lower()]
    return filtered
