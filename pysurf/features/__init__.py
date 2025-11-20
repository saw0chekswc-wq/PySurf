"""Browser features module (bookmarks, history, downloads, etc.)"""

from .bookmarks import BookmarkManager
from .history import HistoryManager
from .downloads import DownloadManager

__all__ = ["BookmarkManager", "HistoryManager", "DownloadManager"]
