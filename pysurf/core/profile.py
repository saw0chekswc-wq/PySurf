"""
Profile management for PySurf browser
Handles web engine profiles and privacy settings
"""
import os
from PyQt5.QtWebEngineWidgets import QWebEngineProfile, QWebEngineSettings


class ProfileManager:
    """Manager for web engine profiles"""
    
    @staticmethod
    def create_default_profile():
        """
        Create default profile for normal browsing
        
        Returns:
            QWebEngineProfile: Configured default profile
        """
        profile = QWebEngineProfile.defaultProfile()
        ProfileManager.configure_privacy_settings(profile, incognito=False)
        ProfileManager.configure_modern_rendering(profile)
        ProfileManager.configure_cache(profile)
        return profile
    
    @staticmethod
    def create_incognito_profile():
        """
        Create incognito profile with no persistence
        
        Returns:
            QWebEngineProfile: Configured incognito profile
        """
        import uuid
        profile = QWebEngineProfile(f"incognito_profile_{uuid.uuid4()}")
        profile.setPersistentCookiesPolicy(QWebEngineProfile.NoPersistentCookies)
        profile.setCachePath("")
        profile.setPersistentStoragePath("")
        
        ProfileManager.configure_privacy_settings(profile, incognito=True)
        ProfileManager.configure_modern_rendering(profile)
        return profile
    
    @staticmethod
    def configure_privacy_settings(profile: QWebEngineProfile, incognito: bool = False):
        """
        Configure enhanced privacy settings for profile
        
        Args:
            profile: QWebEngineProfile to configure
            incognito: Whether this is an incognito profile
        """
        # Cookie policy
        if incognito:
            profile.setPersistentCookiesPolicy(QWebEngineProfile.NoPersistentCookies)
        else:
            profile.setPersistentCookiesPolicy(QWebEngineProfile.AllowPersistentCookies)
        
        # Web settings
        settings = profile.settings()
        
        # Enable necessary features
        settings.setAttribute(QWebEngineSettings.JavascriptEnabled, True)
        settings.setAttribute(QWebEngineSettings.LocalStorageEnabled, True)
        settings.setAttribute(QWebEngineSettings.JavascriptCanOpenWindows, True)
        
        # Disable tracking and privacy-invasive features
        settings.setAttribute(QWebEngineSettings.PluginsEnabled, False)
        settings.setAttribute(QWebEngineSettings.JavascriptCanAccessClipboard, False)
        settings.setAttribute(QWebEngineSettings.LocalContentCanAccessRemoteUrls, False)
        settings.setAttribute(QWebEngineSettings.XSSAuditingEnabled, True)
        settings.setAttribute(QWebEngineSettings.SpatialNavigationEnabled, False)
        settings.setAttribute(QWebEngineSettings.HyperlinkAuditingEnabled, False)  # Disable ping tracking
        
        # User agent - use generic to avoid fingerprinting
        profile.setHttpUserAgent(
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
            "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        )
        
        # Optimized Chromium flags for maximum performance
        chromium_flags = [
            "--disable-background-networking",
            "--disable-sync",
            "--disable-translate",
            "--disable-component-update",
            "--disable-domain-reliability",
            "--no-pings",
            "--disable-breakpad",
            "--disable-crash-reporter",
            "--enable-gpu-rasterization",  # GPU acceleration
            "--enable-zero-copy",  # Better memory performance
            "--enable-features=VaapiVideoDecoder",  # Hardware video decode
            "--ignore-gpu-blocklist",  # Use GPU even if blocklisted
            "--enable-accelerated-video-decode",  # Hardware decode
            "--enable-accelerated-2d-canvas",  # GPU canvas
        ]
        
        # Apply flags to environment
        current_flags = os.environ.get("QTWEBENGINE_CHROMIUM_FLAGS", "")
        new_flags = " ".join(chromium_flags)
        
        # Only add if not already present
        if new_flags not in current_flags:
            os.environ["QTWEBENGINE_CHROMIUM_FLAGS"] = f"{current_flags} {new_flags}".strip()
    
    @staticmethod
    def configure_modern_rendering(profile: QWebEngineProfile):
        """
        Configure for best visual experience and modern web standards
        
        Args:
            profile: QWebEngineProfile to configure
        """
        settings = profile.settings()
        
        # Enable all visual features
        settings.setAttribute(QWebEngineSettings.WebGLEnabled, True)
        settings.setAttribute(QWebEngineSettings.Accelerated2dCanvasEnabled, True)
        settings.setAttribute(QWebEngineSettings.AutoLoadIconsForPage, True)
        settings.setAttribute(QWebEngineSettings.TouchIconsEnabled, True)
        settings.setAttribute(QWebEngineSettings.FocusOnNavigationEnabled, True)
        settings.setAttribute(QWebEngineSettings.AllowRunningInsecureContent, False)
        
        # Font settings
        settings.setFontFamily(QWebEngineSettings.StandardFont, "Segoe UI")
        settings.setFontFamily(QWebEngineSettings.SansSerifFont, "Segoe UI")
        settings.setFontSize(QWebEngineSettings.DefaultFontSize, 16)
        settings.setFontSize(QWebEngineSettings.MinimumFontSize, 10)
    
    @staticmethod
    def configure_cache(profile: QWebEngineProfile, cache_size_mb: int = 500):
        """
        Configure intelligent caching for faster loading
        
        Args:
            profile: QWebEngineProfile to configure
            cache_size_mb: Maximum cache size in megabytes (default 500MB for speed)
        """
        cache_path = os.path.join(os.path.expanduser("~"), ".pysurf", "cache")
        
        # Create cache directory if it doesn't exist
        os.makedirs(cache_path, exist_ok=True)
        
        profile.setCachePath(cache_path)
        profile.setHttpCacheMaximumSize(cache_size_mb * 1024 * 1024)
        profile.setHttpCacheType(QWebEngineProfile.DiskHttpCache)
        
        # Enable DNS prefetching for faster loading
        settings = profile.settings()
        settings.setAttribute(QWebEngineSettings.DnsPrefetchEnabled, True)
