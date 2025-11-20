"""
Dialog windows for PySurf browser
"""
from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QPushButton, QLabel,
    QScrollArea, QWidget, QFrame, QProgressBar, QLineEdit, QMessageBox
)
from PyQt5.QtWebEngineWidgets import QWebEngineView, QWebEngineDownloadItem, QWebEnginePage
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont
import os


class DownloadsDialog(QDialog):
    """Dialog for managing downloads"""
    
    def __init__(self, main_window):
        super().__init__()
        self.setWindowTitle("Downloads")
        self.setMinimumSize(400, 300)
        self.main_window = main_window
        
        self.main_layout = QVBoxLayout()
        self.setLayout(self.main_layout)
        
        self.clear_button = QPushButton("Clear All Downloads")
        self.clear_button.clicked.connect(self.main_window.clear_all_downloads)
        self.main_layout.addWidget(self.clear_button)
        
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        self.downloads_container = QWidget()
        self.downloads_layout = QVBoxLayout(self.downloads_container)
        scroll_area.setWidget(self.downloads_container)
        self.main_layout.addWidget(scroll_area)

    def refresh_downloads(self):
        """Refresh downloads list"""
        from ..ui.main_window import downloads_list
        
        # Clear existing widgets
        for i in reversed(range(self.downloads_layout.count())):
            widget = self.downloads_layout.itemAt(i).widget()
            if widget:
                widget.deleteLater()
        
        all_downloads = list(downloads_list.values()) + self.main_window.downloads_data
        
        for download_info in all_downloads:
            frame = QFrame()
            frame.setObjectName("DownloadItem")
            layout = QHBoxLayout(frame)
            
            file_name = os.path.basename(download_info['path'])
            name_label = QLabel(file_name)
            layout.addWidget(name_label)
            
            if download_info['state'] == QWebEngineDownloadItem.DownloadInProgress:
                progress_bar = QProgressBar()
                
                if download_info['total_bytes'] > 0:
                    progress_bar.setValue(int(download_info.get('progress', 0) * 100))
                    status_text = f"{download_info['received_mb']:.2f} MB / {download_info['total_mb']:.2f} MB"
                else:
                    progress_bar.setRange(0, 0)
                    status_text = f"{download_info['received_mb']:.2f} MB / Unknown Size"
                
                status_label = QLabel(status_text)
                
                layout.addWidget(progress_bar)
                layout.addWidget(status_label)
                
                pause_btn = QPushButton("Pause")
                pause_btn.setCheckable(True)
                if download_info['q_object'].isPaused():
                    pause_btn.setText("Resume")
                    pause_btn.setChecked(True)
                
                pause_btn.toggled.connect(
                    lambda checked, d=download_info['q_object']: 
                    self.main_window.pause_resume_download(d, checked)
                )
                layout.addWidget(pause_btn)
                
                cancel_btn = QPushButton("Cancel")
                cancel_btn.clicked.connect(
                    lambda ch, d=download_info['q_object']: 
                    self.main_window.cancel_download(d)
                )
                layout.addWidget(cancel_btn)
            else:
                status_text = {
                    QWebEngineDownloadItem.DownloadCompleted: "Finished",
                    QWebEngineDownloadItem.DownloadCancelled: "Cancelled",
                    QWebEngineDownloadItem.DownloadInterrupted: "Interrupted",
                    QWebEngineDownloadItem.DownloadRequested: "Waiting...",
                }.get(download_info['state'], 'Unknown')
                
                status_label = QLabel(status_text)
                layout.addStretch()
                layout.addWidget(status_label)
                
                if download_info['state'] == QWebEngineDownloadItem.DownloadCompleted:
                    show_folder_btn = QPushButton("Show in Folder")
                    show_folder_btn.clicked.connect(
                        lambda ch, p=download_info['path']: 
                        self.main_window.show_in_folder(p)
                    )
                    layout.addWidget(show_folder_btn)
            
            self.downloads_layout.addWidget(frame)


class FindDialog(QDialog):
    """Dialog for finding text on page"""
    
    def __init__(self, webview: QWebEngineView):
        super().__init__()
        self.webview = webview
        self.setWindowTitle("Find on Page")
        self.setFixedSize(400, 100)
        self.setWindowFlags(Qt.WindowStaysOnTopHint)
        
        self.query_input = QLineEdit()
        self.query_input.setPlaceholderText("Type to search...")
        self.query_input.returnPressed.connect(self.next_match)
        
        self.prev_btn = QPushButton("Previous")
        self.next_btn = QPushButton("Next")
        self.result_label = QLabel("")
        
        h_layout = QHBoxLayout()
        h_layout.addWidget(self.query_input)
        h_layout.addWidget(self.prev_btn)
        h_layout.addWidget(self.next_btn)
        h_layout.addWidget(self.result_label)
        
        self.setLayout(h_layout)
        
        self.matches = 0
        self.current_index = 0
        
        self.query_input.textChanged.connect(self.start_search)
        self.next_btn.clicked.connect(self.next_match)
        self.prev_btn.clicked.connect(self.prev_match)
    
    def start_search(self, query):
        """Start searching for text"""
        if not query:
            self.webview.findText("", QWebEnginePage.FindFlags())
            self.result_label.clear()
            return
        
        def on_find_finished(matches):
            self.matches = matches
            if self.matches > 0:
                self.current_index = 0
                self.result_label.setText(f"1 of {self.matches}")
                self.webview.findText(query)
            else:
                self.result_label.setText("No results")
        
        self.webview.findText(query, QWebEnginePage.FindFlags(), on_find_finished)
    
    def next_match(self):
        """Go to next match"""
        if self.matches == 0:
            return
        self.current_index = (self.current_index + 1) % self.matches
        self.webview.findText(self.query_input.text())
        self.result_label.setText(f"{self.current_index+1} of {self.matches}")
    
    def prev_match(self):
        """Go to previous match"""
        if self.matches == 0:
            return
        self.current_index = (self.current_index - 1 + self.matches) % self.matches
        self.webview.findText(self.query_input.text(), QWebEnginePage.FindBackward)
        self.result_label.setText(f"{self.current_index+1} of {self.matches}")


class HistoryDialog(QDialog):
    """Dialog for browsing history"""
    
    def __init__(self, main_window):
        super().__init__()
        self.setWindowTitle("Browsing History")
        self.setMinimumSize(400, 300)
        self.main_window = main_window
        
        self.main_layout = QVBoxLayout()
        self.setLayout(self.main_layout)
        
        clear_button = QPushButton("Clear All History")
        clear_button.clicked.connect(self.main_window.delete_all_history)
        self.main_layout.addWidget(clear_button)
        
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        self.history_container = QWidget()
        self.history_layout = QVBoxLayout(self.history_container)
        scroll_area.setWidget(self.history_container)
        self.main_layout.addWidget(scroll_area)
    
    def refresh_history(self):
        """Refresh history list"""
        # Clear existing widgets
        for i in reversed(range(self.history_layout.count())):
            widget = self.history_layout.itemAt(i).widget()
            if widget:
                widget.deleteLater()
        
        for title, url in self.main_window.history_data:
            history_item_frame = QFrame()
            history_item_frame.setObjectName("HistoryItem")
            history_item_frame.setFrameShape(QFrame.StyledPanel)
            history_item_frame.setFrameShadow(QFrame.Sunken)
            
            history_row = QHBoxLayout(history_item_frame)
            title_label = QLabel(title)
            title_label.setWordWrap(True)
            url_label = QLabel(url)
            url_label.setWordWrap(True)
            
            delete_button = QPushButton("X")
            delete_button.setObjectName("DeleteButton")
            delete_button.setFixedSize(24, 24)
            delete_button.clicked.connect(
                lambda ch, t=title, u=url: 
                self.main_window.delete_history_item(t, u)
            )
            
            history_row.addWidget(title_label, 3)
            history_row.addWidget(url_label, 5)
            history_row.addStretch()
            history_row.addWidget(delete_button)
            
            self.history_layout.addWidget(history_item_frame)


class SecurityReportDialog(QDialog):
    """Dialog for security report"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Security Report")
        self.setMinimumSize(400, 200)
        self.main_layout = QVBoxLayout()
        self.setLayout(self.main_layout)
        
        self.status_label = QLabel()
        self.status_label.setFont(QFont("Arial", 16, QFont.Bold))
        self.status_label.setAlignment(Qt.AlignCenter)
        self.main_layout.addWidget(self.status_label)
        
        self.description_label = QLabel()
        self.description_label.setWordWrap(True)
        self.main_layout.addWidget(self.description_label)
        self.main_layout.addStretch()
    
    def show_report(self, status, description, color):
        """Show security report"""
        self.status_label.setText(status)
        self.status_label.setStyleSheet(f"color: {color};")
        self.description_label.setText(description)
        self.exec_()


class AboutDialog(QDialog):
    """Dialog showing information about PySurf and the rendering engine"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("About PySurf")
        self.setMinimumSize(500, 400)
        
        main_layout = QVBoxLayout()
        self.setLayout(main_layout)
        
        # Title
        title_label = QLabel("PySurf Browser")
        title_label.setFont(QFont("Arial", 24, QFont.Bold))
        title_label.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(title_label)
        
        # Version
        version_label = QLabel("Version 1.6.1")
        version_label.setFont(QFont("Arial", 12))
        version_label.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(version_label)
        
        # Description
        description_label = QLabel(
            "A Python-based web browser built with PyQt and QtWebEngine.\n"
            "Privacy-focused, lightweight, and customizable."
        )
        description_label.setWordWrap(True)
        description_label.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(description_label)
        
        main_layout.addSpacing(20)
        
        # Engine information
        from ..config import get_engine_info
        engine_info = get_engine_info()
        
        info_frame = QFrame()
        info_frame.setFrameShape(QFrame.StyledPanel)
        info_layout = QVBoxLayout(info_frame)
        
        info_title = QLabel("Rendering Engine Information")
        info_title.setFont(QFont("Arial", 14, QFont.Bold))
        info_layout.addWidget(info_title)
        
        # Qt version
        qt_label = QLabel(f"Qt Framework: {engine_info['qt_version_string']}")
        info_layout.addWidget(qt_label)
        
        # Qt runtime version
        qt_runtime_label = QLabel(f"Qt Runtime: {engine_info['qt_runtime_version']}")
        info_layout.addWidget(qt_runtime_label)
        
        # Chromium version
        chromium_label = QLabel(f"Chromium Engine: {engine_info['chromium_version']}")
        info_layout.addWidget(chromium_label)
        
        # Status
        status_label = QLabel(f"Status: {engine_info['status']}")
        status_label.setWordWrap(True)
        info_layout.addWidget(status_label)
        
        main_layout.addWidget(info_frame)
        
        # Recommendation for PyQt6
        if engine_info['qt_version_major'] == 5:
            recommendation_label = QLabel(
                "\n💡 Tip: For better performance and modern web standards support,\n"
                "consider upgrading to PyQt6:\n"
                "pip install PyQt6 PyQt6-WebEngine"
            )
            recommendation_label.setWordWrap(True)
            recommendation_label.setStyleSheet("color: #ff9800; padding: 10px;")
            main_layout.addWidget(recommendation_label)
        
        main_layout.addStretch()
        
        # Close button
        close_button = QPushButton("Close")
        close_button.clicked.connect(self.accept)
        main_layout.addWidget(close_button)
