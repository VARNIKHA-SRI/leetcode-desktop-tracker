# LeetCode Desktop Tracker

A small dark floating Windows widget for the LeetCode account `VARNIKHA_SRI`.

## Features
- Total solved, Easy, Medium and Hard
- Acceptance rate (accepted submissions / all submissions)
- Current streak, active days and global ranking where available
- Recent 26-week submission activity grid
- Automatic refresh every 15 minutes
- GitHub Actions daily snapshots in `data/history.json`

## 1. Create the GitHub repository
Create a **public** repository named `leetcode-desktop-tracker` (no README, .gitignore or license needed). Public visibility lets the desktop app read the snapshot file without a token.

Edit `config.py` and replace:
`YOUR_GITHUB_USERNAME/leetcode-desktop-tracker`
with your actual GitHub username and repository name.

## 2. Upload the project
Extract the ZIP. In PowerShell, open the extracted folder and run:

```powershell
git init
git add .
git commit -m "Add LeetCode desktop tracker"
git branch -M main
git remote add origin https://github.com/YOUR_GITHUB_USERNAME/leetcode-desktop-tracker.git
git push -u origin main
```

Replace `YOUR_GITHUB_USERNAME` in the remote URL with your GitHub username. Sign in when Git prompts you.

## 3. Run the desktop widget
Install Python 3.10 or newer from https://www.python.org/downloads/windows/ and select **Add Python to PATH** during installation.

Open PowerShell in this folder and run:

```powershell
py widget.py
```

The widget uses Python's built-in Tkinter and standard library; no pip packages are required. It stays above other windows and refreshes every 15 minutes.

## 4. Enable the GitHub daily snapshots
On GitHub, open your repository → **Actions** → enable workflows if prompted → select **Daily LeetCode snapshot** → **Run workflow**.

The workflow also runs automatically once daily. It saves snapshots in `data/history.json` and the latest result in `data/latest.json`.

## 5. Start automatically with Windows
Press `Win + R`, type `shell:startup`, and press Enter.
Create a shortcut in that folder:
- Right-click inside the folder → New → Shortcut
- Browse to `pythonw.exe` (usually under `%LocalAppData%\Programs\Python\Python3x\pythonw.exe`)
- Add the full path to `widget.py` as the argument, or use a shortcut to a `.bat` file.

Easier option: create `start_tracker.bat` in this folder with:

```bat
@echo off
cd /d "%~dp0"
pyw widget.py
```

Then create a shortcut to `start_tracker.bat` in the Startup folder.

## Notes and troubleshooting
- LeetCode's GraphQL endpoint is unofficial and can change or rate-limit requests. The app does not need your LeetCode password or session cookie.
- If LeetCode returns HTTP 403/429, wait and try later; do not add your password or browser cookies to this project.
- The submission calendar is the current calendar year returned by LeetCode, displayed as the latest 26 weeks.
- A streak value of zero or unavailable calendar can mean LeetCode did not return calendar data for that request.
- The GitHub workflow stores daily snapshots; it cannot reconstruct days before the first successful snapshot.
- The app fetches live LeetCode data directly. GitHub Actions preserves history separately.
