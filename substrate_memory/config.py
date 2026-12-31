"""Deployment configuration helpers (owner name, auto signing secret)."""
from __future__ import annotations

import os
import secrets


def owner_name() -> str:
    return (os.environ.get("OWNER_NAME") or "Owner").strip() or "Owner"


def resolve_signing_secret(store, provided: str | None = None) -> str:
    """Use env secret if strong; otherwise generate once and persist in DB.

    Persisting in app_config means a one-click deploy needs no secret input,
    and tokens survive restarts/redeploys as long as the database does.
    """
    if provided and len(provided) >= 32:
        return provided
    if store is not None:
        existing = store.get_config("oauth_signing_secret")
        if existing and len(existing) >= 32:
            return existing
        generated = secrets.token_urlsafe(48)
        store.set_config("oauth_signing_secret", generated)
        # Re-read: a concurrent first request may have won the insert.
        stored = store.get_config("oauth_signing_secret")
        return stored if stored and len(stored) >= 32 else generated
    return secrets.token_urlsafe(48)
