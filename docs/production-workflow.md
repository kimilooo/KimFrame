# KimFrame

**Turn an idea into a shot plan you can watch before you pay for video.**

KimFrame is an installable filmmaking workflow for AI agents. The agent develops the story and blocking. A small C++20 renderer plays the camera, lighting and subject movement on the CPU. The agent can then take approved shots to a compatible video generator and finish the edit outside that service.

[Agent instructions](../skills/kimframe/SKILL.md) · [Example film](../skills/kimframe/references/keeper.json) · [Production checks](../skills/kimframe/references/motion.md)

## What happens on a real film

The agent coordinates the following work in order. The first ten questions are about the film. Website, model, native resolution and price decisions come after the screening. If you volunteer technical preferences early, the agent carries them forward.

| Stage | What you receive |
| --- | --- |
| Creative interview | Ten questions in your language, then a pause for your answers |
| Writer and director | A complete screenplay, dramatic intent and a timed shot list |
| Design and costume | Visual style, character turnarounds, expressions, wardrobe, prop details and locations |
| Storyboards and camera | One image per shot, staging, light and camera direction |
| 3D layout and editing | C++ source, scene geometry, camera paths, silent motion clips and cut checks |
| Screening | A local review page and a choice to keep the package, revise it or explore MCP video |
| Optional video production | Verified compatible services, model and quality choices, then separate transfer and cost approval |

One agent can perform the roles. It needs appropriate image tools or supplied artwork to finish the illustrated sheets. The CPU renderer provides geometric motion. If an asset is unavailable, you should see completed work and a specific list of gaps. The agent must resolve those gaps before offering video. Paid still work requires separate approval.

## Start here

**Installation and starting a film are separate actions.** When the tools are installed, start a fresh agent conversation in this project and send one line.

> $kimframe Start a new film. A gardener grows flowers on the moon. Ask me all ten questions in my language and wait for my answers.

A working installation should first present ten questions in chat. No screenplay, footage, demo, uploads or charges should follow until you answer. A new premise after a demonstration starts another interview. For agents without skill discovery, explicitly ask them to open `skills/kimframe/SKILL.md` and follow the new-film section. A local CLI cannot intercept ordinary chat messages on its own.

## Install with an agent

Give the following message to an agent that can read this public repository. Choose a workspace where it can run commands. For a planning-only host, give it the instructions and keep the rendering step on a separate worker.

> Install KimFrame from https://github.com/kimilooo/KimFrame using my existing authorized GitHub connection. Read README.md, AGENTS.md and skills/kimframe/SKILL.md first. Check the actual execution host. Use the supported personal skill installer if available, or copy only skills/kimframe to your configured skill root. Preserve existing installations and report conflicts. Run doctor on the installed copy. Verify that kimframe.py lists start and answer, and studio.py lists review and decide. Report the installed path and missing tools, then show me how to start a new film. If I supplied an idea, ask the ten questions and wait. Do not render a sample unless I explicitly ask for one. Do not upload media, buy credits or start a provider job.

### Clone and check requirements

Cloning the public repository does not require an account or token. For authenticated Git operations, use the existing Git credential manager or SSH agent. Keep access tokens out of chat and clone URLs.

```sh
git clone https://github.com/kimilooo/KimFrame.git
cd KimFrame
python3 -B skills/kimframe/scripts/kimframe.py doctor --host local
```

| Stage | Tools |
| --- | --- |
| Interview, screenplay, planning | An agent and Python 3.9+ for the CLI |
| CPU preview | g++, clang++ or c++ with C++20, FFmpeg with libx264 and FFprobe on PATH |
| Comparison and delivery | FFmpeg and FFprobe, write access and enough temporary disk space |
| Optional generated media | A connected provider with verified input types, quality, cost and user permission |

No Blender, GPU, Python packages or API keys are required for the bundled preview. On a Debian or Ubuntu machine with permission to install system packages, the usual prerequisites are `python3 g++ ffmpeg git`. On macOS use a C++20 compiler and an FFmpeg build with libx264. On Windows use Python 3.9+ and a compatible LLVM or MinGW toolchain with both ffmpeg.exe and ffprobe.exe on PATH. OpenMP is optional. Doctor compiles the actual renderer and checks that FFmpeg and FFprobe round-trip two tiny frames. If the compiler is outside PATH, set CXX to its executable path before running doctor. The Windows renderer uses a binary RGB output stream. Run doctor on the target machine to verify it.

### Local agents that discover SKILL.md folders

Use one appropriate destination. The included installer makes a copy and refuses an existing destination unless you explicitly choose the backed-up update option. It does not edit agent settings, run package managers or contact the network.

```sh
# A local Codex installation using its default user skill directory
python3 install.py --root "${CODEX_HOME:-$HOME/.codex}/skills"

# Alternative for an agent configured for a project skill directory
python3 install.py --root /absolute/path/to/your/project/.agents/skills
```

Windows PowerShell example for a local Codex installation with a default home directory

```powershell
py -3 install.py --root (Join-Path $HOME ".codex/skills")
py -3 -B "$HOME/.codex/skills/kimframe/scripts/kimframe.py" doctor --host local
```

Check for `kimframe/SKILL.md` under the selected root. Refresh skill discovery in the host if necessary. Invoke `$kimframe` where named skills are supported. For agents without discovery, attach the folder as project context or tell the agent to read the entry file and use its relative paths. Copying files alone does not register a skill in a managed account.

### Cloud and managed agents

1. Fetch the public repository into the workspace. Use its supported skill import or personal installation workflow for the folder `skills/kimframe`. If the workspace is disposable, keep the repository connected and read that directory at the start of each session.
2. Run doctor with `--host cloud` when the worker is verified to be remote. A remote chat can still be controlling your laptop. Use `--host unknown` when uncertain. Unknown selects planning only.
3. Check that the result includes a compiler, h264 and decoded set to true. If tools are missing, provision them only in an authorized worker or run the plan elsewhere. The agent should explain missing tools before asking the creative questions.
4. Keep the working folder, upload receipts and reservation ledger in private durable storage. Do not use a fresh empty ledger when resuming a job.

### Update or uninstall a copied installation

Run `git pull --ff-only` in a clean clone. Inspect changes, back up the previously installed kimframe folder outside the discovery root and move it out of the way. Run the installer again and repeat doctor. Alternatively, use the explicit update option below on a copied installation. It keeps the prior version outside the discovery folder, including local fixes. Supply a fresh backup path on the same filesystem. Keep the repository outside the installation and the backup directory.

```powershell
py -3 install.py --root (Join-Path $HOME ".codex/skills") --update-backup (Join-Path $HOME "kimframe-before-update")
```

Verify the installed workflow in PowerShell.

```powershell
py -3 -B "$HOME/.codex/skills/kimframe/scripts/studio.py" --help
```

Expect both review and decide. Refresh the agent or open a fresh session. Keep the backup until you have compared any local scene.cpp changes. Restore the backup if the check fails. To uninstall, remove only the copied kimframe folder from discovery. Managed hosts should use their own update and removal controls.

## Optional installation demo only

Run from the repository root, replacing the working directory below with a fresh private path. The example contains two shots at 24 fps. It demonstrates geometric blocking and text briefs. The sample does not contain finished character artwork.

```sh
K="$PWD/skills/kimframe"
WORK="$(mktemp -d)"
python3 -B "$K/scripts/kimframe.py" plan --demo "$K/references/keeper.json" "$WORK/plan"
python3 -B "$K/scripts/kimframe.py" previs --demo "$K/references/keeper.json" "$WORK/previs" --art-from "$WORK/plan"
ffprobe -v error -select_streams v:0 -count_frames -show_entries stream=width,height,avg_frame_rate,nb_read_frames,duration "$WORK/previs/preview.mp4"
echo "$WORK"
```

The demo switch only accepts an unchanged bundled example. A demo never creates a production brief. Do not edit it to start a real film.

Expect **360 × 640, 192 decoded frames, 8 seconds**. Review the preview and the first, mid and last PNG for each shot. Output folders must be new to protect earlier runs. A first render may take a while on a low-power CPU. Use even dimensions such as 144 × 256 for early portrait tests.

## Start a real film

> $kimframe I want a 45-second vertical animated teaser. Ask the creative questions in my language. Keep all visible text in English. Plan the camera and show me the sheets, code and silent preview before any paid work.

### Interview checkpoint for agents

Run these commands from the repository root in a private workspace. Use separate turns. Keep the installed copy and the checkout on the same version. See [intake and project records](../skills/kimframe/references/interview.md).

**Turn one**

```sh
K="$PWD/skills/kimframe"
WORK="$(mktemp -d)"
python3 -B "$K/scripts/kimframe.py" start "$WORK/project" --idea "A gardener grows flowers on the moon" --language en
echo "$WORK"
```

The command creates interview.json and an empty reply.json. The agent localizes the ten prompts and **asks them in chat, then stops**. The user can reply naturally. The agent handles the JSON. Keep the directory path for the next turn.

**After the user replies**

Map the answers or explicit delegations into reply.json following the intake guide. Keep unanswered entries empty. Run the following only after all ten slots have been addressed.

```sh
python3 -B "$K/scripts/kimframe.py" answer "$WORK/project"
```

The command creates a private brief.json and starter film.json. Add scene data to that file using the [production format](../skills/kimframe/references/format.md). Include the production object and the per-shot heading, screenplay and lighting fields in [the studio guide](../skills/kimframe/references/studio.md). Preserve the project ID, idea, language and answers. A changed story requires a new interview. Do not copy the demo answers. If you have an older project, use its actual previous interview to create the records or ask the missing questions. The checks depend on faithful recording by the agent. They cannot verify who typed a response.

```sh
python3 -B "$K/scripts/kimframe.py" plan "$WORK/project/film.json" "$WORK/plan"
# Review the design and complete approved artwork before production.
python3 -B "$K/scripts/kimframe.py" previs "$WORK/project/film.json" "$WORK/previs" --art-from "$WORK/plan"
```

For Windows, use `py -3` and a fresh path such as `..\my-film` for the project. Quoted paths with spaces are supported. To check that the installed copy has the interview commands, run the following in PowerShell.

```powershell
py -3 -B "$HOME/.codex/skills/kimframe/scripts/kimframe.py" --help
```

If start and answer are absent, the agent is using an older copy. Back it up and update the installation. If the host cannot discover copied skills, open the repository as the project and point the agent to its entry file.

The agent asks ten creative questions together and waits for answers or delegated choices. It reuses the brief for a revision. The conversation language, screen text, dialogue and singing are separate settings. The agent writes the screenplay and a film manifest. The CLI consumes structured JSON. It does not interpret free-form prompts on its own.

| File | What to inspect |
| --- | --- |
| screenplay.txt, shotlist.json | Full script and the timed breakdown for production projects |
| film.json, script.txt, timeline.json | Brief, action, sound cues and frame-accurate shot intervals |
| art/index.html and art/*.txt | Design briefs and slots for real approved PNG sheets |
| scene.json, scene.cpp, camera.py, camera.json | C++ renderer source, camera logic snapshot and per-frame eye, target, light and field of view |
| shot-NN/prompt.txt and references.json | Staging, appearance, performance beats and image roles |
| shot-NN/reference.mp4 | Silent rendered motion input for that shot |
| preview.mp4 and render.json | Decoded full preview and file fingerprints for review |

The production preview folder includes the camera code and its four Python helpers. To rebuild a trusted export from inside that folder run `python3 -B camera.py previs film.json ../rebuild`. The renderer uses spheres and boxes, keyframed motion, a point light and simple floor reflections. It cannot reproduce detailed facial acting, arbitrary meshes or cloth. The agent supplies those appearance and performance instructions separately. See [directing](../skills/kimframe/references/direction.md), [art](../skills/kimframe/references/art-direction.md) and [scene format](../skills/kimframe/references/format.md).

## Screening and decision

Run this from the repository root after the full preview and approved PNG sheets exist.

```sh
python3 -B "$K/scripts/studio.py" review "$WORK/previs"
```

Open **review.html** from the preview folder. The page links to local media and source files. Keep the folder together and inspect private files before sharing. Show the actual pages, images, camera work and preview to the user. Explain continuity findings and any remaining limitations. Then ask one question in the user's language and stop.

> Would you like to turn these shots into video through MCP, keep this package as it is, or revise it first?

Wait for a later reply. The agent records the matching choice and a relevant excerpt of that reply. Use only one decision at a time. For example, if the user requests a revision, run the following.

```sh
python3 -B "$K/scripts/studio.py" decide "$WORK/previs" revise --reply "Hold the last shot longer"
```

- `no` keeps the offline package and stops.
- `revise` sends the affected shots back for changes. Show a new edition before asking again.
- `yes` allows the agent to check video options. It grants no permission to upload files or spend credits.

Running review again starts a new decision. Changed artwork, source, timing or review files invalidate the earlier handoff. Checks protect the local workflow. They cannot judge whether an image is artistically correct, verify a user's identity or force a different agent to follow these instructions.

## Choose a connected video service

Only after a completed [screening](#screening-and-decision) and a later yes, the agent checks which Model Context Protocol (MCP) tools are visible to the current host. It verifies access with permitted read-only calls and looks up input types and native quality. It then asks you to choose the website, specific model and generation quality in your own language. Even one connected service still needs your choice. You can choose offline planning at any time.

- **Website first.** If two sites offer the same model, the agent shows them separately. If you name one site, it narrows the list to that site.
- **Model and mode.** The first input must accept the rendered motion video. An extra style video needs a second video slot. Image-only models cannot stand in for motion control.
- **Quality.** Select native generation and final delivery separately. If the only available model renders 1080p, a request for 720p never silently switches to a higher-priced job.
- **Timing and cost.** Check shot durations, reference length, takes, billing unit and quote expiry. The menu can show a pending quote. Generation still requires an exact price and explicit approval.
- **No access.** A listed tool can be unverified, signed out or unavailable. Continue with an offline preview or connect the requested service later.

For example, the agent could ask “Which video site, model and native quality would you like to use? Pick a listed option or choose a local preview.” Naming only the website should prompt a shorter follow-up with models and sizes for that website.

### For agent developers

The host supplies live observations. The Python helper neither reads credentials nor connects to MCP servers. It filters those observations, retains the exact user choice and checks it again before the handoff. See [provider discovery and selection](../skills/kimframe/references/providers.md) for the snapshot schema and the [example request](../skills/kimframe/references/request.example.json) for sample fields. Keep all runtime JSON outside this repository.

```sh
# Optional inventory of tool names from the host
python3 -B "$K/scripts/routes.py" discover "$WORK/tools.json"

# Compare verified model capabilities with the user's constraints
python3 -B "$K/scripts/routes.py" menu "$WORK/snapshot.json"

# Only after a choice, write it separately from the proposed job
python3 -B "$K/scripts/routes.py" select "$WORK/snapshot.json" --choice "$WORK/choice.json" > "$WORK/selection.json"
```

Use the saved selection as request.selection. Refresh capabilities and fill request.settings from the proposed generation. The review blocks a missing or mismatched choice, an expired snapshot or an unsupported route. The selection is a consistency check. It does not authenticate the user or grant spending permission. Older job files must go through selection before a fresh paid request. Existing offline exports remain usable. A fresh video request requires the current screening and decision.

## Review before generation

Use [the request template](../skills/kimframe/references/request.example.json) as a schema. Its model and prices are fictional and the quote is expired on purpose. Copy it outside Git, fill it using the live model capabilities and follow [the handoff instructions](../skills/kimframe/references/motion.md).

```sh
python3 -B "$K/scripts/handoff.py" "$WORK/previs" "$WORK/request.json"
```

- Choose the provider, model, native resolution and pixel size, delivery size, duration, exact shots, takes, quote expiry, currency or credits and maximum total explicitly. A 720p delivery does not authorize buying 1080p. A model with no motion input is incompatible.
- Complete the art pass before production. Keep PNGs beside the matching briefs. The tool checks local files and hashes. A human still needs to check likeness and continuity.
- The first video is the rendered camera reference. The optional second video is aligned appearance footage. Compare the provider's media receipts and actual outgoing parameters before submission. Supply approved stills separately. Never silently substitute other inputs.
- Review displays a digest. After explicit user approval, the agent reserves the exact request once in a persistent ledger. A new price, take, reference, rerun or model requires a new review. After a timeout check the remote job before doing anything else.
- The scripts are offline. The legacy direct submission switch is disabled. The agent's authorized connector performs the actual generation. Local validation cannot enforce provider billing, prove consent or inspect remote files. Music, vocal takes and image services have independent budgets.

## Finish an existing edit

Keep the full-resolution edit outside Git. Supply its expected dimensions explicitly. This example assumes a 720 × 1280 master with audio matching the preview's overall timing.

```sh
python3 -B "$K/scripts/deliver.py" "$WORK/previs" "$WORK/final.mp4" "$WORK/delivery" \
  --size 720 1280 --audio required --compare --compact --backup
```

The tool copies the original unchanged, checks decoding and timing, and optionally makes a compact MP4, a verified ZIP of the master and a split screen with the 3D preview on the left. If the timing changed, supply `--map file.json` for frame mapping, including reverse and hold segments. See [editing and sync](../skills/kimframe/references/edit.md). The agent performs editorial decisions, beat markers and typography separately. These commands never re-upload the master.

## Troubleshooting

| Symptom | Next action |
| --- | --- |
| The agent ran a demo or skipped questions | Check the active installation for scripts/studio.py and scripts/intake.py. Update it, refresh discovery and start a new conversation with the named prompt above |
| Missing production screenplay | Add the fields from the studio guide to the actual project. Rebuild the plan and preview in new directories |
| Stale review | Check the changed files and present the complete new edition to the user |
| Private clone returns 404 | Verify the GitHub account and repository permission |
| doctor reports plan_only | Establish where the shell runs, or continue with the brief and plan |
| Existing output directory | Select a new directory to preserve the previous export |
| Missing visual sheets | Create the actual approved PNGs beside the text briefs and inspect them |
| Unsupported source or stale receipt | Recheck live capabilities and compare media IDs and local hashes |
| Batch already reserved | Inspect stored job IDs and remote status before considering a new approval |
| Audio or duration mismatch | Conform the edit to the expected frame count and check the actual soundtrack |
| Playback link fails | Verify storage and provide a compact file or ZIP without generating new footage |

## Tests

```sh
python3 -B -m unittest discover -s skills/kimframe/scripts -v
python3 -B -m unittest -v test_install
```

The suite compiles and renders a small film, validates motion, checks price and repeat controls and exercises local exports. It needs the native tools above. It makes no paid requests. Never commit private media, approval logs, signed URLs or API credentials.
