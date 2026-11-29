import os
import webbrowser

file_path = os.path.abspath("index.html")
webbrowser.open(f"file://{file_path}")
