"""Shared FastAPI security dependencies: JWT enforcement, admin RBAC, PIN guard, and rate limiting."""
import threading
import time
from collections import defaultdict, deque
from typing import Any, Deque, Dict, Optional

from fastapi import Depends, Header, HTTPException, Request, status

from app.db.studio_store import studio_store, verify_jwt_token


class SlidingWindowRateLimiter:
    """In-memory per-key sliding-window rate limiter for auth and PIN endpoints."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._hits: Dict[str, Deque[float]] = defaultdict(deque)

    def check(self, key: str, max_requests: int = 12, window_seconds: int = 60) -> None:
        now = time.monotonic()
        cutoff = now - window_seconds
        with self._lock:
            q = self._hits[key]
            while q and q[0] < cutoff:
                q.popleft()
            if len(q) >= max_requests:
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail="Demasiados intentos en poco tiempo. Espera un minuto antes de reintentar.",
                )
            q.append(now)

    def reset(self) -> None:
        with self._lock:
            self._hits.clear()


auth_rate_limiter = SlidingWindowRateLimiter()


def client_rate_key(request: Request, bucket: str) -> str:
    ip = (request.headers.get("x-forwarded-for") or (request.client.host if request.client else "unknown")).split(",")[0].strip()
    return f"{bucket}:{ip}"


def get_current_user(authorization: Optional[str] = Header(None)) -> Dict[str, Any]:
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Autenticación requerida. Inicia sesión para continuar.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    token = authorization[7:].strip()
    payload = verify_jwt_token(token)
    if not payload or not payload.get("email"):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Sesión expirada o token inválido.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    row = studio_store.get_user_by_email(payload["email"])
    if not row:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="La cuenta asociada ya no existe en el estudio.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return studio_store._row_to_user(row)


def require_admin(current_user: Dict[str, Any] = Depends(get_current_user)) -> Dict[str, Any]:
    if not current_user.get("is_admin"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Se requieren privilegios de administrador del estudio para esta operación.",
        )
    return current_user


def enforce_security_pin_if_configured(
    current_user: Dict[str, Any],
    x_security_pin: Optional[str] = None,
    x_pin_token: Optional[str] = None,
) -> None:
    """Require valid 2FA PIN or short-lived verified PIN token when the user has a PIN enabled."""
    if not current_user.get("has_security_pin"):
        return

    if x_pin_token:
        pin_payload = verify_jwt_token(x_pin_token.strip())
        if (
            pin_payload
            and pin_payload.get("purpose") == "pin_verified"
            and (pin_payload.get("email") or "").lower() == current_user["email"].lower()
        ):
            return

    if x_security_pin and studio_store.verify_user_pin(current_user["email"], x_security_pin):
        return

    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="PIN de seguridad requerido o inválido para completar esta operación.",
        headers={"X-Pin-Required": "true"},
    )
