from __future__ import annotations

import base64
import hashlib
import hmac
import html
import json
import os
import secrets
import time
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

from .config import owner_name, resolve_signing_secret
from .core import MemoryError, Store
from .mcp_server import McpServer, TOOLS
from .postgres import open_postgres_store

ALLOWED_SCOPES = {
    "memory:read", "memory:write", "memory:admin",
    "domain:personal", "domain:work-greenlight", "domain:public",
}
READ_TOOLS = {"search", "fetch", "memory_list_categories", "memory_status", "memory_list_skills", "memory_get_skill",
              "memory_context_pack", "memory_traverse", "memory_compare"}
WRITE_TOOLS = {"memory_prepare_ingest", "memory_submit_extraction",
               "memory_verify_ingest", "memory_commit_ingest"}
ADMIN_TOOLS = {"memory_approve", "memory_archive", "memory_export_markdown"}

def b64url(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()

def b64url_decode(data: str) -> bytes:
    return base64.urlsafe_b64decode(data + "=" * (-len(data) % 4))

class OAuth:
    def __init__(self, *, issuer: str, signing_secret: str = "", access_code: str = "",
                 store: Store | None = None, owner: str | None = None):
        self.issuer = issuer.rstrip("/")
        self.store = store
        # Auto-generate + persist when env secret is missing/short (one-click deploy).
        self.secret = resolve_signing_secret(store, signing_secret).encode()
        # Missing admin code is a setup state, not a crash: /setup explains it.
        self.access_code = access_code or ""
        self.owner = owner or owner_name()
        self.clients: dict[str, dict[str, Any]] = {}
        self.codes: dict[str, dict[str, Any]] = {}
        self.refresh_tokens: dict[str, dict[str, Any]] = {}

    @property
    def resource(self) -> str:
        return self.issuer + "/mcp"

    def register_client(self, payload: dict[str, Any]) -> dict[str, Any]:
        redirect_uris = payload.get("redirect_uris") or []
        if not redirect_uris or not all(str(u).startswith(("https://", "http://localhost", "http://127.0.0.1")) for u in redirect_uris):
            raise MemoryError("redirect_uris must contain HTTPS or localhost URIs")
        client_id = "client_" + secrets.token_urlsafe(18)
        client = {"client_id": client_id, "client_name": payload.get("client_name", "MCP client"),
                  "redirect_uris": redirect_uris, "grant_types": ["authorization_code", "refresh_token"],
                  "response_types": ["code"], "token_endpoint_auth_method": "none",
                  "scope": " ".join(sorted(ALLOWED_SCOPES))}
        self.clients[client_id] = client
        if self.store is not None:
            self.store.conn.execute(
                "INSERT INTO oauth_clients(client_id,client_name,redirect_uris,created_at) VALUES(?,?,?,?)",
                (client_id, client["client_name"], json.dumps(redirect_uris),
                 time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())))
            self.store.conn.commit()
        return client

    def issue_code(self, *, client_id: str, redirect_uri: str, scope: str,
                   code_challenge: str, code_challenge_method: str) -> str:
        client = self.clients.get(client_id)
        if client is None and self.store is not None:
            row = self.store.conn.execute(
                "SELECT client_id,client_name,redirect_uris FROM oauth_clients WHERE client_id=?",
                (client_id,)).fetchone()
            if row is not None:
                uris = row[2] if isinstance(row[2], list) else json.loads(row[2])
                client = {"client_id": row[0], "client_name": row[1], "redirect_uris": uris}
        if not client or redirect_uri not in client["redirect_uris"]:
            raise MemoryError("Unknown client or redirect_uri")
        if code_challenge_method != "S256" or not code_challenge:
            raise MemoryError("PKCE S256 is required")
        scopes = set(scope.split()) if scope else {"memory:read", "domain:personal"}
        if not scopes <= ALLOWED_SCOPES:
            raise MemoryError("Unsupported scope")
        code = secrets.token_urlsafe(32)
        record = {"client_id": client_id, "redirect_uri": redirect_uri,
                  "scope": " ".join(sorted(scopes)), "challenge": code_challenge,
                  "expires": time.time() + 300}
        code_hash = hashlib.sha256(code.encode()).hexdigest()
        self.codes[code_hash] = record
        if self.store is not None:
            self.store.conn.execute(
                "INSERT INTO oauth_codes(code_hash,client_id,redirect_uri,scope,challenge,expires_at) VALUES(?,?,?,?,?,?)",
                (code_hash, client_id, redirect_uri, record["scope"], code_challenge, record["expires"]))
            self.store.conn.commit()
        return code

    def exchange_code(self, form: dict[str, str]) -> dict[str, Any]:
        code_hash = hashlib.sha256(form.get("code", "").encode()).hexdigest()
        record = self.codes.pop(code_hash, None)
        if record is None and self.store is not None:
            row = self.store.conn.execute(
                "SELECT client_id,redirect_uri,scope,challenge,expires_at FROM oauth_codes WHERE code_hash=?",
                (code_hash,)).fetchone()
            if row is not None:
                record = {"client_id": row[0], "redirect_uri": row[1], "scope": row[2],
                          "challenge": row[3], "expires": float(row[4])}
        if self.store is not None:
            self.store.conn.execute("DELETE FROM oauth_codes WHERE code_hash=?", (code_hash,))
            self.store.conn.commit()
        if not record or record["expires"] < time.time():
            raise MemoryError("Invalid or expired authorization code")
        if form.get("client_id") != record["client_id"] or form.get("redirect_uri") != record["redirect_uri"]:
            raise MemoryError("Client or redirect_uri mismatch")
        verifier = form.get("code_verifier", "")
        challenge = b64url(hashlib.sha256(verifier.encode()).digest())
        if not hmac.compare_digest(challenge, record["challenge"]):
            raise MemoryError("PKCE verification failed")
        return self.issue_token(record["client_id"], record["scope"])

    def issue_token(self, client_id: str, scope: str) -> dict[str, Any]:
        now = int(time.time())
        header = {"alg": "HS256", "typ": "JWT"}
        claims = {"iss": self.issuer, "aud": self.resource, "sub": self.owner,
                  "client_id": client_id, "scope": scope, "iat": now, "exp": now + 86400,
                  "jti": secrets.token_urlsafe(12)}
        signing_input = b64url(json.dumps(header, separators=(",", ":")).encode()) + "." + \
            b64url(json.dumps(claims, separators=(",", ":")).encode())
        signature = b64url(hmac.new(self.secret, signing_input.encode(), hashlib.sha256).digest())
        result = {"access_token": signing_input + "." + signature, "token_type": "Bearer",
                "expires_in": 86400, "scope": scope}
        refresh = secrets.token_urlsafe(48)
        self.refresh_tokens[hashlib.sha256(refresh.encode()).hexdigest()] = {
            "client_id": client_id, "scope": scope, "expires": time.time() + 180*86400}
        if self.store is not None:
            try:
                self.store.conn.execute(
                    "INSERT INTO oauth_refresh_tokens(token_hash,client_id,scope,expires_at) VALUES(?,?,?,?)",
                    (hashlib.sha256(refresh.encode()).hexdigest(), client_id, scope, time.time() + 180*86400))
                self.store.conn.commit()
            except Exception:
                pass
        result["refresh_token"] = refresh
        return result

    def exchange_refresh(self, form: dict[str, str]) -> dict[str, Any]:
        token_hash = hashlib.sha256(form.get("refresh_token", "").encode()).hexdigest()
        record = self.refresh_tokens.pop(token_hash, None)
        if record is None and self.store is not None:
            try:
                row = self.store.conn.execute(
                    "SELECT client_id,scope,expires_at FROM oauth_refresh_tokens WHERE token_hash=?",
                    (token_hash,)).fetchone()
            except Exception:
                row = None
            if row is not None:
                record = {"client_id": row[0], "scope": row[1], "expires": float(row[2])}
        if self.store is not None:
            try:
                self.store.conn.execute("DELETE FROM oauth_refresh_tokens WHERE token_hash=?", (token_hash,))
                self.store.conn.commit()
            except Exception:
                pass
        if not record or record["expires"] < time.time():
            raise MemoryError("Invalid or expired refresh token")
        if form.get("client_id") and form.get("client_id") != record["client_id"]:
            raise MemoryError("Client mismatch")
        return self.issue_token(record["client_id"], record["scope"])

    def verify_token(self, token: str) -> dict[str, Any]:
        try:
            header_b64, claims_b64, signature = token.split(".")
            signing_input = header_b64 + "." + claims_b64
            expected = b64url(hmac.new(self.secret, signing_input.encode(), hashlib.sha256).digest())
            if not hmac.compare_digest(signature, expected):
                raise MemoryError("Invalid token signature")
            claims = json.loads(b64url_decode(claims_b64))
        except Exception as exc:
            raise MemoryError("Invalid access token") from exc
        if claims.get("iss") != self.issuer or claims.get("aud") != self.resource or claims.get("exp", 0) < time.time():
            raise MemoryError("Expired or wrong-audience access token")
        return claims

class RemoteApp:
    def __init__(self, store: Store, oauth: OAuth):
        self.store = store
        self.oauth = oauth

    def call_tool(self, claims: dict[str, Any], name: str, args: dict[str, Any]) -> Any:
        scopes = set(claims.get("scope", "").split())
        if name in READ_TOOLS and "memory:read" not in scopes:
            raise MemoryError("memory:read scope required")
        if name in WRITE_TOOLS and "memory:write" not in scopes:
            raise MemoryError("memory:write scope required")
        if name in ADMIN_TOOLS and "memory:admin" not in scopes:
            raise MemoryError("memory:admin scope required")
        if name not in READ_TOOLS | WRITE_TOOLS | ADMIN_TOOLS:
            raise MemoryError(f"Unknown tool: {name}")
        allowed_domains = {s.split(":", 1)[1] for s in scopes if s.startswith("domain:")}
        if not allowed_domains:
            raise MemoryError("At least one domain scope is required")
        args = dict(args)
        if name in {"search", "fetch", "memory_context_pack", "memory_traverse", "memory_compare", "memory_export_markdown"}:
            requested = set(args.get("domains") or allowed_domains)
            if not requested <= allowed_domains:
                raise MemoryError("Requested domain is outside token scope")
            args["domains"] = sorted(requested)
        if name == "memory_prepare_ingest" and args.get("domain", "personal") not in allowed_domains:
            raise MemoryError("Ingest domain is outside token scope")
        server = McpServer(self.store, actor=f"oauth:{claims.get('client_id')}")
        return server.handlers[name](args)

    def handle_mcp(self, claims: dict[str, Any], message: dict[str, Any]) -> dict[str, Any] | None:
        method = message.get("method")
        request_id = message.get("id")
        params = message.get("params") or {}
        try:
            if method == "initialize":
                result = {"protocolVersion": params.get("protocolVersion", "2025-06-18"),
                          "capabilities": {"tools": {}},
                          "serverInfo": {"name": "substrate-memory-mcp", "title": f"Substrate Memory · {self.oauth.owner}", "version": "0.3.0"}}
            elif method == "notifications/initialized":
                return None
            elif method == "ping":
                result = {}
            elif method == "tools/list":
                scopes = set(claims.get("scope", "").split())
                visible = []
                for tool in TOOLS:
                    if tool["name"] in READ_TOOLS and "memory:read" in scopes:
                        visible.append(tool)
                    elif tool["name"] in WRITE_TOOLS and "memory:write" in scopes:
                        visible.append(tool)
                    elif tool["name"] in ADMIN_TOOLS and "memory:admin" in scopes:
                        visible.append(tool)
                result = {"tools": visible}
            elif method == "tools/call":
                value = self.call_tool(claims, params.get("name", ""), params.get("arguments") or {})
                result = {"content": [{"type": "text", "text": json.dumps(value, ensure_ascii=False, indent=2)}],
                          "structuredContent": value if isinstance(value, dict) else {"results": value},
                          "isError": False}
            else:
                return {"jsonrpc": "2.0", "id": request_id,
                        "error": {"code": -32601, "message": f"Method not found: {method}"}}
            return {"jsonrpc": "2.0", "id": request_id, "result": result}
        except Exception as exc:
            if method == "tools/call":
                return {"jsonrpc": "2.0", "id": request_id, "result": {
                    "content": [{"type": "text", "text": str(exc)}], "isError": True}}
            return {"jsonrpc": "2.0", "id": request_id, "error": {"code": -32000, "message": str(exc)}}

def make_handler(app: RemoteApp):
    class Handler(BaseHTTPRequestHandler):
        server_version = "SubstrateMemoryMCP/0.2"

        def log_message(self, fmt, *args):
            print(f"{self.command} {urllib.parse.urlparse(self.path).path}", flush=True)

        def send_json(self, status: int, value: Any, headers: dict[str, str] | None = None):
            body = json.dumps(value).encode()
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            for key, val in (headers or {}).items():
                self.send_header(key, val)
            self.end_headers()
            self.wfile.write(body)

        def read_body(self) -> bytes:
            return self.rfile.read(int(self.headers.get("Content-Length", "0")))

        def do_GET(self):
            path = urllib.parse.urlparse(self.path).path
            if path in ("/", "/index.html", "/setup"):
                from .frontend import home_page, setup_page
                page = (setup_page(app) if path == "/setup"
                        else home_page(app.oauth.issuer + "/mcp", owner=app.oauth.owner))
                body = page.encode()
                self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)
            elif path == "/health":
                self.send_json(200, {"status": "ok", "backend": app.store.backend,
                                     "setup_required": not app.oauth.access_code})
            elif path == "/.well-known/oauth-protected-resource":
                self.send_json(200, {"resource": app.oauth.resource,
                                     "authorization_servers": [app.oauth.issuer],
                                     "scopes_supported": sorted(ALLOWED_SCOPES),
                                     "bearer_methods_supported": ["header"]})
            elif path == "/.well-known/oauth-authorization-server":
                self.send_json(200, {
                    "issuer": app.oauth.issuer,
                    "authorization_endpoint": app.oauth.issuer + "/authorize",
                    "token_endpoint": app.oauth.issuer + "/token",
                    "registration_endpoint": app.oauth.issuer + "/register",
                    "response_types_supported": ["code"],
                    "grant_types_supported": ["authorization_code", "refresh_token"],
                    "code_challenge_methods_supported": ["S256"],
                    "token_endpoint_auth_methods_supported": ["none"],
                    "scopes_supported": sorted(ALLOWED_SCOPES)})
            elif path == "/authorize":
                query = dict(urllib.parse.parse_qsl(urllib.parse.urlparse(self.path).query))
                fields = "".join(
                    f'<input type="hidden" name="{html.escape(k)}" value="{html.escape(v)}">'
                    for k, v in query.items() if k != 'scope')
                from .authorize_page import authorize_page
                page = authorize_page(query, owner=app.oauth.owner)
                body = page.encode()
                self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)
            elif path == "/mcp":
                self.send_json(405, {"error": "Use POST for MCP requests"})
            else:
                self.send_json(404, {"error": "not found"})

        def do_POST(self):
            path = urllib.parse.urlparse(self.path).path
            try:
                if not app.oauth.access_code and path in ("/register", "/authorize", "/token", "/mcp"):
                    self.send_json(503, {"error": "setup_required",
                        "error_description": "ADMIN_ACCESS_CODE is not set. Open /setup for instructions."})
                elif path == "/register":
                    self.send_json(201, app.oauth.register_client(json.loads(self.read_body() or b"{}")))
                elif path == "/authorize":
                    raw_form = self.read_body().decode(); form = dict(urllib.parse.parse_qsl(raw_form)); form["scope"] = " ".join(v for k, v in urllib.parse.parse_qsl(raw_form) if k == "scope")
                    if not hmac.compare_digest(form.get("access_code", ""), app.oauth.access_code):
                        self.send_json(403, {"error": "invalid access code"}); return
                    code = app.oauth.issue_code(
                        client_id=form.get("client_id", ""), redirect_uri=form.get("redirect_uri", ""),
                        scope=form.get("scope", ""), code_challenge=form.get("code_challenge", ""),
                        code_challenge_method=form.get("code_challenge_method", ""))
                    params = {"code": code}
                    if form.get("state"):
                        params["state"] = form["state"]
                    location = form["redirect_uri"] + ("&" if "?" in form["redirect_uri"] else "?") + urllib.parse.urlencode(params)
                    self.send_response(302); self.send_header("Location", location); self.end_headers()
                elif path == "/token":
                    raw_form = self.read_body().decode(); form = dict(urllib.parse.parse_qsl(raw_form)); form["scope"] = " ".join(v for k, v in urllib.parse.parse_qsl(raw_form) if k == "scope")
                    if form.get("grant_type") == "refresh_token":
                        self.send_json(200, self.oauth.exchange_refresh(form)); return
                    if form.get("grant_type") != "authorization_code":
                        self.send_json(400, {"error": "unsupported_grant_type"}); return
                    self.send_json(200, app.oauth.exchange_code(form))
                elif path == "/mcp":
                    auth = self.headers.get("Authorization", "")
                    if not auth.startswith("Bearer "):
                        self.send_json(401, {"error": "unauthorized"}, {
                            "WWW-Authenticate": f'Bearer resource_metadata="{app.oauth.issuer}/.well-known/oauth-protected-resource"'})
                        return
                    claims = app.oauth.verify_token(auth[7:])
                    message = json.loads(self.read_body() or b"{}")
                    response = app.handle_mcp(claims, message)
                    if response is None:
                        self.send_response(202); self.end_headers()
                    else:
                        headers = {}
                        if message.get("method") == "initialize":
                            headers["Mcp-Session-Id"] = secrets.token_urlsafe(18)
                        self.send_json(200, response, headers)
                else:
                    self.send_json(404, {"error": "not found"})
            except Exception as exc:
                self.send_json(400, {"error": "invalid_request", "error_description": str(exc)})

        def do_DELETE(self):
            if urllib.parse.urlparse(self.path).path == "/mcp":
                self.send_response(204); self.end_headers()
            else:
                self.send_json(404, {"error": "not found"})

    return Handler

def main() -> None:
    public_base_url = os.environ.get("PUBLIC_BASE_URL", "http://localhost:8000")
    signing_secret = os.environ.get("OAUTH_SIGNING_SECRET", "")
    access_code = os.environ.get("ADMIN_ACCESS_CODE", "")
    if os.environ.get("DATABASE_URL") or os.environ.get("NEON_DATABASE_URL"):
        store = open_postgres_store()
    else:
        store = Store(Path(os.environ.get("SUBSTRATE_MEMORY_DB", "substrate-memory.db")))
    app = RemoteApp(store, OAuth(issuer=public_base_url, signing_secret=signing_secret,
                                 access_code=access_code, store=store))
    port = int(os.environ.get("PORT", "8000"))
    print(f"Substrate Memory MCP listening on 0.0.0.0:{port}", flush=True)
    ThreadingHTTPServer(("0.0.0.0", port), make_handler(app)).serve_forever()

if __name__ == "__main__":
    main()
