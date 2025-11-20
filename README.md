# PySurf Browser v1.6.1

Modern, fast, and privacy-focused web browser built with Python and PyQt6.

![PySurf Browser](pysurf/Icons/PySurf_Icon.ico)

## Features

✨ **Modern Interface**
- Clean, intuitive design
- Dark and light themes
- Compact sidebar with quick access buttons
- Tab management with homepage

🔒 **Privacy & Security**
- Incognito mode
- Security status indicators
- SSL/TLS verification
- No tracking or telemetry

⚡ **Performance**
- Modern Chromium 108+ engine (PyQt6)
- GPU acceleration
- Smart caching (500MB)
- Fast page loading

🎯 **Features**
- Bookmarks management
- Download manager
- Browsing history
- Multiple search engines (Google, Bing, DuckDuckGo, Yandex)
- Customizable homepage with shortcuts

## Installation

### Requirements
- Windows 10/11
- Python 3.8 or higher
- Internet connection (for initial setup)

### Quick Start

1. **Install Dependencies**
   ```
   Double-click: install.bat
   ```
   This will automatically install all required packages.

2. **Launch Browser**
   ```
   Double-click: start.bat
   ```

3. **Create Shortcuts (Optional)**
   ```
   Double-click: create_shortcuts.bat
   ```
   This will add PySurf to Start Menu and optionally to Desktop.

### Manual Installation

If you prefer manual installation:

```bash
pip install -r requirements.txt
python main.py
```

## Launching

### Quick Launch (No Console)
Simply double-click `PySurf.pyw` - the browser will start without any console window!

### Alternative Launch Methods
- **With console** (for debugging): `start.bat`
- **Silent VBS launcher**: `start_silent.vbs`
- **Create shortcuts**: Run `create_shortcuts.bat` to add to Start Menu

## Usage

### Keyboard Shortcuts
- `Ctrl+F` - Find in page
- `F11` - Fullscreen mode
- `Ctrl+T` - New tab (via + button)
- `Ctrl+W` - Close tab

### Navigation
- **Back/Forward/Refresh** - Located next to the security icon in URL bar
- **Search Engines** - Click the search engine button in sidebar
- **Bookmarks** - Click bookmark icon to add/view bookmarks
- **Downloads** - Click download icon to view downloads
- **History** - Click history icon to view browsing history
- **Theme** - Toggle between light and dark themes
- **Incognito** - Open private browsing window

## File Structure

```
PySurf/
├── main.py                 # Main application entry point
├── start.bat              # Quick launch script
├── install.bat            # Dependency installer
├── create_shortcuts.bat   # Shortcut creator
├── requirements.txt       # Python dependencies
├── pysurf/
│   ├── config/           # Configuration and settings
│   ├── core/             # Core browser functionality
│   ├── ui/               # User interface components
│   ├── features/         # Features (bookmarks, history, downloads)
│   ├── utils/            # Utility functions
│   └── Icons/            # Application icons
└── README.md             # This file
```

## Dependencies

- **PyQt6** (>=6.10.0) - Modern Qt framework
- **PyQt6-WebEngine** (>=6.10.0) - Chromium web engine
- **qtmodern** (>=0.2.0) - Modern styling

## Troubleshooting

### Browser won't start
- Make sure Python 3.8+ is installed
- Run `install.bat` to install dependencies
- Check if antivirus is blocking the application

### Slow performance
- Make sure PyQt6 is installed (not PyQt5)
- Check GPU drivers are up to date
- Clear browser cache (in settings folder)

### Icons not showing
- Icons are located in `pysurf/Icons/`
- Make sure the folder structure is intact

## Data Storage

Browser data is stored in:
- **Cache**: `~/.pysurf/cache/`
- **Bookmarks**: `pysurf/Data/bookmarks.json`
- **History**: `pysurf/Data/history.json`
- **Downloads**: `pysurf/Data/downloads.json`
- **Settings**: `pysurf/Data/settings.json`

## Privacy

PySurf respects your privacy:
- No telemetry or tracking
- No data sent to external servers
- Incognito mode for private browsing
- Local data storage only

## License

This project is open source and available for personal use.

## Credits

Developed with ❤️ using Python and PyQt6

## Version History

### v1.6.1 (Current)
- Modern PyQt6 with Chromium 108+
- Optimized performance and GPU acceleration
- Improved UI with compact sidebar
- Better loading indicators
- Enhanced privacy settings

### v1.6.0
- Initial release with PyQt5
- Basic browser functionality
- Bookmarks, history, downloads

## Support

For issues or questions, please check the troubleshooting section above.

---

**Enjoy browsing with PySurf! 🏄‍♂️**
