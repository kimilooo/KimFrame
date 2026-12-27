<div align="center">
  <img src="skills/kimframe/assets/icon.svg" width="100" alt="KimFrame">
  <h1>KimFrame</h1>
  <p><strong>Your little virtual film crew, from the first idea to the final cut.</strong></p>
  <p>Creative direction · Production design · C++ camera blocking · AI motion · Offline editing</p>
</div>

**Direct before you generate.** KimFrame gives AI agents a filmmaking workflow rather than a one-shot prompt. It turns an idea into a screenplay, illustrated production book, coded camera and scene preview, then optionally sends approved motion references to a compatible video provider. Blender and a GPU are not required for its lightweight CPU preview.

**Run entirely in your agent's cloud workspace or on your own computer.** With an authorized cloud execution environment, the agent can run the C++ renderer, generate previews, edit footage, and export an MP4 without installing filmmaking software on your device. Your device only needs to access the agent and download the result. Cloud execution and paid AI generation are separate capabilities.

[Start a film](#start-a-film) · [Install on your agent](#install) · [See the films](examples/showcase/README.md) · [Full technical handbook](docs/production-workflow.md)

## A little cinema

| ITIA — The First Light | Nabu — World |
| :---: | :---: |
| <a href="examples/showcase/itia/finished-orbit.mp4"><img src="examples/showcase/itia/orbit.jpg" width="250" alt="Snowy pine with orbiting artwork"></a> | <a href="examples/showcase/nabu/finished-excerpt.mp4"><img src="examples/showcase/nabu/hero.jpg" width="250" alt="Nabu animated with a luminous world orb"></a> |
| [Watch the 12-second orbit excerpt](examples/showcase/itia/finished-orbit.mp4) | [Watch the 10-second animated excerpt](examples/showcase/nabu/finished-excerpt.mp4) |
| [Storyboard & C++ previs](examples/showcase/README.md#itia--the-first-light) | [Character sheet & 3D vs final](examples/showcase/README.md#nabu--world) |

These are compact excerpts from real productions, not canned demo outputs. The visual references, geometric blocking and AI-generated final footage are different artifacts. Open the MP4 files to download them if your GitHub viewer does not play them inline.

## What you can make

| Want to make... | KimFrame helps you produce... |
| --- | --- |
| A cinematic brand or NFT reveal | Visual motifs, hero-object choreography, practical lighting, camera paths and an edited reveal |
| A creator or character introduction | Character turnarounds, expressions, costumes, consistent staging and animated narrative |
| A product or website feature teaser | Shot-by-shot UI choreography and exact reference plates, with real interface details composited offline when needed |
| A short narrative, game trailer or vertical reel | A dramatic hook, script, continuity, motivated camera moves and a shot runtime budget |
| A music-driven montage | Beat-aware cuts, rhythm changes, speed ramps, reversals, typography, sound design and grade |
| A camera test or a pitch without paid AI | CPU-rendered spatial layout, animated blocking, camera plans, silent MP4 and a production review |
| A revision or side-by-side breakdown | Targeted shot changes, retiming, existing-media edit, 3D-versus-final comparison and checked export |

## How the crew works

1. **Creative producer:** asks ten tailored creative questions in the language you started with, then waits.
2. **Writer and director:** writes the screenplay, shot breakdown, dramatic intention, pacing and continuity.
3. **Art department:** builds visual character, expression, costume, prop, environment and storyboard sheets with authorized artwork.
4. **Cinematographer and 3D layout:** designs focal lengths, perspective, blocking, lights, timing and camera movement. The C++20 renderer makes an actual motion preview and returns source code.
5. **Screening:** shows the production book, art, camera data and rendered reference clips. Choose revise, keep the package, or explore video generation. The agent waits.
6. **Optional AI production:** verifies connected services, selects the exact website, model, mode, native quality, resolution and takes with you. Every generated shot receives its motion reference **as a video**, and optional approved identity/style references. Upload permission and the exact credit quote are separate approvals.
7. **Editor:** assembles licensed or authorized footage/audio, sets rhythm, transitions, sound, typography and grade, checks decoding and delivers a master locally or in an authorized cloud workspace.

The renderer uses simple geometric shapes and keyframed motion. It does not simulate detailed facial acting, cloth or photorealistic sets. Finished cinematic imagery comes from your actual authorized assets, compositing or a compatible generation service. The skill coordinates those tools; the offline CLI performs the deterministic checks and rendering.

## Run in the cloud or locally

| Execution option | What you need |
| --- | --- |
| **Agent cloud workspace** | An agent with access to the public repository, a writable cloud executor, Python, a C++20 compiler, FFmpeg and FFprobe. The agent runs and checks the project there; your personal computer is not used for rendering. |
| **Local workspace** | The same lightweight tools installed on your own computer. |
| **Chat-only agent** | Plan and direct in chat; move the project to an authorized executor for real rendering and delivery. |

To use cloud execution, give your agent this instruction:

> Run KimFrame in your own authorized cloud execution workspace, not on my device. Fetch the public repository, verify your runtime with `doctor --host cloud`, keep the working media in that workspace, and handle rendering, editing, and final export there. If a required tool is missing, explain the limitation and ask before making persistent changes. Ask the ten creative questions first; do not transmit media to another provider or purchase generation without my separate permission.

The cloud worker must have the necessary tools, storage and permissions. A browser-only chat is not necessarily a cloud executor. Cloud compute limits, storage retention and provider charges may vary. Return verified, downloadable files and allow the user to keep a backup before temporary storage expires. See the [cloud execution guide](skills/kimframe/references/hosts.md#cloud-execution).

## Install

The repository is public. Clone it directly without repository credentials. Keep provider API keys and other credentials out of chat.

```sh
git clone https://github.com/kimilooo/KimFrame.git
cd KimFrame
python3 -B skills/kimframe/scripts/kimframe.py doctor --host local
```

| Agent | Setup |
| --- | --- |
| Codex | `python3 install.py --agent codex` |
| Gemini CLI | `python3 install.py --agent gemini` |
| Claude Code | `python3 install.py --agent claude` |
| Antigravity / compatible project skill loader | `python3 install.py --agent project --project /path/to/project` |
| ChatGPT, Grok, Gemini and Claude web/apps | Use supported skill import or explicitly load the skill from the authorized repo; render using an available executor |
| Other agents | `python3 install.py --root /verified/skills/directory` or explicitly read the skill |

Windows: use `py -3` instead of `python3`. Reload the skill loader. For detailed setup, cloud vs local execution, safe updates, provider connections, and agent-specific entry points, see the [host guide](skills/kimframe/references/hosts.md).

**Requirements:** Python 3.9+ for command-line planning; C++20 compiler, FFmpeg (libx264) and FFprobe for preview/export. No Python packages, Blender, GPU, or provider credentials needed for the offline preview. For hosted workers, verify where commands run before installing dependencies. 

### Let your agent install it

> Install KimFrame from https://github.com/kimilooo/KimFrame from the public repository. Read README.md, AGENTS.md and skills/kimframe/SKILL.md. Detect the actual host and install only to its supported skill root. Verify doctor and start/answer, review/decide. Explain how I start my film. Preserve prior installations. Do not run a demo or spend credits unless I explicitly request it.

## Start a film

After installation, start a new conversation and say:

> Use KimFrame. I want a dark, magical 30-second vertical teaser for my art collection. Ask me all ten questions in my language before making anything.

You can describe a film as casually as you like. KimFrame should ask the ten questions even after an earlier demo or installation. A setup request alone should not start a film. If the host does not discover skills, explicitly tell it to read [SKILL.md](skills/kimframe/SKILL.md).

For an explicit offline smoke test, follow the [technical handbook](docs/production-workflow.md). The bundled fictional Keeper sample is distinct from the showcase projects; no live provider job is needed.

## Video provider choices

KimFrame is provider-neutral. It works through verified tools available to the current agent, not hardwired paid endpoints.

| Service or model family | Routing approach |
| --- | --- |
| Higgsfield / WaveSpeed | Discover compatible video-input modes, actual native pixels and pricing |
| ImagineArt MCP | Connect through a supported client with permission and verify the exact generation tool |
| Muse Video 2.0 | Check the actual reference/edit mode, per-video duration, combined media limits and quote |
| Grok Imagine | Verify a video editing route, compatible source duration and inherited native size |
| Google Veo or other models | Eligible only if the actual connected endpoint accepts KimFrame's rendered motion video |
| No compatible MCP or paid service | Keep the script, sheets, scene, preview and edit package offline |

A model appearing in a catalog is not proof of account access or motion input. The provider guide explains the schema and mode limits. No paid test, automatic retry, silent quality upgrade, media transfer or extra take is authorized by installation alone.

## Documentation

- [Full production workflow and CLI commands](docs/production-workflow.md)
- [Agent behavior and safeguards](skills/kimframe/SKILL.md)
- [Ten-question interview](skills/kimframe/references/interview.md)
- [Studio workflow and screening](skills/kimframe/references/studio.md)
- [Art direction](skills/kimframe/references/art-direction.md) and [scene format](skills/kimframe/references/format.md)
- [Host setup](skills/kimframe/references/hosts.md) · [Provider selection](skills/kimframe/references/providers.md) · [Motion handoff](skills/kimframe/references/motion.md)
- [Editing and verified delivery](skills/kimframe/references/edit.md)
- [Real production gallery](examples/showcase/README.md)

Keep your working media, API credentials, private prompts, uploads and ledger outside the checkout. Showcase media is not a stock asset library.

---

Made by [kimilooo](https://github.com/kimilooo) 💜
