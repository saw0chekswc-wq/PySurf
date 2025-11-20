"""
Constants and environment configuration for PySurf browser
"""
import os

# Developer Tools Configuration
DEV_TOOLS_PORT = 9000

# File paths for data storage
SHORTCUTS_FILE = "shortcuts.json"
BOOKMARKS_FILE = "bookmarks.json"
HISTORY_FILE = "history.json"
DOWNLOADS_FILE = "downloads.json"
SETTINGS_FILE = "settings.json"

# Icon path
ICON_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "Icons")

# Chromium flags for performance and privacy
CHROMIUM_FLAGS = [
    "--enable-gpu",
    "--ignore-gpu-blocklist",
    "--enable-smooth-scrolling",
    "--enable-accelerated-2d-canvas",
    f"--remote-debugging-port={DEV_TOOLS_PORT}",
]

# Improved dark mode CSS for websites (fixes button visibility issues)
DARK_MODE_CSS = """
(function() {
    const DARK_MODE_ID = 'pysurf-dark-mode-v2';
    
    // Remove existing dark mode if present
    const existing = document.getElementById(DARK_MODE_ID);
    if (existing) {
        existing.remove();
        return;
    }
    
    const style = document.createElement('style');
    style.id = DARK_MODE_ID;
    style.textContent = `
        /* Target specific elements instead of everything */
        html {
            filter: invert(0.9) hue-rotate(180deg);
            background-color: #1a1a1a !important;
        }
        
        /* Revert inversion for media content */
        img, picture, video, canvas, svg,
        iframe, [style*="background-image"] {
            filter: invert(1) hue-rotate(180deg);
        }
        
        /* Ensure buttons and inputs are visible */
        button, input, textarea, select {
            filter: invert(1) hue-rotate(180deg);
        }
        
        /* Preserve code blocks */
        pre, code {
            filter: invert(1) hue-rotate(180deg);
        }
    `;
    
    document.documentElement.appendChild(style);
})();
"""

# Dark mode removal script
DARK_MODE_REMOVE_CSS = """
(function() {
    const elem = document.getElementById('pysurf-dark-mode-v2');
    if (elem) elem.remove();
})();
"""

# Search engines configuration
SEARCH_ENGINES = {
    "Google": {"url": "https://www.google.com/search?q=", "str": "G"},
    "Bing": {"url": "https://www.bing.com/search?q=", "str": "B"},
    "DuckDuckGo": {"url": "https://duckduckgo.com/?q=", "str": "D"}
}

# Default settings
DEFAULT_SETTINGS = {
    "search_engine": "Google",
    "theme": "light",
    "force_dark_mode": False,
    "animations_enabled": True,
    "tab_animation_duration": 150,
    "hardware_acceleration": True,
    "cache_enabled": True,
    "cache_size_mb": 100
}


def setup_environment():
    """Setup environment variables for QtWebEngine"""
    chromium_flags_str = " ".join(CHROMIUM_FLAGS)
    os.environ["QTWEBENGINE_CHROMIUM_FLAGS"] = chromium_flags_str
    os.environ["QTWEBENGINE_DISABLE_SANDBOX"] = "1"
