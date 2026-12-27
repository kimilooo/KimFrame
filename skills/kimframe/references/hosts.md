# Agent hosts and media providers

KimFrame is a portable instruction-and-code package, not a browser extension or a provider account. Host support and media generation support are independent. Installing a skill does not grant shell, GitHub, MCP, upload, or billing access.

## Install on a local coding agent

Clone with existing authorized GitHub access. From the checkout, select exactly one target:

| Host | Command | Location |
| --- | --- | --- |
| OpenAI Codex | `python3 install.py --agent codex` | `$CODEX_HOME/skills` or `~/.codex/skills` |
| Gemini CLI (Google; formerly Bard as a chat brand) | `python3 install.py --agent gemini` | `~/.gemini/skills` |
| Claude Code | `python3 install.py --agent claude` | `~/.claude/skills` |
| Antigravity or a compatible project skill loader | `python3 install.py --agent project --project /absolute/project/path` | `PROJECT/.agents/skills` |
| Other verified loader | `python3 install.py --root /path/to/skills` | The verified skill directory |

On Windows use `py -3` instead of `python3`, and quote paths with spaces. For updates choose a new backup location outside the installation via `--update-backup /absolute/backup/path`. Never overwrite a different skill or a checkout. Reload/discover skills in the host. Gemini CLI supports `/skills list` and `/skills reload`. Claude Code discovers skills from its supported directories. Use the host's documented trust controls only with the user's permission.

Run doctor against the installed scripts (not merely the checkout), confirm that start/answer and studio review/decide are available, and report the verified execution location. A cloud chat connected to a user's workstation is not automatically a cloud execution environment.

## Cloud execution

Treat the agent's cloud workspace as an alternative to a personal computer. With a verified shell or equivalent authorized executor, the same C++20 CPU renderer and FFmpeg delivery pipeline run remotely. An agent may read the public GitHub repository through a supported connector and stage the skill/code in its writable cloud workspace even when it has no permanent skill installation. Never copy credentials into a workspace or prompt.

1. Establish the actual execution location from trusted runtime information. A cloud chat can control a local computer; do not assume it is remote.
2. In the fetched checkout, run `python3 -B skills/kimframe/scripts/kimframe.py doctor --host cloud` and report actual tool, compiler and encoder checks. Use existing cloud tools or obtain permission for missing dependencies. No installation on the user's device is necessary in this mode.
3. Use a separate writable production directory in the cloud. Run the interview, prepare the production book, render the C++ motion references, screen them and wait for approval before any external provider work.
4. Download approved generated footage into the authorized production workspace when available; edit, mix, grade, compare and package the final master there. Do not send a final master back to a generator just to deliver it.
5. Verify the export and supported download or backup mechanism. Explain cloud quotas and temporary storage limitations, and do not claim long-term persistence if it is unverified. Keep job records and the spend ledger in a persistent authorized project location before paid submission; stop if persistence cannot be verified.

Cloud execution is not proof of access to a video model or an MCP server. External reference transfers and spending still require their own permissions. If only a chat interface is available, provide planning and handoff instructions without claiming to have rendered or exported files.

## Chat, hosted agents, and Grok

For ChatGPT, Gemini web/app, Grok chat, Claude web/app, or another hosted agent, use its supported skill import if it has one. Otherwise provide the repository through authorized GitHub access or the complete skill folder as an attachment. A native installation cannot be claimed without verifying the host actually recognizes it. If there is no shell, the agent can conduct the interview, prepare the script and plan, and hand the private project to an authorized worker; it cannot claim to have rendered the C++ preview.

Copy this activation message into a fresh conversation:

> Use KimFrame from the attached or authorized repository. Read AGENTS.md and skills/kimframe/SKILL.md, then classify my request. If my message contains a new premise, ask all ten creative questions in my language and wait. Do not start generation or spend credits. After my answers, produce the complete production book, illustrated character and storyboard sheets, coded scene and actual motion preview. Screen them with me and wait for my separate permission to explore video services.

A Grok-powered custom agent can use xAI's remote MCP integration when its operator has configured a permitted server and restricted the exposed tools. This is not a one-command Grok chat installation. Do not pass credentials into the prompt, install arbitrary MCP servers, or rely on the provider to enforce our approval gate. The controlling application must enforce permission and billing checks before calling remote tools.

## Connect media services only after screening

- **ImagineArt / Muse:** use an authorized ImagineArt MCP connection or a verified Muse endpoint on its actual service (for example, Higgsfield). Muse is a video model, not a skill loader. Do not infer Muse access from an installed ImagineArt integration. The ImagineArt CLI installer can modify client configuration; run it only after the user chooses the client and approves the change. Discover actual media tools, exact endpoint modes and costs on this run.
- **Grok Imagine:** use an authorized xAI video editing connector or another service exposing a verified video-input Grok model. Grok text chat and Grok Imagine are different capabilities. An image-to-video endpoint is not eligible for KimFrame's motion-reference gate. See provider-specific constraints in [providers.md](providers.md).
- **Gemini / Veo / other Google video services:** use only actual authorized interfaces. A Gemini chat account, API key or model name does not establish access to a video-reference endpoint. If the available mode accepts only images or text, keep it unavailable for KimFrame motion handoff.
- **Higgsfield, WaveSpeed and any other MCP/custom connector:** discover the exact tool, account alias, modes, media limits, native dimensions and quotes. No provider is selected by default. No automatic network calls or spending from the bundled CLI.

If no motion-capable connection is verified, return the complete local production package and offer to connect a service later. Never substitute text/image-only video, lower quality, skip the interview, or issue a paid test just to make a host appear supported.

## Official setup resources

- [Gemini CLI skills](https://geminicli.com/docs/cli/tutorials/skills-getting-started/)
- [Google Antigravity skills](https://antigravity.google/docs/skills/)
- [Claude Code skills](https://code.claude.com/docs/en/skills)
- [Grok remote MCP](https://docs.grok.com/developers/tools/remote-mcp)
- [ImagineArt MCP](https://www.imagine.art/mcp) and [CLI options](https://www.imagine.art/mcp/cli)
- [Grok Imagine video editing](https://docs.grok.com/developers/model-capabilities/video/editing)
- [Higgsfield Muse reference-to-video API](https://open.higgsfield.ai/models/meta/muse-video-2.0/reference-to-video/api-reference)

These are setup resources, not evidence of a particular user's account access. Recheck documentation and live schemas when services change.
