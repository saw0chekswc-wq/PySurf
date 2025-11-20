"""
Download management
"""
from typing import List, Dict, Any
from PyQt5.QtCore import QObject, pyqtSignal
from ..utils.data_io import load_data, save_data


class DownloadManager(QObject):
    """Manages browser downloads"""
    
    download_started = pyqtSignal(dict)
    download_progress = pyqtSignal(str, float)
    download_finished = pyqtSignal(str)
    
    def __init__(self, data_file: str):
        """
        Initialize download manager
        
        Args:
            data_file: Path to downloads JSON file
        """
        super().__init__()
        self.data_file = data_file
        self._completed_downloads = load_data(data_file, default_data=[])
        self._active_downloads = {}
    
    def handle_download(self, download) -> None:
        """
        Handle a new download
        
        Args:
            download: QWebEngineDownloadItem
        """
        download_info = {
            'id': download.id(),
            'path': download.path(),
            'state': download.state(),
            'q_object': download,
            'received_bytes': 0,
            'total_bytes': download.totalBytes(),
            'received_mb': 0.0,
            'total_mb': download.totalBytes() / (1024 * 1024),
            'progress': 0.0,
        }
        
        self._active_downloads[download.id()] = download_info
        self.download_started.emit(download_info)
        
        # Connect signals
        download.downloadProgress.connect(
            lambda received, total: self._update_progress(download, received, total)
        )
        download.stateChanged.connect(
            lambda state: self._handle_state_change(download, state)
        )
    
    def _update_progress(self, download, received_bytes: int, total_bytes: int):
        """Update download progress"""
        if download.id() in self._active_downloads:
            info = self._active_downloads[download.id()]
            info['received_bytes'] = received_bytes
            info['total_bytes'] = total_bytes
            info['received_mb'] = received_bytes / (1024 * 1024)
            info['total_mb'] = total_bytes / (1024 * 1024)
            info['progress'] = received_bytes / total_bytes if total_bytes > 0 else 0
            
            self.download_progress.emit(download.path(), info['progress'])
    
    def _handle_state_change(self, download, state):
        """Handle download state change"""
        from PyQt5.QtWebEngineWidgets import QWebEngineDownloadItem
        
        if download.id() in self._active_downloads:
            info = self._active_downloads[download.id()]
            info['state'] = state
            
            # Move to completed if finished
            if state in [
                QWebEngineDownloadItem.DownloadCompleted,
                QWebEngineDownloadItem.DownloadCancelled,
                QWebEngineDownloadItem.DownloadInterrupted
            ]:
                download_info = self._active_downloads.pop(download.id())
                # Remove q_object before saving
                if 'q_object' in download_info:
                    del download_info['q_object']
                self._completed_downloads.append(download_info)
                save_data(self._completed_downloads, self.data_file)
                self.download_finished.emit(download.path())
    
    def get_active_downloads(self) -> List[Dict[str, Any]]:
        """Get list of active downloads"""
        return list(self._active_downloads.values())
    
    def get_completed_downloads(self) -> List[Dict[str, Any]]:
        """Get list of completed downloads"""
        return self._completed_downloads.copy()
    
    def clear_completed(self):
        """Clear completed downloads"""
        self._completed_downloads = []
        save_data(self._completed_downloads, self.data_file)
