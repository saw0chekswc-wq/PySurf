"""
Data I/O utilities for JSON file operations
"""
import json
import os
from typing import Any, Union, List, Dict


def load_data(filename: str, default_data: Any = None) -> Union[List, Dict]:
    """
    Load data from JSON file
    
    Args:
        filename: Path to JSON file
        default_data: Default data to return if file doesn't exist or is invalid
        
    Returns:
        Loaded data or default_data
    """
    if default_data is None:
        default_data = [] if "json" in filename else {}
    
    if os.path.exists(filename):
        try:
            with open(filename, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            return default_data
    return default_data


def save_data(data: Union[List, Dict], filename: str) -> None:
    """
    Save data to JSON file
    
    Args:
        data: Data to save
        filename: Path to JSON file
    """
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4)
