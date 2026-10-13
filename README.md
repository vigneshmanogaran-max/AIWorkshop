# AI Workshop Lab

A browser-based workshop for all 18 units. Students read a lesson, write real Python beside it, run it, and get it checked automatically. Nothing to install.

**What's inside:** 18 units, 42 coding exercises, 6 quizzes, plus viva prep and an "On your laptop" step for every unit. The content is adapted from the AI Skills study notes.

## Two ways to run it

- **Hosted (for students):** one link on Google Apps Script. Students sign in with their Kalvium Google account, progress saves to a Google Sheet, and mentors get reference solutions and a dashboard. To go live, open this folder in VS Code and run `bash golive.sh` (see `DEPLOY.md`). Run `bash update.sh` after changes.
- **As a file (for trying it out):** `workshop.html`. Progress stays in that browser, and mentor mode is a plain tick-box. Don't hand this file to students, because it contains the reference solutions.

## Try the file version

1. Double-click `workshop.html`. Chrome or Edge work best.
2. Wait for **Python ready** at the top right. This takes a few seconds the first time.
3. Click **Settings**. Paste a free Gemini key from https://aistudio.google.com/apikey and press **Test key**. Pick a **backup model**, which the lab uses when Google says the main one is busy.
4. To try it as an evaluator, tick **Mentor mode**. Every exercise then gets a button that loads the reference solution.

**Layout:** drag the dividers to resize the panes. Use the icon at the top left to hide the units list, and **Hide lesson** to give the editor the full width.

## What runs where

| Units | In the lab |
|---|---|
| LU1–5, LU7–11 | Fully in the browser: Gemini calls, structured output, embeddings, RAG, tool calling, agent loops, memory |
| LU6 | A Streamlit chat app runs in an **App** tab. Deployment happens on the laptop |
| LU12, LU15, LU16 | Workshop editions of LangChain, LangGraph and CrewAI, with the same import names and calls as the real packages |
| LU13, LU14 | An MCP server runs in the browser, with **Inspector**, **Ask** (a host with Gemini inside) and **Protocol** tabs. Claude Desktop happens on the laptop |
| LU17 | Guardrails, cache, caps, a JSONL log and prompt-injection defence |
| LU18 | The Year 1 capstone engine, a README checker, and a design quiz |

**Code transfers unchanged.** Student code uses the real SDK spellings, so the same file runs on a laptop with the real packages.

## How checking works

- **Checks replace the model with scripted replies.** They then inspect what the student's code sent and how it handled the answers, including busy servers, broken JSON, wrong keys, hostile documents and agents that never stop. Checks are deterministic and use no quota.
- **Exercises marked "needs your key" also require one live run.**
- **When Google is busy (429/503), the lab retries live calls twice, then uses the backup model.** It prints a `[lab]` note when it does. This applies to live runs only. Checks always see exactly what the student's code does, and LU4 Exercise 3 teaches students to write the retry themselves.

## Tested

In a headless browser, every one of the 42 reference solutions passes its checks, and every starter file fails at least one. Every quiz passes only with the right answers. Every unit's playground runs.

Live runs were tested against a stand-in for Gemini. Your own live runs are the test against the real service: a 503 there means Google was busy, not that the lab is broken.

The workshop editions of LangChain, LangGraph, CrewAI, Streamlit and the MCP server cover what the exercises use, not the whole libraries. The "On your laptop" steps use the real packages.

## Next steps

1. Go live with `bash golive.sh` (see `DEPLOY.md`).
2. Pilot one stage with a small group on one campus.

`source.zip` holds the editable parts. `STATUS.md` explains how they fit together and how to rebuild.
