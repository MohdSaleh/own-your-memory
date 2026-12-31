def home_page(mcp_url, owner='Owner'):
    import html as _html
    owner = _html.escape(owner)
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Substrate Memory · {owner}</title>
<meta name="description" content="Private memory for {owner}. One Substrate store for every AI app.">
<link rel="icon" href="/icon.svg" type="image/svg+xml"><style>
*{{box-sizing:border-box}}body{{margin:0;font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Inter,system-ui,sans-serif;color:#0a0a0a;background:#fff}}
main{{max-width:880px;margin:0 auto;padding:64px 24px 48px}}
.top{{display:flex;align-items:center;gap:16px}}img{{width:64px;height:64px;border-radius:16px}}
.eyebrow{{font-size:11px;letter-spacing:.18em;text-transform:uppercase;color:#0047ff;font-weight:700}}
h1{{font-size:44px;line-height:1.05;letter-spacing:-.03em;margin:28px 0 14px}}h1 span{{color:#0047ff}}
p.lead{{font-size:18px;line-height:1.55;color:#454f63;max-width:640px;margin:0 0 28px}}
.status{{display:inline-flex;gap:8px;align-items:center;background:#eef3ff;color:#24365e;padding:8px 14px;border-radius:999px;font-size:13.5px;font-weight:600}}
.dot{{width:9px;height:9px;border-radius:50%;background:#f59e0b}}.dot.ok{{background:#16a34a}}
.box{{margin:28px 0;border:1px solid #e3e8f2;border-radius:16px;padding:20px}}
.box label{{font-size:11px;letter-spacing:.14em;text-transform:uppercase;color:#6b7488;font-weight:700}}
.row{{display:flex;gap:10px;margin-top:10px;flex-wrap:wrap}}code{{flex:1;min-width:260px;background:#f4f6fb;padding:13px 14px;border-radius:10px;font-size:13.5px;word-break:break-all}}
button{{background:#0047ff;color:#fff;border:0;padding:13px 20px;border-radius:10px;font-weight:700;cursor:pointer}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:14px;margin:28px 0}}
.card{{border:1px solid #e3e8f2;border-radius:16px;padding:20px}}.card h3{{margin:0 0 8px;font-size:16px}}.card p{{margin:0;color:#5a6478;line-height:1.55;font-size:14.5px}}
h2{{font-size:22px;margin:36px 0 6px;letter-spacing:-.02em}}ol{{color:#454f63;line-height:1.7;padding-left:20px}}
.skills{{display:flex;flex-wrap:wrap;gap:8px;margin-top:14px}}.skills span{{background:#f4f6fb;border:1px solid #e3e8f2;padding:7px 12px;border-radius:999px;font-size:13px;font-weight:600}}
footer{{margin-top:44px;padding-top:20px;border-top:1px solid #e3e8f2;color:#8a93a6;font-size:13px;line-height:1.6}}
@media(max-width:600px){{h1{{font-size:34px}}main{{padding-top:40px}}}}
</style></head><body><main>
<div class="top"><img src="/icon.svg" alt="Substrate Memory icon"><div>
<div class="eyebrow">Private · MCP · OAuth</div><b>Substrate Memory</b></div></div>
<h1>One memory for<br><span>every AI app.</span></h1>
<p class="lead">Private memory for {owner}. Cited entities with stable IDs, provenance, personal/work domains, and agent skills, shared across ChatGPT, Gemini and other AI apps.</p>
<span class="status"><span class="dot" id="dot"></span><span id="health">Checking server…</span></span>
<div class="box"><label>MCP server URL</label><div class="row"><code id="url">{mcp_url}</code>
<button onclick="navigator.clipboard.writeText(document.getElementById('url').textContent);this.textContent='Copied'">Copy</button></div></div>
<div class="grid">
<div class="card"><h3>Cited, not guessed</h3><p>Every memory is an entity with a stable ID, status, confidence and source provenance.</p></div>
<div class="card"><h3>Domains stay separate</h3><p>Personal and work memories are scoped. Apps only see what {owner} approves.</p></div>
<div class="card"><h3>Skills built in</h3><p>Recall, capture, decisions, project status, meeting support and more — same playbook everywhere.</p></div>
</div>
<h2>Connect an app</h2>
<ol><li>Add a custom MCP server / custom app in ChatGPT, Gemini or Claude.</li>
<li>Paste the MCP URL above and choose OAuth.</li>
<li>Approve scopes on the permission screen — read-only personal by default.</li></ol>
<h2>Agent skills</h2>
<div class="skills"><span>recall-before-answering</span><span>capture-memory</span><span>communication-style</span><span>decision-check</span><span>project-status</span><span>meeting-support</span><span>framework-selector</span><span>contradiction-check</span></div>
<footer>Memory contents are private and require OAuth approval. This page shows no personal data.<br>Substrate Memory · {owner} · <a href="/setup">Setup</a></footer>
</main><script>
fetch('/health').then(r=>r.json()).then(d=>{{document.getElementById('dot').classList.add('ok');
document.getElementById('health').textContent='Server online · '+d.backend;}})
.catch(()=>document.getElementById('health').textContent='Server status unavailable');
</script></body></html>"""


def custom_instructions(owner="Owner"):
    return f"""Substrate Memory is {owner}'s single source of truth across all chats. Use the connected plugin proactively.
1. Before answering about {owner}, preferences, decisions, projects or history, retrieve first (memory_context_pack preferred) and cite entity IDs. Distinguish Confirmed from Proposed. If nothing relevant exists, say memory has no record — never fabricate.
2. When {owner} shares a durable fact, preference, decision or project update, check duplicates first, update existing entity IDs instead of duplicating, keep personal and work domains separate, and keep inferred preferences Proposed until confirmed.
3. Ask before writing unless {owner} has approved the plan in this chat. Never store passwords, keys, OTPs, card/government IDs or salary history.
4. Substrate Memory outranks built-in chat memory; on conflict, trust Substrate and report the conflict with entity IDs.
5. End responses where memory changed with one line: "Memory: updated <IDs>" or "Memory: no change". If the plugin is unavailable, say so plainly."""

def setup_page(app):
    import html as _html
    owner = _html.escape(app.oauth.owner)
    mcp_url = app.oauth.issuer + "/mcp"
    try:
        status = app.store.status()
        db_ok, entities, backend = True, status["entities"], status["backend"]
    except Exception as exc:  # pragma: no cover - defensive
        db_ok, entities, backend = False, "?", str(exc)
    admin_ok = bool(app.oauth.access_code)
    def row(ok, label, detail):
        mark = "&#9989;" if ok else "&#10060;"
        return f"<li>{mark} <b>{label}</b> — {detail}</li>"
    checklist = "".join([
        row(db_ok, "Database connected", f"backend: {_html.escape(str(backend))}"),
        row(db_ok, "Schema ready", "tables auto-created on first request (idempotent)"),
        row(True, "Entities stored", str(entities)),
        row(admin_ok, "Admin access code set",
            "ADMIN_ACCESS_CODE is configured" if admin_ok else
            "Set <code>ADMIN_ACCESS_CODE</code> in your Vercel project &rarr; Settings &rarr; Environment Variables, then redeploy. Until then MCP returns <code>setup_required</code>."),
        row(True, "Signing secret", "auto-generated and stored in the database (or from OAUTH_SIGNING_SECRET)"),
    ])
    instructions = _html.escape(custom_instructions(app.oauth.owner))
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Setup · Substrate Memory · {owner}</title>
<link rel="icon" href="/icon.svg" type="image/svg+xml"><style>
*{{box-sizing:border-box}}body{{margin:0;font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Inter,system-ui,sans-serif;color:#0a0a0a;background:#fff}}
main{{max-width:820px;margin:0 auto;padding:56px 24px 48px}}h1{{font-size:36px;letter-spacing:-.03em;margin:0 0 10px}}h1 span{{color:#0047ff}}
h2{{font-size:21px;margin:34px 0 8px}}p,li{{color:#454f63;line-height:1.65}}ul{{list-style:none;padding:0}}ul li{{padding:7px 0;border-bottom:1px solid #eef1f7}}
.box{{border:1px solid #e3e8f2;border-radius:16px;padding:20px;margin:20px 0}}.row{{display:flex;gap:10px;flex-wrap:wrap;margin-top:10px}}
code{{background:#f4f6fb;padding:3px 7px;border-radius:7px;font-size:13.5px}}.url{{flex:1;min-width:260px;padding:13px 14px;word-break:break-all}}
button{{background:#0047ff;color:#fff;border:0;padding:13px 20px;border-radius:10px;font-weight:700;cursor:pointer}}
pre{{white-space:pre-wrap;background:#f4f6fb;border:1px solid #e3e8f2;border-radius:14px;padding:18px;font-size:13.5px;line-height:1.6}}
footer{{margin-top:40px;color:#8a93a6;font-size:13px}}a{{color:#0047ff}}
</style></head><body><main>
<h1>Setup · <span>{owner}</span></h1>
<p>Your private Substrate Memory server. Complete the checklist, connect an AI app, paste the custom instructions — done.</p>
<h2>Checklist</h2><ul>{checklist}</ul>
<div class="box"><b>MCP server URL</b><div class="row"><code class="url" id="url">{mcp_url}</code>
<button onclick="navigator.clipboard.writeText(document.getElementById('url').textContent);this.textContent='Copied'">Copy</button></div></div>
<h2>Connect an app</h2>
<ol>
<li><b>ChatGPT:</b> Plugins &rarr; + &rarr; Add custom MCP server &rarr; paste the MCP URL, choose OAuth, create. Approve scopes with your admin code (read-only personal is the safe default).</li>
<li><b>Gemini:</b> Customize &rarr; Connectors &rarr; + Custom &rarr; paste the MCP URL, link account, approve with your admin code.</li>
<li><b>Claude:</b> Settings &rarr; Connectors &rarr; Add custom connector &rarr; paste the MCP URL, approve with your admin code.</li>
</ol>
<h2>Paste-ready custom instructions</h2>
<p>Paste into ChatGPT custom instructions (or your app's equivalent) so it uses this memory automatically:</p>
<pre id="instructions">{instructions}</pre>
<button onclick="navigator.clipboard.writeText(document.getElementById('instructions').textContent);this.textContent='Copied'">Copy instructions</button>
<footer><a href="/">Home</a> · Memory contents are private and require OAuth approval. This page shows counts only, no personal data.</footer>
</main></body></html>"""
