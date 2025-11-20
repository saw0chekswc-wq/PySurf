"""
PySurf Browser - Main Entry Point
A Python-based web browser built with PyQt5 and QtWebEngine
"""
import sys
import os
from PyQt5.QtWidgets import QApplication, QMainWindow, QMessageBox, QFileDialog, QAction, QMenu
from PyQt5.QtWebEngineWidgets import QWebEngineProfile, QWebEngineDownloadItem
from PyQt5.QtCore import QUrl, QSize, QProcess
from PyQt5.QtGui import QIcon, QFont
import uuid

# Setup environment before importing modules
from pysurf.config import setup_environment, get_engine_info, QT_VERSION_STR
setup_environment()

# Display Qt version information
print(f"\n{'='*60}")
print(f"PySurf Browser v1.6.1")
print(f"{'='*60}")
engine_info = get_engine_info()
print(f"Qt Framework: {engine_info['qt_version_string']}")
print(f"Qt Runtime: {engine_info['qt_runtime_version']}")
print(f"Chromium: {engine_info['chromium_version']}")
print(f"Status: {engine_info['status']}")
print(f"{'='*60}\n")

from pysurf.config import (
    ICON_PATH, BOOKMARKS_FILE, HISTORY_FILE, DOWNLOADS_FILE,
    SETTINGS_FILE, SEARCH_ENGINES
)
from pysurf.features.passwords import PasswordManager, PasswordManagerDialog
from pysurf.ui import (
    BaseBrowserWindow, BrowserTab, HomePage, DownloadsDialog,
    HistoryDialog, SecurityReportDialog, apply_stylesheet, create_separator
)
from pysurf.utils import load_data, save_data


# Global list for incognito windows
incognito_windows = []

# Global downloads list
downloads_list = {}


class MyMainWindow(BaseBrowserWindow):
    """Main browser window with history and downloads persistence"""
    
    def __init__(self):
        # Create default profile with optimizations
        from pysurf.core import ProfileManager
        profile = ProfileManager.create_default_profile()
        super().__init__(profile, is_incognito=False)
        
        self.setWindowTitle("PySurf Browser")
        self.setWindowIcon(QIcon(os.path.join(ICON_PATH, "PySurf_Icon.ico")))
        self.resize(1200, 700)
        
        # Load persistent data
        self.history_data = load_data(HISTORY_FILE, default_data=[])
        self.downloads_data = load_data(DOWNLOADS_FILE, default_data=[])
        self.bookmarks_data = load_data(BOOKMARKS_FILE, default_data=[])
        self.settings = load_data(
            SETTINGS_FILE,
            default_data={"search_engine": "Google", "theme": "light", "force_dark_mode": False}
        )
        
        # Setup search engine and theme
        self.current_search_engine = SEARCH_ENGINES.get(
            self.settings.get("search_engine", "Google"),
            SEARCH_ENGINES["Google"]
        )
        self.current_theme = self.settings.get("theme", "light")
        self.force_dark_mode_on_sites = self.settings.get("force_dark_mode", False)
        
        # Setup UI
        self.setup_ui()
        
        # Add incognito button to sidebar
        self.add_incognito_button()
        
        # Lazy load dialogs (create on first use)
        self._history_dialog = None
        self._downloads_dialog = None
        self._security_report_dialog = None
        self._password_manager_dialog = None
        
        # Password manager
        passwords_file = os.path.join(os.path.dirname(__file__), 'pysurf', 'Data', 'passwords.json')
        self.password_manager = PasswordManager(passwords_file)
        
        # Setup download handling
        self.profile.downloadRequested.connect(self.handle_download_requested)
        
        # Apply theme
        apply_stylesheet(self.current_theme)
        
        # Initialize UI
        self.refresh_bookmarks_menu()
        self.create_homepage()
    
    @property
    def history_dialog(self):
        """Lazy load history dialog"""
        if self._history_dialog is None:
            self._history_dialog = HistoryDialog(self)
        return self._history_dialog
    
    @property
    def downloads_dialog(self):
        """Lazy load downloads dialog"""
        if self._downloads_dialog is None:
            self._downloads_dialog = DownloadsDialog(self)
        return self._downloads_dialog
    
    @property
    def security_report_dialog(self):
        """Lazy load security report dialog"""
        if self._security_report_dialog is None:
            self._security_report_dialog = SecurityReportDialog(self)
        return self._security_report_dialog
    
    @property
    def password_manager_dialog(self):
        """Lazy load password manager dialog"""
        if self._password_manager_dialog is None:
            self._password_manager_dialog = PasswordManagerDialog(self.password_manager, self)
        return self._password_manager_dialog
    
    def show_password_manager(self):
        """Show password manager dialog"""
        self._password_manager_dialog = None  # Reset to refresh data
        self.password_manager_dialog.exec_()

    def add_incognito_button(self):
        """Add incognito button to sidebar"""
        # Find sidebar in the layout
        main_container = self.centralWidget()
        main_layout = main_container.layout()
        
        # Get content_and_sidebar_layout (it's at index 2: url_layout=0, progress=1, content=2)
        content_and_sidebar_layout = main_layout.itemAt(2)
        if content_and_sidebar_layout is None:
            return
            
        content_and_sidebar_layout = content_and_sidebar_layout.layout()
        if content_and_sidebar_layout is None:
            return
        
        # Get sidebar (it's at index 1: tabs=0, sidebar=1)
        sidebar_item = content_and_sidebar_layout.itemAt(1)
        if sidebar_item is None:
            return
            
        sidebar = sidebar_item.layout()
        if sidebar is None:
            return
        
        # Add incognito button before the stretch
        from PyQt5.QtWidgets import QToolButton
        from PyQt5.QtCore import Qt
        incognito_btn = QToolButton()
        incognito_btn.setIcon(QIcon(os.path.join(ICON_PATH, "Incognito_Icon.svg")))
        incognito_btn.setIconSize(QSize(24, 24))
        incognito_btn.setFixedSize(48, 48)
        incognito_btn.setToolTip("Open Incognito Window")
        incognito_btn.clicked.connect(self.open_incognito_window)
        # Insert before the last item (stretch)
        sidebar.insertWidget(sidebar.count() - 1, incognito_btn, 0, Qt.AlignCenter)
    
    def open_incognito_window(self):
        """Open incognito window"""
        incognito_window = IncognitoWindow()
        incognito_window.show()
        global incognito_windows
        incognito_windows.append(incognito_window)
        incognito_window.destroyed.connect(lambda: incognito_windows.remove(incognito_window))
    
    def add_page_to_global_history(self, title, url):
        """Add page to global history"""
        if not self.history_data or [title, url] != self.history_data[-1]:
            self.history_data.append([title, url])
            save_data(self.history_data, HISTORY_FILE)
    
    def show_history_dialog(self):
        """Show history dialog"""
        self.history_dialog.refresh_history()
        self.history_dialog.exec_()
    
    def delete_history_item(self, title, url):
        """Delete history item"""
        self.history_data = [item for item in self.history_data if item != [title, url]]
        save_data(self.history_data, HISTORY_FILE)
        self.history_dialog.refresh_history()
    
    def delete_all_history(self):
        """Delete all history"""
        reply = QMessageBox.question(
            self, "Clear History",
            "Are you sure you want to clear all browsing history?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self.history_data = []
            save_data(self.history_data, HISTORY_FILE)
            self.history_dialog.refresh_history()
            QMessageBox.information(self, "Success", "History cleared successfully!")
    
    def handle_download_requested(self, download):
        """Handle download request"""
        path, _ = QFileDialog.getSaveFileName(
            self, "Save File", os.path.basename(download.path())
        )
        if path:
            download.setPath(path)
            download.accept()
            downloads_list[download.id()] = {
                'id': download.id(),
                'path': path,
                'state': download.state(),
                'q_object': download,
                'received_bytes': 0,
                'total_bytes': download.totalBytes(),
                'received_mb': 0.0,
                'total_mb': download.totalBytes() / (1024 * 1024),
                'progress': 0.0,
            }
            download.downloadProgress.connect(
                lambda received, total: self.update_download_progress(download, received, total)
            )
            download.stateChanged.connect(
                lambda state: self.handle_download_state_change(download, state)
            )
            self.downloads_dialog.refresh_downloads()
            self.downloads_dialog.show()
        else:
            download.cancel()
    
    def update_download_progress(self, download, received_bytes, total_bytes):
        """Update download progress"""
        if download.id() in downloads_list:
            downloads_list[download.id()]['received_bytes'] = received_bytes
            downloads_list[download.id()]['total_bytes'] = total_bytes
            downloads_list[download.id()]['received_mb'] = received_bytes / (1024 * 1024)
            downloads_list[download.id()]['total_mb'] = total_bytes / (1024 * 1024)
            downloads_list[download.id()]['progress'] = received_bytes / total_bytes if total_bytes > 0 else 0
            self.downloads_dialog.refresh_downloads()
    
    def handle_download_state_change(self, download, state):
        """Handle download state change"""
        if download.id() in downloads_list:
            downloads_list[download.id()]['state'] = state
            if state in [
                QWebEngineDownloadItem.DownloadCompleted,
                QWebEngineDownloadItem.DownloadCancelled,
                QWebEngineDownloadItem.DownloadInterrupted
            ]:
                download_info = downloads_list.pop(download.id())
                if 'q_object' in download_info:
                    del download_info['q_object']
                self.downloads_data.append(download_info)
                save_data(self.downloads_data, DOWNLOADS_FILE)
            self.downloads_dialog.refresh_downloads()
    
    def pause_resume_download(self, download_obj, checked):
        """Pause or resume download"""
        if checked:
            download_obj.pause()
        else:
            download_obj.resume()
    
    def cancel_download(self, download_obj):
        """Cancel download"""
        download_obj.cancel()
    
    def show_in_folder(self, path):
        """Show file in folder"""
        if sys.platform == "win32":
            QProcess.startDetached("explorer.exe", ["/select,", os.path.normpath(path)])
        elif sys.platform == "darwin":
            QProcess.startDetached("open", ["-R", path])
        else:
            QProcess.startDetached("xdg-open", [os.path.dirname(path)])
    
    def clear_all_downloads(self):
        """Clear all downloads"""
        self.downloads_data = []
        save_data(self.downloads_data, DOWNLOADS_FILE)
        self.downloads_dialog.refresh_downloads()
    
    def add_current_to_bookmarks(self):
        """Add current page to bookmarks"""
        current_tab = self.tabs.currentWidget()
        if not isinstance(current_tab, BrowserTab):
            return
        
        title = current_tab.browser.title()
        current_url = current_tab.browser.url().toString()
        
        if not any(bm[1] == current_url for bm in self.bookmarks_data):
            self.bookmarks_data.append([title, current_url])
            save_data(self.bookmarks_data, BOOKMARKS_FILE)
            self.refresh_bookmarks_menu()
    
    def remove_bookmark(self, url_to_remove):
        """Remove bookmark"""
        self.bookmarks_data = [bm for bm in self.bookmarks_data if bm[1] != url_to_remove]
        save_data(self.bookmarks_data, BOOKMARKS_FILE)
        self.refresh_bookmarks_menu()
    
    def refresh_bookmarks_menu(self):
        """Refresh bookmarks menu"""
        self.bookmarks_menu.clear()
        add_action = QAction("Add This Page to Bookmarks", self.bookmarks_menu)
        add_action.triggered.connect(self.add_current_to_bookmarks)
        self.bookmarks_menu.addAction(add_action)
        self.bookmarks_menu.addSeparator()
        
        for name, link in self.bookmarks_data:
            action = QAction(name, self.bookmarks_menu)
            action.triggered.connect(lambda ch, u=link: self.open_new_tab(u))
            self.bookmarks_menu.addAction(action)
            delete_action = QAction("Delete", action)
            delete_action.triggered.connect(lambda ch, u=link: self.remove_bookmark(u))
            action.setToolTip(f"Right-click to delete\n{link}")
            action.setMenu(QMenu())
            action.menu().addAction(delete_action)


class IncognitoWindow(BaseBrowserWindow):
    """Incognito browser window with no persistence"""
    
    def __init__(self):
        # Create incognito profile with optimizations
        from pysurf.core import ProfileManager
        profile = ProfileManager.create_incognito_profile()
        
        super().__init__(profile, is_incognito=True)
        
        self.setWindowTitle("PySurf Incognito")
        self.setWindowIcon(QIcon(os.path.join(ICON_PATH, "Incognito_Icon.svg")))
        self.resize(1200, 700)
        
        # No persistent data for incognito
        self.history_data = []
        self.downloads_data = []
        self.bookmarks_data = load_data(BOOKMARKS_FILE, default_data=[])
        
        # Load settings
        settings = load_data(
            SETTINGS_FILE,
            default_data={"search_engine": "Google", "theme": "light", "force_dark_mode": False}
        )
        self.settings = settings
        self.current_search_engine = SEARCH_ENGINES.get(
            settings.get("search_engine", "Google"),
            SEARCH_ENGINES["Google"]
        )
        self.current_theme = settings.get("theme", "light")
        self.force_dark_mode_on_sites = settings.get("force_dark_mode", False)
        
        # Setup UI
        self.setup_ui()
        
        # Lazy load dialogs (create on first use)
        self._history_dialog = None
        self._downloads_dialog = None
        self._security_report_dialog = None
        
        # Setup download handling
        self.profile.downloadRequested.connect(self.handle_download_requested)
        
        # Apply theme
        apply_stylesheet(self.current_theme)
        
        # Initialize UI
        self.refresh_bookmarks_menu()
        self.create_homepage()
    
    @property
    def history_dialog(self):
        """Lazy load history dialog"""
        if self._history_dialog is None:
            self._history_dialog = HistoryDialog(self)
        return self._history_dialog
    
    @property
    def downloads_dialog(self):
        """Lazy load downloads dialog"""
        if self._downloads_dialog is None:
            self._downloads_dialog = DownloadsDialog(self)
        return self._downloads_dialog
    
    @property
    def security_report_dialog(self):
        """Lazy load security report dialog"""
        if self._security_report_dialog is None:
            self._security_report_dialog = SecurityReportDialog(self)
        return self._security_report_dialog
    
    def show_history_dialog(self):
        """Show message that history is not saved in incognito"""
        QMessageBox.information(
            self, "Incognito Mode",
            "History is not saved or viewable in Incognito Mode."
        )
    
    def handle_download_requested(self, download):
        """Handle download request"""
        path, _ = QFileDialog.getSaveFileName(
            self, "Save File", os.path.basename(download.path())
        )
        if path:
            download.setPath(path)
            download.accept()
            downloads_list[download.id()] = {
                'id': download.id(),
                'path': path,
                'state': download.state(),
                'q_object': download,
                'received_bytes': 0,
                'total_bytes': download.totalBytes(),
                'received_mb': 0.0,
                'total_mb': download.totalBytes() / (1024 * 1024),
                'progress': 0.0,
            }
            download.downloadProgress.connect(
                lambda received, total: self.update_download_progress(download, received, total)
            )
            download.stateChanged.connect(
                lambda state: self.handle_download_state_change(download, state)
            )
            self.downloads_dialog.refresh_downloads()
            self.downloads_dialog.show()
        else:
            download.cancel()
    
    def update_download_progress(self, download, received_bytes, total_bytes):
        """Update download progress"""
        if download.id() in downloads_list:
            downloads_list[download.id()]['received_bytes'] = received_bytes
            downloads_list[download.id()]['total_bytes'] = total_bytes
            downloads_list[download.id()]['received_mb'] = received_bytes / (1024 * 1024)
            downloads_list[download.id()]['total_mb'] = total_bytes / (1024 * 1024)
            downloads_list[download.id()]['progress'] = received_bytes / total_bytes if total_bytes > 0 else 0
            self.downloads_dialog.refresh_downloads()
    
    def handle_download_state_change(self, download, state):
        """Handle download state change"""
        if download.id() in downloads_list:
            downloads_list[download.id()]['state'] = state
            if state in [
                QWebEngineDownloadItem.DownloadCompleted,
                QWebEngineDownloadItem.DownloadCancelled,
                QWebEngineDownloadItem.DownloadInterrupted
            ]:
                download_info = downloads_list.pop(download.id())
                if 'q_object' in download_info:
                    del download_info['q_object']
                self.downloads_data.append(download_info)
            self.downloads_dialog.refresh_downloads()
    
    def pause_resume_download(self, download_obj, checked):
        """Pause or resume download"""
        if checked:
            download_obj.pause()
        else:
            download_obj.resume()
    
    def cancel_download(self, download_obj):
        """Cancel download"""
        download_obj.cancel()
    
    def show_in_folder(self, path):
        """Show file in folder"""
        if sys.platform == "win32":
            QProcess.startDetached("explorer.exe", ["/select,", os.path.normpath(path)])
        elif sys.platform == "darwin":
            QProcess.startDetached("open", ["-R", path])
        else:
            QProcess.startDetached("xdg-open", [os.path.dirname(path)])
    
    def clear_all_downloads(self):
        """Clear all downloads"""
        self.downloads_data = []
        self.downloads_dialog.refresh_downloads()
    
    def add_current_to_bookmarks(self):
        """Add current page to bookmarks"""
        current_tab = self.tabs.currentWidget()
        if not isinstance(current_tab, BrowserTab):
            return
        
        title = current_tab.browser.title()
        current_url = current_tab.browser.url().toString()
        
        if not any(bm[1] == current_url for bm in self.bookmarks_data):
            self.bookmarks_data.append([title, current_url])
            save_data(self.bookmarks_data, BOOKMARKS_FILE)
            self.refresh_bookmarks_menu()
    
    def remove_bookmark(self, url_to_remove):
        """Remove bookmark"""
        self.bookmarks_data = [bm for bm in self.bookmarks_data if bm[1] != url_to_remove]
        save_data(self.bookmarks_data, BOOKMARKS_FILE)
        self.refresh_bookmarks_menu()
    
    def refresh_bookmarks_menu(self):
        """Refresh bookmarks menu"""
        self.bookmarks_menu.clear()
        add_action = QAction("Add This Page to Bookmarks", self.bookmarks_menu)
        add_action.triggered.connect(self.add_current_to_bookmarks)
        self.bookmarks_menu.addAction(add_action)
        self.bookmarks_menu.addSeparator()
        
        for name, link in self.bookmarks_data:
            action = QAction(name, self.bookmarks_menu)
            action.triggered.connect(lambda ch, u=link: self.open_new_tab(u))
            self.bookmarks_menu.addAction(action)
            delete_action = QAction("Delete", action)
            delete_action.triggered.connect(lambda ch, u=link: self.remove_bookmark(u))
            action.setToolTip(f"Right-click to delete\n{link}")
            action.setMenu(QMenu())
            action.menu().addAction(delete_action)


if __name__ == "__main__":
    # Check for required icons
    required_icons = [
        "Safe_Icon.svg", "Unsafe_Icon.svg", "Incognito_Icon.svg", "Plus_Icon.svg",
        "Back_Icon.svg", "Forward_Icon.svg", "Refresh_Icon.svg", "Bookmarks_Icon.svg",
        "Downloads_Icon.svg", "History_Icon.svg", "Zoom_In_Icon.svg", "Zoom_Out_Icon.svg",
        "Light_Mode_Icon.svg", "Dark_Mode_Icon.svg", "Dev_Icon.svg", "Local_Icon.svg",
        "Blocked_Icon.svg", "Password_Icon.svg"
    ]
    
    for icon_name in required_icons:
        if not os.path.exists(os.path.join(ICON_PATH, icon_name)):
            print(f"Warning: Missing icon file: {icon_name} at {ICON_PATH}")
    
    # Create application
    app = QApplication(sys.argv)
    
    # Set application icon
    icon_path = os.path.join(ICON_PATH, "PySurf_Icon.ico")
    if os.path.exists(icon_path):
        app.setWindowIcon(QIcon(icon_path))
    
    # Set application metadata
    app.setApplicationName("PySurf Browser")
    app.setApplicationDisplayName("PySurf Browser")
    app.setApplicationVersion("1.6.1")
    app.setOrganizationName("PySurf")
    app.setFont(QFont("Segoe UI"))
    
    # Create and show main window
    window = MyMainWindow()
    window.show()
    
    sys.exit(app.exec_())
