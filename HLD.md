# High-Level Design (HLD)

## 1. Purpose

This document describes the architecture of the AI Workshop Lab as implemented in this repository. It is intended for project assessment and technical review. The lab is a browser-based learning environment for practical AI and software-engineering exercises; it combines course content, an in-browser Python runtime, deterministic exercise checks, optional live Gemini calls, and (in the hosted deployment) progress persistence and mentor reporting.

## 2. System Context

### Users and external systems

- **Student:** reads lessons, edits and runs code, checks exercises, completes quizzes and viva preparation, and optionally performs live AI runs with a personal Gemini API key.
- **Mentor:** uses the student experience, accesses reference solutions, and reviews cohort progress and commonly failed checks.
- **Programme administrator:** maintains mentor and campus lists and operates the Apps Script deployment and its bound Google Sheet.
- **Google Apps Script and Google Sheets:** host the hosted application endpoints and store learner records.
- **Google Gemini API:** receives direct requests from the browser-side Python runtime when a live run or AI-assisted feature is used.
- **CDN-hosted libraries:** provide Pyodide, pydantic, CodeMirror, and other browser resources.

### System context diagram

```mermaid
flowchart LR
  Student[Student browser]
  Mentor[Mentor browser]
  Lab[AI Workshop Lab UI]
  Worker[Web Worker: Pyodide Python runtime]
  GAS[Google Apps Script web app]
  Sheet[(Bound Google Sheet)]
  Gemini[Google Gemini API]
  CDN[CDNs: Pyodide, pydantic, editor assets]

  Student --> Lab
  Mentor --> Lab
  Lab --> Worker
  Lab -->|Hosted mode: google.script.run| GAS
  GAS --> Sheet
  Worker -->|Live requests using learner key| Gemini
  Lab --> CDN
  Worker --> CDN
```

The standalone `workshop.html` build runs without Apps Script and stores state in the current browser. It includes reference solutions and is intended for evaluation or local trial, not student distribution. The hosted build separates student content from mentor-only solutions and uses Apps Script for identity, persistence, and reporting.

## 3. Architecture Overview

The system has a source-and-build layer, a browser application, an isolated Python execution environment, and an optional hosted service layer.

```mermaid
flowchart TB
  subgraph Repo[Source repository]
    Lessons[web shell, styles, app, unit content]
    Exercises[Python starters, checks, solutions]
    Runtime[Python compatibility modules]
    Server[Apps Script server and manifest]
    Build[build.py + tools_catalog.js]
  end

  Build -->|Standalone bundle, solutions included| FileBuild[workshop.html]
  Build -->|Hosted student page, no solutions| StudentBuild[Index.html]
  Build -->|Generated mentor content| Solutions[Solutions.gs]
  Build -->|Generated unit metadata| Catalog[Catalog.gs]
  Build -->|Copies server assets| HostedBuild[Apps Script project]

  StudentBuild --> Browser[Student browser]
  FileBuild --> Browser
  Browser --> UI[Lesson, editor, quiz, mentor dashboard entry]
  UI --> Worker[Web Worker]
  Worker --> Pyodide[Pyodide + pydantic + workshop modules]
  UI -->|Hosted only| AppsScript[Apps Script endpoints]
  AppsScript --> Sheet[(Google Sheet)]
  Worker -->|Live AI only| Gemini[Gemini API]
```

### Main responsibilities

| Component | Responsibility |
|---|---|
| `source/web/shell.html`, `app.css`, `app.js` | Browser shell, responsive workbench, editor, user interactions, local state, hosted sync, and initialization. |
| `source/web/content.js`, `source/web/units/` | Unit catalog, learning content, playgrounds, exercise metadata, quiz content, and navigation structure. |
| `source/units/` | Per-exercise Python starter, reference solution, and check script. |
| `source/web/worker.js` | Loads Pyodide and Python dependencies off the main thread; dispatches run, check, inspector, Streamlit-style, and MCP Ask operations. |
| `source/py/` | Teaching-focused Python modules and compatibility shims used by exercises. These cover the exercised APIs, not complete upstream libraries. |
| `source/server/Code.gs` | Apps Script web entry points, identity checks, Sheet access, record writes, mentor solution access, and dashboard aggregation. |
| `source/web/dashboard.html` | Mentor dashboard user interface. |
| `source/build.py`, `source/tools_catalog.js` | Generate standalone and hosted artifacts, catalog metadata, and the separate hosted solution file. |

## 4. Runtime and Data Flows

### Exercise execution

1. The browser loads the selected unit and Python code into the editor.
2. The browser sends the requested operation and source to the Web Worker using `postMessage`.
3. The worker initializes Pyodide, loads pydantic, writes the workshop Python modules into its virtual filesystem, then invokes `_lab` or `_host` functions.
4. Output, status, and results are returned to the UI as worker messages.
5. A deterministic check runs the student program with scripted model responses and evaluates its behavior. It does not consume Gemini quota. Exercises marked as requiring a key additionally need a live run for that requirement.
6. Live requests use the learner-provided key and are made from the browser-side Python runtime to Google Gemini.

### Hosted sign-in and progress synchronization

1. Apps Script serves the application to a signed-in Kalvium user. The deployment is documented as executing as the owner and available within the Kalvium domain.
2. The page calls `getBootstrap()` to obtain the active user's identity, campus, mentor status, available campuses, and saved records.
3. Student changes are added to a browser-local outbox. The client batches pending records and calls `saveRecords()` through `google.script.run`.
4. Apps Script associates the write with the active user's email, updates the student's row, and writes the exercise record to the bound Sheet. The client removes records from the outbox after a successful response and retries failures with backoff.
5. On a later visit, saved rows are merged into browser state. Unsent local viva edits are retained during the merge.

### Mentor access and reporting

Mentor membership is stored in the Sheet's `Mentors` tab and checked by Apps Script. The server independently checks mentor status for dashboard and solution calls; hiding a UI control is not the security boundary. The dashboard aggregates student and exercise rows into campus/unit completion figures and commonly failed checks. Mentor activity is excluded from learner statistics.

## 5. Data and Persistence

| Data | Hosted mode | Standalone mode |
|---|---|---|
| Identity and campus | Active Google identity and campus held in Apps Script/Sheet records. | No server identity; local browser only. |
| Exercise/check progress, live-run flags, quiz and viva answers/feedback | Synced to the bound Sheet; browser outbox buffers pending writes. | Local browser storage only. |
| Code drafts, layout, selected unit, settings, Gemini key | Browser local storage. The key is not sent to Apps Script or stored in the Sheet. | Browser local storage. |
| Reference solutions | Generated into `Solutions.gs`, returned only after a server-side mentor check. | Embedded in `workshop.html`; therefore not confidential. |

The Google Sheet contains four managed tabs: `Progress`, `Students`, `Mentors`, and `Campuses`. The Sheet is an operational datastore rather than a transactional database; Apps Script locking, batching, caching, and idempotency reduce concurrent-write and retry issues.

## 6. Build and Deployment

`source/build.py` assembles the single-file artifact and the Apps Script project files under `source/dist/`. The hosted build omits reference solutions from `Index.html`, generates `Solutions.gs` separately, generates `Catalog.gs`, and asserts that exercise solutions have not leaked into the student page. `golive.sh` creates and deploys a Sheet-bound Apps Script project; `update.sh` rebuilds and updates an existing deployment. See [DEPLOY.md](DEPLOY.md) for operator steps.

Production hosting depends on Google Apps Script, Google Sheets, Kalvium Google identity, network access to the configured CDNs, and Google Gemini for live AI features. The repository records a successful Apps Script hosting test in October 2026; the production configuration and remaining identity verification must still be confirmed by the operator before treating deployment readiness as fully signed off.

## 7. Security and Privacy

- Hosted access relies on the Apps Script deployment's Kalvium-domain access and the active Google identity.
- Mentor-only operations are authorized on the server against the `Mentors` sheet.
- Student progress writes are associated with the caller's active identity; clients do not choose the stored email.
- The deployment is designed to keep the Sheet private by executing as the owner rather than granting students Sheet access.
- The hosted build keeps reference solutions out of the student page, but exercise checks and starter code are shipped to the browser. Checks are instructional feedback, not tamper-proof assessment or anti-cheating controls.
- A Gemini key is stored locally in the browser when the remember setting is enabled and is sent to Google for live calls. It is not persisted to the workshop Sheet or Apps Script server.
- Student email, campus, progress, quiz/viva answers, and feedback are stored in the Sheet. Access, retention, ownership, and deletion policy should be agreed with the programme owner.

## 8. Quality Attributes and Constraints

- **Usability:** no local Python installation is needed for the browser lab; the first load downloads Python runtime assets.
- **Responsiveness:** Python work is moved to a Web Worker so execution does not monopolize the UI thread.
- **Resilience:** hosted writes use a persistent browser outbox, batching, idempotency tokens, retries, and server-side locking.
- **Maintainability:** course content and exercise files are source-controlled and assembled by a reproducible build script.
- **Portability:** the standalone artifact runs locally in a modern browser, subject to browser/CDN behavior.
- **Compatibility boundary:** the in-browser LangChain, LangGraph, CrewAI, Streamlit, and MCP support is a workshop subset tailored to the exercises, not a drop-in implementation of the complete libraries.
- **External dependencies:** application startup and live AI depend on external network services; Gemini availability, quotas, and key validity are outside the lab's control.

## 9. Known Risks and Follow-up

1. Confirm the production Apps Script execution identity and complete the second-account Kalvium identity test documented in `STATUS.md`.
2. Re-run the full exercise suite against real Pyodide and pydantic in the intended environment; the status report notes that the full suite was not rerun in that session because the dependency download was unavailable.
3. Define privacy, retention, backup, and deletion practices for learner records in the Sheet.
4. Treat deployment capacity figures in `DEPLOY.md` as operational estimates unless supported by a representative load test.
5. Keep `workshop.html` restricted to trusted evaluation use because it contains reference solutions.

## 10. Repository References

- Product and operator overview: [README.md](README.md), [DEPLOY.md](DEPLOY.md)
- Current implementation status and verification notes: [STATUS.md](STATUS.md)
- Build pipeline: `source/build.py`
- Browser UI and state synchronization: `source/web/app.js`
- Python worker: `source/web/worker.js`
- Hosted server: `source/server/Code.gs`
- Exercise definitions: `source/units/`