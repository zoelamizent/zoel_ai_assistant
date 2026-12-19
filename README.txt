ZOEL DESKTOP APP
================
Zoel, the AI assistant, running on your own laptop in its own window.

START
  Windows: double-click Start-Zoel.bat   (needs Python 3.10+ from python.org, "Add python.exe to PATH" ticked)
  Mac/Linux: ./start-zoel.sh
  A Zoel window opens (Microsoft Edge or Google Chrome app window). Close the window to stop Zoel.

DESKTOP ICON
  Double-click Create-Desktop-Shortcut.bat once. Then start Zoel from the "Zoel" icon on your desktop.

YOUR CONTENT
  Put your files in my-content\content   (PDF, Word .docx, .txt, .md, .html, .csv, .json)
  Put web pages, one per line, in my-content\config\urls.txt
  Then Settings (gear icon) -> Re-index now.

REAL ANSWERS FROM CLAUDE
  Settings -> Anthropic API key -> paste your key (sk-ant-...) -> Save. The badge changes to LIVE.
  Without a key Zoel runs in LOCAL TEST mode: answers are the best-matching text, and nothing is sent anywhere.

10-QUESTION LIMIT
  Each person who signs up gets 10 free questions; then Zoel says "This is a sample".
  To test again: Settings -> Reset my questions, or Switch user.

FILES
  app\zoel_app.py      the app (a small local web server plus the window)
  app\chat.py, ingest.py, zoel_core.py   the same code as the AWS version
  app\ui\              the window: index.html, zoel-logo.png, zoel.ico
  data\                created on first run: settings.json (key encrypted), usage.json (question counts)
  tests\               7 offline tests:  python -m unittest discover -s tests -t .

Everything stays on this computer, except the questions sent to Claude in LIVE mode.
Copyright - Amizent Tech Services - All Rights Reserved. amizentai.com
