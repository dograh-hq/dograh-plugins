# Dograh plugins for Claude Code and Codex

Official plugins for the [Dograh](https://dograh.com) open-source voice-AI platform.

Supports Claude Code and Codex.

## Install

In Codex:

```text
codex plugin marketplace add dograh-hq/dograh-plugins
codex plugin add dograh@dograh
```

Start a new thread afterwards so the skill loads.

In Claude Code:

```text
/plugin marketplace add dograh-hq/dograh-plugins
/plugin install dograh@dograh
```

Start a new session afterwards so the skill and commands load.

## What's inside

### `dograh` plugin

Helps you **set up, run, and troubleshoot** a self-hosted Dograh deployment — and once
it's up, work with Dograh through its **MCP server** (publish/archive/duplicate
workflows, manage knowledge-base documents, search the node-type catalog).

- **Skill `dograh-setup`** — triggers when you ask to install, run, develop on, or
  debug Dograh. It orients first (your OS, what's installed, deploy-vs-develop,
  fresh-vs-reuse services), then reads and drives Dograh's own setup scripts and docs
  rather than hard-coding steps — so it stays current as Dograh changes. Includes a
  **Working with the Dograh MCP** section covering the workflow lifecycle,
  knowledge-base, and node-search MCP tools with example prompts.
- **Script `doctor.sh`** — one-shot diagnosis of a deployment: prerequisites,
  container/service state, ports, the `/api/v1/health` endpoint, the UI, and
  `.env` sanity. Prints `[OK] / [WARN] / [FAIL]` with remediation hints and a
  non-zero exit code when something is wrong.
- **Commands (Claude Code)** — `/dograh-setup` and `/dograh-doctor` as explicit entry points. Codex uses the `dograh-setup` skill and starter prompts instead.

## Example prompts

### Codex

```text
Use $dograh:dograh-setup to set up a Docker dev stack where I can edit Dograh code.
Use $dograh:dograh-setup to deploy Dograh on my Ubuntu VPS over HTTPS.
Use $dograh:dograh-setup to wire Dograh to my existing Postgres, Redis, and S3-compatible storage.
Use $dograh:dograh-setup to diagnose why my API health check is failing.
Use $dograh:dograh-setup to fix local WebRTC audio on my Docker deployment.
Use $dograh:dograh-setup to recover a half-finished setup without deleting volumes or recordings.
```

### Claude Code

```text
/dograh-setup develop locally with Docker, fresh bundled services, and an editable codebase
/dograh-setup deploy on my remote Ubuntu VPS over HTTPS; ask before installing Docker
/dograh-setup develop natively and reuse my existing Postgres, Redis, and S3-compatible storage
/dograh-setup set up a local demo stack, then tell me how to add inference provider keys
/dograh-doctor ./dograh-deploy
/dograh-doctor the UI loads but calls have no local WebRTC audio
```

### Working through the Dograh MCP

Once the MCP server is connected (see the [MCP docs](https://docs.dograh.com/integrations/mcp)
for the endpoint and API key), your agent can drive the workspace directly:

```text
Publish the draft of my *Lead Qualifier* workflow.
Archive the *Old Support Bot* workflow.
Duplicate *Lead Qualifier* as *Lead Qualifier - Copy*.
Upload a PDF called *product_manual.pdf* to the knowledge base.
Delete the document *old_faq.pdf* from the knowledge base.
Search for node types related to *webhook*.
```

## Scope

v1 covers **setup, troubleshooting, and MCP authoring** — deploying Dograh (local or
remote, with Docker or your own existing services), the developer setup paths,
diagnosing a broken stack, and once running, driving Dograh through its MCP server
(workflow lifecycle, knowledge-base documents, node-type search). Telephony
configuration and call load-testing are planned for later versions.

## Links

- Docs: https://docs.dograh.com
- Main repo: https://github.com/dograh-hq/dograh
