# Low-Level Design (LLD)

## 1. Purpose and Scope

This document describes the implementation-level design of the AI Workshop Lab. It covers the browser application, Python execution worker, Apps Script server, Sheet data model, generated artifacts, and validation strategy. It reflects the current repository and does not define a future replacement architecture.

## 2. Module Map

| Module | Key files | Design details |
|---|---|---|
| Browser document | `source/web/shell.html` | Template containing placeholders replaced by the build for styles, content, Python files, worker source, and application code. |
| UI and client state | `source/web/app.js`, `source/web/app.css` | Vanilla JavaScript and CSS; manages unit/step navigation, editor, console, quiz/viva interactions, browser storage, worker lifecycle, and hosted sync. |
| Course catalog/content | `source/web/content.js`, `source/web/units/lu*.js` | Unit metadata, lesson markup, playgrounds, exercise identifiers, and learner-facing content. |
| Exercise packages | `source/units/luNN-K/{starter,solution,check}.py` | Python starter, reference implementation, and deterministic validation for an exercise. |
| Browser Python runtime | `source/web/worker.js`, `source/py/` | Pyodide initialization and dispatch to `_lab` and `_host`; compatibility modules implement the APIs needed by the curriculum. |
| Hosted service | `source/server/Code.gs` | Apps Script pages, identity/role enforcement, Sheets schema and access, record persistence, and dashboard aggregation. |
| Mentor experience | `source/web/dashboard.html` | Dashboard page served only after server-side mentor authorization. |
| Artifact generation | `source/build.py`, `source/tools_catalog.js` | Inline source assembly, filtered unit builds, generated catalog/solutions, and hosted solution-leak assertion. |

## 3. Browser Application Design

### Initialization

The assembled page reads embedded `code-data`, `py-files`, and worker-source script elements. `app.js` initializes default settings and layout, restores persisted state from `localStorage`, creates the editor, starts a Web Worker, renders unit navigation, and performs hosted bootstrap when `google.script.run` is available. The `SERVER` feature check selects hosted or standalone behavior.

### Client state

The client uses a small JSON wrapper over `localStorage` with the `aiwl.` key prefix. Important values include:

| State | Purpose |
|---|---|
| `settings` | Gemini key, remember preference, selected model and backup model, and local mentor toggle for standalone mode. In hosted mode, mentor state is overridden by the server result. |
| `layout` | Pane dimensions and visibility preferences. |
| `progress` | Locally cached pass timestamps keyed by exercise ID. |
| `live` | Locally cached live-run flags. |
| `unit` | Most recently selected unit. |
| `code.<fileKey>` | Editor drafts for playgrounds and exercises. |
| `quiz.<exerciseId>` | Quiz answers. |
| `viva.<unit>.<question>` / `vivafb.<unit>` | Viva answers and feedback. |
| `outbox` | Hosted records awaiting successful server acknowledgement. |

Storage calls catch browser storage errors rather than crashing the UI. If the learner disables key remembering, `saveSettings()` clears the key from the persisted settings copy. The key is still present in client memory while the page is open.

### Execution request/response

The UI assigns each worker request an incrementing `id`, stores its Promise handlers in `pending`, and posts `{id, cmd, ...payload}`. The worker emits status/stdout/stderr messages and a terminal `done` or `error` message with the same ID. The UI resolves or rejects the matching Promise. Supported commands are:

| Command | Worker operation |
|---|---|
| `run` | `_lab.run_program(code, key, fallback)` |
| `check` | `_lab.run_check(code, check, key)` |
| `inspect` | `_lab.inspector(method, params)` |
| `st` | `_lab.st_run(code, key, fallback, event)` |
| `ask` | `_host.host_ask(question, model, key, fallback)` |

Worker initialization imports Pyodide from the configured CDN, loads pydantic, writes the generated Python modules into the Pyodide filesystem, imports `_lab` and `_host`, and announces readiness. Exceptions are converted to a concise final traceback line before being sent to the page.

## 4. Hosted Service Interface

The page calls Apps Script through `google.script.run`, wrapping success and failure handlers in a Promise. The relevant public server functions are:

| Function | Caller | Contract and authorization |
|---|---|---|
| `doGet(e)` | Browser navigation | Resolves active email; serves sign-in guidance if absent; serves student page by default and dashboard only if the caller is a mentor. |
| `getBootstrap()` | Student page | Requires an active user; returns email, mentor flag, campus, campus choices, saved rows, and mentor URLs when authorized. |
| `setCampus(campus)` | Student page | Requires an active user; validates the value against the configured campus list when one exists; updates the student row. |
| `saveRecords(records)` | Student page | Requires an active user; accepts a bounded batch of up to 50 records; filters to known exercise IDs and deduplicates resent UIDs; applies records to the caller's rows. |
| `getSolution(ex)` | Mentor UI | Requires an active user and server-side mentor membership; returns only a known generated solution. |
| `getDashboard()` | Mentor dashboard | Requires an active user and server-side mentor membership; aggregates students, unit progress, live runs, and failed checks. |
| `setup()` | Project owner/editor | Creates missing tabs and stores the Sheet ID; safe to rerun without recreating removed mentors. |

The server uses suffixed-underscore helpers for internal functions. These are not intended to be called directly from the browser. Apps Script public functions perform authorization checks because every public function can be invoked through the client bridge.

## 5. Hosted Synchronization and Record Lifecycle

### Client outbox

1. A record is ignored if hosted mode is unavailable or the user has not been bootstrapped.
2. A unique `uid` is attached and the record is appended to the locally persisted outbox. Pending viva entries for the same unit can be merged until they are sent.
3. The client schedules a flush, normally after a short debounce. `flush()` sends at most 20 records in one request and tracks in-flight UIDs.
4. On success, the acknowledged records are removed from the queue. On failure, they remain persisted and retry delay increases exponentially, capped at 60 seconds.
5. The status chip reports saved, saving, or unsaved changes. A page-unload handler attempts a final flush and warns if the queue remains pending.

### Server write path

`saveRecords()` validates the caller, batch size, record UID, and exercise membership in `CATALOG`. It groups records by exercise and updates one row per caller/exercise. The server uses a script lock around writes, applies all records for an exercise to a row, updates timestamps/campus, sanitizes values through `safeCell_()`, flushes the Sheet, updates row caches, then caches UIDs as processed. The server also uses a dirty marker when the cached bootstrap rows cannot be updated.

The design is retry-friendly, but the Sheet is not a transactional event store. Duplicate suppression is cache-backed and should not be treated as a durable exactly-once guarantee across cache expiry or service failures.

## 6. Google Sheet Data Model

### `Progress`

The server creates these ordered columns. `Key` is hidden by the setup path.

| Column | Meaning |
|---|---|
| `Key` | Composite identity used for the row, currently email plus exercise ID. |
| `Updated` | Last update time for the exercise record. |
| `Email` | Active user's email, assigned server-side. |
| `Campus` | Student's current campus. |
| `Unit` | Unit identifier. |
| `Exercise` | Exercise or unit-viva identifier. |
| `Title` | Display title from the generated catalog. |
| `Kind` | Record category from the catalog. |
| `Status` | Current pass status. |
| `First passed` | First successful completion time, when applicable. |
| `Attempts` | Recorded check/quiz attempts. |
| `Checks passed` | Number of checks passed in the last/current applied record. |
| `Checks total` | Total checks for the applied record. |
| `Failing now` | Current failing check labels. |
| `Live run` | Whether a live run was recorded. |
| `Answers` | Serialized quiz/viva answers as applicable. |
| `Feedback` | Serialized viva feedback as applicable. |
| `Fail counts` | Serialized per-check failure counts. |

The server supports record payloads documented in `saveRecords()`: check `{passed, total, failing}`, quiz `{passed, right, total, wrong, answers}`, viva `{answers, feedback}`, and live `true`. Record IDs for viva are unit-scoped; exercise records are catalog-scoped.

### Other tabs

| Tab | Columns / use |
|---|---|
| `Students` | Email, Campus, First seen, Last seen; one row per observed user. |
| `Mentors` | Email and optional note; membership is used by server-side role checks. |
| `Campuses` | Campus name per row; source list for the learner campus selector. |

Tabs are created lazily on first use. `Config.gs` can seed the campus list, and the initial mentor list is created only when the Mentors tab is first created.

## 7. Generated Artifacts

Running `python3 build.py` from `source/` creates:

- `source/dist/workshop.html`: standalone single-file build with reference solutions.
- `source/dist/apps-script/Index.html`: hosted student page with starters/checks but no reference solutions.
- `source/dist/apps-script/Solutions.gs`: generated reference solutions served through `getSolution()`.
- `source/dist/apps-script/Catalog.gs`: generated unit/exercise/viva metadata for server validation and reporting.
- `source/dist/apps-script/Dashboard.html`: mentor dashboard UI.
- `source/dist/apps-script/Code.gs` and `appsscript.json`: copied server and manifest.

The build asserts that each non-identical solution is absent from the hosted student HTML. Generated artifacts should be rebuilt from source rather than edited manually.

## 8. Failure Handling and Security Boundaries

- Missing identity blocks hosted bootstrap and Apps Script operations that require a user.
- Non-mentors are denied dashboard and solution requests on the server.
- Unknown exercise IDs, invalid campus choices, and oversized save batches are rejected or filtered on the server.
- Network failures retain records in the browser outbox for retry; learners may still lose unsaved state if browser storage is unavailable or cleared.
- Python initialization errors are surfaced in the UI with a reload/network hint; runtime operation errors are returned to the matching request.
- The standalone mentor switch is a convenience only and provides no authorization. All its solutions are already embedded in that artifact.
- Client-delivered check logic is inspectable and modifiable. The checks measure exercise behavior for learning feedback, not secure grading.
- Stored Gemini keys are browser-local and are not encrypted by the application. Access to the browser profile and local storage is therefore within the key's trust boundary.

## 9. Verification Strategy

The repository includes these test paths (run from `source/` unless otherwise noted):

| Command | Coverage | Caveat |
|---|---|---|
| `node test/server_test.js` | Apps Script server logic using an in-memory Google Apps Script mock. | Does not replace validation in the deployed Google environment. |
| `node test/e2e_hosted.js` | Hosted UI, identity/sync bridge, mentor gating, and dashboard with a sandboxed iframe and fake Python worker. | Does not execute real Pyodide. |
| `node test/e2e_local_smoke.js` | Standalone UI and local storage behavior with a fake worker. | Does not validate real Python execution. |
| `node test/e2e_units.js` | Unit playgrounds, checks, quizzes, starters, and solutions with real Pyodide. | Requires Playwright and local runtime assets; the latest status note says it was not rerun in that session. |
| `python3 test_checks.py` | CPython sweep of exercise checks. | Does not reproduce browser/Pyodide or live Gemini behavior. |

The documented baseline reports all 42 reference solutions passing checks, all starters failing at least one check, and quiz correctness coverage. These are repository status claims; rerun the applicable suites in the assessment environment for current evidence. Live Gemini behavior is separate from scripted checks and depends on a valid student key and external service availability.

## 10. Implementation Risks and Assumptions

- The Google Sheet is a shared operational datastore; its ownership, access control, backups, retention, and deletion procedures need an explicit owner.
- The deployment guide's capacity numbers are estimates, not a substitute for load testing the intended cohort.
- The Apps Script manifest and deployment guide specify owner execution and Kalvium-only access; the status report still flags confirmation and a second-account identity check as pending.
- Browser/CDN compatibility, Apps Script quotas, Google identity behavior, and Gemini API availability are external dependencies.