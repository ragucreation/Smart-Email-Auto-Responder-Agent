# Smart Email Auto-Responder Setup

## 1. Prerequisites
- Python 3.10+
- Google Cloud Project with Gmail API enabled.
- `credentials.json` (OAuth Client ID - Desktop App) in this directory.

## 2. Setting up Google Credentials
1. Go to the [Google Cloud Console](https://console.cloud.google.com/).
2. Create a new project.
3. Search for **Gmail API** and enable it.
4. Go to **APIs & Services > Credentials**.
5. Click **Create Credentials > OAuth client ID**.
6. Set component type to **Desktop app** and give it a name.
7. Download the JSON and rename it to `credentials.json`.
8. Place it in this folder.

## 3. Running the Agent
1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Start the Streamlit dashboard:
   ```bash
   streamlit run main.py
   ```
3. On the first run, a browser tab will open for Google authentication.

## 4. How it works
- **Sync**: Fetches your latest emails and analyzes them using local LLM (**Ollama**).
- **Classification**: Sorts emails into Urgent, Leads, Business, etc.
- **Auto-Reply**: Generates a professional draft you can edit and send with one click.
- **Lead Qualification**: Automatically extracts budget and requirements from potential clients.
