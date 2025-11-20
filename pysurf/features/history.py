"""
History management
"""
from typing import List, Tuple
from ..utils.data_io import load_data, save_data


class HistoryManager:
    """Manages browsing history"""
    
    def __init__(self, data_file: str, enabled: bool = True):
        """
        Initialize history manager
        
        Args:
            data_file: Path to history JSON file
            enabled: Whether history tracking is enabled (False for incognito)
        """
        self.data_file = data_file
        self.enabled = enabled
        self._history = load_data(data_file, default_data=[]) if enabled else []
    
    def add_entry(self, title: str, url: str) -> None:
        """
        Add entry to history
        
        Args:
            title: Page title
            url: Page URL
        """
        if not self.enabled:
            return
        
        # Avoid duplicate consecutive entries
        if not self._history or (title, url) != tuple(self._history[-1]):
            self._history.append([title, url])
            save_data(self._history, self.data_file)
    
    def get_history(self) -> List[Tuple[str, str]]:
        """
        Get all history entries
        
        Returns:
            List of (title, url) tuples
        """
        return self._history.copy() if self.enabled else []
    
    def clear_history(self) -> None:
        """Clear all history"""
        if not self.enabled:
            return
        
        self._history = []
        save_data(self._history, self.data_file)
    
    def remove_entry(self, title: str, url: str) -> None:
        """
        Remove specific history entry
        
        Args:
            title: Page title
            url: Page URL
        """
        if not self.enabled:
            return
        
        self._history = [item for item in self._history if item != [title, url]]
        save_data(self._history, self.data_file)
    
    def reload(self):
        """Reload history from file"""
        if self.enabled:
            self._history = load_data(self.data_file, default_data=[])
