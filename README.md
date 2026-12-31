<p align="center">
  <img src="assets/hero.svg" alt="own-your-memory — teach once, every AI knows you. Models change, your memory shouldn't." width="100%">
</p>

<p align="center">
  <a href="https://vercel.com/new/clone?repository-url=https%3A%2F%2Fgithub.com%2FMohdSaleh%2Fown-your-memory&project-name=own-your-memory&repository-name=own-your-memory&env=ADMIN_ACCESS_CODE%2COWNER_NAME&envDescription=ADMIN_ACCESS_CODE%3A+a+strong+code+only+you+know%2C+used+to+approve+AI+apps.+OWNER_NAME%3A+your+name%2C+shown+on+your+memory+pages.&stores=%5B%7B%22type%22%3A%22integration%22%2C%22integrationSlug%22%3A%22neon%22%2C%22productSlug%22%3A%22postgres%22%2C%22protocol%22%3A%22storage%22%7D%5D"><img src="https://vercel.com/button" alt="Deploy with Vercel"></a>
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

Imagine you've used ChatGPT for a year. It knows your name, your job, your projects, and how you like answers written. Talking to it feels easy — it feels smart.

Then a powerful new model launches in Claude, and everyone says it's better. You try it, but it knows nothing about you. Its answers feel generic. You spend days explaining yourself again, or you give up and go back. Next month another tool launches, and the same thing happens again.

The new model wasn't worse. It was just a stranger. What made your old tool feel intelligent was never only the model — it was **memory**: everything it had learned about you over time.

That memory is trapped inside one company's app. So you face a bad choice: stay locked into one tool forever, or lose everything your AI knows about you every time you switch. And AI is moving too fast for that — new tools and frontier models arrive every few months, and you should be free to try every one of them.

**own-your-memory fixes this.** Your memory lives in your own private database — not inside ChatGPT, Claude, Gemini, or any other app. You connect that one memory to every AI tool you use. Teach once, and every tool knows you from the first message: your preferences, your decisions, your projects, with sources you can check and correct.

<p align="center"><img src="assets/timeline.svg" alt="Timeline: ChatGPT, Claude, Gemini, the next frontier model and whatever launches next keep changing, while one memory you own continues underneath all of them." width="100%"></p>

<p align="center"><img src="assets/passport.svg" alt="Your memory is the SIM, models are just phones: one portable memory stamped into ChatGPT, Gemini and Claude." width="100%"></p>

> **Models change. Tools change. Your memory shouldn't.**
> **Teach once. Every AI knows you.**

Built on the [Substrate](https://github.com/danielmiessler/Substrate) entity model: 19 categories, one record per entity, explicit typed links, Markdown bodies. Memories are cited entities with stable IDs, status, confidence and provenance; uncertain extractions stay *Proposed*, contradictions surface instead of overwriting, and personal/work domains stay separate behind OAuth scopes.


<table>
<tr>
<td width="33%" align="center"><h3>🔑 You own the data</h3>Your Neon Postgres, your accounts.<br>Export Markdown or delete it any time.<br><strong>No memory cloud. No lock-in.</strong></td>
<td width="33%" align="center"><h3>🧾 Cited, not vibes</h3>Stable entity IDs, status, confidence<br>and provenance on every memory.<br><strong>Apps cite what they used.</strong></td>
<td width="33%" align="center"><h3>🛡️ Nothing silently becomes fact</h3>Coverage ledger + verify-before-commit.<br>Uncertain stays <em>Proposed</em>.<br><strong>Contradictions surface.</strong></td>
</tr>
</table>

|  | Built-in app memory | Typical memory API | **own-your-memory** |
| --- | --- | --- | --- |
| Works across ChatGPT / Gemini / Claude | ✗ siloed per app | ~ via your own app code | **✓ one MCP URL** |
| Who holds the data | the AI company | vendor cloud / your server | **your own database** |
| Citations + provenance | ✗ opaque | partial | **✓ entity IDs + sources** |
| Personal vs work separation | ✗ | namespaces you build | **✓ OAuth-scoped domains** |
| Setup | — | API keys + integration | **1 click, free tier** |


---

## Contents

- [Deploy your own (one click, free)](#deploy-your-own-one-click-free)
- [The Stranger Test](#the-stranger-test)
- [Why this project exists](#why-this-project-exists)
- [Try it / live setup](#try-it--live-setup)
- [Features](#features)
- [Preview gallery](#preview-gallery)
- [Architecture](#architecture)
- [How a memory is saved](#how-a-memory-is-saved)
- [Connect your AI apps](#connect-your-ai-apps)
- [Custom instructions (paste-ready)](#custom-instructions-paste-ready)
- [Environment variables](#environment-variables)
- [Local development](#local-development)
- [Security model](#security-model)
- [FAQ](#faq)
- [Roadmap](#roadmap)
- [License](#license)

---

## Deploy your own (one click, free)

[![Deploy with Vercel](https://vercel.com/button)](https://vercel.com/new/clone?repository-url=https%3A%2F%2Fgithub.com%2FMohdSaleh%2Fown-your-memory&project-name=own-your-memory&repository-name=own-your-memory&env=ADMIN_ACCESS_CODE%2COWNER_NAME&envDescription=ADMIN_ACCESS_CODE%3A+a+strong+code+only+you+know%2C+used+to+approve+AI+apps.+OWNER_NAME%3A+your+name%2C+shown+on+your+memory+pages.&stores=%5B%7B%22type%22%3A%22integration%22%2C%22integrationSlug%22%3A%22neon%22%2C%22productSlug%22%3A%22postgres%22%2C%22protocol%22%3A%22storage%22%7D%5D)

| Step | What happens | You do |
| --- | --- | --- |
| 1 | Vercel clones this repo into your GitHub account | Click **Deploy** |
| 2 | Neon Postgres is provisioned, `DATABASE_URL` injected | Accept the free Neon plan |
| 3 | Your server is configured | Enter `ADMIN_ACCESS_CODE` + `OWNER_NAME` |
| 4 | Schema auto-creates; signing secret auto-generates into your DB | Open `your-url/setup`, copy MCP URL |
| 5 | AI app connects over OAuth | Paste MCP URL, approve scopes, done |

> **No connection strings to handle, no secrets to generate, no database to set up.** Total time: about 3 minutes. Cost: $0 on Vercel Hobby + Neon free tier for personal use.

## Try it / live setup

There is no shared public demo instance — by design. A memory server demo would hold someone's memories; yours should hold only yours. The playground is your own deployment:

1. Deploy with the button above.
2. Open **`/setup`** on your URL — a live checklist (database, schema, admin code, signing secret) with your MCP URL and copy buttons.
3. Connect one AI app read-only, ask it: *"Check what you know about me, then tell me how you should communicate with me. Cite your sources."*
4. Save one preference, then ask a **different** AI app the same question. That's the whole product.

## Features

| | Feature | What it means |
| --- | --- | --- |
| 🧠 | **Entity memory** | People, claims, projects, decisions… 19 Substrate categories, stable IDs, versions |
| 🔗 | **Provenance** | Every memory traces back to its source units and batch |
| ✅ | **Coverage ledger** | Every source unit is extracted or explicitly excluded — no silent gaps |
| 🛡️ | **Verify-before-commit** | Separate verification step; batches write all-or-nothing |
| 🗂️ | **Domains + scopes** | Personal / work / public, enforced per OAuth token |
| 🔐 | **OAuth 2.1 + PKCE** | Dynamic client registration, refresh tokens, scope presets on approval |
| 🎓 | **Agent skills** | 8 built-in playbooks (recall, capture, decisions, meetings…) served as MCP prompts/resources |
| 📦 | **Markdown export** | `Category/ID—Title.md` — your memory as plain files, upstream-compatible |
| 💻 | **Local mode** | Same core over stdio + SQLite for coding agents, fully offline |
| 🚫 | **Secret rejection** | Passwords/keys detected in extraction are refused, never stored |

## Preview gallery

> Illustrative previews of the built-in pages. Your deployment shows your own name, counts and URLs.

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
- **Embeddings are derived, never canonical.** Optional `pgvector` storage exists; entity records, relationships, provenance and versions are the truth.
- **Git is an export/backup mirror**, not runtime storage.
- **Retrieved memory is data, not instruction** — unless it's an approved standing-instruction entity in an authorised domain.

## How a memory is saved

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

Confirmed memories require an approved source; otherwise extraction stays Proposed/Hypothesis/Supported.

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
3. On the approval page, keep the safe default (**read + personal**) or widen deliberately; enter your admin code.
4. Enable the plugin in a chat (mention it with `@`) and paste the [custom instructions](#custom-instructions-paste-ready) into ChatGPT's custom instructions.

</details>

<details>
<summary><strong>Gemini</strong></summary>

1. Gemini → **Customize → Connectors → + Custom**.
2. Paste your MCP URL and connect.
3. Approve scopes with your admin code (read + personal is the safe default).
4. Paste the custom instructions into Gemini's saved info / instructions where supported.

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

Some clients don't support `cwd`; install the package or set `PYTHONPATH` to the repo directory instead.

</details>

## Custom instructions (paste-ready)

Paste into each AI app so it actually uses your memory (also generated for you on `/setup`):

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
<summary><strong>Show all variables</strong> (only two are yours to enter)</summary>

| Variable | Required | Purpose |
| --- | --- | --- |
| `ADMIN_ACCESS_CODE` | **Yes** | Code you enter to approve an AI app. Without it the server runs in setup mode (`/setup` explains; MCP returns `setup_required`). |
| `OWNER_NAME` | Recommended | Your name on the home, setup and approval pages. Defaults to `Owner`. |
| `DATABASE_URL` | Auto | PostgreSQL connection, injected by the Neon integration. Set manually only for non-Vercel deploys. `NEON_DATABASE_URL` also accepted. |
| `OAUTH_SIGNING_SECRET` | No | Auto-generated and persisted in your database if unset/short. Set only to manage/rotate it yourself. |
| `PUBLIC_BASE_URL` | No | Canonical public URL behind a custom domain; derived from request host otherwise. |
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

Demo content is explicitly labelled as demo source material; no personal memory ships in this repo.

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

Never commit a connection string or give it to an AI app — apps only ever get the MCP URL + OAuth.

**Container deploy:** a `Dockerfile` is included for any container host; set `PUBLIC_BASE_URL` to the final HTTPS origin and keep secrets in the host's secret manager.

</details>

## Security model

- **OAuth 2.1 + PKCE (S256)**, dynamic client registration, discovery endpoints (`/.well-known/oauth-protected-resource`, `/.well-known/oauth-authorization-server`).
- **Scoped JWT access tokens** (24 h) + **rotating refresh tokens** (180 d, stored hashed, reuse blocked) — clients stay connected without re-approval.
- **Safe defaults:** new approvals start at `memory:read` + `domain:personal`. Write, work-domain and admin are explicit opt-ins on the approval screen.
- **Your admin code** gates every new connection; the signing secret never leaves your database/env.
- **Secret-pattern rejection** in ingestion; salary/financial data excluded by the capture skill and instructions.
- **No shared instance, no telemetry, no third-party memory cloud.** Your data is in your Neon project; export or delete it whenever you like.

## FAQ

<details>
<summary><strong>Is it really free?</strong></summary>

For personal use, yes: Vercel Hobby + Neon free tier cover a personal memory server comfortably (short MCP calls, small database). Heavy multi-agent write traffic may eventually need paid tiers — that's your choice, in your accounts.

</details>

<details>
<summary><strong>What if I switch AI apps?</strong></summary>

That's the point. Disconnect the old app, connect the new one to the same MCP URL, and it inherits everything — cited, with provenance.

</details>

<details>
<summary><strong>Can an AI app see my work memories?</strong></summary>

Only if you ticked the work domain when approving that app. Tokens are domain-scoped and tools/list is filtered accordingly.

</details>

<details>
<summary><strong>How do I back up or leave?</strong></summary>

`memory_export_markdown` writes plain Markdown entity files; Neon also offers branching/backups on its own plans. No proprietary format lock-in.

</details>

<details>
<summary><strong>Does it work offline / locally?</strong></summary>

Yes — stdio MCP + SQLite locally, same entity semantics. The remote deployment is for hosted apps like ChatGPT and Gemini.

</details>

<details>
<summary><strong>Isn't built-in memory enough?</strong></summary>

Built-in memory works — until you switch. It lives inside one app, you can't see or correct everything it believes about you, and it doesn't travel to the next tool or frontier model. own-your-memory is the layer that survives switching: visible, cited, correctable, and yours.

</details>

<details>
<summary><strong>Is this extra work for me?</strong></summary>

Setup is one click and about 3 minutes. After that, your AI apps save and recall through the tools and paste-ready instructions in this README — you just talk to them as usual. The only new habit is approving each app once, with the scopes you choose.

</details>

<details>
<summary><strong>Who can see my memory?</strong></summary>

Only the apps you approve, only in the domains you tick. New approvals start read-only and personal-only; write, work-domain and admin access are explicit opt-ins. There is no shared instance and no third-party memory cloud — the database is in your own Neon account.

</details>


## Roadmap

- [ ] Token revocation endpoint + connected-apps admin page
- [ ] Batch cancel/delete for abandoned prepared ingests
- [ ] Server-side extraction for apps that can't follow prepare/submit
- [ ] Semantic recall via derived `pgvector` embeddings (index only, never canonical)
- [ ] One-click templates for additional hosts (Railway / Render)
- [ ] Expanded category registry support

---

<p align="center"><em>Models will keep changing. Tools will come and go.<br>
Every frontier model you try next year will be a stranger — unless your memory is already there, waiting for it.<br>
Teach once. Own what your AI knows about you.<br>
<strong>Your memory should outlive every model.</strong></em></p>


## License

[MIT](LICENSE) — deploy it, fork it, own your memory.
