"""
Settings management for PySurf browser
"""
import json
import os
from typing import Any, Dict, Optional
from .constants import DEFAULT_SETTINGS, SETTINGS_FILE


class SettingsManager:
    """Manages application settings with persistence"""
    
    def __init__(self, settings_file: str = SETTINGS_FILE):
        """
        Initialize settings manager
        
        Args:
            settings_file: Path to the settings JSON file
        """
        self.settings_file = settings_file
        self._settings = self.load_settings()
    
    def load_settings(self) -> Dict[str, Any]:
        """
        Load settings from file or return defaults
        
        Returns:
            Dictionary containing settings
        """
        if os.path.exists(self.settings_file):
            try:
                with open(self.settings_file, "r", encoding="utf-8") as f:
                    loaded_settings = json.load(f)
                    # Merge with defaults to ensure all keys exist
                    settings = DEFAULT_SETTINGS.copy()
                    settings.update(loaded_settings)
                    return settings
            except (json.JSONDecodeError, FileNotFoundError):
                return DEFAULT_SETTINGS.copy()
        return DEFAULT_SETTINGS.copy()
    
    def save_settings(self, settings: Optional[Dict[str, Any]] = None) -> None:
        """
        Save settings to file
        
        Args:
            settings: Settings dictionary to save. If None, saves current settings.
        """
        if settings is not None:
            self._settings = settings
        
        with open(self.settings_file, "w", encoding="utf-8") as f:
            json.dump(self._settings, f, indent=4)
    
    def get(self, key: str, default: Any = None) -> Any:
        """
        Get a setting value
        
        Args:
            key: Setting key
            default: Default value if key doesn't exist
            
        Returns:
            Setting value or default
        """
        return self._settings.get(key, default)
    
    def set(self, key: str, value: Any) -> None:
        """
        Set a setting value and save to file
        
        Args:
            key: Setting key
            value: Setting value
        """
        self._settings[key] = value
        self.save_settings()
    
    def get_all(self) -> Dict[str, Any]:
        """
        Get all settings
        
        Returns:
            Dictionary containing all settings
        """
        return self._settings.copy()
    
    def reset_to_defaults(self) -> None:
        """Reset all settings to default values"""
        self._settings = DEFAULT_SETTINGS.copy()
        self.save_settings()
