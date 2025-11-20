"""
Stylesheet management for PySurf browser
"""
from PyQt5.QtWidgets import QApplication
import qtmodern.styles


def apply_stylesheet(theme: str):
    """
    Apply stylesheet theme to application
    
    Args:
        theme: "light" or "dark"
    """
    app = QApplication.instance()
    
    if theme == "light":
        qtmodern.styles.light(app)
        app.setStyleSheet("""
            /* Buttons with smooth transitions */
            QPushButton {
                background-color: #ffffff; 
                color: black; 
                border: 1px solid #e0e0e0; 
                padding: 8px 16px; 
                border-radius: 8px;
            }
            QPushButton:hover {
                border: 1px solid #aeb6bf;
                background-color: #f5f5f5;
            }
            QPushButton:pressed {
                background-color: #e0e0e0;
            }
            
            /* Input fields */
            QLineEdit {
                border: 1px solid #ccc; 
                border-radius: 4px; 
                padding: 6px; 
                background-color: #ffffff; 
                color: black;
            }
            QLineEdit:focus {
                border: 1px solid #5d9cec;
            }
            
            /* Tab widget with smooth transitions */
            QTabWidget::pane {
                border: 1px solid #ccc; 
                border-radius: 4px; 
                background-color: #f0f0f0;
            }
            QTabBar::tab {
                background: #ecf0f1; 
                padding: 8px 16px; 
                margin: 2px; 
                border-top-left-radius: 6px; 
                border-top-right-radius: 6px;
            }
            QTabBar::tab:hover {
                background: #d5dbdb;
            }
            QTabBar::tab:selected {
                background: #aeb6bf; 
                font-weight: bold;
            }
            
            /* Labels */
            QLabel {color: #2c3e50;}
            
            /* Dialogs */
            QDialog {background-color: #f8f9fa;}
            
            /* Tool buttons with hover effects */
            QToolButton {
                background-color: #f5f5f5; 
                color: black; 
                border: 1px solid #d0d0d0; 
                padding: 6px; 
                border-radius: 8px;
            }
            QToolButton:hover {
                background-color: #e8e8e8;
                border: 1px solid #aeb6bf;
            }
            QToolButton:pressed {
                background-color: #d8d8d8;
                border: 1px solid #999999;
            }
            
            /* History and download items */
            QFrame#HistoryItem, QFrame#DownloadItem {
                border: 1px solid #ccc; 
                border-radius: 5px; 
                margin: 5px; 
                background-color: #f0f0f0;
            }
            QFrame#HistoryItem:hover, QFrame#DownloadItem:hover {
                background-color: #e8e8e8;
            }
            
            /* Delete button */
            QPushButton.DeleteButton {
                background-color: #dc3545; 
                color: white; 
                border-radius: 4px; 
                padding: 4px 8px; 
                font-weight: bold; 
                border: none;
            }
            QPushButton.DeleteButton:hover {
                background-color: #c82333;
            }
            QPushButton.DeleteButton:pressed {
                background-color: #bd2130;
            }
            
            /* Progress bar */
            QProgressBar {
                border: none; 
                border-radius: 0px; 
                text-align: center; 
                color: black;
                background-color: transparent;
            }
            QProgressBar::chunk {
                background-color: #5d9cec;
                border-radius: 0px;
            }
            
            /* Menu with smooth transitions */
            QMenu {
                background-color: #ffffff; 
                border: 1px solid #ccc;
            }
            QMenu::item {
                padding: 5px 15px; 
                color: black;
            }
            QMenu::item:selected {
                background-color: #aeb6bf;
            }
        """)
    else:
        qtmodern.styles.dark(app)
        app.setStyleSheet("""
            /* Buttons with smooth transitions */
            QPushButton {
                background-color: #2a2a2a; 
                color: #eeeeee; 
                border: 1px solid #444444; 
                padding: 8px 16px; 
                border-radius: 8px;
            }
            QPushButton:hover {
                border: 1px solid #666666;
                background-color: #3a3a3a;
            }
            QPushButton:pressed {
                background-color: #1a1a1a;
            }
            
            /* Input fields */
            QLineEdit {
                border: 1px solid #555555; 
                border-radius: 4px; 
                padding: 6px; 
                background-color: #333333; 
                color: #eeeeee;
            }
            QLineEdit:focus {
                border: 1px solid #5d9cec;
            }
            
            /* Tab widget with smooth transitions */
            QTabWidget::pane {
                border: 1px solid #555555; 
                border-radius: 4px; 
                background-color: #222222;
            }
            QTabBar::tab {
                background: #333333; 
                padding: 8px 16px; 
                margin: 2px; 
                border-top-left-radius: 6px; 
                border-top-right-radius: 6px; 
                color: #eeeeee;
            }
            QTabBar::tab:hover {
                background: #444444;
            }
            QTabBar::tab:selected {
                background: #555555; 
                font-weight: bold; 
                color: #ffffff;
            }
            
            /* Labels */
            QLabel {color: #eeeeee;}
            
            /* Dialogs */
            QDialog {background-color: #333333;}
            
            /* Tool buttons with hover effects */
            QToolButton {
                background-color: #3a3a3a; 
                color: #eeeeee; 
                border: 1px solid #4a4a4a; 
                padding: 6px; 
                border-radius: 8px;
            }
            QToolButton:hover {
                background-color: #4a4a4a;
                border: 1px solid #666666;
            }
            QToolButton:pressed {
                background-color: #2a2a2a;
                border: 1px solid #555555;
            }
            
            /* History and download items */
            QFrame#HistoryItem, QFrame#DownloadItem {
                border: 1px solid #555555; 
                border-radius: 5px; 
                margin: 5px; 
                background-color: #444444;
            }
            QFrame#HistoryItem:hover, QFrame#DownloadItem:hover {
                background-color: #555555;
            }
            
            /* Delete button */
            QPushButton.DeleteButton {
                background-color: #882222; 
                color: white; 
                border-radius: 4px; 
                padding: 4px 8px; 
                font-weight: bold; 
                border: none;
            }
            QPushButton.DeleteButton:hover {
                background-color: #aa3333;
            }
            QPushButton.DeleteButton:pressed {
                background-color: #cc4444;
            }
            
            /* Progress bar */
            QProgressBar {
                border: none; 
                border-radius: 0px; 
                text-align: center; 
                color: #eeeeee;
                background-color: transparent;
            }
            QProgressBar::chunk {
                background-color: #5d9cec;
                border-radius: 0px;
            }
            
            /* Menu with smooth transitions */
            QMenu {
                background-color: #333333; 
                border: 1px solid #555555;
            }
            QMenu::item {
                padding: 5px 15px; 
                color: #eeeeee;
            }
            QMenu::item:selected {
                background-color: #555555;
            }
        """)


def get_stylesheet(theme: str) -> str:
    """
    Get stylesheet string for theme
    
    Args:
        theme: "light" or "dark"
        
    Returns:
        Stylesheet string
    """
    # This function can be used to get stylesheet without applying it
    # For now, just return empty string as we apply directly
    return ""
