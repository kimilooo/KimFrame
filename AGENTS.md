# Working on KimFrame

For a film request, read [the workflow](skills/kimframe/SKILL.md) and its linked references. Run its commands relative to skills/kimframe. Keep each production in a private workspace outside this checkout. An installation request permits only the requested installation and local verification. A demonstration uses the shipped example and no external services.

For new video work, read [the provider guide](skills/kimframe/references/providers.md) before the ten-question interview. Use the current host's verified MCP catalog, ask for the service, model and native quality, and keep the final export size separate. A connection alone never authorizes spending.

For code changes, use the Python standard library and C++20. Run the following from the repository root with FFmpeg, FFprobe and a compiler available.

    python3 -B -m unittest discover -s skills/kimframe/scripts -v

Include a regression test when changing billing checks, media validation, timing or the art contract. Never add paid jobs, automatic retries or hidden provider defaults to tests. Keep private production assets and account data out of commits.
