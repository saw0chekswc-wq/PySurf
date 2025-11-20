"""
Qt version compatibility layer for PySurf
Supports both PyQt5 and PyQt6
"""
import sys

# Try to import PyQt6 first (preferred)
QT_VERSION = None
QT_VERSION_STR = None

try:
    from PyQt6.QtWidgets import *
    from PyQt6.QtCore import *
    from PyQt6.QtGui import *
    from PyQt6.QtWebEngineWidgets import *
    from PyQt6.QtWebEngineCore import *
    QT_VERSION = 6
    QT_VERSION_STR = "PyQt6"
    print("✓ Using PyQt6 with modern Chromium engine")
except ImportError:
    print("⚠ PyQt6 not found. Install with: pip install PyQt6 PyQt6-WebEngine")
    print("  Falling back to PyQt5...")
    try:
        from PyQt5.QtWidgets import *
        from PyQt5.QtCore import *
        from PyQt5.QtGui import *
        from PyQt5.QtWebEngineWidgets import *
        from PyQt5.QtWebEngineCore import *
        QT_VERSION = 5
        QT_VERSION_STR = "PyQt5"
        print("✓ Using PyQt5 (older Chromium engine)")
    except ImportError:
        print("✗ ERROR: Neither PyQt6 nor PyQt5 found!")
        print("  Please install one of them:")
        print("  - PyQt6: pip install PyQt6 PyQt6-WebEngine")
        print("  - PyQt5: pip install PyQt5 PyQtWebEngine")
        sys.exit(1)


def get_qt_version():
    """Get the Qt version being used"""
    return QT_VERSION


def get_qt_version_string():
    """Get the Qt version as a string"""
    return QT_VERSION_STR


def get_engine_info():
    """Get information about the rendering engine"""
    info = {
        "qt_version_major": QT_VERSION,
        "qt_version_string": QT_VERSION_STR,
        "pyqt_version": QT_VERSION_STR,
    }
    
    try:
        from PyQt6.QtCore import qVersion
        info["qt_runtime_version"] = qVersion()
        info["chromium_version"] = "108+" if QT_VERSION == 6 else "87-94"
        info["status"] = "✓ Using modern Chromium engine" if QT_VERSION == 6 else "⚠ Using older Chromium"
    except ImportError:
        try:
            from PyQt5.QtCore import qVersion
            info["qt_runtime_version"] = qVersion()
            info["chromium_version"] = "87-94"
            info["status"] = "⚠ Using older Chromium (consider upgrading to PyQt6)"
        except:
            info["qt_runtime_version"] = "Unknown"
            info["chromium_version"] = "Unknown"
            info["status"] = "✗ Unable to determine version"
    
    return info


def is_pyqt6():
    """Check if using PyQt6"""
    return QT_VERSION == 6


def is_pyqt5():
    """Check if using PyQt5"""
    return QT_VERSION == 5
