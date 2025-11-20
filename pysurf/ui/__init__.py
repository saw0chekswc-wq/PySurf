"""UI components module for PySurf browser"""

from .main_window import BaseBrowserWindow, create_separator
from .browser_tab import BrowserTab
from .homepage import HomePage
from .dialogs import DownloadsDialog, FindDialog, HistoryDialog, SecurityReportDialog, AboutDialog
from .styles import apply_stylesheet, get_stylesheet

__all__ = [
    "BaseBrowserWindow",
    "create_separator",
    "BrowserTab",
    "HomePage",
    "DownloadsDialog",
    "FindDialog",
    "HistoryDialog",
    "SecurityReportDialog",
    "AboutDialog",
    "apply_stylesheet",
    "get_stylesheet",
]
