# Deploying ProductPulse to Streamlit Community Cloud

A free, public, shareable link for recruiters. The app's **demo mode works with no API keys**, so you can
deploy safely without exposing your LLM quota.

## Prerequisites
- The repo is pushed to a **public GitHub repo** (see the README / push steps).
- `app.py` is the entry point and `requirements.txt` is at the repo root (both already in place).

## Steps
1. Go to **https://share.streamlit.io** and sign in with GitHub.
2. **New app** -> pick your repo, branch **`main`**, main file path **`app.py`**.
3. **Advanced settings -> Python version: 3.13** (CrewAI needs 3.10-3.13).
4. **Secrets** (optional - see the safety note below). Format:
   ```toml
   GEMINI_API_KEY = "your_key"
   GROQ_API_KEY   = "your_key"
   SERPER_API_KEY = "your_key"
   ```
   Streamlit injects these as environment variables, so the app picks them up automatically.
5. Click **Deploy**. First build takes a few minutes (CrewAI is a large dependency tree).
6. Copy the public URL and add it to the README header (replace the "Live demo" placeholder).

## ⚠️ Quota-safety note (recommended)
A public app with your keys in Secrets means **anyone can trigger live runs and burn your LLM quota**.
Two safe options:

- **Recommended - deploy WITHOUT secrets.** Live "Run analysis" then shows a "no key" message, but the
  **"Run example (cached, no API)"** button and the `?demo=1` link show the full pre-generated TaskFlow
  report. Recruiters get the complete experience with zero cost or abuse risk. (The app was refactored so
  the demo path does not even load the heavy CrewAI stack - fast, robust cold start.)
- Or add secrets but treat the live runs as ephemeral and rotate/remove the keys after sharing.

## Sharing a one-click demo
Link recruiters straight to the rendered report with the demo query param:
```
https://<your-app>.streamlit.app/?demo=1
```

## Troubleshooting

- **`ModuleNotFoundError` on startup + logs say "Using Python 3.14…"** — CrewAI requires Python **< 3.14**,
  so it can't install on 3.14. Fix: set **Python 3.13** in the app's **Advanced settings** (easiest to
  delete the app and redeploy, choosing 3.13 *before* clicking Deploy).
- **`Invalid format: please enter valid TOML` in Secrets** — Secrets are TOML: values must be **quoted**
  with spaces around `=`. Use `GEMINI_API_KEY = "..."`, not `GEMINI_API_KEY=...`. (Or skip Secrets entirely
  and run in demo mode — recommended above.)
- **Keys exposed?** If your keys ever appear in a screenshot/screen-share, rotate them at the provider.

## Resource notes
- Free tier ~1 GB RAM. Demo mode is light (no CrewAI import). A *live* run on the cloud is heavier and may
  be slow or memory-tight; the demo is the reliable public path.
