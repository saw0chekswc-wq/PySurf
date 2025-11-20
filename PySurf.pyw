"""
PySurf Browser - Launch without console
Double-click this file to start PySurf Browser
"""
import sys
import os

# Set working directory
current_dir = os.path.dirname(os.path.abspath(__file__))
os.chdir(current_dir)
sys.path.insert(0, current_dir)

# Run main.py
if __name__ == "__main__":
    with open('main.py', 'r', encoding='utf-8') as f:
        exec(f.read())
