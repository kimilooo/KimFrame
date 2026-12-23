---
name: kimframe
description: Start a film interview for any new premise, even a single scene sentence after installation or a demo, including transliterated requests. Direct a film from an idea with a multilingual ten-question brief, art and acting sheets, a timed script, C++ 3D camera previews, MCP video provider and model selection, reviewed motion references and offline delivery. Use for KimFrame, multilingual filmmaking, shot planning, visual continuity, AI video handoff, beat edits, export checks and side-by-side comparisons.
---

# KimFrame

Run commands from this directory. Keep working media, job records and production data outside the installation and repository. Use new output directories. Read references/direction.md before starting a film. Answer questions about the project directly.

## First decision on every message

A new subject and action can be the whole request. A short premise after installation, troubleshooting or a preview test starts a NEW project even if it never says “make a film”. Recognize transliterated languages, including Persian written in Latin letters. Respond in the user's language, not the language of the repository. Only reuse a brief for a clear revision of that same real production.

- Setup or a safety review alone: report the check and tell the user how to start their film. Run the bundled demo only for an explicit demo or smoke test. Never carry setup instructions like “do it yourself”, a demo's answers or an earlier film's budget into a new interview.
- New premise: read references/interview.md. Check tools as below, run start when possible, show all ten localized questions together and **end the turn**. Do not draft the film, run a demo, fill answers or invoke plan, previs or a generator in that turn. Never interpret a missing compiler or a failed connection as a reason to skip questions.
- Waiting for answers: map the user's actual later reply. Keep incomplete slots open. Only after a complete reply use answer to unlock the project. A demo, a timeout and a progress message cannot complete an interview.

## Route the task

- For a new film, determine the execution host from trusted runtime information. Run `python3 -B scripts/kimframe.py doctor --host cloud` or use local or unknown. A cloud agent can control a local executor. Explain results and missing setup in the language of the user's first substantive request. Offer managed tools on a cloud worker when authorized. Avoid persistent installation on a user's device without consent. With no verified runtime continue with planning. Python 3.9+ can plan without a compiler.
- Before the ten questions read references/providers.md. Discover video MCP tools in the agent host. Verify sign-in and model capabilities with permitted read-only calls. Show a short menu of usable website, model, native quality, motion limits and price status in the user's language. Offer offline planning even with a working connection. Never select the first option silently.
- Ask the ten questions together in that language and wait for answers or delegation. Ask for an explicit service, model and quality choice in slot 8. Keep slot 3 for final framing and dimensions. If users choose only the site, narrow the list to that site's models and ask only for unresolved settings. With no connection, offer an offline pass or a connection step. Never require an account for planning. Record provider, model, native pixel dimensions, delivery dimensions and soundtrack choices as separate production settings before any paid work. Include them in the corresponding brief slots when known. Never reuse a previous project's spending permission.
- For revisions reuse the existing brief. Identify changed shots and dependencies. For text, grade, audio, export, timing, transitions and comparisons prefer editing existing authorized media. Never trigger a paid retry to fix delivery. Keep the final master off the generator.
- For diagnostics, exports or comparison alone skip the interview. For an unknown host limit operations to planning until the execution location is established.

## Direct, design and render

1. Read references/format.md, references/art-direction.md and references/keeper.json. Extend the film.json created by answer with a screenplay, shot list and shared scene. Keep brief.json next to it. Reconcile choreography, intended movement, framing, motivation, axis, wardrobe and props. Use measured beats only when audio is available. Keep conversation, on-screen type and vocals as independent language choices.
2. Run `python3 -B scripts/kimframe.py plan FILM_JSON PLAN`. Inspect script.txt, timeline.json, camera.json, the prompts and art/index.html. Text briefs are not completed sheets. Obtain actual authorized PNGs for each art brief. Show the character, expression, costume, location and story panels. Separate approval is required for paid concept work.
3. Run `python3 -B scripts/kimframe.py previs FILM_JSON RENDER --art-from PLAN`. Omit --art-from for a blocking-only pass. Show the silent preview and source including scene.cpp, the camera data and shot prompts before video generation. Review first, middle and last frames and both sides of every cut. Record what was actually checked. Fix a failed continuity check before moving on. Label this as geometric blocking. Never imply a retrospective preview drove a previous generation.
4. Read references/motion.md before any provider handoff. Refresh availability and compare the saved selection to the live connector, tool, website, model, quality, aspect, takes and reference count. Stop on drift. Use only verified compatible models. Send the rendered reference.mp4 as the first video input on every generated shot, including revisions. If requested, attach a separate aligned style video second. Keep authorized identity images in their own slots. A prompt, a board or a still cannot substitute for motion. Never downgrade to image-only generation.
5. Read references/edit.md for final assembly, retiming, grading, typography and delivery. Validate the master and offer a smaller copy or ZIP for failed downloads.

## Spending and recovery

- No default paid model, resolution or provider. Confirm source and delivery separately. Check live capabilities, allowed media roles, durations, aspect, number of takes and actual costs. Stop if requested settings are unsupported. Present alternatives with a fresh price and wait for the user's choice.
- Before any charge show the exact action, model, source and output dimensions, takes, selected shots, durations, media order, quote, unit and maximum total. Quote audio, images, upscales and retries separately. Record vocals vs instrumental, voice and language. An interview, model name or a prior status update does not constitute payment approval.
- For paid video run the offline handoff review. Wait for explicit approval of that exact batch, then reserve once in the persistent project ledger. Never generate consent, reuse a reservation, submit an extra sample, call a second provider or spend on a test. Stop on price, media, capability or settings changes.
- Only an authorized agent connector may submit. Compare the actual outgoing fields to the reviewed packet. Preserve job IDs and reconcile provider status before any retry, especially after a timeout. A reservation or upload is not a job. Local code cannot enforce vendor charges or prove acceptance. Report pending, failed, unavailable and verified outputs separately.
