"""
Password manager for PySurf browser
Securely stores and autofills login credentials
"""
import json
import os
import base64
from cryptography.fernet import Fernet
from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QTableWidget, QTableWidgetItem, QMessageBox,
    QHeaderView, QCheckBox
)
from PyQt5.QtCore import Qt


class PasswordManager:
    """Manages password storage and retrieval"""
    
    def __init__(self, passwords_file):
        self.passwords_file = passwords_file
        self.key = self._get_or_create_key()
        self.cipher = Fernet(self.key)
        self.passwords = self._load_passwords()
    
    def _get_or_create_key(self):
        """Get or create encryption key"""
        key_file = os.path.join(os.path.dirname(self.passwords_file), 'key.key')
        
        if os.path.exists(key_file):
            with open(key_file, 'rb') as f:
                return f.read()
        else:
            key = Fernet.generate_key()
            os.makedirs(os.path.dirname(key_file), exist_ok=True)
            with open(key_file, 'wb') as f:
                f.write(key)
            return key
    
    def _load_passwords(self):
        """Load passwords from file"""
        if not os.path.exists(self.passwords_file):
            return {}
        
        try:
            with open(self.passwords_file, 'r', encoding='utf-8') as f:
                encrypted_data = json.load(f)
                
            passwords = {}
            for domain, data in encrypted_data.items():
                passwords[domain] = {
                    'username': self._decrypt(data['username']),
                    'password': self._decrypt(data['password'])
                }
            return passwords
        except:
            return {}
    
    def _save_passwords(self):
        """Save passwords to file"""
        encrypted_data = {}
        for domain, data in self.passwords.items():
            encrypted_data[domain] = {
                'username': self._encrypt(data['username']),
                'password': self._encrypt(data['password'])
            }
        
        os.makedirs(os.path.dirname(self.passwords_file), exist_ok=True)
        with open(self.passwords_file, 'w', encoding='utf-8') as f:
            json.dump(encrypted_data, f, indent=2)
    
    def _encrypt(self, text):
        """Encrypt text"""
        return self.cipher.encrypt(text.encode()).decode()
    
    def _decrypt(self, encrypted_text):
        """Decrypt text"""
        return self.cipher.decrypt(encrypted_text.encode()).decode()
    
    def save_password(self, domain, username, password):
        """Save password for domain"""
        self.passwords[domain] = {
            'username': username,
            'password': password
        }
        self._save_passwords()
    
    def get_password(self, domain):
        """Get password for domain"""
        return self.passwords.get(domain)
    
    def delete_password(self, domain):
        """Delete password for domain"""
        if domain in self.passwords:
            del self.passwords[domain]
            self._save_passwords()
    
    def get_all_domains(self):
        """Get all saved domains"""
        return list(self.passwords.keys())


class SavePasswordDialog(QDialog):
    """Dialog to save password"""
    
    def __init__(self, domain, username="", password="", parent=None):
        super().__init__(parent)
        self.domain = domain
        self.username = username
        self.password = password
        self.saved = False
        
        self.setWindowTitle("Save Password")
        self.setMinimumSize(450, 250)
        
        layout = QVBoxLayout(self)
        layout.setSpacing(10)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Domain
        domain_label = QLabel(f"Save password for: {domain}")
        domain_label.setStyleSheet("font-weight: bold; font-size: 12pt;")
        layout.addWidget(domain_label)
        
        layout.addSpacing(10)
        
        # Username
        layout.addWidget(QLabel("Username:"))
        self.username_input = QLineEdit(username)
        layout.addWidget(self.username_input)
        
        # Password
        layout.addWidget(QLabel("Password:"))
        self.password_input = QLineEdit(password)
        self.password_input.setEchoMode(QLineEdit.Password)
        layout.addWidget(self.password_input)
        
        # Show password checkbox
        self.show_password_cb = QCheckBox("Show password")
        self.show_password_cb.stateChanged.connect(self.toggle_password_visibility)
        layout.addWidget(self.show_password_cb)
        
        # Buttons
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        
        save_btn = QPushButton()
        save_btn.setText("Save")
        save_btn.setMinimumSize(80, 32)
        save_btn.setDefault(True)
        save_btn.clicked.connect(self.save)
        
        cancel_btn = QPushButton()
        cancel_btn.setText("Cancel")
        cancel_btn.setMinimumSize(80, 32)
        cancel_btn.clicked.connect(self.reject)
        
        button_layout.addWidget(save_btn)
        button_layout.addWidget(cancel_btn)
        layout.addLayout(button_layout)
    
    def toggle_password_visibility(self, state):
        """Toggle password visibility"""
        if state == Qt.Checked:
            self.password_input.setEchoMode(QLineEdit.Normal)
        else:
            self.password_input.setEchoMode(QLineEdit.Password)
    
    def save(self):
        """Save password"""
        self.username = self.username_input.text().strip()
        self.password = self.password_input.text()
        
        if not self.username or not self.password:
            QMessageBox.warning(self, "Error", "Username and password cannot be empty!")
            return
        
        self.saved = True
        self.accept()


class PasswordManagerDialog(QDialog):
    """Dialog to manage saved passwords"""
    
    def __init__(self, password_manager, parent=None):
        super().__init__(parent)
        self.password_manager = password_manager
        
        self.setWindowTitle("Password Manager")
        self.resize(600, 400)
        
        layout = QVBoxLayout(self)
        
        # Title
        title = QLabel("Saved Passwords")
        title.setStyleSheet("font-size: 16px; font-weight: bold;")
        layout.addWidget(title)
        
        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(3)
        self.table.setHorizontalHeaderLabels(["Domain", "Username", "Actions"])
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeToContents)
        layout.addWidget(self.table)
        
        # Buttons
        button_layout = QHBoxLayout()
        add_btn = QPushButton("Add Password")
        add_btn.clicked.connect(self.add_password_manually)
        refresh_btn = QPushButton("Refresh")
        refresh_btn.clicked.connect(self.refresh_table)
        close_btn = QPushButton("Close")
        close_btn.clicked.connect(self.accept)
        
        button_layout.addWidget(add_btn)
        button_layout.addWidget(refresh_btn)
        button_layout.addStretch()
        button_layout.addWidget(close_btn)
        layout.addLayout(button_layout)
        
        self.refresh_table()
    
    def refresh_table(self):
        """Refresh password table"""
        self.table.setRowCount(0)
        
        domains = self.password_manager.get_all_domains()
        for domain in sorted(domains):
            data = self.password_manager.get_password(domain)
            
            row = self.table.rowCount()
            self.table.insertRow(row)
            
            # Domain
            self.table.setItem(row, 0, QTableWidgetItem(domain))
            
            # Username
            self.table.setItem(row, 1, QTableWidgetItem(data['username']))
            
            # Delete button
            delete_btn = QPushButton("Delete")
            delete_btn.clicked.connect(lambda checked, d=domain: self.delete_password(d))
            self.table.setCellWidget(row, 2, delete_btn)
    
    def delete_password(self, domain):
        """Delete password"""
        reply = QMessageBox.question(
            self, "Confirm Delete",
            f"Delete password for {domain}?",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self.password_manager.delete_password(domain)
            self.refresh_table()
    
    def add_password_manually(self):
        """Add password manually"""
        # Create custom dialog for manual password entry
        dialog = QDialog(self)
        dialog.setWindowTitle("Add Password Manually")
        dialog.setMinimumSize(450, 300)
        
        layout = QVBoxLayout(dialog)
        layout.setSpacing(10)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Title
        title_label = QLabel("Add new password:")
        title_label.setStyleSheet("font-weight: bold; font-size: 12pt;")
        layout.addWidget(title_label)
        
        layout.addSpacing(10)
        
        # Domain
        layout.addWidget(QLabel("Website domain (e.g., google.com):"))
        domain_input = QLineEdit()
        domain_input.setPlaceholderText("example.com")
        layout.addWidget(domain_input)
        
        # Username
        layout.addWidget(QLabel("Username:"))
        username_input = QLineEdit()
        username_input.setPlaceholderText("your_username")
        layout.addWidget(username_input)
        
        # Password
        layout.addWidget(QLabel("Password:"))
        password_input = QLineEdit()
        password_input.setEchoMode(QLineEdit.Password)
        password_input.setPlaceholderText("your_password")
        layout.addWidget(password_input)
        
        # Show password checkbox
        show_password_cb = QCheckBox("Show password")
        show_password_cb.stateChanged.connect(
            lambda state: password_input.setEchoMode(
                QLineEdit.Normal if state == Qt.Checked else QLineEdit.Password
            )
        )
        layout.addWidget(show_password_cb)
        
        layout.addStretch()
        
        # Buttons
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        
        save_btn = QPushButton("Save")
        save_btn.setMinimumSize(80, 32)
        save_btn.setDefault(True)
        
        cancel_btn = QPushButton("Cancel")
        cancel_btn.setMinimumSize(80, 32)
        
        button_layout.addWidget(save_btn)
        button_layout.addWidget(cancel_btn)
        layout.addLayout(button_layout)
        
        # Connect buttons
        cancel_btn.clicked.connect(dialog.reject)
        
        def save_password():
            domain = domain_input.text().strip()
            username = username_input.text().strip()
            password = password_input.text()
            
            if not domain:
                QMessageBox.warning(dialog, "Error", "Please enter a website domain!")
                return
            
            if not username or not password:
                QMessageBox.warning(dialog, "Error", "Username and password cannot be empty!")
                return
            
            self.password_manager.save_password(domain, username, password)
            self.refresh_table()
            QMessageBox.information(dialog, "Success", f"Password saved for {domain}")
            dialog.accept()
        
        save_btn.clicked.connect(save_password)
        
        dialog.exec_()
