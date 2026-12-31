# own-your-memory

One private memory for every AI app. You own it, not the AI company. One Substrate store — cited entities with stable IDs, provenance, personal/work domains and agent skills — shared across ChatGPT, Gemini, Claude and coding agents over remote MCP + OAuth.

## Deploy your own (one click, free)

[![Deploy with Vercel](https://vercel.com/button)](https://vercel.com/new/clone?repository-url=https%3A%2F%2Fgithub.com%2FMohdSaleh%2Fown-your-memory&project-name=own-your-memory&repository-name=own-your-memory&env=ADMIN_ACCESS_CODE%2COWNER_NAME&envDescription=ADMIN_ACCESS_CODE%3A+a+strong+code+only+you+know%2C+used+to+approve+AI+apps.+OWNER_NAME%3A+your+name%2C+shown+on+your+memory+pages.&stores=%5B%7B%22type%22%3A%22integration%22%2C%22integrationSlug%22%3A%22neon%22%2C%22productSlug%22%3A%22postgres%22%2C%22protocol%22%3A%22storage%22%7D%5D)

1. Click **Deploy with Vercel**. Vercel clones this repo into your GitHub account and creates your project.
2. Accept the **Neon Postgres** integration when prompted (free plan). Your database is created automatically and `DATABASE_URL` is injected — you never handle a connection string.
3. Enter two values: `ADMIN_ACCESS_CODE` (a strong code only you know, used to approve AI apps) and `OWNER_NAME` (your name).
4. Wait for the deploy, then open your new URL + `/setup`. The checklist should be all green; copy your MCP URL there. Schema is auto-created on first request and the OAuth signing secret is auto-generated and stored in your database.
5. Add the MCP URL as a custom MCP server / connector in ChatGPT, Gemini or Claude (OAuth), approve scopes with your admin code (read-only personal is the safe default), and paste the custom instructions from `/setup` into the app so it uses your memory automatically.

> Note for the repo owner: the Deploy button clones the source repository, so this repo must be **public** for anyone to use the button, or each friend must be **invited as a collaborator** first. The code contains no secrets and no personal data; memories live only in each deployer's own Neon database.

### Environment variables

| Variable | Required | Purpose |
| --- | --- | --- |
| `DATABASE_URL` | Auto (Neon integration) | PostgreSQL connection. Injected by Vercel/Neon; set manually only for non-Vercel deploys. |
| `ADMIN_ACCESS_CODE` | Yes | Code you enter to approve an AI app connection. Without it the server runs in setup mode (`/setup` explains, MCP returns `setup_required`). |
| `OWNER_NAME` | Recommended | Your name, shown on the home, setup and approval pages. Defaults to `Owner`. |
| `OAUTH_SIGNING_SECRET` | No | Token signing secret. Auto-generated and persisted in the database if unset or shorter than 32 characters. Set it only if you want to manage/rotate it yourself. |
| `PUBLIC_BASE_URL` | No | Canonical public URL, if behind a custom domain. Derived from the request host otherwise. |
| `SUBSTRATE_MEMORY_DB` | No | SQLite path for local runs without `DATABASE_URL`. |

### Local development

```bash
python3 -m substrate_memory.cli --db ./substrate-memory.db demo
python3 -m substrate_memory.cli --db ./substrate-memory.db status
ADMIN_ACCESS_CODE=choose-a-code OWNER_NAME="Your Name" python3 -m substrate_memory.remote
# then open http://localhost:8000/setup
python3 -m unittest discover -s tests
```

---

## Architecture decision

- **Local canonical store:** SQLite database.
- **Production remote store:** Neon PostgreSQL using the same logical schema, plus optional `pgvector`.
- **Substrate fidelity:** upstream categories, stable category-prefixed IDs, one entity record per memory, Markdown body, explicit typed relationships, provenance, status/confidence, and Markdown export into upstream category directories.
- **Git:** optional export/backup/audit mirror, not runtime storage.
- **Transport:** MCP over stdio in this MVP. Remote Streamable HTTP + OAuth (with refresh tokens) for hosted AI apps; stdio for local agents. Both call the identical core store.

SQLite remains useful for local/offline work. The PostgreSQL adapter uses the same Store contract and entity semantics, with JSONB metadata, a generated full-text search vector, and optional pgvector embeddings.

## What is implemented

- 19 upstream Substrate categories present in the pinned clone.
- Source capture with immutable source records and addressable source units.
- Coverage ledger: every source unit must be extracted or explicitly excluded.
- Structured extraction submission by the calling AI agent.
- Separate verification step.
- All-or-nothing commit.
- Same-batch relationship resolution through temporary references.
- ID-preserving updates with entity versions.
- Provenance from entity to source units and batch.
- Domain-filtered search, fetch, traversal, and context packs.
- Secret-pattern rejection.
- Markdown export as `Category/ID—Title.md`.
- MCP tools: `search`, `fetch`, category/status, context pack, traversal, prepare/submit/verify/commit, approve/archive, export.
- MCP resources and prompts.

## Run

```bash
cd own-your-memory
python3 -m substrate_memory.cli --db ./substrate-memory.db init
python3 -m substrate_memory.cli --db ./substrate-memory.db demo
python3 -m substrate_memory.cli --db ./substrate-memory.db status
python3 -m substrate_memory.cli --db ./substrate-memory.db search "short final answers"
python3 -m substrate_memory.cli --db ./substrate-memory.db export ./export
```

Run tests:

```bash
python3 -m unittest discover -s tests -v
```

## Connect a local MCP client

Use a stdio server command equivalent to:

```json
{
  "mcpServers": {
    "substrate-memory": {
      "command": "python3",
      "args": [
        "-m", "substrate_memory.mcp_server",
        "--db", "/absolute/path/to/substrate-memory.db"
      ],
      "cwd": "/absolute/path/to/own-your-memory"
    }
  }
}
```

Some clients do not support `cwd`; in that case install the package or set `PYTHONPATH` to the MVP directory.

## Ingestion contract

1. `memory_prepare_ingest` captures the source and returns source units + categories.
2. The calling agent extracts entities and accounts for every unit.
3. `memory_submit_extraction` validates coverage, categories, provenance, secrets, duplicate/update targets, and relationships.
4. `memory_verify_ingest` records a separate verification decision.
5. `memory_commit_ingest` writes the whole batch transactionally or writes nothing.

Confirmed memories require an approved source. Otherwise extraction remains Proposed/Hypothesis/Supported as appropriate.

## Neon PostgreSQL

Install the adapter:

```bash
pip install -e '.[postgres]'
```

Create a Neon project/database, then provide its pooled or direct connection string through the environment. Never commit it or give it to an AI app:

```bash
export DATABASE_URL='postgresql://USER:PASSWORD@HOST/DATABASE?sslmode=require'
python3 -m substrate_memory.cli init
python3 -m substrate_memory.cli status
python3 -m substrate_memory.cli demo   # optional demo data only
python3 -m substrate_memory.cli serve  # local stdio MCP backed by Neon
```

`NEON_DATABASE_URL` is also accepted. Neon hosts automatically get `sslmode=require` if omitted. Status output redacts credentials.

Migrate an existing SQLite MVP database into an empty Neon database:

```bash
export DATABASE_URL='postgresql://...'
python3 -m substrate_memory.cli migrate-sqlite-to-postgres --source-db ./substrate-memory.db
```

Enable optional derived embeddings storage:

```bash
python3 -m substrate_memory.cli enable-pgvector
```

Embeddings and graph indexes remain derived. Entity records, relationships, provenance, and versions are canonical.

## Not yet implemented

- Hosted deployment and public URL
- Token revocation / refresh-token persistence across restarts
- Server-side extraction model
- Admin/approval UI
- SharedMind's expanded 37-category registry

No personal memory is included in the demo database unless the demo command is run; demo content is explicitly labelled as demo source material.


## Remote MCP + OAuth

The remote server implements Streamable HTTP MCP at `/mcp`, OAuth protected-resource and authorization-server discovery, dynamic client registration, authorization-code flow with PKCE S256, and scoped JWT access tokens.

Scopes:

- `memory:read`
- `memory:write`
- `memory:admin`
- `domain:personal`
- `domain:work-greenlight`
- `domain:public`

Run locally:

```bash
export PUBLIC_BASE_URL='http://localhost:8000'
export OAUTH_SIGNING_SECRET='replace-with-at-least-32-random-characters'
export ADMIN_ACCESS_CODE='replace-with-a-strong-access-code'
export DATABASE_URL='postgresql://USER:PASSWORD@HOST/DATABASE?sslmode=require'
python3 -m substrate_memory.remote
```

Deploy with the included `Dockerfile` to a container host. Set `PUBLIC_BASE_URL` to the final HTTPS origin, keep `DATABASE_URL`, `OAUTH_SIGNING_SECRET`, and `ADMIN_ACCESS_CODE` in the host secret manager, and connect MCP clients to:

```text
https://YOUR-DOMAIN/mcp
```

Start clients with `memory:read domain:personal`. Add work or write scopes only when needed. The current OAuth client/code registry is in-memory, so clients re-register after a server restart; access tokens remain verifiable until expiry if the signing secret is unchanged.
