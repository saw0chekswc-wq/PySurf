"""
Main window classes for PySurf browser
"""
from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLineEdit,
    QPushButton, QToolButton, QTabWidget, QMenu, QAction, QFileDialog, QMessageBox
)
from PyQt5.QtWebEngineWidgets import QWebEngineView, QWebEngineProfile, QWebEngineDownloadItem
from PyQt5.QtCore import Qt, QUrl, QSize, QProcess
from PyQt5.QtGui import QIcon, QKeySequence
import os
import sys
import uuid

from ..config import (
    ICON_PATH, SEARCH_ENGINES, BOOKMARKS_FILE, HISTORY_FILE,
    DOWNLOADS_FILE, SETTINGS_FILE
)


# Global list for incognito windows
incognito_windows = []

# Global downloads list
downloads_list = {}


def create_separator():
    """Create a horizontal separator line"""
    from PyQt5.QtWidgets import QFrame
    separator = QFrame()
    separator.setFrameShape(QFrame.HLine)
    separator.setFrameShadow(QFrame.Sunken)
    return separator


class BaseBrowserWindow(QMainWindow):
    """Base class for both normal and incognito browser windows"""
    
    def __init__(self, profile: QWebEngineProfile, is_incognito: bool = False):
        super().__init__()
        self.profile = profile
        self.is_incognito = is_incognito
        self.tab_security_status = {}
        self.ssl_errors_list = []
        self.blocked_requests = []
        
        # Search engines
        self.search_engines = SEARCH_ENGINES
        
        # Will be set by subclasses
        self.bookmarks_data = []
        self.history_data = []
        self.downloads_data = []
        self.settings = {}
        self.current_search_engine = None
        self.current_theme = "light"
        self.force_dark_mode_on_sites = False
        
        # UI components (will be initialized in setup_ui)
        self.tabs = None
        self.url_bar = None
        self.security_icon_button = None
        self.search_engine_button = None
        self.search_engine_menu = None
        self.theme_button = None
        self.bookmarks_menu = None
        # Note: dialogs are initialized by subclasses (lazy loading)
    
    def setup_ui(self):
        """Setup the user interface - to be called by subclasses"""
        main_container = QWidget()
        self.setCentralWidget(main_container)
        main_layout = QVBoxLayout(main_container)
        
        # URL bar layout with navigation buttons on the left
        url_layout = QHBoxLayout()
        
        # Security icon
        self.security_icon_button = QToolButton()
        self.security_icon_button.setIconSize(QSize(20, 20))
        self.security_icon_button.clicked.connect(self.show_security_report)
        url_layout.addWidget(self.security_icon_button)
        
        # Navigation buttons (back, forward, refresh) next to security icon
        back_btn = QToolButton()
        back_btn.setIcon(QIcon(os.path.join(ICON_PATH, "Back_Icon.svg")))
        back_btn.setIconSize(QSize(20, 20))
        back_btn.setToolTip("Back")
        back_btn.clicked.connect(self.back_button_clicked)
        url_layout.addWidget(back_btn)
        
        forward_btn = QToolButton()
        forward_btn.setIcon(QIcon(os.path.join(ICON_PATH, "Forward_Icon.svg")))
        forward_btn.setIconSize(QSize(20, 20))
        forward_btn.setToolTip("Forward")
        forward_btn.clicked.connect(self.forward_button_clicked)
        url_layout.addWidget(forward_btn)
        
        refresh_btn = QToolButton()
        refresh_btn.setIcon(QIcon(os.path.join(ICON_PATH, "Refresh_Icon.svg")))
        refresh_btn.setIconSize(QSize(20, 20))
        refresh_btn.setToolTip("Refresh")
        refresh_btn.clicked.connect(self.refresh_button_clicked)
        url_layout.addWidget(refresh_btn)
        
        # URL bar with loading indicator
        self.url_bar = QLineEdit()
        self.url_bar.setPlaceholderText("Enter URL or search...")
        url_layout.addWidget(self.url_bar)
        
        # Loading indicator (will be shown/hidden)
        from PyQt5.QtWidgets import QProgressBar
        self.loading_progress = QProgressBar()
        self.loading_progress.setMaximum(100)
        self.loading_progress.setTextVisible(False)
        self.loading_progress.setFixedHeight(3)
        self.loading_progress.hide()
        
        main_layout.addLayout(url_layout)
        main_layout.addWidget(self.loading_progress)
        self.url_bar.returnPressed.connect(self.navigate)
        
        # Content and sidebar layout
        content_and_sidebar_layout = QHBoxLayout()
        
        # Tabs
        self.tabs = QTabWidget()
        self.tabs.setTabsClosable(True)
        self.tabs.tabCloseRequested.connect(self.close_tab)
        self.tabs.currentChanged.connect(self.update_ui_on_tab_change)
        
        # Plus button in corner (right side)
        plus_button = QToolButton()
        plus_button.setText("+")
        plus_button.setFixedSize(32, 32)
        plus_button.setToolTip("New Tab")
        plus_button.setStyleSheet("""
            QToolButton {
                background-color: transparent;
                border: none;
                font-size: 20px;
                font-weight: bold;
            }
            QToolButton:hover {
                background-color: rgba(128, 128, 128, 0.2);
                border-radius: 4px;
            }
        """)
        plus_button.clicked.connect(self.create_homepage)
        self.tabs.setCornerWidget(plus_button, Qt.TopLeftCorner)
        
        content_and_sidebar_layout.addWidget(self.tabs, 1)
        
        # Sidebar - compact vertical layout
        sidebar = self.create_sidebar()
        content_and_sidebar_layout.addLayout(sidebar, 0)
        
        main_layout.addLayout(content_and_sidebar_layout)
    
    def create_sidebar(self) -> QVBoxLayout:
        """Create and return the sidebar layout - compact vertical buttons"""
        sidebar = QVBoxLayout()
        sidebar.setSpacing(8)
        sidebar.setContentsMargins(8, 8, 8, 8)
        
        # Search engine button
        self.search_engine_button = QToolButton()
        self.search_engine_button.setIconSize(QSize(24, 24))
        self.search_engine_button.setToolButtonStyle(Qt.ToolButtonTextOnly)
        self.search_engine_button.setPopupMode(QToolButton.InstantPopup)
        self.search_engine_menu = QMenu(self)
        self.search_engine_button.setMenu(self.search_engine_menu)
        self.search_engine_button.setFixedSize(48, 48)
        sidebar.addWidget(self.search_engine_button, 0, Qt.AlignCenter)
        self.update_search_engine_menu()
        self.update_search_engine_button_icon()
        
        # Theme button
        self.theme_button = QToolButton()
        self.theme_button.setIconSize(QSize(24, 24))
        self.theme_button.setFixedSize(48, 48)
        self.theme_button.clicked.connect(self.toggle_theme)
        sidebar.addWidget(self.theme_button, 0, Qt.AlignCenter)
        self.update_theme_button_icon()
        
        # Bookmarks button
        self.bookmarks_menu = QMenu(self)
        bookmarks_btn = QToolButton()
        bookmarks_btn.setIcon(QIcon(os.path.join(ICON_PATH, "Bookmarks_Icon.svg")))
        bookmarks_btn.setIconSize(QSize(24, 24))
        bookmarks_btn.setFixedSize(48, 48)
        bookmarks_btn.setPopupMode(QToolButton.InstantPopup)
        bookmarks_btn.setMenu(self.bookmarks_menu)
        sidebar.addWidget(bookmarks_btn, 0, Qt.AlignCenter)
        
        # Downloads button
        downloads_btn = QToolButton()
        downloads_btn.setIcon(QIcon(os.path.join(ICON_PATH, "Downloads_Icon.svg")))
        downloads_btn.setIconSize(QSize(24, 24))
        downloads_btn.setFixedSize(48, 48)
        downloads_btn.clicked.connect(self.show_downloads_dialog)
        sidebar.addWidget(downloads_btn, 0, Qt.AlignCenter)
        
        # History button
        history_btn = QToolButton()
        history_btn.setIcon(QIcon(os.path.join(ICON_PATH, "History_Icon.svg")))
        history_btn.setIconSize(QSize(24, 24))
        history_btn.setFixedSize(48, 48)
        history_btn.setToolTip("History")
        history_btn.clicked.connect(self.show_history_dialog)
        sidebar.addWidget(history_btn, 0, Qt.AlignCenter)
        
        # Password manager button
        password_btn = QToolButton()
        password_btn.setIcon(QIcon(os.path.join(ICON_PATH, "Password_Icon.svg")))
        password_btn.setIconSize(QSize(24, 24))
        password_btn.setFixedSize(48, 48)
        password_btn.setToolTip("Password Manager")
        password_btn.clicked.connect(self.show_password_manager)
        sidebar.addWidget(password_btn, 0, Qt.AlignCenter)
        
        # About button
        about_btn = QToolButton()
        about_btn.setText("ℹ")
        about_btn.setToolTip("About PySurf")
        about_btn.setFixedSize(48, 48)
        about_btn.clicked.connect(self.show_about_dialog)
        sidebar.addWidget(about_btn, 0, Qt.AlignCenter)
        
        sidebar.addStretch()
        
        return sidebar

    def navigate(self):
        """Navigate to URL from URL bar"""
        current_tab = self.tabs.currentWidget()
        text = self.url_bar.text()
        
        if not text.startswith("http://") and not text.startswith("https://"):
            if "." in text:
                text = "https://" + text
            else:
                text = self.current_search_engine['url'] + text
        
        # Import here to avoid circular dependency
        from .browser_tab import BrowserTab
        from .homepage import HomePage
        
        if isinstance(current_tab, BrowserTab):
            current_tab.browser.load(QUrl(text))
        elif isinstance(current_tab, HomePage):
            self.open_new_tab(text)
    
    def create_homepage(self):
        """Create and display homepage"""
        from .homepage import HomePage
        homepage_widget = HomePage(self, is_incognito=self.is_incognito)
        self.tabs.addTab(homepage_widget, "Home")
        self.tabs.setCurrentWidget(homepage_widget)
    
    def open_new_tab(self, url_string):
        """Open a new browser tab with the given URL"""
        from .browser_tab import BrowserTab
        
        if "." not in url_string:
            url_string = self.current_search_engine['url'] + url_string
        if not url_string.startswith("http"):
            url_string = "https://" + url_string
        
        browser_tab = BrowserTab(
            self.tabs, url_string, self, self.profile, 
            is_incognito=self.is_incognito
        )
        
        tab_index = self.tabs.addTab(browser_tab, "Loading...")
        self.tabs.setCurrentIndex(tab_index)
    
    def open_new_tab_page(self, qurl, is_incognito=False):
        """Open a new tab page (used by createWindow)"""
        from .browser_tab import BrowserTab
        
        browser_tab = BrowserTab(
            self.tabs, qurl.toString(), self, self.profile, is_incognito
        )
        tab_index = self.tabs.addTab(browser_tab, "Loading...")
        self.tabs.setCurrentIndex(tab_index)
        return browser_tab.browser.page()
    
    def switch_to_tab(self, index: int):
        """
        Switch to tab at index (no animations for performance)
        
        Args:
            index: Tab index to switch to
        """
        self.tabs.setCurrentIndex(index)
    
    def close_tab(self, i):
        """Close tab at index i"""
        if self.tabs.count() < 2:
            return
        w = self.tabs.widget(i)
        self.tabs.removeTab(i)
        w.deleteLater()
    
    def back_button_clicked(self):
        """Navigate back in current tab"""
        from .browser_tab import BrowserTab
        current_tab = self.tabs.currentWidget()
        if isinstance(current_tab, BrowserTab):
            current_tab.browser.back()
    
    def forward_button_clicked(self):
        """Navigate forward in current tab"""
        from .browser_tab import BrowserTab
        current_tab = self.tabs.currentWidget()
        if isinstance(current_tab, BrowserTab):
            current_tab.browser.forward()
    
    def refresh_button_clicked(self):
        """Refresh current tab"""
        from .browser_tab import BrowserTab
        current_tab = self.tabs.currentWidget()
        if isinstance(current_tab, BrowserTab):
            current_tab.browser.reload()
    
    def zoom_in(self):
        """Zoom in current tab"""
        from .browser_tab import BrowserTab
        current_tab = self.tabs.currentWidget()
        if isinstance(current_tab, BrowserTab):
            zoom = current_tab.browser.zoomFactor()
            new_zoom = min(zoom + 0.25, 3.0)
            current_tab.browser.setZoomFactor(new_zoom)
    
    def zoom_out(self):
        """Zoom out current tab"""
        from .browser_tab import BrowserTab
        current_tab = self.tabs.currentWidget()
        if isinstance(current_tab, BrowserTab):
            zoom = current_tab.browser.zoomFactor()
            new_zoom = max(zoom - 0.25, 0.25)
            current_tab.browser.setZoomFactor(new_zoom)

    def update_ui_on_tab_change(self):
        """Update UI when tab changes (no animations for performance)"""
        from .browser_tab import BrowserTab
        from .homepage import HomePage
        
        current_tab = self.tabs.currentWidget()
        
        # Update UI elements
        if isinstance(current_tab, BrowserTab):
            self.url_bar.setText(current_tab.browser.url().toString())
            self.update_security_icon(current_tab)
        elif isinstance(current_tab, HomePage):
            self.url_bar.clear()
            self.update_security_icon(current_tab)
        else:
            self.url_bar.clear()
            self.security_icon_button.setIcon(QIcon())
    
    def _handle_url_change(self, tab, qurl):
        """Handle URL change in a tab"""
        self.check_security(tab, qurl)
        
        if tab == self.tabs.currentWidget():
            self.url_bar.setText(qurl.toString())
    
    def set_search_engine(self, engine_name):
        """Set the search engine"""
        self.current_search_engine = self.search_engines[engine_name]
        self.settings['search_engine'] = engine_name
        from ..utils.data_io import save_data
        save_data(self.settings, SETTINGS_FILE)
        self.update_search_engine_button_icon()
    
    def update_search_engine_menu(self):
        """Update search engine menu"""
        self.search_engine_menu.clear()
        for name, data in self.search_engines.items():
            action = QAction(data['str'] + " - " + name, self)
            action.triggered.connect(lambda checked, n=name: self.set_search_engine(n))
            self.search_engine_menu.addAction(action)
    
    def update_search_engine_button_icon(self):
        """Update search engine button icon"""
        self.search_engine_button.setToolButtonStyle(Qt.ToolButtonTextOnly)
        self.search_engine_button.setText(self.current_search_engine['str'])
        self.search_engine_button.setIcon(QIcon())
    
    def toggle_theme(self):
        """Toggle between light and dark theme"""
        from ..ui.styles import apply_stylesheet
        from ..utils.data_io import save_data
        
        if self.current_theme == "light":
            self.current_theme = "dark"
        else:
            self.current_theme = "light"
        
        self.settings["theme"] = self.current_theme
        save_data(self.settings, SETTINGS_FILE)
        apply_stylesheet(self.current_theme)
        self.update_theme_button_icon()
        
        # Don't force dark mode on sites - it causes issues
        # Users can enable it separately if needed
    
    def update_theme_button_icon(self):
        """Update theme button icon"""
        if self.current_theme == "light":
            self.theme_button.setIcon(QIcon(os.path.join(ICON_PATH, "Light_Mode_Icon.svg")))
            self.theme_button.setToolTip("Switch to Dark Mode")
        else:
            self.theme_button.setIcon(QIcon(os.path.join(ICON_PATH, "Dark_Mode_Icon.svg")))
            self.theme_button.setToolTip("Switch to Light Mode")
        self.theme_button.setText("")
    
    def toggle_dark_mode_on_sites(self):
        """Toggle dark mode on all sites"""
        from ..utils.data_io import save_data
        from .browser_tab import BrowserTab
        
        self.force_dark_mode_on_sites = not self.force_dark_mode_on_sites
        self.settings['force_dark_mode'] = self.force_dark_mode_on_sites
        save_data(self.settings, SETTINGS_FILE)
        
        # Apply to all open tabs without reloading
        for i in range(self.tabs.count()):
            tab = self.tabs.widget(i)
            if isinstance(tab, BrowserTab):
                tab.apply_dark_mode(self.force_dark_mode_on_sites)

    def check_security(self, tab, qurl):
        """Check security status of URL"""
        url_str = qurl.toString()
        if url_str.startswith("https://"):
            tab.security_status = {
                "status": "Secure",
                "description": "Connection is secure.",
                "icon_path": os.path.join(ICON_PATH, "Safe_Icon.svg"),
                "icon_color": "#28a745"
            }
        elif url_str.startswith("http://"):
            tab.security_status = {
                "status": "Not Secure",
                "description": "Connection is not secure.",
                "icon_path": os.path.join(ICON_PATH, "Unsafe_Icon.svg"),
                "icon_color": "#dc3545"
            }
        else:
            tab.security_status = {
                "status": "Local Page",
                "description": "This is a local browser page.",
                "icon_path": os.path.join(ICON_PATH, "Local_Icon.svg"),
                "icon_color": "#6c757d"
            }
        
        self.update_security_icon(tab)
    
    def handle_ssl_errors(self, tab, ssl_errors):
        """Handle SSL errors"""
        error_descriptions = []
        for error in ssl_errors:
            error_descriptions.append(error.errorDescription())
        self.ssl_errors_list = list(set(error_descriptions))
        
        tab.security_status = {
            "status": "Connection Error",
            "description": "This site has a certificate issue. " + " ".join(self.ssl_errors_list),
            "icon_path": os.path.join(ICON_PATH, "Unsafe_Icon.svg"),
            "icon_color": "#ffc107"
        }
        self.update_security_icon(tab)
    
    def handle_request_blocked(self, tab):
        """Handle blocked request"""
        self.blocked_requests.append("A resource on this page was blocked for security reasons.")
        tab.security_status = {
            "status": "Blocked Content",
            "description": "Content on this page was blocked due to a security violation.",
            "icon_path": os.path.join(ICON_PATH, "Blocked_Icon.svg"),
            "icon_color": "#dc3545"
        }
        self.update_security_icon(tab)
    
    def update_security_icon(self, tab):
        """Update security icon"""
        from .browser_tab import BrowserTab
        from .homepage import HomePage
        
        if isinstance(tab, BrowserTab):
            icon_path = tab.security_status.get("icon_path")
            if icon_path and os.path.exists(icon_path):
                self.security_icon_button.setIcon(QIcon(icon_path))
            else:
                self.security_icon_button.setIcon(QIcon())
        elif isinstance(tab, HomePage):
            if self.is_incognito:
                self.security_icon_button.setIcon(QIcon(os.path.join(ICON_PATH, "Incognito_Icon.svg")))
            else:
                self.security_icon_button.setIcon(QIcon())
        else:
            self.security_icon_button.setIcon(QIcon())
    
    def show_security_report(self):
        """Show security report dialog"""
        from .browser_tab import BrowserTab
        
        current_tab = self.tabs.currentWidget()
        if not isinstance(current_tab, BrowserTab):
            return
        
        status = current_tab.security_status.get("status", "Unknown Status")
        description = current_tab.security_status.get("description", "No information available.")
        color = current_tab.security_status.get("icon_color", "#000000")
        self.security_report_dialog.show_report(status, description, color)
    
    def show_downloads_dialog(self):
        """Show downloads dialog"""
        self.downloads_dialog.refresh_downloads()
        self.downloads_dialog.show()
    
    def show_history_dialog(self):
        """Show history dialog - to be overridden by subclasses"""
        pass
    
    def show_password_manager(self):
        """Show password manager - to be overridden by subclasses"""
        pass
    
    def show_about_dialog(self):
        """Show about dialog with engine information"""
        from .dialogs import AboutDialog
        about_dialog = AboutDialog(self)
        about_dialog.exec_()
    
    def add_page_to_global_history(self, title, url):
        """Add page to history - to be overridden by subclasses"""
        pass
    
    def keyPressEvent(self, event):
        """Handle key press events"""
        if event.key() == Qt.Key_F11:
            if self.isFullScreen():
                self.showNormal()
            else:
                self.showFullScreen()
    
    def handle_fullscreen_request(self, request):
        """Handle fullscreen request"""
        if request.toggleOn():
            self.showFullScreen()
        else:
            self.showNormal()
        request.accept()
    
    def show_dev_tools_window(self):
        """Show developer tools window"""
        self.dev_tools_window = QWebEngineView()
        self.dev_tools_window.setUrl(QUrl("http://localhost:9000"))
        self.dev_tools_window.show()
