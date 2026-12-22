# Cloud AI

A chatbot website that answers questions using Google's Gemini API.

## Run it

1. Install Python 3.8 or newer from python.org.
2. Create a free API key at https://aistudio.google.com/apikey
3. Unzip, open a terminal inside the `chatbot` folder, then run:

Windows (PowerShell):

    $env:GEMINI_API_KEY="paste-your-key"
    python server.py

Windows (Command Prompt):

    set GEMINI_API_KEY=paste-your-key
    python server.py

Mac or Linux:

    export GEMINI_API_KEY="paste-your-key"
    python3 server.py

4. Open http://localhost:8000 in your browser.

## Website URL :

https://cloudai-app.wasmer.app/

this website was hosted using wasmer

## Notes

- Do not put your key in index.html or upload it to GitHub.
- The free tier has request limits.
- To use another model, set GEMINI_MODEL (default: gemini-3.8-flash).
- The server only accepts connections from your own computer.
- Answers can be wrong. Check important ones.
