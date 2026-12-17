import base64
import hashlib
import hmac
import json
import os
import secrets
import sqlite3
import threading
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional
from cryptography.fernet import Fernet, InvalidToken

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
DEFAULT_DB_PATH = DATA_DIR / "oraculo_studio.db"
PROJECTS_JSON_LEGACY = DATA_DIR / "projects_store.json"

_LOCK = threading.RLock()
_ENC_PREFIX = "enc:v1:"


def _get_jwt_secret() -> str:
    """Resolve JWT signing secret from environment or persistent per-installation key file."""
    env_secret = os.getenv("ORACULO_JWT_SECRET", "").strip()
    if env_secret:
        return env_secret
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    secret_file = DATA_DIR / ".jwt_secret"
    with _LOCK:
        if secret_file.exists():
            stored = secret_file.read_text(encoding="utf-8").strip()
            if len(stored) >= 32:
                return stored
        generated = secrets.token_urlsafe(48)
        secret_file.write_text(generated, encoding="utf-8")
        try:
            os.chmod(secret_file, 0o600)
        except Exception:
            pass
        return generated


def _get_fernet() -> Fernet:
    master = os.getenv("ORACULO_MASTER_KEY", "").strip() or _get_jwt_secret()
    digest = hashlib.sha256(f"oraculo-ai-vault:{master}".encode("utf-8")).digest()
    return Fernet(base64.urlsafe_b64encode(digest))


def encrypt_api_secret(raw: str) -> str:
    clean = (raw or "").strip()
    if not clean:
        return ""
    token = _get_fernet().encrypt(clean.encode("utf-8")).decode("ascii")
    return f"{_ENC_PREFIX}{token}"


def decrypt_api_secret(stored: str) -> str:
    clean = (stored or "").strip()
    if not clean:
        return ""
    if not clean.startswith(_ENC_PREFIX):
        return clean
    token = clean[len(_ENC_PREFIX):]
    try:
        return _get_fernet().decrypt(token.encode("ascii")).decode("utf-8")
    except InvalidToken:
        return ""


def _utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")


def _get_db_path() -> Path:
    env_path = os.getenv("ORACULO_DB_PATH", "").strip()
    if env_path:
        p = Path(env_path)
        p.parent.mkdir(parents=True, exist_ok=True)
        return p
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    return DEFAULT_DB_PATH


def _conn() -> sqlite3.Connection:
    conn = sqlite3.connect(str(_get_db_path()), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    try:
        conn.execute("PRAGMA journal_mode=WAL;")
    except Exception:
        pass
    return conn


def hash_secret(raw: str, salt: Optional[str] = None) -> str:
    if not raw:
        return ""
    s = salt or secrets.token_hex(16)
    dk = hashlib.pbkdf2_hmac("sha256", raw.encode("utf-8"), s.encode("utf-8"), 120_000).hex()
    return f"pbkdf2_sha256${s}${dk}"


def verify_secret(raw: str, stored_hash: str) -> bool:
    if not raw or not stored_hash:
        return False
    parts = stored_hash.split("$")
    if len(parts) != 3 or parts[0] != "pbkdf2_sha256":
        return hmac.compare_digest(raw, stored_hash)
    _, salt, expected = parts
    dk = hashlib.pbkdf2_hmac("sha256", raw.encode("utf-8"), salt.encode("utf-8"), 120_000).hex()
    return hmac.compare_digest(dk, expected)


def create_jwt_token(payload: Dict[str, Any], expires_seconds: int = 86400 * 7) -> str:
    secret = _get_jwt_secret()
    header = {"alg": "HS256", "typ": "JWT"}
    body = {**payload, "iat": int(time.time()), "exp": int(time.time()) + expires_seconds}
    b64_h = base64.urlsafe_b64encode(json.dumps(header, separators=(",", ":")).encode("utf-8")).rstrip(b"=").decode("ascii")
    b64_b = base64.urlsafe_b64encode(json.dumps(body, separators=(",", ":")).encode("utf-8")).rstrip(b"=").decode("ascii")
    signing_input = f"{b64_h}.{b64_b}".encode("ascii")
    sig = base64.urlsafe_b64encode(hmac.new(secret.encode("utf-8"), signing_input, hashlib.sha256).digest()).rstrip(b"=").decode("ascii")
    return f"{b64_h}.{b64_b}.{sig}"


def verify_jwt_token(token: str) -> Optional[Dict[str, Any]]:
    try:
        parts = (token or "").split(".")
        if len(parts) != 3:
            return None
        secret = _get_jwt_secret()
        b64_h, b64_b, sig = parts
        signing_input = f"{b64_h}.{b64_b}".encode("ascii")
        expected_sig = base64.urlsafe_b64encode(hmac.new(secret.encode("utf-8"), signing_input, hashlib.sha256).digest()).rstrip(b"=").decode("ascii")
        if not hmac.compare_digest(sig, expected_sig):
            return None
        padded = b64_b + "=" * (-len(b64_b) % 4)
        payload = json.loads(base64.urlsafe_b64decode(padded).decode("utf-8"))
        if payload.get("exp", 0) < int(time.time()):
            return None
        return payload
    except Exception:
        return None


def mask_key(raw: str) -> str:
    clean = (raw or "").strip()
    if not clean:
        return ""
    if len(clean) <= 10:
        return clean[:2] + "*" * (len(clean) - 2)
    return f"{clean[:6]}...{clean[-4:]}"


class StudioStore:
    def __init__(self) -> None:
        self._initialized_path: Optional[str] = None
        self.ensure_initialized()

    def ensure_initialized(self) -> None:
        cur_path = str(_get_db_path())
        with _LOCK:
            if self._initialized_path == cur_path and Path(cur_path).exists():
                return
            with _conn() as conn:
                conn.executescript(
                    """
                    CREATE TABLE IF NOT EXISTS users (
                        id TEXT PRIMARY KEY,
                        name TEXT NOT NULL,
                        email TEXT NOT NULL UNIQUE,
                        organization TEXT NOT NULL,
                        role TEXT NOT NULL,
                        plan TEXT NOT NULL,
                        status TEXT NOT NULL,
                        password_hash TEXT NOT NULL DEFAULT '',
                        security_pin_hash TEXT NOT NULL DEFAULT '',
                        is_2fa_enabled INTEGER NOT NULL DEFAULT 0,
                        is_unlimited INTEGER NOT NULL DEFAULT 1,
                        is_admin INTEGER NOT NULL DEFAULT 0,
                        created_at TEXT NOT NULL
                    );

                    CREATE TABLE IF NOT EXISTS projects (
                        id TEXT PRIMARY KEY,
                        name TEXT NOT NULL,
                        slug TEXT NOT NULL,
                        owner_email TEXT NOT NULL,
                        legacy_stack TEXT NOT NULL DEFAULT '',
                        target_stack TEXT NOT NULL DEFAULT '',
                        frontend_stack TEXT NOT NULL DEFAULT '',
                        backend_stack TEXT NOT NULL DEFAULT '',
                        database_stack TEXT NOT NULL DEFAULT '',
                        architecture_mode TEXT NOT NULL DEFAULT 'fullstack',
                        strategy TEXT NOT NULL DEFAULT 'modular',
                        files_count INTEGER NOT NULL DEFAULT 0,
                        obsolescence_score INTEGER NOT NULL DEFAULT 0,
                        payload_json TEXT NOT NULL,
                        created_at TEXT NOT NULL
                    );
                    CREATE INDEX IF NOT EXISTS idx_projects_owner ON projects(owner_email);

                    CREATE TABLE IF NOT EXISTS ai_settings (
                        id INTEGER PRIMARY KEY CHECK (id = 1),
                        provider TEXT NOT NULL DEFAULT 'auto',
                        model TEXT NOT NULL DEFAULT 'gemini-2.5-flash',
                        gemini_api_key TEXT NOT NULL DEFAULT '',
                        anthropic_api_key TEXT NOT NULL DEFAULT '',
                        updated_at TEXT NOT NULL
                    );

                    CREATE TABLE IF NOT EXISTS audit_history (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        audit_id TEXT NOT NULL,
                        owner_email TEXT NOT NULL DEFAULT '',
                        legacy_language TEXT NOT NULL,
                        target_stack TEXT NOT NULL,
                        ai_provider_used TEXT NOT NULL,
                        obsolescence_index INTEGER NOT NULL,
                        created_at TEXT NOT NULL
                    );

                    CREATE TABLE IF NOT EXISTS billing_requests (
                        id TEXT PRIMARY KEY,
                        owner_email TEXT NOT NULL,
                        plan_id TEXT NOT NULL,
                        plan_name TEXT NOT NULL,
                        payment_method TEXT NOT NULL,
                        rfc TEXT NOT NULL DEFAULT '',
                        razon_social TEXT NOT NULL DEFAULT '',
                        codigo_postal TEXT NOT NULL DEFAULT '',
                        regimen_fiscal TEXT NOT NULL DEFAULT '',
                        uso_cfdi TEXT NOT NULL DEFAULT '',
                        billing_email TEXT NOT NULL DEFAULT '',
                        amount_label TEXT NOT NULL DEFAULT '',
                        status TEXT NOT NULL DEFAULT 'Pendiente de Validación',
                        created_at TEXT NOT NULL
                    );
                    """
                )
                cols = {r["name"] for r in conn.execute("PRAGMA table_info(users)").fetchall()}
                if "is_admin" not in cols:
                    conn.execute("ALTER TABLE users ADD COLUMN is_admin INTEGER NOT NULL DEFAULT 0")
                    conn.execute("UPDATE users SET is_admin = 1 WHERE lower(email) = 'director@softwaretech.io'")

                row_ai = conn.execute("SELECT id FROM ai_settings WHERE id = 1").fetchone()
                if not row_ai:
                    conn.execute(
                        "INSERT INTO ai_settings (id, provider, model, gemini_api_key, anthropic_api_key, updated_at) VALUES (1, 'auto', 'gemini-2.5-flash', '', '', ?)",
                        (_utc_now(),),
                    )
                self._seed_default_users(conn)
                conn.commit()
            self._initialized_path = cur_path

    def _seed_default_users(self, conn: sqlite3.Connection) -> None:
        count = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
        if count > 0:
            return
        defaults = [
            ("usr_oraculo_001", "Miguel Ángel Ibarra Flores", "director@softwaretech.io", "Software Technologies", "Chief Technology Officer / Director", "Enterprise Modernization", "Activo / Sin Deuda", 1),
            ("usr_oraculo_002", "Carlos Mendoza", "carlos.mendoza@mendozadev.io", "Mendoza Dev Studio", "Lead Architect", "Scale-Up Modernization", "Activo / Sin Deuda", 0),
            ("usr_oraculo_003", "Lic. Roberto Garza", "roberto.garza@grupoindustrial.mx", "Grupo Industrial del Norte S.A.", "VP de Tecnología", "Enterprise Modernization", "Activo / Sin Deuda", 0),
        ]
        now = _utc_now()
        for uid, name, email, org, role, plan, st, is_admin in defaults:
            conn.execute(
                """
                INSERT OR IGNORE INTO users
                (id, name, email, organization, role, plan, status, password_hash, security_pin_hash, is_2fa_enabled, is_unlimited, is_admin, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, '', '', 0, 1, ?, ?)
                """,
                (uid, name, email.lower(), org, role, plan, st, is_admin, now),
            )

    def _row_to_user(self, row: sqlite3.Row) -> Dict[str, Any]:
        return {
            "id": row["id"],
            "name": row["name"],
            "email": row["email"],
            "organization": row["organization"],
            "role": row["role"],
            "plan": row["plan"],
            "status": row["status"],
            "is_2fa_enabled": bool(row["is_2fa_enabled"]),
            "has_security_pin": bool(row["security_pin_hash"]),
            "has_password": bool(row["password_hash"]),
            "is_unlimited": bool(row["is_unlimited"]),
            "is_admin": bool(row["is_admin"]) if "is_admin" in row.keys() else False,
            "created_at": row["created_at"],
        }

    def list_users(self) -> List[Dict[str, Any]]:
        self.ensure_initialized()
        with _LOCK, _conn() as conn:
            rows = conn.execute("SELECT * FROM users ORDER BY created_at ASC, id ASC").fetchall()
            return [self._row_to_user(r) for r in rows]

    def get_user_by_email(self, email: str) -> Optional[sqlite3.Row]:
        self.ensure_initialized()
        with _LOCK, _conn() as conn:
            return conn.execute("SELECT * FROM users WHERE lower(email) = lower(?)", (email.strip(),)).fetchone()

    def count_configured_passwords(self) -> int:
        self.ensure_initialized()
        with _LOCK, _conn() as conn:
            return int(conn.execute("SELECT COUNT(*) FROM users WHERE trim(password_hash) != ''").fetchone()[0])

    def count_admins(self) -> int:
        self.ensure_initialized()
        with _LOCK, _conn() as conn:
            return int(conn.execute("SELECT COUNT(*) FROM users WHERE is_admin = 1 AND trim(password_hash) != ''").fetchone()[0])

    def bootstrap_admin_password(
        self,
        email: str,
        password: str,
        name: str = "",
        organization: str = "",
    ) -> Dict[str, Any]:
        """Configure the initial administrator password once when no user password exists yet."""
        self.ensure_initialized()
        clean_email = email.strip().lower()
        now = _utc_now()
        pw_hash = hash_secret(password)
        with _LOCK, _conn() as conn:
            configured = conn.execute("SELECT COUNT(*) FROM users WHERE trim(password_hash) != ''").fetchone()[0]
            if configured > 0:
                raise PermissionError("BOOTSTRAP_ALREADY_COMPLETED")
            existing = conn.execute("SELECT * FROM users WHERE lower(email) = lower(?)", (clean_email,)).fetchone()
            if existing:
                conn.execute(
                    """
                    UPDATE users
                    SET name = ?, organization = ?, password_hash = ?, is_admin = 1
                    WHERE lower(email) = lower(?)
                    """,
                    (name.strip() or existing["name"], organization.strip() or existing["organization"], pw_hash, clean_email),
                )
            else:
                uid = f"usr_{secrets.token_hex(6)}"
                conn.execute(
                    """
                    INSERT INTO users (id, name, email, organization, role, plan, status, password_hash, security_pin_hash, is_2fa_enabled, is_unlimited, is_admin, created_at)
                    VALUES (?, ?, ?, ?, 'Chief Technology Officer / Director', 'Enterprise Modernization', 'Activo / Sin Deuda', ?, '', 0, 1, 1, ?)
                    """,
                    (uid, name.strip() or clean_email.split("@")[0], clean_email, organization.strip() or "Software Technologies", pw_hash, now),
                )
            conn.commit()
            row = conn.execute("SELECT * FROM users WHERE lower(email) = lower(?)", (clean_email,)).fetchone()
            return self._row_to_user(row)

    def register_user(
        self,
        name: str,
        email: str,
        organization: str,
        password: str = "",
        role: str = "Arquitecto / Usuario Empresarial",
        plan: str = "Scale-Up Modernization",
    ) -> Dict[str, Any]:
        self.ensure_initialized()
        clean_email = email.strip().lower()
        now = _utc_now()
        pw_hash = hash_secret(password) if password else ""
        with _LOCK, _conn() as conn:
            existing = conn.execute("SELECT * FROM users WHERE lower(email) = lower(?)", (clean_email,)).fetchone()
            if existing:
                raise ValueError("EMAIL_ALREADY_EXISTS")
            has_configured_admin = conn.execute("SELECT COUNT(*) FROM users WHERE is_admin = 1 AND trim(password_hash) != ''").fetchone()[0]
            is_admin = 1 if has_configured_admin == 0 else 0
            uid = f"usr_{secrets.token_hex(6)}"
            conn.execute(
                """
                INSERT INTO users (id, name, email, organization, role, plan, status, password_hash, security_pin_hash, is_2fa_enabled, is_unlimited, is_admin, created_at)
                VALUES (?, ?, ?, ?, ?, ?, 'Activo / Sin Deuda', ?, '', 0, 1, ?, ?)
                """,
                (uid, name or clean_email.split("@")[0], clean_email, organization or "Software Technologies", role, plan, pw_hash, is_admin, now),
            )
            conn.commit()
            row = conn.execute("SELECT * FROM users WHERE lower(email) = lower(?)", (clean_email,)).fetchone()
            return self._row_to_user(row)

    def set_security_pin(self, email: str, pin: str) -> bool:
        self.ensure_initialized()
        with _LOCK, _conn() as conn:
            row = conn.execute("SELECT id FROM users WHERE lower(email) = lower(?)", (email.strip(),)).fetchone()
            if not row:
                return False
            pin_hash = hash_secret(pin)
            conn.execute("UPDATE users SET security_pin_hash = ?, is_2fa_enabled = 1 WHERE id = ?", (pin_hash, row["id"]))
            conn.commit()
            return True

    def verify_user_pin(self, email: str, pin: str) -> bool:
        self.ensure_initialized()
        with _LOCK, _conn() as conn:
            row = conn.execute("SELECT security_pin_hash FROM users WHERE lower(email) = lower(?)", (email.strip(),)).fetchone()
            if not row or not row["security_pin_hash"]:
                return False
            return verify_secret((pin or "").strip(), row["security_pin_hash"])

    def delete_user(self, email: str) -> bool:
        self.ensure_initialized()
        with _LOCK, _conn() as conn:
            cur = conn.execute("DELETE FROM users WHERE lower(email) = lower(?)", (email.strip(),))
            conn.commit()
            return cur.rowcount > 0

    def upsert_project(self, proj_dict: Dict[str, Any]) -> None:
        self.ensure_initialized()
        owner = (proj_dict.get("owner_email") or "director@softwaretech.io").strip().lower()
        payload_json = json.dumps(proj_dict, ensure_ascii=False)
        with _LOCK, _conn() as conn:
            conn.execute(
                """
                INSERT INTO projects (
                    id, name, slug, owner_email, legacy_stack, target_stack,
                    frontend_stack, backend_stack, database_stack, architecture_mode,
                    strategy, files_count, obsolescence_score, payload_json, created_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(id) DO UPDATE SET
                    name = excluded.name,
                    slug = excluded.slug,
                    owner_email = excluded.owner_email,
                    legacy_stack = excluded.legacy_stack,
                    target_stack = excluded.target_stack,
                    frontend_stack = excluded.frontend_stack,
                    backend_stack = excluded.backend_stack,
                    database_stack = excluded.database_stack,
                    architecture_mode = excluded.architecture_mode,
                    strategy = excluded.strategy,
                    files_count = excluded.files_count,
                    obsolescence_score = excluded.obsolescence_score,
                    payload_json = excluded.payload_json
                """,
                (
                    proj_dict["id"],
                    proj_dict["name"],
                    proj_dict["slug"],
                    owner,
                    proj_dict.get("legacy_stack") or "",
                    proj_dict.get("target_stack") or "",
                    proj_dict.get("frontend_stack") or "",
                    proj_dict.get("backend_stack") or "",
                    proj_dict.get("database_stack") or "",
                    proj_dict.get("architecture_mode") or "fullstack",
                    proj_dict.get("strategy") or "modular",
                    len(proj_dict.get("files") or []),
                    int(proj_dict.get("obsolescence_score") or 0),
                    payload_json,
                    proj_dict.get("created_at") or _utc_now(),
                ),
            )
            conn.commit()

    def load_all_projects(self) -> List[Dict[str, Any]]:
        self.ensure_initialized()
        with _LOCK, _conn() as conn:
            rows = conn.execute("SELECT payload_json FROM projects ORDER BY created_at DESC, rowid DESC").fetchall()
            out: List[Dict[str, Any]] = []
            for r in rows:
                try:
                    out.append(json.loads(r["payload_json"]))
                except Exception:
                    continue
            return out

    def get_project(self, project_id: str) -> Optional[Dict[str, Any]]:
        self.ensure_initialized()
        with _LOCK, _conn() as conn:
            row = conn.execute("SELECT payload_json FROM projects WHERE id = ?", (project_id,)).fetchone()
            if not row:
                return None
            return json.loads(row["payload_json"])

    def delete_project(self, project_id: str) -> bool:
        self.ensure_initialized()
        with _LOCK, _conn() as conn:
            cur = conn.execute("DELETE FROM projects WHERE id = ?", (project_id,))
            conn.commit()
            return cur.rowcount > 0

    def get_ai_settings_raw(self) -> Dict[str, Any]:
        self.ensure_initialized()
        with _LOCK, _conn() as conn:
            row = conn.execute("SELECT * FROM ai_settings WHERE id = 1").fetchone()
            db_gem = decrypt_api_secret((row["gemini_api_key"] if row else "") or "")
            db_ant = decrypt_api_secret((row["anthropic_api_key"] if row else "") or "")
            env_gem = os.getenv("GEMINI_API_KEY", "").strip()
            env_ant = os.getenv("ANTHROPIC_API_KEY", "").strip()
            return {
                "provider": (row["provider"] if row else "auto") or "auto",
                "model": (row["model"] if row else "gemini-2.5-flash") or "gemini-2.5-flash",
                "gemini_api_key": db_gem or env_gem,
                "anthropic_api_key": db_ant or env_ant,
                "gemini_source": "studio" if db_gem else ("env" if env_gem else "none"),
                "anthropic_source": "studio" if db_ant else ("env" if env_ant else "none"),
                "updated_at": row["updated_at"] if row else _utc_now(),
            }

    def get_ai_settings_public(self) -> Dict[str, Any]:
        raw = self.get_ai_settings_raw()
        has_gem = bool(raw["gemini_api_key"])
        has_ant = bool(raw["anthropic_api_key"])
        return {
            "provider": raw["provider"],
            "model": raw["model"],
            "has_gemini_key": has_gem,
            "has_anthropic_key": has_ant,
            "gemini_key_masked": mask_key(raw["gemini_api_key"]),
            "anthropic_key_masked": mask_key(raw["anthropic_api_key"]),
            "gemini_source": raw["gemini_source"],
            "anthropic_source": raw["anthropic_source"],
            "active_mode": (
                "deterministic_ast"
                if raw["provider"] == "deterministic" or (not has_gem and not has_ant)
                else f"hybrid_ai ({raw['provider']})"
            ),
            "updated_at": raw["updated_at"],
        }

    def update_ai_settings(
        self,
        provider: Optional[str] = None,
        model: Optional[str] = None,
        gemini_api_key: Optional[str] = None,
        anthropic_api_key: Optional[str] = None,
        clear_gemini_key: bool = False,
        clear_anthropic_key: bool = False,
    ) -> Dict[str, Any]:
        self.ensure_initialized()
        with _LOCK, _conn() as conn:
            cur = conn.execute("SELECT * FROM ai_settings WHERE id = 1").fetchone()
            next_provider = (provider or cur["provider"] or "auto").strip().lower()
            next_model = (model or cur["model"] or "gemini-2.5-flash").strip()
            if clear_gemini_key:
                next_gem = ""
            elif gemini_api_key is None:
                next_gem = cur["gemini_api_key"]
            else:
                next_gem = encrypt_api_secret(gemini_api_key)

            if clear_anthropic_key:
                next_ant = ""
            elif anthropic_api_key is None:
                next_ant = cur["anthropic_api_key"]
            else:
                next_ant = encrypt_api_secret(anthropic_api_key)

            conn.execute(
                "UPDATE ai_settings SET provider = ?, model = ?, gemini_api_key = ?, anthropic_api_key = ?, updated_at = ? WHERE id = 1",
                (next_provider, next_model, next_gem, next_ant, _utc_now()),
            )
            conn.commit()
        return self.get_ai_settings_public()

    def record_audit(self, audit_id: str, legacy_language: str, target_stack: str, ai_provider_used: str, obsolescence_index: int, owner_email: str = "") -> None:
        self.ensure_initialized()
        with _LOCK, _conn() as conn:
            conn.execute(
                "INSERT INTO audit_history (audit_id, owner_email, legacy_language, target_stack, ai_provider_used, obsolescence_index, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (audit_id, owner_email.strip().lower(), legacy_language, target_stack, ai_provider_used, obsolescence_index, _utc_now()),
            )
            conn.commit()

    def list_audit_history(self, limit: int = 30, owner_email: Optional[str] = None) -> List[Dict[str, Any]]:
        self.ensure_initialized()
        with _LOCK, _conn() as conn:
            if owner_email:
                rows = conn.execute(
                    "SELECT * FROM audit_history WHERE lower(owner_email) = lower(?) ORDER BY id DESC LIMIT ?",
                    (owner_email.strip(), limit),
                ).fetchall()
            else:
                rows = conn.execute("SELECT * FROM audit_history ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
            return [dict(r) for r in rows]

    def record_billing_request(self, req_data: Dict[str, Any]) -> Dict[str, Any]:
        self.ensure_initialized()
        req_id = f"BILL-{secrets.token_hex(4).upper()}"
        now = _utc_now()
        with _LOCK, _conn() as conn:
            conn.execute(
                """
                INSERT INTO billing_requests
                (id, owner_email, plan_id, plan_name, payment_method, rfc, razon_social, codigo_postal, regimen_fiscal, uso_cfdi, billing_email, amount_label, status, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    req_id,
                    req_data["owner_email"].strip().lower(),
                    req_data.get("plan_id", "scaleup"),
                    req_data.get("plan_name", "Scale-Up Modernization"),
                    req_data.get("payment_method", "cfdi_spei"),
                    (req_data.get("rfc") or "").strip().upper(),
                    (req_data.get("razon_social") or "").strip(),
                    (req_data.get("codigo_postal") or "").strip(),
                    (req_data.get("regimen_fiscal") or "").strip(),
                    (req_data.get("uso_cfdi") or "").strip(),
                    (req_data.get("billing_email") or "").strip().lower(),
                    (req_data.get("amount_label") or "").strip(),
                    req_data.get("status", "Registrado para Validación Fiscal"),
                    now,
                ),
            )
            conn.commit()
            row = conn.execute("SELECT * FROM billing_requests WHERE id = ?", (req_id,)).fetchone()
            return dict(row)

    def list_billing_requests(self, owner_email: Optional[str] = None, limit: int = 30) -> List[Dict[str, Any]]:
        self.ensure_initialized()
        with _LOCK, _conn() as conn:
            if owner_email:
                rows = conn.execute(
                    "SELECT * FROM billing_requests WHERE lower(owner_email) = lower(?) ORDER BY created_at DESC LIMIT ?",
                    (owner_email.strip(), limit),
                ).fetchall()
            else:
                rows = conn.execute("SELECT * FROM billing_requests ORDER BY created_at DESC LIMIT ?", (limit,)).fetchall()
            return [dict(r) for r in rows]


studio_store = StudioStore()
