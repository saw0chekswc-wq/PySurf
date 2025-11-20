"""
Bookmark management
"""
from typing import List, Tuple
from ..utils.data_io import load_data, save_data


class BookmarkManager:
    """Manages browser bookmarks"""
    
    def __init__(self, data_file: str):
        """
        Initialize bookmark manager
        
        Args:
            data_file: Path to bookmarks JSON file
        """
        self.data_file = data_file
        self._bookmarks = load_data(data_file, default_data=[])
    
    def add_bookmark(self, title: str, url: str) -> bool:
        """
        Add a bookmark
        
        Args:
            title: Bookmark title
            url: Bookmark URL
            
        Returns:
            True if added, False if already exists
        """
        if not self.bookmark_exists(url):
            self._bookmarks.append([title, url])
            save_data(self._bookmarks, self.data_file)
            return True
        return False
    
    def remove_bookmark(self, url: str) -> bool:
        """
        Remove a bookmark by URL
        
        Args:
            url: Bookmark URL to remove
            
        Returns:
            True if removed, False if not found
        """
        original_length = len(self._bookmarks)
        self._bookmarks = [bm for bm in self._bookmarks if bm[1] != url]
        
        if len(self._bookmarks) < original_length:
            save_data(self._bookmarks, self.data_file)
            return True
        return False
    
    def get_all_bookmarks(self) -> List[Tuple[str, str]]:
        """
        Get all bookmarks
        
        Returns:
            List of (title, url) tuples
        """
        return self._bookmarks.copy()
    
    def bookmark_exists(self, url: str) -> bool:
        """
        Check if bookmark exists
        
        Args:
            url: URL to check
            
        Returns:
            True if bookmark exists
        """
        return any(bm[1] == url for bm in self._bookmarks)
    
    def reload(self):
        """Reload bookmarks from file"""
        self._bookmarks = load_data(self.data_file, default_data=[])
