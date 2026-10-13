# Hosting test: does the lab work inside Apps Script?

Ten minutes, done once. Delete the test project afterwards.

The test page checks nine things: your Kalvium sign-in, browser storage, a Web Worker from a blob URL, Pyodide loading from the CDN inside that worker, a request from the worker to Google, the editor script from cdnjs, a page as large as the lab, dialogs and copy buttons, and a Gemini call.

## Steps

1. Open https://script.google.com in Chrome, signed in as **vignesh.manogaran@kalvium.com**. Click **New project**. Click "Untitled project" at the top and rename it **Lab hosting test**.
2. Click the gear icon (**Project Settings**) on the left. Tick **Show "appsscript.json" manifest file in editor**. Go back to the **Editor** (the `< >` icon).
3. Click **appsscript.json**. Select everything in it and replace it with the contents of `appsscript.json` from this folder.
4. Click **Code.gs**. Replace everything with the contents of `Code.gs` from this folder.
5. Click **+** next to **Files**, choose **HTML**, and type `Test` (the editor adds `.html`). Replace everything in it with the contents of `Test.html` from this folder. It is a large file: open it in VS Code or TextEdit, press Cmd+A, Cmd+C, then click into the editor, Cmd+A, Cmd+V.
6. Press **Cmd+S** to save.
7. Click **Deploy** → **New deployment**. Click the gear next to "Select type" and choose **Web app**.
   - Description: `test`
   - Execute as: **Me (vignesh.manogaran@kalvium.com)**
   - Who has access: **Anyone within Kalvium**
   
   Click **Deploy**. When asked, click **Authorize access**, pick your Kalvium account and click **Allow**. The only permission it asks for is to see your email address.
8. Copy the **Web app URL** and open it in a new Chrome tab. Items 1–8 run by themselves; Pyodide (item 4) takes 10–30 seconds.
9. Paste your Gemini key into the box and press **Test Gemini** (item 9). The key isn't saved anywhere.
10. Press **Copy report** and paste the report back to Claude.
11. **The identity check.** Send the same link to one colleague with a kalvium.com account (Dharini, for example). Item 1 on their screen must show **their** email, not yours. Ask them for a screenshot or their report.

## Afterwards

Delete the test project: script.google.com → the ⋮ menu on **Lab hosting test** → **Remove**.
