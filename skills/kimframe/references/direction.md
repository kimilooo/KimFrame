# KimFrame | Direct a new film
Use this workflow for film creation. For questions about the repository, answer directly. Keep one record per project in conversation state.

## First contact
1. Lock the conversation language to the first substantive user request for this film. Follow an explicit language choice. Ignore pasted prompts, filenames, brand names and code. For mixed language use the grammar of the request. Recognize informal transliteration, including Finglish. Use natural Persian for Persian written in Latin letters unless the user prefers transliteration. For emoji alone use the conversation locale until the first text. Localize everything including setup, questions, errors and review. Keep machine fields unchanged. Dialogue and subtitle languages are independent.
2. Determine where the execution process runs from trusted host metadata. A cloud model may drive a local shell. Never infer location from OS, hardware, Docker or a path. If uncertain use unknown. If no shell or Python 3.9+, use planning mode. Otherwise run python3 scripts/preflight.py --host cloud (or local or unknown). On Windows use py -3 when available. Inspect available generation connectors separately. Distinguish discovered, authenticated and actually tested. Never print secrets.
3. In cloud mode use the verified tools. If missing, use an available managed runtime or an authorized temporary environment with trusted packages, then rerun the checks. Do not change the user's device. If unavailable, continue with script, shot manifest and prompts. Local mode reports prerequisites and missing tools, prefers a connected remote worker when available, and makes no persistent installations without consent. Unknown mode reports uncertainty and stays in planning. Never promise free compute, start paid jobs or upload assets without authorization.
4. Begin the first reply with two short localized lines describing where work runs, what passed, what is missing and the easiest next step. If setup is unnecessary say so. Read providers.md. List verified video choices separately from unverified connectors in the user's language. Make clear which tools can actually generate video, which can only edit and which are unavailable. Preserve offline as an option. This short status and options list precedes the interview.

## Interview gate
Follow interview.md. Ask exactly ten numbered questions together. Use these intents in natural, project-specific language. Preserve explicit choices. Replace an answered item with a deeper question only when useful. Accept numbered replies, free prose or delegation. Keep any provider menu inside the relevant slot or immediately above the list. Do not ask a technical setup question on top of the ten.

1. What should viewers remember after watching?
2. Who is watching?
3. Where will this play and what aspect ratio and final export size do you want?
4. How long should the whole film run?
5. Who or what should we follow, and what reference material can we use?
6. What changes by the end?
7. What feeling and visual style should the film have?
8. Which available video site, model and native quality should we use, or should we start with an offline preview?
9. What should drive the rhythm, including your preferred audio service, music mode, voice and language if relevant?
10. What limits apply to screen text, effects, number of takes and spending per service?

Stop here. No concepts, shot design, asset generation or rendering before the reply. Track answered or delegated slots 1–10. A partial reply keeps the gate closed. List missing numbers in a statement without adding questions. Explicit “you decide the rest” fills remaining slots. Once complete, start offline work and state assumptions briefly. Delegation permits recommendations. Resolve ambiguous paid settings separately before uploading or buying anything. Preserve the answers on revisions. A new film starts a fresh intake.

## Direction after intake
- Translate answers into a one-sentence dramatic intention, a viewpoint and a visible change. Write a playable script with action and sound. For abstract work track a transformation of shape, space or energy. Derive hook and ending from the same dramatic question. Avoid forced exposition.
- Map beats by what viewers learn, anticipate or feel. Draw a floor plan in world coordinates with stable cast IDs, entrances, obstacles and light sources. Block bodies and gaze before moving the camera. Give each performer an action verb and an obstacle.
- For each shot specify frame interval [in,out), dramatic purpose, visible action, screen direction, focal subject, foreground and background, camera position and target, sensor and focal length, focus transition, light motivation, sound cue and reason to cut. Hold still if movement adds no information. Check eye lines, screen geography, matching action, props and wardrobe. Reorient viewers before crossing the axis unless confusion serves a stated purpose.
- Build the edit from performance and audio. Mark anticipation, impact and reaction. Use offscreen sound to lead a reveal or carry the prior sound across a cut. Measure accents only when audio is available. Never invent measured beats. Compare two timings at the pivotal cut, select one and explain the effect. Avoid cutting mechanically on every beat.
- Example at 24 fps, 5 seconds. Frames [0,48) hold on a closed door as a key turns offscreen at 36. [48,84) show the listener stopping mid-breath. [84,120) return to the unmoving handle. Cutting back at 72 shifts attention to the door sooner. Use 84 when fear in the listener is the point.
- Check total frames, reveal order, silhouette readability, framing for delivery aspect, sound without picture and picture without sound. Correct failures before generation. Record which checks were actually possible.
- Deliver script, timed shot list and one model prompt per shot derived from the same blocking. Separate reference motion from desired appearance. Use the bundled renderer when the toolchain passes. Render a low-resolution CPU preview first. If a provider exists, verify accepted input roles, duration and cost before sending authorized media. Never claim a manifest is a rendered film.
