"""
Homepage widget
"""
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLineEdit, QPushButton,
    QLabel, QMenu, QAction, QDialog, QGridLayout
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont, QCursor

from ..config import SHORTCUTS_FILE
from ..utils.data_io import load_data, save_data


class ShortcutButton(QPushButton):
    """Button with context menu for shortcuts"""
    
    def __init__(self, name, url, remove_callback, *args, **kwargs):
        super().__init__(name, *args, **kwargs)
        self.url = url
        self.remove_callback = remove_callback
    
    def contextMenuEvent(self, e):
        """Show context menu on right click"""
        menu = QMenu(self)
        delete = QAction("Delete", self)
        delete.triggered.connect(lambda: self.remove_callback(self, self.url))
        menu.addAction(delete)
        menu.exec_(e.globalPos())


class HomePage(QWidget):
    """Homepage widget with search and shortcuts"""
    
    def __init__(self, main_window, is_incognito=False, parent=None):
        super().__init__(parent)
        self.main_window = main_window
        self.is_incognito = is_incognito
        
        main_layout = QVBoxLayout(self)
        main_layout.setAlignment(Qt.AlignCenter)
        
        # Title
        title_text = "PySurf Search"
        if self.is_incognito:
            title_text = "PySurf Incognito Search"
        
        title_label = QLabel(title_text)
        title_label.setFont(QFont("Segoe UI", 48))
        title_label.setAlignment(Qt.AlignCenter)
        
        # Search bar
        search_bar = QLineEdit()
        search_bar.setPlaceholderText("Search for anything...")
        search_bar.setFont(QFont("Arial", 18))
        
        search_button = QPushButton("Search")
        search_button.setFont(QFont("Arial", 18))
        
        def search():
            query = search_bar.text().strip()
            if query:
                self.main_window.open_new_tab(
                    self.main_window.current_search_engine['url'] + query
                )
        
        search_button.clicked.connect(search)
        search_bar.returnPressed.connect(search)
        
        # Shortcuts - using grid layout for compact tiles
        shortcuts_container = QWidget()
        shortcuts_layout = QGridLayout(shortcuts_container)
        shortcuts_layout.setSpacing(10)
        shortcuts_layout.setAlignment(Qt.AlignCenter)
        
        shortcuts_data = load_data(
            SHORTCUTS_FILE,
            default_data=[
                ("YouTube", "https://www.youtube.com"),
                ("Google", "https://www.google.com")
            ]
        )
        
        def refresh_shortcuts():
            # Clear layout
            while shortcuts_layout.count():
                item = shortcuts_layout.takeAt(0)
                if item.widget():
                    item.widget().deleteLater()
            
            # Add shortcuts in grid (max 6 per row)
            max_per_row = 6
            for i, (name, url) in enumerate(shortcuts_data):
                row = i // max_per_row
                col = i % max_per_row
                button = ShortcutButton(name, url, remove_shortcut)
                button.setFixedSize(120, 100)
                button.clicked.connect(
                    lambda ch, u=url: self.main_window.open_new_tab(u)
                )
                shortcuts_layout.addWidget(button, row, col)
            
            # Add "Add Shortcut" button at the end
            row = len(shortcuts_data) // max_per_row
            col = len(shortcuts_data) % max_per_row
            add_shortcut_button = QPushButton("+\nAdd")
            add_shortcut_button.setFixedSize(120, 100)
            add_shortcut_button.clicked.connect(add_shortcut_dialog)
            shortcuts_layout.addWidget(add_shortcut_button, row, col)
        
        def remove_shortcut(btn, url):
            nonlocal shortcuts_data
            shortcuts_data = [sc for sc in shortcuts_data if sc[1] != url]
            save_data(shortcuts_data, SHORTCUTS_FILE)
            refresh_shortcuts()
        
        def add_shortcut_dialog():
            dialog = QDialog(self)
            dialog.setWindowTitle("Add Shortcut")
            dialog.setFixedSize(300, 150)
            name_input = QLineEdit()
            name_input.setPlaceholderText("Name")
            url_input = QLineEdit()
            url_input.setPlaceholderText("URL (include https://)")
            ok_button = QPushButton("OK")
            
            def on_ok():
                name = name_input.text().strip()
                url = url_input.text().strip()
                if name and url:
                    shortcuts_data.append([name, url])
                    save_data(shortcuts_data, SHORTCUTS_FILE)
                    refresh_shortcuts()
                    dialog.accept()
            
            ok_button.clicked.connect(on_ok)
            dialog_layout = QVBoxLayout()
            dialog_layout.addWidget(name_input)
            dialog_layout.addWidget(url_input)
            dialog_layout.addWidget(ok_button)
            dialog.setLayout(dialog_layout)
            dialog.exec_()
        
        refresh_shortcuts()
        
        # Add widgets to layout
        main_layout.addWidget(title_label)
        main_layout.addWidget(search_bar)
        main_layout.addWidget(search_button)
        main_layout.addWidget(shortcuts_container)
