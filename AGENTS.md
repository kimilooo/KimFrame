# Working on KimFrame

A new story idea, even a short informal sentence after a successful demo, starts an interview. Read [the intake guide](skills/kimframe/references/interview.md), check the host and available tools, run start when possible, show ten questions in the user's language and end the turn. Never use sample answers or earlier setup delegation. Do not fill reply.json until a later user response. The --demo option is for explicit tests of unchanged bundled examples only.

For a film request, read [the workflow](skills/kimframe/SKILL.md) and its linked references. Run its commands relative to skills/kimframe. Keep each production in a private workspace outside this checkout. Use [host setup](skills/kimframe/references/hosts.md) for Codex, Gemini, Claude, Grok and other hosts. An installation request permits only the requested installation and local verification. A demonstration uses the shipped example and no external services.

Keep the interview creative. After answers follow [the studio guide](skills/kimframe/references/studio.md). Deliver the screenplay, visual cast and location sheets, storyboard, shot breakdown, coded 3D scene and preview. Run studio.py review and show the work. Ask whether to use MCP for video, keep the package or revise. End the turn. Only after a later yes use [the provider guide](skills/kimframe/references/providers.md) to verify and ask about the site, model, native quality, delivery size and takes. Keep upload and spending approvals separate.

For code changes, use the Python standard library and C++20. Run the following from the repository root with FFmpeg, FFprobe and a compiler available.

    python3 -B -m unittest discover -s skills/kimframe/scripts -v

Include a regression test when changing billing checks, media validation, timing or the art contract. Never add paid jobs, automatic retries or hidden provider defaults to tests. Keep private production assets and account data out of commits. Only explicitly approved, curated derivatives belong in examples/showcase; they are not runtime inputs. Never include private job records or full production packages.
