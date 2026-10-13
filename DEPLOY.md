# Putting the lab on Apps Script

There are two scripts, both run from VS Code's terminal and both in this folder:

- **`golive.sh`** runs once. It creates the progress Sheet and the Apps Script project, uploads the lab and deploys it.
- **`update.sh`** runs whenever the units change. It rebuilds, uploads and updates the live lab. The student link stays the same.

Nothing is copied or pasted by hand.

## Before you start (5 minutes, once)

1. **Node.js.** In VS Code, open this folder (**File → Open Folder… → Workshop Lab prototype**). Open a terminal with **Terminal → New Terminal** and type `node -v`. A version number (v18 or later) means you're set. If you get "command not found", install the LTS version from https://nodejs.org and reopen VS Code.
2. **Campuses** (optional, saves typing later). Open `campuses.txt` and type the 21 campuses, one per line, exactly as students should see them. You can also add them in the Sheet afterwards.
3. **Delete the test project.** In script.google.com, open the ⋮ menu on **Lab hosting test** and choose **Remove**.

## Go live

In the VS Code terminal:

```
bash golive.sh
```

The script runs five steps and tells you when to act:

| Step | What you do |
|---|---|
| 1. Apps Script API | Open https://script.google.com/home/usersettings, switch **Google Apps Script API** to **On**, then press Enter in the terminal. You only do this once. |
| 2. Sign in | A browser tab opens. Choose your **kalvium.com** account and click **Allow**. |
| 3. Create | Nothing to do. The script creates a Google Sheet called **AI Workshop Lab** in your Drive, with the script attached to it. |
| 4. Upload | Nothing to do. |
| 5. Deploy | Nothing to do. The lab is deployed as **Execute as: Me** and **Anyone within Kalvium**. |

At the end, the script prints the **student link** and the **Sheet link**, saves both in `LAB-LINKS.txt`, and opens the student link.

**Last step, once:** if that page says **Authorization required**, click **Review permissions**, choose your Kalvium account and click **Allow**. You're the only person who ever sees this screen.

The first time anyone opens the lab, it creates the Sheet's four tabs by itself: Progress, Students, Mentors (with you and Dharini) and Campuses (from `campuses.txt`).

**Check it.**
1. You should see your name in the green chip, a **Dashboard** button and, under Settings, **Mentor mode**.
2. A student account should get the campus prompt and none of the mentor features.
3. Press **Check** on an exercise. A row appears in the Progress tab.

Then share the student link.

## Publishing changes later

When the units change (Claude edits the files in `source/`):

```
bash update.sh
```

It rebuilds from `source/`, uploads, and updates the same deployment. The link doesn't change, and students get the new version when they reload. Progress stays in the Sheet. The rebuild needs Python 3; macOS offers to install it the first time if it's missing.

## Everyday tasks (in the Sheet, no code)

- **Add a mentor:** add their email as a new row in **Mentors**. It works the next time they open or reload the lab. Delete the row to remove them.
- **Add a campus:** add a row in **Campuses**.
- **Dashboard:** click the **Dashboard** button in the lab. It shows completion by unit and campus and the checks students fail most often, with a campus filter. Mentors are left out of the numbers.
- **One student's work:** filter the Progress tab by email. "Failing now" shows the checks from their last attempt, "Answers" holds quiz and viva answers, and "Fail counts" records how often each check has failed.

## If something goes wrong

- **"Access blocked" or "This app is blocked" at sign-in (step 2).** Kalvium's Google admin blocks the clasp tool. Ask them to allow it, or use the copy-paste route at the end of this guide.
- **"User has not enabled the Apps Script API".** Step 1 isn't done yet, or it was done under another account. Turn it on, wait a minute, delete `.clasp.json`, and run `bash golive.sh` again.
- **The lab says "Authorization is required" for everyone.** You skipped the last step. Open the student link yourself and click **Allow**.
- **Students signed in to several Google accounts get "Sorry, unable to open the file".** This is a long-standing Apps Script problem. They should open the link in a Chrome profile, or an Incognito window, that's signed in only to the Kalvium account.
- **golive.sh stopped halfway.** If `.clasp.json` exists but `.deployment-id` doesn't, the project exists but wasn't deployed. In the terminal, run `npx -y @google/clasp@2.4.2 push -f`, then `npx -y @google/clasp@2.4.2 deploy -d v1`. Copy the ID that starts with `AKfyc` into a new file named `.deployment-id`.

## Good to know

- **Gemini key.** Each student's key stays in their browser and goes only to Google's Gemini API. It never reaches the Sheet or the server.
- **Saving.** Changes wait in the browser until the server confirms them. The chip at the top shows **Saved**, **Saving…** or **N changes not saved yet**, and the lab retries by itself.
- **Capacity.** The script runs under your account. About 30 saves can run at the same moment, and the lab batches and retries beyond that, so a full classroom is fine. A Sheet holds 10 million cells, and each student who does everything uses about 1,200, so start a new Sheet and project per cohort once you pass roughly 6,000 students.
- **Don't rename the tabs or reorder the Progress columns.** Adding your own columns to the right of "Fail counts" is fine.
- **Why "Execute as: Me".** With "User accessing the web app", every student would need edit access to the Sheet. They could then read everyone's answers and add themselves to the Mentors tab. With "Me", the Sheet stays private and Google still tells the script which student is signed in.
- **`.clasp.json`, `.deployment-id` and `apps-script/Config.gs`** link this folder to the live project. Keep them. They're how `update.sh` finds the deployment.

---

## Appendix: copy-paste route (only if clasp is blocked)

1. Create a Google Sheet. Choose **Extensions → Apps Script**. Under **Project Settings**, tick **Show "appsscript.json"**.
2. Paste each file from `apps-script/` into a file of the same name, using **+ → Script** for `.gs` files and **+ → HTML** for `.html` files. Replace the contents of `appsscript.json` and `Code.gs`. You don't need `Config.gs` on this route.
3. Choose **setup** in the function menu and click **Run**, then **Allow**.
4. Click **Deploy → New deployment → Web app**, with **Execute as: Me** and **Who has access: Anyone within Kalvium**.
5. For updates, paste the changed files. Then choose **Deploy → Manage deployments**, click the pencil, choose **New version** and click **Deploy**.
