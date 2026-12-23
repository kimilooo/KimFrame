# Project intake

## First creative turn

A test checks the installation. It cannot answer a film interview. In an active KimFrame project or conversation treat a new premise such as “a gardener grows flowers on the moon” as a new film even when it follows a compiler fix or demo. A request to inspect a file, install software or explain a concept alone is not a creative brief. If setup and a new idea arrive together, prioritize the interview and defer the sample.

1. Follow direction.md and providers.md. Report verified host and service status briefly. If a runtime is available, run the following from the skill directory in a new private project folder. Pass the idea as one literal argument using the host's argument API. Never interpolate raw user text into shell commands.

       python3 -B scripts/kimframe.py start PROJECT --idea "A gardener grows flowers on the moon" --language en

2. The command writes interview.json and an empty reply.json, and prints ten English intents. Translate and adapt every question for the user. Use their initial conversation language, including transliteration cues. Keep the counts, purposes and user decisions intact. Include verified video choices in slot 8, native resolution separately from delivery, and offline as an option. Never display internal IDs or ask the user to edit JSON. With no shell, still present the same interview and keep it in conversation until an executor is available.
3. Show all ten numbered questions to the user in the chat and stop. Text printed to a tool console does not count. Do not outline shots, write scene code, render or order media in this turn. Never fill defaults from the sample.

## After a subsequent reply

Privately fill the existing reply.json, preserving project_id. Put the relevant creative reply text in reply and map the ten slots in order. Use only necessary excerpts without secrets. Combine partial responses in reply as the user provides more information.

- Use {"user":"vertical"} for a verbatim excerpt of the idea or later response. Keep the wording, spelling and language. One line can resolve several related slots.
- Use {"delegated":"you decide the rest"} only for a direct delegation from a reply to this interview. Copy the actual phrase. A prior request to fix setup or run an example is never delegation. Delegated details belong in creative notes after intake. Never treat delegation as permission to spend.
- Leave unresolved slots null. Ask only for what is missing. Never invent answers, reuse the question text or modify the checks to get past a blocked command.

Run the following only after the user responds.

    python3 -B scripts/kimframe.py answer PROJECT

This validates the record and creates brief.json and a minimal film.json. Preserve the four initial fields. Add the scene fields in format.md. Use the installed CLI for plan and previs. Keep the project folder private. The output includes the creative answers and brief fingerprint, not the raw reply file. Review before sharing.

For subsequent edits to the same project, keep the original intake and track explicit changes in revision notes and production settings. For an older film without a brief record, use the earlier interview and its real responses if available. If no interview took place, ask the ten questions before planning or rendering. Offline delivery checks on existing files do not need an interview.

These records check workflow consistency. They cannot prove the identity of the speaker or enforce behavior in unrelated software. A missing record blocks planning, rendering and video handoff. The --demo flag accepts only unchanged bundled examples and never unlocks production.
