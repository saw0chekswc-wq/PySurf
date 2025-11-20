"""
Browser tab component
"""
from PyQt5.QtWidgets import QWidget, QVBoxLayout, QShortcut, QMessageBox
from PyQt5.QtWebEngineWidgets import QWebEngineView, QWebEngineProfile, QWebEngineSettings, QWebEngineScript
from PyQt5.QtCore import Qt, QUrl, pyqtSignal
from PyQt5.QtGui import QKeySequence

from ..config import DARK_MODE_CSS, DARK_MODE_REMOVE_CSS, BOOKMARKS_FILE
from ..utils.data_io import load_data, save_data


class BrowserTab(QWidget):
    """Browser tab widget containing a web view"""
    
    url_changed = pyqtSignal(QUrl)
    title_changed = pyqtSignal(str)
    
    def __init__(self, parent, url_string, main_window, profile, is_incognito=False):
        super().__init__(parent)
        
        self.browser = QWebEngineView()
        
        # Import here to avoid circular dependency
        from ..core.web_page import PySurfWebPage
        self.web_page = PySurfWebPage(main_window, profile, self.browser)
        self.browser.setPage(self.web_page)
        
        self.parent_tabs = parent
        self.main_window = main_window
        self.is_incognito = is_incognito
        self.security_status = {}
        
        # Find dialog
        from .dialogs import FindDialog
        self.find_dialog = FindDialog(self.browser)
        
        self.find_shortcut = QShortcut(QKeySequence("Ctrl+F"), self)
        self.find_shortcut.activated.connect(self.find_dialog.show)
        
        # Layout
        content_layout = QVBoxLayout(self)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.addWidget(self.browser)
        
        # Settings
        self.browser.settings().setAttribute(QWebEngineSettings.FullScreenSupportEnabled, True)
        self.browser.page().fullScreenRequested.connect(self.handle_fullscreen_request)
        self.browser.page().featurePermissionRequested.connect(self.handle_permission_request)
        
        # Connections
        self.browser.urlChanged.connect(lambda qurl: self.main_window._handle_url_change(self, qurl))
        self.browser.loadFinished.connect(self.update_tab_title)
        self.browser.loadFinished.connect(self.add_page_to_history)
        self.browser.loadFinished.connect(self.apply_dark_mode_if_needed)
        self.browser.loadFinished.connect(self.inject_password_capture)
        
        # Loading progress
        self.browser.loadStarted.connect(self.on_load_started)
        self.browser.loadProgress.connect(self.on_load_progress)
        self.browser.loadFinished.connect(self.on_load_finished)
        
        # Load URL
        self.browser.load(QUrl(url_string))

    def apply_dark_mode_if_needed(self):
        """Apply dark theme to websites if enabled"""
        # Disabled by default - causes issues with many sites
        pass
    
    def apply_dark_mode(self, enabled: bool):
        """Apply or remove dark mode from the current page"""
        if enabled:
            # Inject dark mode CSS
            script = QWebEngineScript()
            script.setName("dark_mode_injector")
            script.setSourceCode(DARK_MODE_CSS)
            script.setInjectionPoint(QWebEngineScript.DocumentReady)
            script.setWorldId(QWebEngineScript.MainWorld)
            script.setRunsOnSubFrames(True)
            self.browser.page().scripts().insert(script)
        else:
            # Remove dark mode by injecting removal script
            self.browser.page().runJavaScript(DARK_MODE_REMOVE_CSS)
    
    def handle_permission_request(self, origin, feature):
        """Handle permission requests from websites"""
        from PyQt5.QtWebEngineWidgets import QWebEnginePage
        
        feature_name = self.get_feature_name(feature)
        
        dialog = QMessageBox()
        dialog.setWindowTitle("Permission Request")
        dialog.setText(f"{origin.host()} is asking for access to your {feature_name}.")
        dialog.setStandardButtons(QMessageBox.Yes | QMessageBox.No)
        dialog.setDefaultButton(QMessageBox.Yes)
        
        result = dialog.exec_()
        
        if result == QMessageBox.Yes:
            self.browser.page().setFeaturePermission(origin, feature, 1)
        else:
            self.browser.page().setFeaturePermission(origin, feature, 0)
    
    def get_feature_name(self, feature):
        """Get human-readable feature name"""
        from PyQt5.QtWebEngineWidgets import QWebEnginePage
        
        feature_map = {
            QWebEnginePage.Geolocation: "Geolocation",
            QWebEnginePage.MediaAudioCapture: "Media Audio Capture (Microphone)",
            QWebEnginePage.MediaVideoCapture: "Media Video Capture (Camera)",
            QWebEnginePage.MediaAudioVideoCapture: "Media Audio and Video Capture",
            QWebEnginePage.MouseLock: "Mouse Lock",
            QWebEnginePage.DesktopVideoCapture: "Desktop Video Capture",
            QWebEnginePage.DesktopAudioVideoCapture: "Desktop Audio and Video Capture",
        }
        return feature_map.get(feature, "an unknown device")
    
    def update_tab_title(self):
        """Update tab title"""
        index = self.parent_tabs.indexOf(self)
        self.browser.page().runJavaScript(
            "document.title",
            lambda title: self.parent_tabs.setTabText(index, title or "New Tab")
        )
    
    def add_page_to_history(self):
        """Add page to history if not incognito"""
        if not self.is_incognito:
            title = self.browser.page().title()
            url = self.browser.url().toString()
            self.main_window.add_page_to_global_history(title, url)
    
    def handle_fullscreen_request(self, request):
        """Handle fullscreen request"""
        if request.toggleOn():
            self.main_window.showFullScreen()
        else:
            self.main_window.showNormal()
        request.accept()
    
    def add_current_to_bookmarks(self):
        """Add current page to bookmarks"""
        bookmarks_data = load_data(BOOKMARKS_FILE, default_data=[])
        title = self.browser.title()
        current_url = self.browser.url().toString()
        
        if not any(bm[1] == current_url for bm in bookmarks_data):
            bookmarks_data.append([title, current_url])
            save_data(bookmarks_data, BOOKMARKS_FILE)
            self.main_window.refresh_bookmarks_menu()
    
    def remove_bookmark(self, url_to_remove):
        """Remove bookmark"""
        bookmarks_data = load_data(BOOKMARKS_FILE, default_data=[])
        bookmarks_data = [bm for bm in bookmarks_data if bm[1] != url_to_remove]
        save_data(bookmarks_data, BOOKMARKS_FILE)
        self.main_window.refresh_bookmarks_menu()
    
    def on_load_started(self):
        """Handle load started"""
        if hasattr(self.main_window, 'loading_progress'):
            self.main_window.loading_progress.setValue(0)
            self.main_window.loading_progress.show()
    
    def on_load_progress(self, progress):
        """Handle load progress"""
        if hasattr(self.main_window, 'loading_progress'):
            self.main_window.loading_progress.setValue(progress)
    
    def on_load_finished(self, success):
        """Handle load finished"""
        if hasattr(self.main_window, 'loading_progress'):
            self.main_window.loading_progress.hide()
    
    def inject_password_capture(self):
        """Inject JavaScript to capture password forms and autofill"""
        if self.is_incognito:
            return
        
        # Check if we have saved password for this domain
        domain = self.browser.url().host()
        saved_password = self.main_window.password_manager.get_password(domain)
        
        if saved_password:
            # Autofill saved credentials
            autofill_js = f"""
            (function() {{
                var forms = document.querySelectorAll('form');
                forms.forEach(function(form) {{
                    var passwordField = form.querySelector('input[type="password"]');
                    var usernameField = form.querySelector('input[type="text"], input[type="email"], input[name*="user"], input[name*="email"], input[name*="login"]');
                    
                    if (passwordField && usernameField) {{
                        usernameField.value = '{saved_password['username']}';
                        passwordField.value = '{saved_password['password']}';
                        
                        // Trigger input events
                        usernameField.dispatchEvent(new Event('input', {{ bubbles: true }}));
                        passwordField.dispatchEvent(new Event('input', {{ bubbles: true }}));
                    }}
                }});
            }})();
            """
            self.browser.page().runJavaScript(autofill_js)
        
        # Inject password capture code
        js_code = """
        (function() {
            // Find all forms with password fields
            var forms = document.querySelectorAll('form');
            forms.forEach(function(form) {
                var passwordField = form.querySelector('input[type="password"]');
                var usernameField = form.querySelector('input[type="text"], input[type="email"], input[name*="user"], input[name*="email"], input[name*="login"]');
                
                if (passwordField && usernameField) {
                    form.addEventListener('submit', function(e) {
                        var username = usernameField.value;
                        var password = passwordField.value;
                        
                        if (username && password) {
                            // Send to Python
                            window.pysurf_credentials = {
                                username: username,
                                password: password,
                                domain: window.location.hostname
                            };
                        }
                    });
                }
            });
        })();
        """
        
        self.browser.page().runJavaScript(js_code)
        
        # Check for captured credentials periodically
        self.browser.page().runJavaScript(
            "window.pysurf_credentials",
            self.handle_captured_credentials
        )
    
    def handle_captured_credentials(self, credentials):
        """Handle captured login credentials"""
        if not credentials or self.is_incognito:
            return
        
        domain = credentials.get('domain')
        username = credentials.get('username')
        password = credentials.get('password')
        
        if domain and username and password:
            # Check if password already saved
            saved = self.main_window.password_manager.get_password(domain)
            
            if not saved or saved['username'] != username or saved['password'] != password:
                # Ask user to save
                from ..features.passwords import SavePasswordDialog
                dialog = SavePasswordDialog(domain, username, password, self.main_window)
                
                if dialog.exec_() and dialog.saved:
                    self.main_window.password_manager.save_password(
                        domain, dialog.username, dialog.password
                    )
            
            # Clear the captured credentials
            self.browser.page().runJavaScript("delete window.pysurf_credentials;")
