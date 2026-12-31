from __future__ import annotations

import html
import hmac
import json
import os
import secrets
import urllib.parse
from pathlib import Path

from .core import Store
from .postgres import open_postgres_store
from .remote import ALLOWED_SCOPES, OAuth, RemoteApp

def _app_for_request(environ):
    if os.environ.get("DATABASE_URL") or os.environ.get("NEON_DATABASE_URL"):
        store = open_postgres_store()
    else:
        store = Store(Path(os.environ.get("SUBSTRATE_MEMORY_DB", "/tmp/substrate-memory.db")))
    issuer = os.environ.get("PUBLIC_BASE_URL", "").rstrip("/")
    if not issuer:
        scheme = environ.get("HTTP_X_FORWARDED_PROTO", environ.get("wsgi.url_scheme", "https"))
        host = environ.get("HTTP_X_FORWARDED_HOST") or environ.get("HTTP_HOST", "localhost")
        issuer = f"{scheme}://{host}"
    oauth = OAuth(issuer=issuer,
                  signing_secret=os.environ.get("OAUTH_SIGNING_SECRET", ""),
                  access_code=os.environ.get("ADMIN_ACCESS_CODE", ""),
                  store=store)
    return RemoteApp(store, oauth)

def application(environ, start_response):
    method = environ.get("REQUEST_METHOD", "GET")
    path = environ.get("PATH_INFO", "/")
    query = dict(urllib.parse.parse_qsl(environ.get("QUERY_STRING", "")))
    length = int(environ.get("CONTENT_LENGTH") or 0)
    body = environ["wsgi.input"].read(length) if length else b""

    def respond(status, payload, content_type="application/json", headers=None):
        data = payload if isinstance(payload, bytes) else (
            payload.encode() if isinstance(payload, str) else json.dumps(payload).encode())
        response_headers = [("Content-Type", content_type), ("Content-Length", str(len(data)))]
        response_headers.extend((headers or {}).items())
        start_response(status, response_headers)
        return [data]

    app = None
    try:
        app = _app_for_request(environ)
        if method == "GET" and path in ("/", "/index.html"):
            from .frontend import home_page
            return respond("200 OK", home_page(app.oauth.issuer + "/mcp", owner=app.oauth.owner), "text/html; charset=utf-8")
        if method == "GET" and path == "/setup":
            from .frontend import setup_page
            return respond("200 OK", setup_page(app), "text/html; charset=utf-8")
        if method == "GET" and path == "/health":
            return respond("200 OK", {"status": "ok", "backend": app.store.backend, "setup_required": not app.oauth.access_code})
        if method == "GET" and path == "/.well-known/oauth-protected-resource":
            return respond("200 OK", {"resource": app.oauth.resource,
                                      "authorization_servers": [app.oauth.issuer],
                                      "scopes_supported": sorted(ALLOWED_SCOPES),
                                      "bearer_methods_supported": ["header"]})
        if method == "GET" and path == "/.well-known/oauth-authorization-server":
            return respond("200 OK", {
                "issuer": app.oauth.issuer,
                "authorization_endpoint": app.oauth.issuer + "/authorize",
                "token_endpoint": app.oauth.issuer + "/token",
                "registration_endpoint": app.oauth.issuer + "/register",
                "response_types_supported": ["code"],
                "grant_types_supported": ["authorization_code", "refresh_token"],
                "code_challenge_methods_supported": ["S256"],
                "token_endpoint_auth_methods_supported": ["none"],
                "scopes_supported": sorted(ALLOWED_SCOPES)})
        if method == "GET" and path in ("/icon.svg", "/favicon.ico"):
            return respond("200 OK", '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1024 1024"><rect width="1024" height="1024" rx="220" fill="#0047ff"/><g stroke="#8cb4ff" stroke-width="26"><path d="M512 300 300 560 724 560 512 300 512 760 300 560M724 560 512 760"/></g><g fill="#fff"><circle cx="512" cy="300" r="92"/><circle cx="300" cy="560" r="72"/><circle cx="724" cy="560" r="72"/><circle cx="512" cy="760" r="72"/></g><g fill="#0047ff"><circle cx="512" cy="300" r="28"/><circle cx="300" cy="560" r="28"/><circle cx="724" cy="560" r="28"/><circle cx="512" cy="760" r="28"/></g></svg>\n', "image/svg+xml")
        if not app.oauth.access_code and path in ("/register", "/authorize", "/token", "/mcp"):
            return respond("503 Service Unavailable", {"error": "setup_required",
                "error_description": "ADMIN_ACCESS_CODE is not set. Open /setup for instructions."})
        if method == "GET" and path == "/authorize":
            fields = "".join(f'<input type="hidden" name="{html.escape(k)}" value="{html.escape(v)}">'
                             for k, v in query.items() if k != 'scope')
            from .authorize_page import authorize_page
            page = authorize_page(query, owner=app.oauth.owner)
            return respond("200 OK", page, "text/html; charset=utf-8")
        if method == "POST" and path == "/register":
            return respond("201 Created", app.oauth.register_client(json.loads(body or b"{}")))
        if method == "POST" and path == "/authorize":
            form = dict(urllib.parse.parse_qsl(body.decode())); form["scope"] = " ".join(v for k, v in urllib.parse.parse_qsl(body.decode()) if k == "scope")
            if not hmac.compare_digest(form.get("access_code", ""), app.oauth.access_code):
                return respond("403 Forbidden", {"error": "invalid access code"})
            code = app.oauth.issue_code(
                client_id=form.get("client_id", ""), redirect_uri=form.get("redirect_uri", ""),
                scope=form.get("scope", ""), code_challenge=form.get("code_challenge", ""),
                code_challenge_method=form.get("code_challenge_method", ""))
            params = {"code": code}
            if form.get("state"):
                params["state"] = form["state"]
            location = form["redirect_uri"] + ("&" if "?" in form["redirect_uri"] else "?") + urllib.parse.urlencode(params)
            return respond("302 Found", b"", headers={"Location": location})
        if method == "POST" and path == "/token":
            form = dict(urllib.parse.parse_qsl(body.decode()))
            if form.get("grant_type") == "refresh_token":
                return respond("200 OK", app.oauth.exchange_refresh(form))
            if form.get("grant_type") != "authorization_code":
                return respond("400 Bad Request", {"error": "unsupported_grant_type"})
            return respond("200 OK", app.oauth.exchange_code(form))
        if path == "/mcp":
            if method == "DELETE":
                return respond("204 No Content", b"")
            if method != "POST":
                return respond("405 Method Not Allowed", {"error": "Use POST for MCP requests"})
            auth = environ.get("HTTP_AUTHORIZATION", "")
            if not auth.startswith("Bearer "):
                return respond("401 Unauthorized", {"error": "unauthorized"}, headers={
                    "WWW-Authenticate": f'Bearer resource_metadata="{app.oauth.issuer}/.well-known/oauth-protected-resource"'})
            claims = app.oauth.verify_token(auth[7:])
            message = json.loads(body or b"{}")
            response = app.handle_mcp(claims, message)
            if response is None:
                return respond("202 Accepted", b"")
            headers = {}
            if message.get("method") == "initialize":
                headers["Mcp-Session-Id"] = secrets.token_urlsafe(18)
            return respond("200 OK", response, headers=headers)
        return respond("404 Not Found", {"error": "not found"})
    except Exception as exc:
        return respond("400 Bad Request", {"error": "invalid_request", "error_description": str(exc)})
    finally:
        if app is not None:
            app.store.close()
