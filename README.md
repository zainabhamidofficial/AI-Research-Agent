# Research Buddy

A single-agent research app: DuckDuckGo search, CrewAI, Gemini, Streamlit.

## File structure

    research-agent/
    ├── .streamlit/
    │   ├── config.toml            # colours and theme
    │   └── secrets.toml.example   # template, safe to upload
    ├── .gitignore
    ├── README.md
    ├── agent.py                   # search + AI agent
    ├── app.py                     # user interface
    └── requirements.txt           # libraries

## 1. Get a key
Create a free API key at https://aistudio.google.com

## 2. Run on your computer
Install Python 3.12, open a terminal in this folder, then:

    python -m venv .venv
    .venv\Scripts\activate          # Windows
    source .venv/bin/activate       # macOS / Linux
    pip install -r requirements.txt

Copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml`, paste your key, then:

    streamlit run app.py

## 3. Upload to GitHub
Create a new repository. With Git installed:

    git init
    git add .
    git commit -m "Research agent"
    git branch -M main
    git remote add origin https://github.com/YOUR-NAME/YOUR-REPO.git
    git push -u origin main

Check on GitHub that `secrets.toml` is NOT there. If it is, delete the key in AI Studio
and make a new one. Deleting the file is not enough, because Git keeps history.

## 4. Deploy on Streamlit Cloud
1. Go to https://share.streamlit.io and sign in with GitHub.
2. Create an app, choose your repo, branch `main`, main file `app.py`.
3. In **Advanced settings**, choose Python **3.12** and paste into Secrets:
   `GEMINI_API_KEY = "your-key"`
4. Deploy.

## Limits to know
- Model fallback helps with per-model limits, not an exhausted account or bad key.
- Anyone who can open your app spends your quota. Keep it private or share carefully.
- Search is free but unofficial, so it can be rate limited, especially on cloud servers.
- The report is based on short search snippets, not full articles.

## Common errors
- `No module named ...`: activate `.venv` and reinstall requirements.
- `API key not valid`: recheck the key in secrets.
- Install fails: confirm Python is 3.12.
