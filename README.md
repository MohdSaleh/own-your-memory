<p align="center">
  <img src="assets/hero.svg" alt="own-your-memory — teach once, every AI knows you. Models change, your memory shouldn't." width="100%">
</p>

<p align="center">
  <a href="https://vercel.com/new/clone?repository-url=https%3A%2F%2Fgithub.com%2FMohdSaleh%2Fown-your-memory&project-name=own-your-memory&repository-name=own-your-memory&env=ADMIN_ACCESS_CODE%2COWNER_NAME&envDescription=ADMIN_ACCESS_CODE%3A+a+strong+code+only+you+know%2C+used+to+approve+AI+apps.+OWNER_NAME%3A+your+name%2C+shown+on+your+memory+pages.&stores=%5B%7B%22type%22%3A%22integration%22%2C%22integrationSlug%22%3A%22neon%22%2C%22productSlug%22%3A%22postgres%22%2C%22protocol%22%3A%22storage%22%7D%5D"><img src="assets/deploy-button.svg" alt="Deploy your memory — free, about 3 minutes, on your own database" width="560"></a>
</p>

<p align="center"><sub><strong>Free tier on Vercel + Neon</strong> · No connection strings or secrets to manage · Database provisioned in your own accounts</sub></p>

<p align="center">
  <img src="https://img.shields.io/badge/python-3.10%2B-0047ff?style=flat-square&logo=python&logoColor=white" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/MCP-remote%20%2B%20stdio-0047ff?style=flat-square" alt="MCP remote and stdio">
  <img src="https://img.shields.io/badge/OAuth-2.1%20%2B%20PKCE-0a7d33?style=flat-square" alt="OAuth 2.1 with PKCE">
  <img src="https://img.shields.io/badge/database-Neon%20Postgres-0a7d33?style=flat-square&logo=postgresql&logoColor=white" alt="Neon Postgres">
  <img src="https://img.shields.io/badge/hosting-Vercel%20free%20tier-000000?style=flat-square&logo=vercel&logoColor=white" alt="Vercel free tier">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue?style=flat-square" alt="MIT license"></a>
</p>

<p align="center"><strong>Teach once. Every AI knows you.</strong><br>Models change. Your memory shouldn't.</p>

<p align="center">
  <img src="assets/demo.svg" alt="Animated demo: ChatGPT saves a preference as entity CL-00005, Gemini and Claude recall it with a citation from your own memory store." width="100%">
</p>

## The Stranger Test

<p align="center"><img src="assets/stranger-test.svg" alt="The Stranger Test: the same question to a familiar AI that knows you versus a brand-new AI that starts from zero. Connect one memory and every new AI answers like the familiar one." width="100%"></p>

## Why this project exists

New AI tools and frontier models arrive every few months. Yet each new tool often feels worse than the one you already use — not because its model is weaker, but because it knows nothing about you.

Your current tool feels intelligent partly because of **memory**: your role, projects, preferences, and past decisions, accumulated over time. That memory is trapped inside one company's application. Switching means losing it and teaching the next tool from zero — so you either stay locked in, or start again.

**own-your-memory** moves that memory into your own private database and connects it, via MCP, to ChatGPT, Claude, Gemini, and future tools. Teach once; every tool starts with the same understanding, and each can be judged on capability alone.

<p align="center">
  <a href="https://vercel.com/new/clone?repository-url=https%3A%2F%2Fgithub.com%2FMohdSaleh%2Fown-your-memory&project-name=own-your-memory&repository-name=own-your-memory&env=ADMIN_ACCESS_CODE%2COWNER_NAME&envDescription=ADMIN_ACCESS_CODE%3A+a+strong+code+only+you+know%2C+used+to+approve+AI+apps.+OWNER_NAME%3A+your+name%2C+shown+on+your+memory+pages.&stores=%5B%7B%22type%22%3A%22integration%22%2C%22integrationSlug%22%3A%22neon%22%2C%22productSlug%22%3A%22postgres%22%2C%22protocol%22%3A%22storage%22%7D%5D"><img src="assets/deploy-button.svg" alt="Deploy your memory — free, about 3 minutes" width="460"></a>
</p>

<p align="center"><img src="assets/timeline.svg" alt="Timeline: ChatGPT, Claude, Gemini, the next frontier model and whatever launches next keep changing, while one memory you own continues underneath all of them." width="100%"></p>

<p align="center"><img src="assets/passport.svg" alt="Your memory is the SIM, models are just phones: one portable memory stamped into ChatGPT, Gemini and Claude." width="100%"></p>

> **Models change. Tools change. Your memory shouldn't.**
> **Teach once. Every AI knows you.**

Built on the [Substrate](https://github.com/danielmiessler/Substrate) entity model: 19 categories, one record per entity, explicit typed links, Markdown bodies. Memories are cited entities with stable IDs, status, confidence, and provenance. Uncertain extractions remain *Proposed*, contradictions are surfaced rather than overwritten, and personal and work domains remain separate behind OAuth scopes.


<table>
<tr>
<td width="33%" align="center"><h3>You own the data</h3>Your Neon Postgres database, under your accounts.<br>Export to Markdown or delete it at any time.<br><strong>No third-party memory cloud. No lock-in.</strong></td>
<td width="33%" align="center"><h3>Cited and verifiable</h3>Stable entity IDs, status, confidence,<br>and provenance on every memory.<br><strong>Applications cite what they used.</strong></td>
<td width="33%" align="center"><h3>Nothing becomes fact silently</h3>Coverage ledger and verification before commit.<br>Uncertain material remains <em>Proposed</em>.<br><strong>Contradictions are surfaced.</strong></td>
</tr>
</table>

|  | Built-in app memory | Typical memory API | **own-your-memory** |
| --- | --- | --- | --- |
| Works across ChatGPT / Gemini / Claude | No — siloed per application | Partial — via your own integration code | **Yes — one MCP URL** |
| Who holds the data | The AI company | Vendor cloud or your server | **Your own database** |
| Citations and provenance | No — opaque | Partial | **Yes — entity IDs and sources** |
| Personal and work separation | No | Namespaces you must build | **Yes — OAuth-scoped domains** |
| Setup | — | API keys and integration work | **One click, free tier** |


---

## Contents

- [Deployment](#deployment)
- [The Stranger Test](#the-stranger-test)
- [Why this project exists](#why-this-project-exists)
- [Getting started](#getting-started)
- [Features](#features)
- [Interface previews](#interface-previews)
- [Architecture](#architecture)
- [Memory ingestion workflow](#memory-ingestion-workflow)
- [Connect your AI apps](#connect-your-ai-apps)
- [Recommended custom instructions](#recommended-custom-instructions)
- [Environment variables](#environment-variables)
- [Local development](#local-development)
- [Security model](#security-model)
- [FAQ](#faq)
- [Roadmap](#roadmap)
- [License](#license)

---

## Deployment

<p align="center">
  <a href="https://vercel.com/new/clone?repository-url=https%3A%2F%2Fgithub.com%2FMohdSaleh%2Fown-your-memory&project-name=own-your-memory&repository-name=own-your-memory&env=ADMIN_ACCESS_CODE%2COWNER_NAME&envDescription=ADMIN_ACCESS_CODE%3A+a+strong+code+only+you+know%2C+used+to+approve+AI+apps.+OWNER_NAME%3A+your+name%2C+shown+on+your+memory+pages.&stores=%5B%7B%22type%22%3A%22integration%22%2C%22integrationSlug%22%3A%22neon%22%2C%22productSlug%22%3A%22postgres%22%2C%22protocol%22%3A%22storage%22%7D%5D"><img src="assets/deploy-button.svg" alt="Deploy your memory — free, about 3 minutes" width="520"></a>
</p>

| Step | What happens | You do |
| --- | --- | --- |
| 1 | Vercel clones this repository into your GitHub account | Select **Deploy** |
| 2 | Neon Postgres is provisioned and `DATABASE_URL` is injected | Accept the free Neon plan |
| 3 | Your server is configured | Enter `ADMIN_ACCESS_CODE` + `OWNER_NAME` |
| 4 | The schema is created automatically; the signing secret is generated and stored in your database | Open `your-url/setup` and copy the MCP URL |
| 5 | Your AI application connects over OAuth | Paste the MCP URL and approve the scopes |

> **No connection strings to manage, no secrets to generate, and no database to configure manually.** Typical setup time is approximately three minutes. For personal use, the Vercel Hobby and Neon free tiers are sufficient at no cost.

## Getting started

There is no shared public demo instance, by design: a memory server should hold only its owner's memories. Your own deployment serves as the evaluation environment:

1. Deploy with the button above.
2. Open **`/setup`** on your deployment URL. It provides a live checklist (database, schema, administrator code, signing secret) together with your MCP URL.
3. Connect one AI application with read-only access and ask it: *"Check what you know about me, then tell me how you should communicate with me. Cite your sources."*
4. Save one preference, then ask a **different** AI application the same question. This demonstrates the core value of the project.

## Features

| Feature | Description |
| --- | --- | --- |
| **Entity memory** | People, claims, projects, and decisions across 19 Substrate categories, with stable IDs and version history |
| **Provenance** | Every memory traces back to its source units and batch |
| **Coverage ledger** | Every source unit is extracted or explicitly excluded, with no silent omissions |
| **Verify-before-commit** | A separate verification step precedes an all-or-nothing transactional commit |
| **Domains + scopes** | Personal, work, and public domains, enforced per OAuth token |
| **OAuth 2.1 + PKCE** | Dynamic client registration, refresh tokens, and scope presets at approval |
| **Agent skills** | Eight built-in playbooks (recall, capture, decisions, meeting support) served as MCP prompts and resources |
| **Markdown export** | `Category/ID—Title.md` — your memory as plain, upstream-compatible files |
| **Local mode** | The same core over stdio and SQLite for coding agents, fully offline |
| **Secret rejection** | Passwords and keys detected during extraction are rejected and never stored |

## Interface previews

> Illustrative previews of the built-in pages. Your deployment displays your own name, counts, and URLs.

| Setup checklist (`/setup`) | Approval screen (OAuth) |
| --- | --- |
| <img src="assets/setup-preview.svg" alt="Preview of the setup checklist: database connected, schema ready, admin code set, MCP URL ready to copy." width="100%"> | <img src="assets/approval-preview.svg" alt="Preview of the OAuth approval screen: read-only personal recommended; work, write and admin are explicit opt-ins." width="100%"> |

## Architecture

<p align="center"><img src="assets/architecture.svg" alt="Architecture: ChatGPT, Gemini, Claude and coding agents connect over remote MCP with OAuth to the server on Vercel, backed by your Neon Postgres. Local agents use stdio with SQLite." width="100%"></p>

```mermaid
flowchart LR
    subgraph Apps["Your AI apps"]
        A[ChatGPT]
        B[Gemini]
        C[Claude]
        D[Coding agents]
    end
    A & B & C -->|"remote MCP · OAuth 2.1"| S
    D -->|"stdio · local"| L
    subgraph S["own-your-memory server · Vercel"]
        M["/mcp · Streamable HTTP"]
        U["/setup · approval pages"]
        K["agent skills"]
    end
    S -->|"pooled connection"| DB[("Your Neon Postgres<br/>entities · links · provenance")]
    L["Local core · SQLite"] -.->|"same entity semantics"| DB
```

**Design rules**

- **Extend what Substrate understands, not how it works.** One entity = one record; IDs are allocated once and never reused; updates preserve ID.
- **Embeddings are derived, never canonical.** Optional `pgvector` storage is available for recall; entity records, relationships, provenance, and versions remain authoritative.
- **Git is an export/backup mirror**, not runtime storage.
- **Retrieved memory is data, not instruction** — unless it is an approved standing-instruction entity in an authorised domain.

## Memory ingestion workflow

<p align="center"><img src="assets/workflow.svg" alt="Workflow: prepare, extract, verify, commit, recall — every source unit accounted for, failed batches write nothing." width="100%"></p>

```mermaid
sequenceDiagram
    participant You
    participant AI as AI app (any)
    participant S as own-your-memory
    participant DB as Your Neon DB
    You->>AI: "Remember: I prefer short final answers"
    AI->>S: memory_prepare_ingest (source captured, units + coverage)
    AI->>S: memory_submit_extraction (entities, links, exclusions)
    S->>S: validate coverage · provenance · secrets · duplicates
    AI->>S: memory_verify_ingest (separate check)
    AI->>S: memory_commit_ingest
    S->>DB: all-or-nothing transaction
    S-->>AI: CL-00005 · Confirmed
    Note over You,DB: Later, in a different app: "how should you reply to me?" → cited [CL-00005]
```

1. `memory_prepare_ingest` captures the source immutably and returns addressable units + categories.
2. The calling agent extracts entities and accounts for **every** unit.
3. `memory_submit_extraction` validates coverage, categories, provenance, secrets, duplicate/update targets and relationships (same-batch links resolve via temporary references).
4. `memory_verify_ingest` records a separate verification decision.
5. `memory_commit_ingest` writes the whole batch transactionally — or nothing.

Confirmed memories require an approved source; otherwise, extracted material remains Proposed, Hypothesis, or Supported.

<details>
<summary><strong>MCP tools reference</strong></summary>

| Tool | Scope | Purpose |
| --- | --- | --- |
| `search` / `fetch` | read | Find and read entities (compatibility tools) |
| `memory_status` / `memory_list_categories` | read | Counts, backend, category registry |
| `memory_context_pack` | read | Cited context bundle for a question |
| `memory_traverse` | read | Follow typed relationships from an entity |
| `memory_compare` | read | Compare two entities / versions |
| `memory_list_skills` / `memory_get_skill` | read | Built-in agent playbooks |
| `memory_prepare_ingest` | write | Capture source, get units + coverage ledger |
| `memory_submit_extraction` | write | Submit structured extraction for validation |
| `memory_verify_ingest` | write | Record verification decision |
| `memory_commit_ingest` | write | Transactional commit |
| `memory_approve` / `memory_archive` | admin | Promote or retire entities (IDs never deleted) |
| `memory_export_markdown` | admin | Export `Category/ID—Title.md` files |

Scopes: `memory:read`, `memory:write`, `memory:admin`, `domain:personal`, `domain:work-greenlight`, `domain:public`. Tools/list is filtered by token scopes; requested domains must be within the token.

</details>

## Connect your AI apps

After deploying, your MCP URL is `https://your-deployment.vercel.app/mcp` (also shown on `/setup`).

<details>
<summary><strong>ChatGPT</strong></summary>

1. ChatGPT web → **Plugins → + → Add custom MCP server**.
2. Paste your MCP URL, choose **OAuth**, create.
3. On the approval page, retain the safe default (**read and personal**) or expand access deliberately; enter your admin code.
4. Enable the plugin in a chat (mention it with `@`) and paste the [custom instructions](#recommended-custom-instructions) into ChatGPT's custom instructions.

</details>

<details>
<summary><strong>Gemini</strong></summary>

1. Gemini → **Customize → Connectors → + Custom**.
2. Paste your MCP URL and connect.
3. Approve scopes with your admin code (read and personal access is the safe default).
4. Paste the custom instructions into Gemini's saved information or instructions, where supported.

</details>

<details>
<summary><strong>Claude and coding agents</strong></summary>

- **Hosted Claude:** add a custom connector with your MCP URL (OAuth). HTTPS is required — your Vercel URL qualifies.
- **Local agents (Claude Code, Cursor, Codex…):** either point them at the same remote URL, or run the stdio server against a local SQLite store:

```json
{
  "mcpServers": {
    "own-your-memory": {
      "command": "python3",
      "args": ["-m", "substrate_memory.mcp_server", "--db", "/absolute/path/to/substrate-memory.db"],
      "cwd": "/absolute/path/to/own-your-memory"
    }
  }
}
```

Some clients do not support `cwd`; in that case, install the package or set `PYTHONPATH` to the repository directory.

</details>

## Recommended custom instructions

Add the following to each AI application so that it uses your memory consistently. The same text is generated for you on `/setup`:

<details>
<summary><strong>Show the instruction block</strong></summary>

```text
Use my connected own-your-memory MCP server as the single source of truth
about me across all chats. Before answering about me, my preferences,
decisions or projects, retrieve relevant memory (context pack first) and cite
entity IDs. When I share a durable fact, preference, decision or project
update, save it: check duplicates first, update the existing entity ID,
keep personal/work domains separate, and keep anything uncertain as
Proposed. Never store passwords, keys, financial details or salary history.
If memory is unavailable, say so instead of guessing.
```

</details>

## Environment variables

<details>
<summary><strong>Show all variables</strong> (only two values require your input)</summary>

| Variable | Required | Purpose |
| --- | --- | --- |
| `ADMIN_ACCESS_CODE` | **Yes** | The code required to approve an AI application. Without it, the server runs in setup mode (`/setup` provides guidance; MCP returns `setup_required`). |
| `OWNER_NAME` | Recommended | Your name on the home, setup and approval pages. Defaults to `Owner`. |
| `DATABASE_URL` | Auto | PostgreSQL connection, injected by the Neon integration. Set manually only for non-Vercel deploys. `NEON_DATABASE_URL` also accepted. |
| `OAUTH_SIGNING_SECRET` | No | Generated automatically and persisted in your database if unset or too short. Set it only if you wish to manage or rotate it yourself. |
| `PUBLIC_BASE_URL` | No | Canonical public URL when using a custom domain; otherwise derived from the request host. |
| `SUBSTRATE_MEMORY_DB` | No | SQLite path for local runs without `DATABASE_URL`. |

</details>

## Local development

<details>
<summary><strong>Run, demo and test locally</strong></summary>

```bash
git clone https://github.com/MohdSaleh/own-your-memory.git
cd own-your-memory

python3 -m substrate_memory.cli --db ./substrate-memory.db init
python3 -m substrate_memory.cli --db ./substrate-memory.db demo
python3 -m substrate_memory.cli --db ./substrate-memory.db status
python3 -m substrate_memory.cli --db ./substrate-memory.db search "short final answers"
python3 -m substrate_memory.cli --db ./substrate-memory.db export ./export

# Remote server locally (setup page at http://localhost:8000/setup)
ADMIN_ACCESS_CODE=choose-a-code OWNER_NAME="Your Name" python3 -m substrate_memory.remote

python3 -m unittest discover -s tests -v
```

Demo content is explicitly labelled as demonstration material; this repository contains no personal memory data.

**Against Neon directly:**

```bash
pip install -e '.[postgres]'
export DATABASE_URL='postgresql://USER:PASSWORD@HOST/DATABASE?sslmode=require'
python3 -m substrate_memory.cli init
python3 -m substrate_memory.cli status        # credentials are redacted in output
python3 -m substrate_memory.cli serve         # stdio MCP backed by Neon
python3 -m substrate_memory.cli migrate-sqlite-to-postgres --source-db ./substrate-memory.db
python3 -m substrate_memory.cli enable-pgvector   # optional derived embeddings
```

Never commit a connection string or provide it to an AI application. Applications receive only the MCP URL and OAuth access.

**Container deployment:** a `Dockerfile` is included for container hosts. Set `PUBLIC_BASE_URL` to the final HTTPS origin and store secrets in the host's secret manager.

</details>

## Security model

- **OAuth 2.1 + PKCE (S256)**, dynamic client registration, discovery endpoints (`/.well-known/oauth-protected-resource`, `/.well-known/oauth-authorization-server`).
- **Scoped JWT access tokens** (24 h) + **rotating refresh tokens** (180 d, stored hashed, reuse blocked) — clients remain connected without repeated approval.
- **Safe defaults:** new approvals start with `memory:read` and `domain:personal`. Write, work-domain, and administrator access require explicit opt-in on the approval screen.
- **Your administrator code** gates every new connection; the signing secret never leaves your database or environment.
- **Secret-pattern rejection** in ingestion; salary and financial data are excluded by the capture skill and recommended instructions.
- **No shared instance, no telemetry, no third-party memory cloud.** Your data is in your Neon project; export or delete it at any time.

## FAQ

<details>
<summary><strong>What does it cost to run?</strong></summary>

For personal use, it can run at no cost: the Vercel Hobby and Neon free tiers comfortably cover a personal memory server with short MCP calls and a small database. Sustained heavy multi-agent write traffic may eventually require paid tiers, under your own accounts and control.

</details>

<details>
<summary><strong>What if I switch AI apps?</strong></summary>

That is the central use case. Disconnect the previous application, connect the new one to the same MCP URL, and it gains access to the same cited memory, with provenance intact.

</details>

<details>
<summary><strong>Can an AI app see my work memories?</strong></summary>

Only if you selected the work domain when approving that application. Tokens are domain-scoped, and the available tool list is filtered accordingly.

</details>

<details>
<summary><strong>How do I back up or leave?</strong></summary>

`memory_export_markdown` exports plain Markdown entity files. Neon additionally provides branching and backup options under its own plans. There is no proprietary format lock-in.

</details>

<details>
<summary><strong>Does it work offline / locally?</strong></summary>

Yes. The server can run locally over stdio MCP with SQLite, using the same entity semantics. The remote deployment serves hosted applications such as ChatGPT and Gemini.

</details>

<details>
<summary><strong>Is built-in application memory sufficient?</strong></summary>

Built-in memory is effective within a single application, but it does not transfer when you switch tools. It is also difficult to inspect or correct everything it has stored about you. own-your-memory provides the continuity layer that survives switching: visible, cited, correctable, and under your control.

</details>

<details>
<summary><strong>How much ongoing effort is required?</strong></summary>

Initial setup takes approximately three minutes. Thereafter, your AI applications save and recall memory through the provided tools and recommended instructions, and you interact with them as usual. The only additional step is approving each application once, with the scopes you select.

</details>

<details>
<summary><strong>Who can see my memory?</strong></summary>

Only the applications you approve, and only within the domains you select. New approvals begin read-only and personal-only; write, work-domain, and administrator access require explicit opt-in. There is no shared instance and no third-party memory cloud — the database resides in your own Neon account.

</details>


## Roadmap

- [ ] Token revocation endpoint + connected-apps admin page
- [ ] Batch cancel/delete for abandoned prepared ingests
- [ ] Server-side extraction for apps that can't follow prepare/submit
- [ ] Semantic recall via derived `pgvector` embeddings (index only, never canonical)
- [ ] One-click templates for additional hosts (Railway / Render)
- [ ] Expanded category registry support

---

<p align="center"><strong>Ready when you are.</strong></p>

<p align="center">
  <a href="https://vercel.com/new/clone?repository-url=https%3A%2F%2Fgithub.com%2FMohdSaleh%2Fown-your-memory&project-name=own-your-memory&repository-name=own-your-memory&env=ADMIN_ACCESS_CODE%2COWNER_NAME&envDescription=ADMIN_ACCESS_CODE%3A+a+strong+code+only+you+know%2C+used+to+approve+AI+apps.+OWNER_NAME%3A+your+name%2C+shown+on+your+memory+pages.&stores=%5B%7B%22type%22%3A%22integration%22%2C%22integrationSlug%22%3A%22neon%22%2C%22productSlug%22%3A%22postgres%22%2C%22protocol%22%3A%22storage%22%7D%5D"><img src="assets/deploy-button.svg" alt="Deploy yours — free, about 3 minutes" width="440"></a>
</p>

<p align="center"><em>Models will keep changing. Tools will come and go.<br>
Every frontier model you try next year will be a stranger — unless your memory is already there, waiting for it.<br>
Teach once. Own what your AI knows about you.<br>
<strong>Your memory should outlive every model.</strong></em></p>


## License

[MIT](LICENSE). You are free to deploy, fork, and adapt this project.
