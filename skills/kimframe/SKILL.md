---
name: kimframe
description: Direct a film from an idea with a multilingual ten-question brief, art and acting sheets, a timed script, C++ 3D camera previews, reviewed motion references and offline delivery. Use for KimFrame, ساخت فیلم با کیم‌فریم, shot planning, visual continuity, AI video handoff, beat edits, export checks and side-by-side comparisons.
---

# KimFrame

Run commands from this directory. Keep working media, job records and production data outside the installation and repository. Use new output directories. Read references/direction.md before starting a film. Answer questions about the project directly.

## Route the task

- For a new film, determine the execution host from trusted runtime information. Run `python3 -B scripts/kimframe.py doctor --host cloud` or use local or unknown. A cloud agent can control a local executor. Explain results and missing setup in the language of the user's first substantive request. Offer managed tools on a cloud worker when authorized. Avoid persistent installation on a user's device without consent. With no verified runtime continue with planning. Python 3.9+ can plan without a compiler.
- Ask the ten creative questions together in that language and wait for answers or delegation. Record provider, model, native pixel dimensions, delivery dimensions and soundtrack choices as separate production settings before any paid work. Include them in the corresponding brief slots when known. Never reuse a previous project's spending permission.
- For revisions reuse the existing brief. Identify changed shots and dependencies. For text, grade, audio, export, timing, transitions and comparisons prefer editing existing authorized media. Never trigger a paid retry to fix delivery. Keep the final master off the generator.
- For diagnostics, exports or comparison alone skip the interview. For an unknown host limit operations to planning until the execution location is established.

## Direct, design and render

1. Read references/format.md, references/art-direction.md and references/keeper.json. Build a screenplay, shot list and shared scene in film.json. Reconcile choreography, intended movement, framing, motivation, axis, wardrobe and props. Use measured beats only when audio is available. Keep conversation, on-screen type and vocals as independent language choices.
2. Run `python3 -B scripts/kimframe.py plan FILM_JSON PLAN`. Inspect script.txt, timeline.json, camera.json, the prompts and art/index.html. Text briefs are not completed sheets. Obtain actual authorized PNGs for each art brief. Show the character, expression, costume, location and story panels. Separate approval is required for paid concept work.
3. Run `python3 -B scripts/kimframe.py previs FILM_JSON RENDER --art-from PLAN`. Omit --art-from for a blocking-only pass. Show the silent preview and source including scene.cpp, the camera data and shot prompts before video generation. Review first, middle and last frames and both sides of every cut. Record what was actually checked. Fix a failed continuity check before moving on. Label this as geometric blocking. Never imply a retrospective preview drove a previous generation.
4. Read references/motion.md before any provider handoff. Use only verified compatible models. Send the rendered reference.mp4 as the first video input on every generated shot, including revisions. If requested, attach a separate aligned style video second. Keep authorized identity images in their own slots. A prompt, a board or a still cannot substitute for motion. Never downgrade to image-only generation.
5. Read references/edit.md for final assembly, retiming, grading, typography and delivery. Validate the master and offer a smaller copy or ZIP for failed downloads.

## Spending and recovery

- No default paid model, resolution or provider. Confirm source and delivery separately. Check live capabilities, allowed media roles, durations, aspect, number of takes and actual costs. Stop if requested settings are unsupported. Present alternatives with a fresh price and wait for the user's choice.
- Before any charge show the exact action, model, source and output dimensions, takes, selected shots, durations, media order, quote, unit and maximum total. Quote audio, images, upscales and retries separately. Record vocals vs instrumental, voice and language. An interview, model name or a prior status update does not constitute payment approval.
- For paid video run the offline handoff review. Wait for explicit approval of that exact batch, then reserve once in the persistent project ledger. Never generate consent, reuse a reservation, submit an extra sample, call a second provider or spend on a test. Stop on price, media, capability or settings changes.
- Only an authorized agent connector may submit. Compare the actual outgoing fields to the reviewed packet. Preserve job IDs and reconcile provider status before any retry, especially after a timeout. A reservation or upload is not a job. Local code cannot enforce vendor charges or prove acceptance. Report pending, failed, unavailable and verified outputs separately.
