import re
from typing import Any, Dict, Optional
import httpx
from fastapi import APIRouter, Depends, Header, HTTPException, Request, status
from pydantic import BaseModel, Field

from app.api.deps import (
    auth_rate_limiter,
    client_rate_key,
    enforce_security_pin_if_configured,
    get_current_user,
    require_admin,
)
from app.db.studio_store import create_jwt_token, studio_store, verify_jwt_token, verify_secret

router = APIRouter(prefix="/auth", tags=["Studio Auth & AI Engine Settings"])

_RFC_RE = re.compile(r"^[A-ZÑ&]{3,4}\d{6}[A-Z0-9]{3}$")


class BootstrapAdminRequest(BaseModel):
    email: str = "director@softwaretech.io"
    name: str = ""
    organization: str = ""
    password: str = Field(min_length=8, max_length=128)


class RegisterAccountRequest(BaseModel):
    name: str
    email: str
    organization: str = "Software Technologies"
    password: str = Field(min_length=8, max_length=128)
    role: str = "Arquitecto / Usuario Empresarial"
    plan: str = "Scale-Up Modernization"


class LoginAccountRequest(BaseModel):
    email: str
    password: str = Field(min_length=1, max_length=128)


class SetPinRequest(BaseModel):
    email: Optional[str] = None
    pin: str = Field(min_length=4, max_length=12)


class VerifyPinRequest(BaseModel):
    pin: str = Field(min_length=4, max_length=12)


class AiSettingsUpdateRequest(BaseModel):
    provider: Optional[str] = None
    model: Optional[str] = None
    gemini_api_key: Optional[str] = None
    anthropic_api_key: Optional[str] = None
    clear_gemini_key: bool = False
    clear_anthropic_key: bool = False


class BillingRequestPayload(BaseModel):
    plan_id: str = "scaleup"
    plan_name: str = "Scale-Up Modernization"
    payment_method: str = "cfdi_spei"
    rfc: str = ""
    razon_social: str = ""
    codigo_postal: str = ""
    regimen_fiscal: str = "601"
    uso_cfdi: str = "G03"
    billing_email: str = ""
    amount_label: str = ""


@router.get("/bootstrap-status")
def get_bootstrap_status():
    return {"needs_initial_setup": studio_store.count_configured_passwords() == 0}


@router.post("/bootstrap-admin")
def bootstrap_admin(req: BootstrapAdminRequest, request: Request):
    auth_rate_limiter.check(client_rate_key(request, "bootstrap"), max_requests=8, window_seconds=60)
    clean_email = req.email.strip().lower()
    if "@" not in clean_email or len(clean_email) < 5:
        raise HTTPException(status_code=400, detail="Ingresa un correo válido para el administrador.")
    try:
        user = studio_store.bootstrap_admin_password(
            email=clean_email,
            password=req.password,
            name=req.name,
            organization=req.organization,
        )
    except PermissionError:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="La plataforma ya fue inicializada. Inicia sesión con tu contraseña.",
        )
    token = create_jwt_token({"sub": user["id"], "email": user["email"], "role": user["role"], "is_admin": user["is_admin"]})
    return {"user": user, "access_token": token, "token_type": "bearer"}


@router.get("/me")
def get_me(current_user: Dict[str, Any] = Depends(get_current_user)):
    return current_user


@router.get("/accounts")
def list_accounts(current_user: Dict[str, Any] = Depends(get_current_user)):
    if current_user.get("is_admin"):
        return studio_store.list_users()
    return [current_user]


@router.post("/register")
def register_account(req: RegisterAccountRequest, request: Request):
    auth_rate_limiter.check(client_rate_key(request, "register"), max_requests=10, window_seconds=60)
    clean_email = req.email.strip().lower()
    if not clean_email or "@" not in clean_email:
        raise HTTPException(status_code=400, detail="El correo electrónico es obligatorio y debe ser válido.")
    try:
        user = studio_store.register_user(
            name=req.name.strip(),
            email=clean_email,
            organization=req.organization.strip(),
            password=req.password,
            role=req.role,
            plan=req.plan,
        )
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Ya existe una cuenta registrada con ese correo electrónico.",
        )
    token = create_jwt_token({"sub": user["id"], "email": user["email"], "role": user["role"], "is_admin": user["is_admin"]})
    return {"user": user, "access_token": token, "token_type": "bearer"}


@router.post("/login")
def login_account(req: LoginAccountRequest, request: Request):
    auth_rate_limiter.check(client_rate_key(request, "login"), max_requests=12, window_seconds=60)
    email = req.email.strip().lower()
    if not email:
        raise HTTPException(status_code=400, detail="Correo requerido.")
    existing = studio_store.get_user_by_email(email)
    if not existing:
        raise HTTPException(status_code=401, detail="Correo no registrado o credenciales inválidas.")
    if not existing["password_hash"]:
        if studio_store.count_configured_passwords() == 0:
            raise HTTPException(
                status_code=401,
                detail="Cuenta inicial sin contraseña configurada. Completa la configuración inicial de administrador.",
            )
        raise HTTPException(
            status_code=401,
            detail="Esta cuenta heredada aún no tiene contraseña asignada. Registra una cuenta nueva o solicita al administrador habilitarla.",
        )
    if not verify_secret(req.password, existing["password_hash"]):
        raise HTTPException(status_code=401, detail="Contraseña incorrecta para esta cuenta.")

    user = studio_store._row_to_user(existing)
    token = create_jwt_token({"sub": user["id"], "email": user["email"], "role": user["role"], "is_admin": user["is_admin"]})
    return {"user": user, "access_token": token, "token_type": "bearer"}


@router.post("/pin")
def update_security_pin(req: SetPinRequest, current_user: Dict[str, Any] = Depends(get_current_user)):
    target_email = (req.email or current_user["email"]).strip().lower()
    if target_email != current_user["email"].lower() and not current_user.get("is_admin"):
        raise HTTPException(status_code=403, detail="No puedes modificar el PIN de otra cuenta.")
    clean_pin = req.pin.strip()
    if not re.fullmatch(r"\d{4,12}", clean_pin):
        raise HTTPException(status_code=400, detail="El PIN de seguridad debe contener entre 4 y 12 dígitos numéricos.")
    ok = studio_store.set_security_pin(target_email, clean_pin)
    if not ok:
        raise HTTPException(status_code=404, detail="Cuenta no encontrada en el estudio.")
    updated = studio_store._row_to_user(studio_store.get_user_by_email(target_email))
    return {"ok": True, "message": "PIN de seguridad cifrado y guardado en SQLite.", "user": updated}


@router.post("/pin/verify")
def verify_security_pin(
    req: VerifyPinRequest,
    request: Request,
    current_user: Dict[str, Any] = Depends(get_current_user),
):
    auth_rate_limiter.check(client_rate_key(request, f"pin:{current_user['email']}"), max_requests=6, window_seconds=60)
    if not current_user.get("has_security_pin"):
        return {"ok": True, "pin_required": False, "pin_token": ""}
    if not studio_store.verify_user_pin(current_user["email"], req.pin):
        raise HTTPException(status_code=403, detail="PIN de seguridad incorrecto.")
    pin_token = create_jwt_token(
        {"sub": current_user["id"], "email": current_user["email"], "purpose": "pin_verified"},
        expires_seconds=600,
    )
    return {"ok": True, "pin_required": True, "pin_token": pin_token}


@router.delete("/accounts/{email}")
def delete_account(
    email: str,
    current_user: Dict[str, Any] = Depends(get_current_user),
    x_security_pin: Optional[str] = Header(None),
    x_pin_token: Optional[str] = Header(None),
):
    clean_target = email.strip().lower()
    if clean_target != current_user["email"].lower() and not current_user.get("is_admin"):
        raise HTTPException(status_code=403, detail="No tienes autorización para eliminar cuentas de otros usuarios.")
    enforce_security_pin_if_configured(current_user, x_security_pin, x_pin_token)
    target_row = studio_store.get_user_by_email(clean_target)
    if not target_row:
        raise HTTPException(status_code=404, detail="Cuenta no encontrada.")
    if target_row["is_admin"] and studio_store.count_admins() <= 1 and target_row["password_hash"]:
        raise HTTPException(status_code=400, detail="No puedes eliminar el último administrador configurado del estudio.")
    deleted = studio_store.delete_user(clean_target)
    if not deleted:
        raise HTTPException(status_code=404, detail="Cuenta no encontrada.")
    return {"ok": True, "deleted": clean_target}


@router.get("/verify-token")
def verify_token_endpoint(
    token: Optional[str] = None,
    authorization: Optional[str] = Header(None),
):
    raw_token = token
    if not raw_token and authorization and authorization.lower().startswith("bearer "):
        raw_token = authorization[7:].strip()
    payload = verify_jwt_token(raw_token or "")
    if not payload:
        raise HTTPException(status_code=401, detail="Token inválido o expirado.")
    return {"valid": True, "payload": payload}


@router.get("/ai-status")
def get_ai_status(current_user: Dict[str, Any] = Depends(get_current_user)):
    pub = studio_store.get_ai_settings_public()
    return {
        "provider": pub["provider"],
        "model": pub["model"],
        "has_gemini_key": pub["has_gemini_key"],
        "has_anthropic_key": pub["has_anthropic_key"],
        "active_mode": pub["active_mode"],
        "can_manage": bool(current_user.get("is_admin")),
        "updated_at": pub["updated_at"],
    }


@router.get("/ai-settings")
def get_ai_settings(_admin: Dict[str, Any] = Depends(require_admin)):
    return studio_store.get_ai_settings_public()


@router.put("/ai-settings")
def update_ai_settings(req: AiSettingsUpdateRequest, _admin: Dict[str, Any] = Depends(require_admin)):
    return studio_store.update_ai_settings(
        provider=req.provider,
        model=req.model,
        gemini_api_key=req.gemini_api_key,
        anthropic_api_key=req.anthropic_api_key,
        clear_gemini_key=req.clear_gemini_key,
        clear_anthropic_key=req.clear_anthropic_key,
    )


@router.post("/ai-settings/test")
def test_ai_connection(_admin: Dict[str, Any] = Depends(require_admin)):
    cfg = studio_store.get_ai_settings_raw()
    provider = cfg["provider"]
    if provider == "deterministic":
        return {"ok": True, "mode": "deterministic_ast", "message": "Modo AST Determinista ($0 tokens) activo."}
    if provider in {"auto", "gemini"} and cfg["gemini_api_key"]:
        model = cfg["model"] if "gemini" in cfg["model"].lower() else "gemini-2.5-flash"
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}"
        try:
            r = httpx.get(url, headers={"x-goog-api-key": cfg["gemini_api_key"]}, timeout=8.0)
            if r.status_code == 200:
                return {"ok": True, "provider": "gemini", "model": model, "message": f"Conexión verificada con Gemini ({model})."}
            return {"ok": False, "provider": "gemini", "message": f"Gemini respondió HTTP {r.status_code}: verifica tu API key."}
        except Exception as e:
            return {"ok": False, "provider": "gemini", "message": f"No se pudo conectar a Gemini: {e}"}
    if provider in {"auto", "anthropic"} and cfg["anthropic_api_key"]:
        try:
            r = httpx.get(
                "https://api.anthropic.com/v1/models",
                headers={"x-api-key": cfg["anthropic_api_key"], "anthropic-version": "2023-06-01"},
                timeout=8.0,
            )
            if r.status_code == 200:
                return {"ok": True, "provider": "anthropic", "message": "Conexión verificada con Anthropic Claude."}
            return {"ok": False, "provider": "anthropic", "message": f"Anthropic respondió HTTP {r.status_code}: verifica tu API key."}
        except Exception as e:
            return {"ok": False, "provider": "anthropic", "message": f"No se pudo conectar a Anthropic: {e}"}
    return {"ok": True, "mode": "deterministic_ast", "message": "Sin API key configurada: operando con Motor AST Determinista a $0."}


@router.get("/audits")
def get_audit_history(current_user: Dict[str, Any] = Depends(get_current_user)):
    if current_user.get("is_admin"):
        return studio_store.list_audit_history()
    return studio_store.list_audit_history(owner_email=current_user["email"])


@router.post("/billing-request")
def create_billing_request(req: BillingRequestPayload, current_user: Dict[str, Any] = Depends(get_current_user)):
    if req.rfc:
        clean_rfc = req.rfc.strip().upper()
        if not _RFC_RE.match(clean_rfc):
            raise HTTPException(
                status_code=400,
                detail="Formato de RFC inválido. Debe contener 12 (persona moral) o 13 (física) caracteres alfanuméricos válidos ante el SAT.",
            )
    if req.codigo_postal and not re.fullmatch(r"\d{5}", req.codigo_postal.strip()):
        raise HTTPException(status_code=400, detail="El Código Postal fiscal debe tener exactamente 5 dígitos.")
    saved = studio_store.record_billing_request(
        {
            "owner_email": current_user["email"],
            "plan_id": req.plan_id,
            "plan_name": req.plan_name,
            "payment_method": req.payment_method,
            "rfc": req.rfc,
            "razon_social": req.razon_social,
            "codigo_postal": req.codigo_postal,
            "regimen_fiscal": req.regimen_fiscal,
            "uso_cfdi": req.uso_cfdi,
            "billing_email": req.billing_email or current_user["email"],
            "amount_label": req.amount_label,
            "status": "Registrado • Pendiente de Emisión / Conciliación",
        }
    )
    return {"ok": True, "request": saved}


@router.get("/billing-requests")
def list_billing_requests(current_user: Dict[str, Any] = Depends(get_current_user)):
    if current_user.get("is_admin"):
        return studio_store.list_billing_requests()
    return studio_store.list_billing_requests(owner_email=current_user["email"])
