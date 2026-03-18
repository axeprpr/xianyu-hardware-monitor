"""Shared dependencies for API routes."""

from __future__ import annotations

import json
from collections.abc import AsyncGenerator
from functools import wraps
from typing import Any, Callable

import redis.asyncio as aioredis
from fastapi import Depends, Header, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.database import get_db  # noqa: F401  – re-exported for convenience

settings = get_settings()

# ---------------------------------------------------------------------------
# Redis
# ---------------------------------------------------------------------------

_redis_pool: aioredis.Redis | None = None


async def get_redis() -> AsyncGenerator[aioredis.Redis, None]:
    """Yield a Redis connection from the global pool."""
    global _redis_pool
    if _redis_pool is None:
        _redis_pool = aioredis.from_url(
            settings.redis_url,
            decode_responses=True,
            max_connections=20,
        )
    yield _redis_pool


# ---------------------------------------------------------------------------
# Admin auth
# ---------------------------------------------------------------------------


async def verify_admin_token(
    authorization: str = Header(..., description="Bearer <ADMIN_TOKEN>"),
) -> str:
    """Validate the Authorization header against the configured admin token.

    Returns the token string on success; raises 401/403 otherwise.
    """
    scheme, _, token = authorization.partition(" ")
    if scheme.lower() != "bearer" or not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authorization header. Expected: Bearer <token>",
        )
    if token != settings.ADMIN_TOKEN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid admin token",
        )
    return token


# ---------------------------------------------------------------------------
# Redis cache helper
# ---------------------------------------------------------------------------


def redis_cache(prefix: str, expire: int = 300):
    """Decorator that caches the JSON-serialisable return value in Redis.

    Parameters
    ----------
    prefix : str
        Key prefix, e.g. ``"categories:list"``.
    expire : int
        TTL in seconds (default 5 min).

    The final cache key is ``prefix:<sorted-kwargs>``.
    """

    def decorator(func: Callable[..., Any]) -> Callable[..., Any]:
        @wraps(func)
        async def wrapper(*args: Any, **kwargs: Any) -> Any:
            # Try to grab the redis instance from kwargs
            rd: aioredis.Redis | None = kwargs.get("redis") or kwargs.get("rd")

            # Build a deterministic cache key from relevant kwargs (skip db/redis)
            key_parts = {
                k: v
                for k, v in sorted(kwargs.items())
                if k not in ("db", "redis", "rd")
            }
            cache_key = f"{prefix}:{json.dumps(key_parts, sort_keys=True, default=str)}"

            if rd is not None:
                try:
                    cached = await rd.get(cache_key)
                    if cached is not None:
                        return json.loads(cached)
                except Exception:
                    pass  # Redis down – fall through to DB

            result = await func(*args, **kwargs)

            if rd is not None:
                try:
                    await rd.set(cache_key, json.dumps(result, default=str), ex=expire)
                except Exception:
                    pass

            return result

        return wrapper

    return decorator
