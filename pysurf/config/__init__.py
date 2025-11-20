"""Configuration module for PySurf browser"""

from .constants import (
    DEV_TOOLS_PORT,
    SHORTCUTS_FILE,
    BOOKMARKS_FILE,
    HISTORY_FILE,
    DOWNLOADS_FILE,
    SETTINGS_FILE,
    ICON_PATH,
    CHROMIUM_FLAGS,
    DARK_MODE_CSS,
    DARK_MODE_REMOVE_CSS,
    SEARCH_ENGINES,
    DEFAULT_SETTINGS,
    setup_environment,
)
from .settings import SettingsManager
from .qt_compat import (
    get_qt_version,
    get_qt_version_string,
    get_engine_info,
    is_pyqt6,
    is_pyqt5,
    QT_VERSION,
    QT_VERSION_STR,
)

__all__ = [
    "DEV_TOOLS_PORT",
    "SHORTCUTS_FILE",
    "BOOKMARKS_FILE",
    "HISTORY_FILE",
    "DOWNLOADS_FILE",
    "SETTINGS_FILE",
    "ICON_PATH",
    "CHROMIUM_FLAGS",
    "DARK_MODE_CSS",
    "DARK_MODE_REMOVE_CSS",
    "SEARCH_ENGINES",
    "DEFAULT_SETTINGS",
    "setup_environment",
    "SettingsManager",
    "get_qt_version",
    "get_qt_version_string",
    "get_engine_info",
    "is_pyqt6",
    "is_pyqt5",
    "QT_VERSION",
    "QT_VERSION_STR",
]
