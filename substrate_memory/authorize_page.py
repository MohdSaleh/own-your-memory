import html
SCOPES=[("memory:read","Read memory","Search and retrieve entities",True,"safe"),
("domain:personal","Personal domain","Your personal memories",True,"safe"),
("domain:work-greenlight","Work domain","Work-confidential memories",False,"warn"),
("memory:write","Write memory","Propose and commit new memories",False,"warn"),
("memory:admin","Admin","Approve, archive and export",False,"danger")]
def authorize_page(query, owner='Owner'):
    owner=html.escape(owner)
    fields="".join(f'<input type="hidden" name="{html.escape(k)}" value="{html.escape(v)}">' for k,v in query.items() if k!="scope")
    rows=""
    for val,name,desc,checked,risk in SCOPES:
        rows+=f'<label class="row"><input type="checkbox" name="scope" value="{val}" {"checked" if checked else ""}><span class="txt"><b>{name}</b><small>{desc} · <code>{val}</code></small></span><span class="tag {risk}">{"default" if checked else risk}</span></label>'
    requested=html.escape(query.get("scope","memory:read domain:personal"))
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Connect · Substrate Memory</title><link rel="icon" href="/icon.svg" type="image/svg+xml"><style>
*{{box-sizing:border-box}}body{{margin:0;font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Inter,system-ui,sans-serif;background:#f4f6fb;color:#0a0a0a;display:grid;place-items:center;min-height:100vh;padding:24px}}
.card{{background:#fff;width:100%;max-width:520px;border:1px solid #e3e8f2;border-radius:20px;padding:36px 36px 30px;box-shadow:0 24px 60px rgba(10,30,80,.10)}}
.eyebrow{{font-size:11px;letter-spacing:.18em;text-transform:uppercase;color:#0047ff;font-weight:700}}
h1{{font-size:28px;line-height:1.15;margin:10px 0 8px;letter-spacing:-.02em}}p.sub{{color:#5a6478;margin:0 0 22px;font-size:15px;line-height:1.5}}
.req{{background:#eef3ff;border-radius:10px;padding:10px 14px;font-size:13px;color:#24365e;margin-bottom:20px;word-break:break-word}}
.presets{{display:flex;gap:8px;margin-bottom:14px}}.presets button{{flex:1;padding:9px;border:1px solid #d5ddef;background:#fff;border-radius:999px;font-weight:600;cursor:pointer;font-size:13px}}
.presets button:hover{{border-color:#0047ff;color:#0047ff}}
.row{{display:flex;align-items:center;gap:12px;padding:13px 14px;border:1px solid #e3e8f2;border-radius:12px;margin-bottom:8px;cursor:pointer}}
.row:has(input:checked){{border-color:#0047ff;background:#f5f8ff}}.row input{{width:18px;height:18px;accent-color:#0047ff;flex:none}}
.txt{{flex:1;display:flex;flex-direction:column;gap:2px}}.txt b{{font-size:15px}}.txt small{{color:#6b7488;font-size:12.5px}}code{{font-family:ui-monospace,monospace}}
.tag{{font-size:10.5px;font-weight:700;letter-spacing:.06em;text-transform:uppercase;padding:4px 8px;border-radius:999px}}
.safe{{background:#e6f4ea;color:#137333}}.warn{{background:#fef3c7;color:#92400e}}.danger{{background:#fde8e8;color:#b3261e}}
label.code{{display:block;margin:20px 0 6px;font-size:13px;font-weight:700;letter-spacing:.04em;text-transform:uppercase}}
.wrap{{display:flex;gap:8px}}input[type=password],input[type=text].codein{{flex:1;padding:13px 14px;border:1.5px solid #d5ddef;border-radius:12px;font-size:16px;outline:none}}
input:focus{{border-color:#0047ff;box-shadow:0 0 0 3px #dbe7ff}}
#toggle{{padding:0 16px;border:1px solid #d5ddef;background:#fff;border-radius:12px;cursor:pointer;font-weight:600}}
button.approve{{width:100%;margin-top:20px;padding:15px;border:0;border-radius:12px;background:#0047ff;color:#fff;font-size:16px;font-weight:700;cursor:pointer}}
button.approve:hover{{background:#0038cc}}.foot{{margin-top:16px;text-align:center;color:#8a93a6;font-size:12.5px;line-height:1.5}}
@media(max-width:560px){{.card{{padding:26px 20px}}h1{{font-size:24px}}}}
</style></head><body><main class="card">
<div class="eyebrow">Substrate Memory · Private</div>
<h1>Connect this app to {owner}&rsquo;s memory?</h1>
<p class="sub">Choose exactly what it can access, then enter your admin code to approve.</p>
<div class="req"><b>App requested:</b> {requested}</div>
<form method="post" action="/authorize">{fields}
<div class="presets"><button type="button" onclick="preset(false)">Read-only personal</button><button type="button" onclick="preset(true)">Full access</button></div>
{rows}
<label class="code" for="code">Admin access code</label>
<div class="wrap"><input class="codein" id="code" type="password" name="access_code" required autocomplete="current-password" placeholder="Enter your code" autofocus>
<button type="button" id="toggle" onclick="let i=document.getElementById('code');i.type=i.type=='password'?'text':'password';this.textContent=i.type=='password'?'Show':'Hide'">Show</button></div>
<button class="approve" type="submit">Approve connection</button></form>
<p class="foot">Only approve apps you trust. Work, write and admin stay off unless you tick them.</p>
</main><script>function preset(full){{document.querySelectorAll('input[name=scope]').forEach(c=>c.checked=full||c.value=='memory:read'||c.value=='domain:personal')}}</script>
</body></html>"""
