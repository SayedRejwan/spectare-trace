import sys
import subprocess

if __name__ == "__main__":
    subprocess.run([sys.executable, "-m", "streamlit", "run", "app/ui/streamlit_app.py"])
