# SpecterTrace 🔍

SpecterTrace is a powerful, Python-based Digital Footprint Intelligence Engine that utilizes Open-Source Intelligence (OSINT) to perform leak scans and alias hunting.

## Features

- **📛 Breach Report (`leakscan`)**: Checks whether an email address has appeared in data breaches using the "Have I Been Pwned" API.
- **🌐 Alias Profile Presence (`aliashunter`)**: Searches for a target alias across multiple platforms (e.g., GitHub, Twitter, Reddit, Medium) to establish an online footprint.
- **🧠 Anonymity Score (`anonymity`)**: Calculates a comprehensive anonymity score (0-100) based on detected breaches, aliases, and social profiles.

## Prerequisites

- **Python 3.10** or higher
- System libraries: `libgl1-mesa-glx`, `libglib2.0-0` (for OpenCV)
- A valid `HIBP_API_KEY` (Have I Been Pwned API Key)

## Getting Started

### Local Setup

1. **Clone the repository:**
   ```bash
   git clone <repository-url>
   cd spectertrace
   ```

2. **Create a virtual environment (optional but recommended):**
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Install the dependencies:**
   ```bash
   pip install -r requirements.txt
   playwright install --with-deps chromium
   ```

4. **Environment Variables:**
   Create a `.env` file in the root directory and add your Have I Been Pwned API Key:
   ```env
   HIBP_API_KEY=your_api_key_here
   ```

5. **Run the Streamlit Application:**
   ```bash
   PYTHONPATH=. streamlit run app/ui/streamlit_app.py
   ```

### Docker Deployment

You can run the application directly using Docker without manually installing system dependencies:

1. **Build the image:**
   ```bash
   docker build -t spectertrace .
   ```

2. **Run the container:**
   ```bash
   docker run -p 8501:8501 --env HIBP_API_KEY=your_api_key_here spectertrace
   ```

Access the web interface at `http://localhost:8501`.
