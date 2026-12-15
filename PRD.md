# Product Requirements Document (PRD)

## 1. Product Summary

**Product:** AI Workshop Lab
**Product type:** Browser-based practical learning environment
**Primary audience:** Kalvium undergraduate computer science students and their mentors

The AI Workshop Lab provides a structured, hands-on way to learn applied AI programming. Learners read a lesson, edit and execute Python in the browser, receive deterministic feedback against exercise checks, and track their progress. Hosted deployment adds Kalvium sign-in, progress persistence across computers, mentor-only reference solutions, and a cohort dashboard.

The current course contains 18 units, 42 coding exercises, and 6 quizzes, with viva preparation and laptop setup guidance included in the unit experience.

## 2. Problem and Opportunity

AI programming workshops commonly require learners to install several tools, manage package/version differences, and switch between lesson material and a local development environment. This increases setup friction and makes it harder for instructors to observe progress consistently. The lab addresses this by putting lessons, a Python workbench, feedback, and course navigation in one browser experience, while preserving a path to run code with real packages on a learner's laptop.

## 3. Goals

1. Let a learner begin a lesson and run Python without installing the workshop runtime locally.
2. Provide actionable, repeatable feedback so learners can iterate on exercises independently.
3. Teach practical AI concepts through a progression of units, examples, exercises, quizzes, viva preparation, and laptop deployment steps.
4. Persist hosted learner progress across sessions and computers.
5. Give authorized mentors visibility into cohort progress and common points of difficulty without exposing reference solutions to student clients.
6. Keep the exercise code transferable to the real libraries and packages used in the laptop instructions, within the compatibility limits of the workshop runtime.

## 4. Non-Goals

- Replacing a full Python IDE, production deployment environment, or general-purpose notebook platform.
- Implementing the complete LangChain, LangGraph, CrewAI, Streamlit, or MCP libraries in the browser.
- Providing secure, proctored, tamper-resistant grading. Exercise checks are delivered to the browser and are intended for learning feedback.
- Supplying Gemini usage or API keys. Learners configure their own key for live AI features.
- Automatically deploying learner applications to production.
- Guaranteeing third-party model availability, response quality, or quota.

## 5. Users and Needs

| User | Needs |
|---|---|
| Student / learner | Understand concepts, edit and run Python quickly, know what is wrong, retry safely, resume work on another computer in hosted mode, and understand when live AI/key setup is required. |
| Mentor | Try the learner workflow, retrieve reference solutions when authorized, see completion by campus and unit, identify frequently failed checks, and understand which learners need help. |
| Programme administrator | Configure campuses and mentors, deploy and update the application, manage Sheet access, and verify identity and operational readiness. |
| Project assessor | Evaluate product intent, functional scope, architecture, implementation evidence, tests, known limitations, and deployment assumptions. |

## 6. User Journeys

### Learner: hosted exercise

1. Opens the Kalvium-hosted link while signed in with a Kalvium Google account.
2. Selects a campus when prompted and chooses a unit from the course navigation.
3. Reads the lesson and opens an exercise.
4. Edits the Python starter, runs it in the browser, and presses Check.
5. Reviews failed-check feedback, edits, and checks again until the exercise passes.
6. For an exercise marked as requiring a key, configures a Gemini API key and performs a live run.
7. Sees saved/saving/unsaved status; hosted progress and quiz/viva responses are restored on a later visit.

### Learner: standalone evaluation

1. Opens `workshop.html` locally in a supported browser.
2. Uses the course and exercise workflows; state remains in that browser.
3. An evaluator may use the local mentor toggle to inspect solutions.

This build contains all reference solutions and must not be distributed as the student-facing course artifact.

### Mentor

1. Opens the hosted application using a Kalvium account listed in the Sheet's Mentors tab.
2. Uses the student workflow and can request reference solutions.
3. Opens the dashboard to review learner counts, unit completion by campus, and commonly failed checks.
4. Uses the Sheet for record-level details and maintains the mentor/campus lists according to programme procedures.

## 7. Functional Requirements

| ID | Requirement | Acceptance criteria / current behavior |
|---|---|---|
| FR-01 | Present the course structure and learning content. | The application provides navigation for 18 units, lesson content, playgrounds, exercises, quizzes, viva preparation, and laptop guidance. |
| FR-02 | Edit and run Python in the browser. | A learner can edit code and receive output/errors from the Pyodide runtime running in a Web Worker, without installing Python locally. |
| FR-03 | Check coding exercises. | Each coding exercise exposes a deterministic check; the learner sees pass/fail state and can retry. Checks use scripted replies rather than live model calls. |
| FR-04 | Check quizzes. | The learner can submit quiz answers, receive correctness feedback, and revisit saved answers. Correct responses are required to pass. |
| FR-05 | Support live AI exercises. | The learner can configure a Gemini key and use it for marked live exercises. Key-related, network, quota, and service errors are surfaced to the learner. |
| FR-06 | Provide guided unit-specific activities. | The experience includes the LU6 App workflow, LU13–14 MCP Inspector/Ask/Protocol activities, viva preparation, and laptop instructions as applicable. |
| FR-07 | Save learner work locally. | Code drafts, layout preferences, selected unit, and settings are stored in browser local storage where available. Standalone progress is browser-specific. |
| FR-08 | Identify hosted learners and campus. | Hosted access uses the active Kalvium Google identity; a learner can select a campus from the configured list. |
| FR-09 | Persist hosted learning records. | Exercise/check progress, live-run flags, quiz answers, and viva answers/feedback are queued and saved to the bound Sheet, then restored during bootstrap. |
| FR-10 | Resiliently synchronize hosted records. | Pending writes remain in a browser outbox until acknowledged, are batched, and are retried after failure. The UI indicates save state. |
| FR-11 | Restrict mentor capabilities. | Hosted reference solutions and dashboard requests are authorized server-side against the Mentors tab; non-mentors are denied. |
| FR-12 | Provide mentor reporting. | The dashboard shows learner activity and completion by unit/campus plus commonly failed checks; mentor records are excluded from learner totals. |
| FR-13 | Generate separate distribution artifacts. | The build produces a standalone bundle and hosted Apps Script files; hosted student HTML excludes solutions, with a build assertion guarding against solution leakage. |
| FR-14 | Support operator deployment and updates. | `golive.sh` creates/deploys the hosted project and `update.sh` rebuilds and updates the existing deployment, as documented in `DEPLOY.md`. |

## 8. Quality and Operational Requirements

| ID | Requirement | Target / evidence |
|---|---|---|
| NFR-01 | Minimize learner setup. | Browser runtime is downloaded on first use; no local Python installation is needed for browser exercises. |
| NFR-02 | Keep interaction responsive during execution. | Python runs in a Web Worker rather than directly on the browser UI thread. |
| NFR-03 | Protect mentor-only operations. | Enforce role checks in Apps Script for every solution and dashboard operation, not only in the UI. |
| NFR-04 | Avoid accidental loss of hosted progress. | Persist pending records locally and retry; show whether changes have been acknowledged. No guarantee applies if browser storage is unavailable or cleared before synchronization. |
| NFR-05 | Keep learner API keys out of the workshop server. | Gemini calls originate from the browser-side runtime; keys are not written to the Sheet or sent to Apps Script. The browser profile remains in the key trust boundary. |
| NFR-06 | Maintain source/build separation. | Build generated artifacts from source; verify hosted solution separation with the build assertion. |
| NFR-07 | Be transparent about external dependencies. | Application requires network access to runtime/editor CDNs; live AI requires Google Gemini availability, a valid key, and remaining quota. |
| NFR-08 | Provide maintainable course content. | Units, exercise starters, solutions, checks, server logic, and UI are versioned in the repository and have documented tests. |

The repository does not establish formal availability, performance, accessibility-conformance, retention, or load-test service-level targets. These should be agreed with the programme owner before production sign-off.

## 9. Data and Privacy Requirements

- Hosted records include learner email, campus, timestamps, exercise/check outcomes, live-run flags, quiz answers, viva answers, and feedback.
- The Google Sheet is the hosted persistence store. Access should remain restricted to authorized programme operators and mentors as required by policy.
- Gemini API keys are held in browser storage when the learner enables remembering; the learner can disable that preference. Keys are not sent to the Apps Script server or stored in the Sheet.
- Live prompts and code that invoke Gemini are sent to Google's API under the learner's key and are subject to Google's terms and policies.
- Before broad deployment, the programme owner should document the Sheet owner, access list, retention duration, backup/recovery, learner notice, and deletion process.

## 10. Constraints and Dependencies

- Hosted mode depends on Apps Script web-app deployment, Google Sheets, Google account identity, and Kalvium domain access.
- Client runtime depends on modern browser Worker, WebAssembly, storage, and network behavior, plus externally hosted runtime/editor assets.
- Live AI depends on learner-provided credentials, Google Gemini model access, network connectivity, quota, and service availability.
- Browser compatibility implementations are limited to APIs used by the workshop exercises. Laptop instructions use the real upstream packages.
- Student-facing hosted checks and starter files are inspectable in the browser; this product must not be used as a high-stakes secure assessment system.

## 11. Success Measures

The product can be evaluated using these measures; numeric targets should be set by the programme owner:

- Learners can complete initial setup and run a first playground without local Python installation.
- Hosted exercise progress survives sign-out/reload and is available on another computer after successful synchronization.
- Learners can use check feedback to progress from starter code to passing reference-equivalent behavior.
- Mentors can identify unit/campus completion and the most common failing checks.
- All generated hosted student artifacts pass the solution-leak build guard.
- The server, hosted workflow, standalone storage behavior, and real Pyodide unit workflows pass their respective test suites.

## 12. Verification and Current Evidence

The repository documents server tests (`node test/server_test.js`), hosted and standalone browser tests (`node test/e2e_hosted.js`, `node test/e2e_local_smoke.js`), real-Pyodide unit tests (`node test/e2e_units.js`), and a CPython check sweep (`python3 test_checks.py`), run from `source/`.

The status notes report that all 42 reference solutions passed checks and all starter files failed at least one check in prior runs. They also note that the full real-Pyodide suite was not rerun in the reported session because pydantic could not be downloaded. A real hosting test passed in October 2026, while the second-account identity check and production execution-mode confirmation remain items to verify. These are evidence statements from the repository, not a claim that the current live deployment has been independently revalidated.

## 13. Risks and Open Questions

1. Who owns the learner-data policy, Sheet access review, retention, backup, and deletion process?
2. Has the production deployment's `Execute as: Me` / Kalvium-domain access configuration been confirmed, and does identity resolve correctly for a second student account?
3. What learner volume and peak concurrency should be supported, and what load test will demonstrate it?
4. What minimum browser/device/accessibility support is required for the cohort?
5. Which exercises must require a live Gemini run for completion, and how should this requirement behave when the provider is unavailable?
6. What review process governs course-content accuracy and changes to model names, SDK examples, and workshop compatibility shims?