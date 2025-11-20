"""
Custom QWebEnginePage implementation
"""
from PyQt5.QtWebEngineWidgets import QWebEnginePage
from PyQt5.QtCore import QUrl


class PySurfWebPage(QWebEnginePage):
    """Custom web page with SSL error handling, window creation, and error pages"""
    
    def __init__(self, main_window, profile, parent=None):
        super().__init__(profile, parent)
        self.main_window = main_window
        self.is_incognito = main_window.is_incognito
        
        # Connect to loadFinished signal for error handling
        self.loadFinished.connect(self.handle_load_finished)
    
    def certificateError(self, certificateError):
        """Handle SSL certificate errors"""
        current_tab = self.parent().parent()
        self.main_window.handle_ssl_errors(current_tab, [certificateError])
        return True
    
    def javaScriptConsoleMessage(self, level, message, lineNumber, sourceID):
        """Suppress JavaScript console messages"""
        pass
    
    def createWindow(self, window_type):
        """Create new window/tab when requested by JavaScript"""
        return self.main_window.open_new_tab_page(
            QUrl("about:blank"),
            is_incognito=self.is_incognito
        )
    
    def handle_load_finished(self, success: bool):
        """Handle page load completion"""
        if not success:
            error_html = self.generate_error_page()
            self.setHtml(error_html, self.url())
    
    def generate_error_page(self) -> str:
        """
        Generate HTML for error page
        
        Returns:
            HTML string for error page
        """
        url = self.url().toString()
        
        return f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Page Load Error</title>
            <style>
                body {{
                    font-family: 'Segoe UI', Arial, sans-serif;
                    text-align: center;
                    padding: 50px;
                    background-color: #f5f5f5;
                    color: #333;
                }}
                .error-container {{
                    max-width: 600px;
                    margin: 0 auto;
                    background: white;
                    padding: 40px;
                    border-radius: 10px;
                    box-shadow: 0 2px 10px rgba(0,0,0,0.1);
                }}
                h1 {{
                    color: #dc3545;
                    font-size: 48px;
                    margin: 0 0 20px 0;
                }}
                h2 {{
                    color: #555;
                    font-size: 24px;
                    margin: 0 0 20px 0;
                }}
                p {{
                    color: #666;
                    font-size: 16px;
                    line-height: 1.6;
                    margin: 20px 0;
                }}
                .url {{
                    background: #f8f9fa;
                    padding: 10px;
                    border-radius: 5px;
                    word-break: break-all;
                    font-family: monospace;
                    color: #495057;
                }}
                button {{
                    background-color: #5d9cec;
                    color: white;
                    border: none;
                    padding: 12px 30px;
                    font-size: 16px;
                    border-radius: 5px;
                    cursor: pointer;
                    margin: 10px 5px;
                    transition: background-color 0.2s;
                }}
                button:hover {{
                    background-color: #4a89dc;
                }}
                .suggestions {{
                    text-align: left;
                    margin: 30px 0;
                }}
                .suggestions ul {{
                    padding-left: 20px;
                }}
                .suggestions li {{
                    margin: 10px 0;
                    color: #666;
                }}
            </style>
        </head>
        <body>
            <div class="error-container">
                <h1>⚠️</h1>
                <h2>Unable to Load Page</h2>
                <p>The page at <span class="url">{url}</span> could not be loaded.</p>
                
                <div class="suggestions">
                    <p><strong>Possible reasons:</strong></p>
                    <ul>
                        <li>No internet connection</li>
                        <li>The website is down or unavailable</li>
                        <li>The URL might be incorrect</li>
                        <li>Firewall or network restrictions</li>
                    </ul>
                </div>
                
                <button onclick="location.reload()">Try Again</button>
                <button onclick="history.back()">Go Back</button>
            </div>
        </body>
        </html>
        """
