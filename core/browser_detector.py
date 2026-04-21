import os
from typing import List, Dict

def get_chromium_browsers() -> List[Dict[str, str]]:
    """
    Returns a list of detected Chromium browsers and their User Data paths.
    """
    local_app_data = os.environ.get('LOCALAPPDATA', '')
    app_data = os.environ.get('APPDATA', '')
    
    browsers = [
        {
            "name": "Chrome",
            "path": os.path.join(local_app_data, "Google", "Chrome", "User Data"),
            "type": "chromium"
        },
        {
            "name": "Brave",
            "path": os.path.join(local_app_data, "BraveSoftware", "Brave-Browser", "User Data"),
            "type": "chromium"
        },
        {
            "name": "Edge",
            "path": os.path.join(local_app_data, "Microsoft", "Edge", "User Data"),
            "type": "chromium"
        },
        {
            "name": "Opera",
            "path": os.path.join(app_data, "Opera Software", "Opera Stable"),
            "type": "chromium"
        },
        {
            "name": "Opera GX",
            "path": os.path.join(app_data, "Opera Software", "Opera GX Stable"),
            "type": "chromium"
        }
    ]
    
    detected = []
    for browser in browsers:
        if os.path.exists(browser["path"]):
            detected.append(browser)
            
    return detected

def get_firefox_profiles() -> List[Dict[str, str]]:
    """
    Returns a list of detected Firefox profiles.
    """
    app_data = os.environ.get('APPDATA', '')
    firefox_path = os.path.join(app_data, "Mozilla", "Firefox", "Profiles")
    
    if not os.path.exists(firefox_path):
        return []
    
    profiles = []
    for profile_dir in os.listdir(firefox_path):
        profile_path = os.path.join(firefox_path, profile_dir)
        if os.path.isdir(profile_path):
            profiles.append({
                "name": f"Firefox ({profile_dir})",
                "path": profile_path,
                "type": "firefox"
            })
            
    return profiles

def get_all_browsers() -> List[Dict[str, str]]:
    return get_chromium_browsers() + get_firefox_profiles()

if __name__ == "__main__":
    for b in get_all_browsers():
        print(f"Detected {b['name']} at {b['path']}")
