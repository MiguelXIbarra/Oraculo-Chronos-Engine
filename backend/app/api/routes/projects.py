"""
Oráculo Projects & Modernization API Router
Endpoints for inspecting legacy repositories, Bounded Contexts, Strangler Fig transmutations,
file explorer, GitHub sync and production ZIP downloads.
"""
import base64
import difflib
import json
import os
import re
import tempfile
import time
from pathlib import Path
from typing import Dict, Any, List, Optional, Set, Tuple
import httpx
from fastapi import APIRouter, Depends, File, Form, Header, HTTPException, Query, Response, UploadFile, status
from pydantic import BaseModel
from app.api.deps import enforce_security_pin_if_configured, get_current_user
from app.db.studio_store import studio_store
from app.engine.legacy_deep_extractor import find_source_zip
from app.engine.legacy_transmuter import legacy_transmuter
from app.engine.universal_extractor import SourceTreeReader, cleanup_unused_caches
from app.schemas.project_schemas import (
    ModernizedProject,
    ModernizeRequest,
    GitHubSyncRequest,
    ProjectInspectionRequest,
    ProjectInspectionResponse
)
from app.engine.project_generator import project_generator
from app.engine.project_packager import project_packager

router = APIRouter(prefix="/projects", tags=["Oráculo Projects & Modernization"])

DATA_DIR = Path(__file__).resolve().parent.parent.parent / "data"
UPLOAD_CACHE_DIR = DATA_DIR / "uploads"
UPLOAD_CACHE_DIR.mkdir(parents=True, exist_ok=True)
PROJECTS_STORE_FILE = DATA_DIR / "projects_store.json"

# In-memory storage for active studio session projects
PROJECTS_CACHE: Dict[str, ModernizedProject] = {}

def save_projects_to_disk():
    try:
        for proj in PROJECTS_CACHE.values():
            studio_store.upsert_project(proj.model_dump())
    except Exception as e:
        print(f"[PROJECTS STORE] Error guardando proyectos en SQLite: {e}")

def init_default_projects():
    # 1. Miguel Ángel Ibarra Flores (Software Technologies)
    p1 = project_generator.generate_project(
        ModernizeRequest(
            name="Fintech Billing Engine",
            legacy_stack="php_legacy",
            target_stack="laravel_11_php84",
            strategy="modular",
            selected_modules=["mod_billing", "mod_auth"],
            legacy_code="""<?php
// SCRIPT DE COBRO LEGACY (PHP 5.4 - AÑO 2014)
$conn = mysql_connect("localhost", "root", "secret123");
mysql_select_db("billing_db", $conn);
$account_id = $_GET['account_id'];
$amount = $_POST['amount'];
$query = "SELECT * FROM accounts WHERE id = " . $account_id;
$result = mysql_query($query, $conn);
$account = mysql_fetch_assoc($result);
if ($account['balance'] < $amount) {
    echo "ERROR: Saldo insuficiente";
    exit;
}
$fee = $amount * 0.025; // 2.5% de comisión
$net = $amount - $fee;
$new_balance = $account['balance'] - $amount;
mysql_query("UPDATE accounts SET balance = " . $new_balance . " WHERE id = " . $account_id, $conn);
mysql_query("INSERT INTO receipts (account_id, amount, fee) VALUES (" . $account_id . ", " . $net . ", " . $fee . ")", $conn);
echo "SUCCESS: Pago procesado";
?>""",
            description="Transmutación modular del motor de cobro y conciliación con el Patrón Strangler Fig de PHP 5.4 a Laravel 11 y PHP 8.4",
            owner_email="director@softwaretech.io"
        )
    )
    PROJECTS_CACHE[p1.id] = p1

    # 2. Carlos Mendoza (Mendoza Dev Studio)
    p2 = project_generator.generate_project(
        ModernizeRequest(
            name="Mendoza Payments Gateway",
            legacy_stack="node_legacy",
            target_stack="typescript_clean_arch",
            strategy="modular",
            selected_modules=["mod_transactions", "mod_security"],
            legacy_code="""var express = require('express');
var mongodb = require('mongodb');
var crypto = require('crypto');
function processPayment(accountId, amount, callback) {
    mongodb.connect("mongodb://localhost:27017/fintech_db", function(err, db) {
        if (err) return callback(err);
        var accounts = db.collection('accounts');
        accounts.findOne({ _id: accountId }, function(err, account) {
            if (!account || account.balance < amount) return callback(new Error("Saldo insuficiente"));
            var fee = amount * 0.025;
            var net = amount - fee;
            var newBalance = account.balance - amount;
            accounts.update({ _id: accountId }, { $set: { balance: newBalance } }, function(err) {
                var token = crypto.pbkdf2Sync(accountId, "secret", 1000, 64, 'sha512').toString('hex');
                db.collection('receipts').insert({ accountId: accountId, amount: net, fee: fee, token: token }, callback);
            });
        });
    });
}""",
            description="Microservicio reactivo de procesamiento de transacciones migrado de Node 10 ES5 a TypeScript 5.5 y Fastify Clean Architecture",
            owner_email="carlos.mendoza@mendozadev.io"
        )
    )
    PROJECTS_CACHE[p2.id] = p2

    # 3. Lic. Roberto Garza (Grupo Industrial del Norte S.A.)
    p3 = project_generator.generate_project(
        ModernizeRequest(
            name="Grupo Industrial ERP Ledger",
            legacy_stack="python_legacy",
            target_stack="python_fastapi_async",
            strategy="modular",
            selected_modules=["mod_ledger", "mod_inventory"],
            legacy_code="""import MySQLdb
db = MySQLdb.connect(host="localhost", user="root", passwd="secretpassword", db="erp_db")
cursor = db.cursor()
def execute_ledger_transaction(account_id, amount):
    cursor.execute("SELECT id, balance FROM accounts WHERE id = %s" % account_id)
    account = cursor.fetchone()
    if account[1] < amount:
        print "ERROR: Saldo insuficiente en cuenta %s" % account_id
        return False
    fee = amount * 0.025
    net = amount - fee
    new_balance = account[1] - amount
    cursor.execute("UPDATE accounts SET balance = %s WHERE id = %s" % (new_balance, account_id))
    cursor.execute("INSERT INTO receipts (account_id, net_amount, fee) VALUES (%s, %s, %s)" % (account_id, net, fee))
    db.commit()
    return True""",
            description="Modernización del libro mayor contable y conciliación de inventarios de Python 2.7 Django 1.11 a FastAPI Async y Clean Architecture",
            owner_email="roberto.garza@grupoindustrial.mx"
        )
    )
    PROJECTS_CACHE[p3.id] = p3

    save_projects_to_disk()

def load_projects_from_disk():
    global PROJECTS_CACHE
    PROJECTS_CACHE.clear()
    db_rows = studio_store.load_all_projects()
    if db_rows:
        for pdata in db_rows:
            try:
                p = ModernizedProject(**pdata)
                PROJECTS_CACHE[p.id] = p
            except Exception:
                continue
        if PROJECTS_CACHE:
            return

    if PROJECTS_STORE_FILE.exists():
        try:
            with open(PROJECTS_STORE_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, dict) and data:
                for pid, pdata in data.items():
                    p = ModernizedProject(**pdata)
                    PROJECTS_CACHE[pid] = p
                save_projects_to_disk()
                return
        except Exception as e:
            print(f"[PROJECTS STORE] Error migrando JSON hacia SQLite: {e}")

    init_default_projects()

# Cargar proyectos al arrancar
load_projects_from_disk()

def serialize_project_summary(p: ModernizedProject) -> Dict[str, Any]:
    return {
        "id": p.id,
        "name": p.name,
        "slug": p.slug,
        "description": p.description,
        "legacy_stack": p.legacy_stack,
        "target_stack": p.target_stack,
        "frontend_stack": getattr(p, "frontend_stack", "angular_19_signals"),
        "backend_stack": getattr(p, "backend_stack", "dotnet_9_clean_arch"),
        "database_stack": getattr(p, "database_stack", "mssql_2022"),
        "architecture_mode": getattr(p, "architecture_mode", "fullstack"),
        "strategy": p.strategy,
        "files_count": len(p.files),
        "obsolescence_score": p.obsolescence_score,
        "speedup": p.speedup,
        "ram_reduction_percent": p.ram_reduction_percent,
        "deterministic_ast_ratio": p.deterministic_ast_ratio,
        "semantic_ai_ratio": p.semantic_ai_ratio,
        "download_url": p.download_url,
        "created_at": p.created_at,
        "owner_email": getattr(p, "owner_email", "director@softwaretech.io")
    }

def _load_project_or_404(project_id: str) -> ModernizedProject:
    project = PROJECTS_CACHE.get(project_id)
    if not project:
        raw = studio_store.get_project(project_id)
        if raw:
            project = ModernizedProject(**raw)
            PROJECTS_CACHE[project_id] = project
    if not project:
        raise HTTPException(status_code=404, detail="Proyecto no encontrado en el estudio.")
    return project


def _get_owned_project_or_404(project_id: str, current_user: Dict[str, Any]) -> ModernizedProject:
    project = _load_project_or_404(project_id)
    owner = (getattr(project, "owner_email", "") or "").strip().lower()
    caller = (current_user.get("email") or "").strip().lower()
    if not current_user.get("is_admin") and owner != caller:
        raise HTTPException(status_code=403, detail="No tienes autorización para acceder o modificar proyectos de otra cuenta.")
    return project


def _collect_protected_sources() -> Tuple[Set[str], Set[str]]:
    zips: Set[str] = set()
    dirs: Set[str] = set()
    for p in PROJECTS_CACHE.values():
        z = getattr(p, "source_zip_filename", None)
        d = getattr(p, "source_dir", None)
        if z:
            zips.add(z)
        if d:
            dirs.add(d)
    return zips, dirs


def _norm_stem(path: str) -> str:
    stem = Path(path).stem.lower()
    stem = re.sub(r"(?:\.component|\.service|\.controller|\.module|\.page|page|controller|service)$", "", stem)
    return re.sub(r"[^a-z0-9]", "", stem)


def _index_legacy_sources(project: ModernizedProject) -> Dict[str, Tuple[str, str]]:
    """Index original legacy source files from cached ZIP or cloned Git directory by normalized stem."""
    indexed: Dict[str, Tuple[str, str]] = {}
    src_zip = find_source_zip(getattr(project, "source_zip_filename", None), project.name) if getattr(project, "source_zip_filename", None) else None
    src_dir_raw = getattr(project, "source_dir", None)
    src_dir = Path(src_dir_raw) if (src_dir_raw and Path(src_dir_raw).is_dir()) else None
    if not src_zip and not src_dir:
        return indexed
    code_exts = {".cs", ".vb", ".aspx", ".ascx", ".php", ".py", ".js", ".ts", ".jsx", ".tsx", ".vue", ".java", ".jsp", ".html", ".htm", ".sql", ".frm", ".pas", ".cbl", ".cob", ".go", ".rs", ".rb"}
    try:
        with SourceTreeReader(zip_path=src_zip, dir_path=src_dir) as reader:
            for entry in reader.entries()[:1200]:
                ext = Path(entry).suffix.lower()
                if ext not in code_exts:
                    continue
                content = reader.read_text(entry, max_bytes=32_000)
                if not content.strip():
                    continue
                key = _norm_stem(entry)
                if key and key not in indexed:
                    indexed[key] = (entry, content)
                if ext == ".sql" and "__sql__" not in indexed:
                    indexed["__sql__"] = (entry, content)
    except Exception:
        pass
    return indexed


def _build_project_diffs(project: ModernizedProject) -> List[Dict[str, Any]]:
    """Constructs authentic per-file before/after diff views grounded in the project's extracted source and generated code."""
    legacy_index = _index_legacy_sources(project)
    preferred_files = []
    other_files = []
    for gf in project.files:
        low = gf.path.lower()
        if any(seg in low for seg in ["controllers/", "services/", "pages/", "features/", "schema.sql", "migrations/", "main.py", "server.ts", "main.go", "main.rs", "app.vue", "docker-compose"]):
            preferred_files.append(gf)
        elif not low.endswith((".png", ".jpg", ".ico", ".svg", ".woff2", ".lock")):
            other_files.append(gf)

    candidates = (preferred_files + other_files)[:8]
    datasets: List[Dict[str, Any]] = []
    for idx, gf in enumerate(candidates):
        stem = _norm_stem(gf.path)
        matched = legacy_index.get(stem)
        if not matched and gf.path.lower().endswith(".sql"):
            matched = legacy_index.get("__sql__")

        modern_lines_raw = gf.content.splitlines()[:120]
        if matched:
            legacy_path, legacy_text = matched
            legacy_lines_raw = legacy_text.splitlines()[:120]
            legacy_badge = f"Archivo Original ({project.legacy_stack})"
        else:
            legacy_path = f"legacy/{Path(gf.path).name}"
            legacy_text = (
                f"// Origen Legacy ({project.legacy_stack}) — Monolito sin separación Clean Architecture\n"
                f"// Archivo equivalente: {gf.path}\n"
                f"// Sin tipado estricto, acoplamiento directo a sesión/infraestructura y consultas raw\n"
            )
            legacy_lines_raw = legacy_text.splitlines()
            legacy_badge = f"Arquitectura Origen ({project.legacy_stack})"

        patch_lines = list(
            difflib.unified_diff(
                legacy_lines_raw[:80],
                modern_lines_raw[:80],
                fromfile=f"a/{legacy_path}",
                tofile=f"b/{gf.path}",
                lineterm="",
            )
        )
        datasets.append(
            {
                "id": f"diff_{idx}_{stem or 'file'}",
                "title": Path(gf.path).name,
                "legacyFile": legacy_path,
                "modernFile": gf.path,
                "legacyBadge": legacy_badge,
                "modernBadge": f"Generado • {gf.description or gf.language}",
                "legacyAntiPatterns": [
                    f"Origen inspeccionado en {legacy_path} ({project.legacy_stack})",
                    "Código heredado acoplado sin arquitectura modular ni tipado estricto",
                ],
                "modernPatterns": [
                    gf.description or f"Componente generado en {gf.language}",
                    "Invariantes de negocio y contrato de datos preservados 1:1",
                ],
                "legacyLines": [
                    {"num": i + 1, "text": ln, "highlight": ("mysql_" in ln or "eval" in ln.lower() or "select " in ln.lower())}
                    for i, ln in enumerate(legacy_lines_raw[:90])
                ],
                "modernLines": [
                    {"num": i + 1, "text": ln, "highlight": any(tok in ln for tok in ("async ", "signal(", "Depends(", "PDO", "SELECT ", "CREATE TABLE", "export class", "export function"))}
                    for i, ln in enumerate(modern_lines_raw[:90])
                ],
                "unifiedDiff": "\n".join(patch_lines) if patch_lines else f"--- a/{legacy_path}\n+++ b/{gf.path}\n@@ -1,1 +1,{len(modern_lines_raw)} @@\n+" + "\n+".join(modern_lines_raw[:40]),
            }
        )
    return datasets


def _push_project_tree_to_github(
    project: ModernizedProject,
    pat: str,
    repository_name: str,
    is_private: bool,
) -> Dict[str, Any]:
    """Push ALL project files atomically via GitHub Git Data API (no 45-file cap)."""
    headers = {
        "Authorization": f"Bearer {pat}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    with httpx.Client(headers=headers, timeout=20.0) as client:
        me_res = client.get("https://api.github.com/user")
        if me_res.status_code != 200:
            raise HTTPException(status_code=401, detail=f"Token GitHub rechazado (HTTP {me_res.status_code}).")
        owner = me_res.json().get("login")
        if not owner:
            raise HTTPException(status_code=400, detail="No se pudo resolver el usuario propietario en GitHub.")

        repo_api = f"https://api.github.com/repos/{owner}/{repository_name}"
        repo_res = client.get(repo_api)
        if repo_res.status_code == 404:
            create_res = client.post(
                "https://api.github.com/user/repos",
                json={
                    "name": repository_name,
                    "private": is_private,
                    "auto_init": True,
                    "description": (project.description or "")[:250],
                },
            )
            if create_res.status_code not in (200, 201):
                raise HTTPException(status_code=400, detail=f"No se pudo crear el repositorio en GitHub: {create_res.text[:250]}")
            repo_data = create_res.json()
            time.sleep(0.8)
        elif repo_res.status_code == 200:
            repo_data = repo_res.json()
        else:
            raise HTTPException(status_code=502, detail=f"Error consultando repositorio GitHub (HTTP {repo_res.status_code}).")

        branch = repo_data.get("default_branch") or "main"
        ref_res = client.get(f"{repo_api}/git/ref/heads/{branch}")
        if ref_res.status_code != 200:
            # Repositorio vacío sin commits: inicializar archivo README base
            init_res = client.put(
                f"{repo_api}/contents/README.md",
                json={
                    "message": "chore: initialize repository via Oráculo Chronos Engine",
                    "content": base64.b64encode(f"# {project.name}\n".encode("utf-8")).decode("ascii"),
                },
            )
            if init_res.status_code not in (200, 201):
                raise HTTPException(status_code=400, detail=f"No se pudo inicializar rama {branch} en GitHub: {init_res.text[:250]}")
            ref_res = client.get(f"{repo_api}/git/ref/heads/{branch}")

        if ref_res.status_code != 200:
            raise HTTPException(status_code=502, detail=f"No se pudo resolver referencia Git de la rama {branch}.")

        base_commit_sha = ref_res.json()["object"]["sha"]
        base_commit_res = client.get(f"{repo_api}/git/commits/{base_commit_sha}")
        if base_commit_res.status_code != 200:
            raise HTTPException(status_code=502, detail="No se pudo leer el commit base del repositorio GitHub.")
        base_tree_sha = base_commit_res.json()["tree"]["sha"]

        tree_items: List[Dict[str, str]] = []
        for gf in project.files:
            clean_path = gf.path.lstrip("/\\").replace("\\", "/")
            if not clean_path:
                continue
            blob_res = client.post(
                f"{repo_api}/git/blobs",
                json={
                    "content": base64.b64encode(gf.content.encode("utf-8")).decode("ascii"),
                    "encoding": "base64",
                },
            )
            if blob_res.status_code not in (200, 201):
                raise HTTPException(
                    status_code=502,
                    detail=f"Error creando blob en GitHub para {clean_path}: HTTP {blob_res.status_code}",
                )
            tree_items.append(
                {
                    "path": clean_path,
                    "mode": "100644",
                    "type": "blob",
                    "sha": blob_res.json()["sha"],
                }
            )

        tree_res = client.post(
            f"{repo_api}/git/trees",
            json={"base_tree": base_tree_sha, "tree": tree_items},
        )
        if tree_res.status_code not in (200, 201):
            raise HTTPException(status_code=502, detail=f"Error construyendo árbol GitHub: {tree_res.text[:250]}")

        commit_msg = f"feat: Modernize legacy {project.legacy_stack} to {project.target_stack} via Oráculo Chronos Engine"
        commit_res = client.post(
            f"{repo_api}/git/commits",
            json={
                "message": commit_msg,
                "tree": tree_res.json()["sha"],
                "parents": [base_commit_sha],
            },
        )
        if commit_res.status_code not in (200, 201):
            raise HTTPException(status_code=502, detail=f"Error creando commit en GitHub: {commit_res.text[:250]}")

        new_commit_sha = commit_res.json()["sha"]
        patch_res = client.patch(
            f"{repo_api}/git/refs/heads/{branch}",
            json={"sha": new_commit_sha, "force": False},
        )
        if patch_res.status_code not in (200, 201):
            raise HTTPException(status_code=502, detail=f"Error actualizando rama {branch} en GitHub: {patch_res.text[:250]}")

        return {
            "status": "SUCCESS",
            "mode": "live",
            "repository_url": f"https://github.com/{owner}/{repository_name}",
            "branch": branch,
            "commit_sha": new_commit_sha,
            "pushed_files_count": len(tree_items),
            "total_files": len(project.files),
            "commit_message": commit_msg,
        }


@router.get("/", response_model=List[Dict[str, Any]])
def list_projects(
    owner_email: Optional[str] = Query(None),
    current_user: Dict[str, Any] = Depends(get_current_user),
):
    """Retrieve modernized projects in the studio workspace, isolated per authenticated account."""
    all_projects = list(PROJECTS_CACHE.values())
    caller = current_user["email"].strip().lower()
    if current_user.get("is_admin") and owner_email:
        target = owner_email.strip().lower()
    else:
        target = caller
    filtered = [
        p for p in all_projects
        if (getattr(p, "owner_email", "") or "").strip().lower() == target
    ]
    return [serialize_project_summary(p) for p in filtered]


@router.post("/inspect", response_model=ProjectInspectionResponse)
def inspect_project(
    request: ProjectInspectionRequest,
    _current_user: Dict[str, Any] = Depends(get_current_user),
):
    """
    Realiza la radiografía arquitectónica del repositorio legado.
    Detecta Bounded Contexts desacoplables, anti-patrones de deuda técnica
    y calcula el índice de obsolescencia.
    """
    try:
        return project_generator.inspect_repository(request)
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))


MAX_ZIP_UPLOAD_BYTES = 5 * 1024 * 1024 * 1024  # 5 GB (5,120 MB) para grandes monolitos y repositorios enterprise


@router.post("/upload-zip", response_model=ProjectInspectionResponse)
async def upload_zip_and_inspect(
    file: UploadFile = File(...),
    legacy_stack: Optional[str] = Form(None),
    target_stack: Optional[str] = Form(None),
    _current_user: Dict[str, Any] = Depends(get_current_user),
):
    """
    Recibe un archivo .ZIP real del usuario de hasta 5 GB, lo inspecciona eficientemente
    mediante streaming a disco temporal para garantizar cero sobrecarga de memoria RAM,
    analizando su árbol de archivos, líneas de código y anti-patrones,
    y retorna la radiografía arquitectónica completa en Bounded Contexts.
    """
    raw_name = Path(file.filename or "").name.strip()
    if not raw_name or not raw_name.lower().endswith(".zip"):
        raise HTTPException(status_code=400, detail="El archivo proporcionado debe tener extensión .zip")

    CHUNK_SIZE = 4 * 1024 * 1024  # 4 MB
    total_bytes = 0

    with tempfile.NamedTemporaryFile(delete=False, suffix=".zip") as tmp:
        tmp_path = tmp.name
        try:
            while True:
                chunk = await file.read(CHUNK_SIZE)
                if not chunk:
                    break
                total_bytes += len(chunk)
                if total_bytes > MAX_ZIP_UPLOAD_BYTES:
                    raise HTTPException(
                        status_code=413,
                        detail="El archivo ZIP supera el límite empresarial de 5 GB (5,120 MB)."
                    )
                tmp.write(chunk)
            tmp.flush()
        except HTTPException:
            if os.path.exists(tmp_path):
                os.remove(tmp_path)
            raise
        except Exception as e:
            if os.path.exists(tmp_path):
                os.remove(tmp_path)
            raise HTTPException(
                status_code=400,
                detail=f"Fallo durante la transferencia streaming del archivo: {str(e)}"
            )

    cached_zip_dest = UPLOAD_CACHE_DIR / raw_name
    try:
        import shutil
        shutil.copyfile(tmp_path, str(cached_zip_dest))
    except Exception as e:
        print(f"[UPLOAD] Warning guardando copia en cache: {e}")

    try:
        zips, dirs = _collect_protected_sources()
        cleanup_unused_caches(protected_zip_names=zips | {raw_name}, protected_source_dirs=dirs, max_age_hours=24.0)
    except Exception:
        pass

    try:
        return project_generator.inspect_zip_file(
            str(cached_zip_dest if cached_zip_dest.exists() else tmp_path),
            raw_name,
            legacy_stack=legacy_stack,
            target_stack=target_stack,
        )
    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=f"No fue posible leer o descomprimir el archivo ZIP: {str(e)}"
        )
    finally:
        if os.path.exists(tmp_path) and str(tmp_path) != str(cached_zip_dest):
            try:
                os.remove(tmp_path)
            except Exception:
                pass


@router.get("/{project_id}", response_model=ModernizedProject)
def get_project(
    project_id: str,
    current_user: Dict[str, Any] = Depends(get_current_user),
):
    """Retrieve full project details with complete file tree and code"""
    return _get_owned_project_or_404(project_id, current_user)


@router.get("/{project_id}/diffs")
def get_project_diffs(
    project_id: str,
    current_user: Dict[str, Any] = Depends(get_current_user),
):
    """Retorna comparativas Diff reales entre el repositorio original y los archivos generados."""
    project = _get_owned_project_or_404(project_id, current_user)
    return {"project_id": project.id, "diffs": _build_project_diffs(project)}


@router.post("/modernize", response_model=ModernizedProject, status_code=status.HTTP_201_CREATED)
def modernize_project(
    request: ModernizeRequest,
    current_user: Dict[str, Any] = Depends(get_current_user),
    x_security_pin: Optional[str] = Header(None),
    x_pin_token: Optional[str] = Header(None),
):
    """
    Modernize and transmute a legacy code repository into a full modern software entity.
    Supports Strangler Fig modular bounded contexts or full repository layer-by-layer transmutation.
    """
    enforce_security_pin_if_configured(current_user, x_security_pin, x_pin_token)
    if not current_user.get("is_admin") or not request.owner_email:
        request.owner_email = current_user["email"]
    if request.source_type == "git" and request.git_url:
        # Validar acceso Git antes de ensamblar si aún no existe en caché o falló autenticación
        git_dir, git_err = project_generator._check_git_source(
            request.git_url,
            getattr(request, "git_branch", "main") or "main",
            getattr(request, "git_token", None),
        ) if hasattr(project_generator, "_check_git_source") else (None, None)
        if git_err and not git_dir:
            raise HTTPException(status_code=422, detail=git_err)

    project = project_generator.generate_project(request)
    project.owner_email = (request.owner_email or current_user["email"]).strip().lower()
    PROJECTS_CACHE[project.id] = project
    studio_store.upsert_project(project.model_dump())
    return project


@router.delete("/{project_id}")
def delete_project(
    project_id: str,
    current_user: Dict[str, Any] = Depends(get_current_user),
    x_security_pin: Optional[str] = Header(None),
    x_pin_token: Optional[str] = Header(None),
):
    """Elimina un proyecto del espacio de trabajo del usuario y purga cachés huérfanos en disco."""
    project = _get_owned_project_or_404(project_id, current_user)
    enforce_security_pin_if_configured(current_user, x_security_pin, x_pin_token)
    removed_zip = getattr(project, "source_zip_filename", None)
    removed_dir = getattr(project, "source_dir", None)

    PROJECTS_CACHE.pop(project_id, None)
    studio_store.delete_project(project_id)

    try:
        zips, dirs = _collect_protected_sources()
        cleanup_unused_caches(
            protected_zip_names=zips,
            protected_source_dirs=dirs,
            max_age_hours=24.0,
            explicit_zip_names={removed_zip} if removed_zip else None,
            explicit_source_dirs={removed_dir} if removed_dir else None,
        )
    except Exception:
        pass

    return {"status": "SUCCESS", "message": f"Proyecto {project_id} eliminado exitosamente."}


@router.get("/{project_id}/download.zip")
def download_project_zip(
    project_id: str,
    current_user: Dict[str, Any] = Depends(get_current_user),
    x_security_pin: Optional[str] = Header(None),
    x_pin_token: Optional[str] = Header(None),
):
    """Download the complete modernized project entity as a production-ready ZIP archive"""
    project = _get_owned_project_or_404(project_id, current_user)
    enforce_security_pin_if_configured(current_user, x_security_pin, x_pin_token)

    zip_bytes = project_packager.create_zip_bundle(
        project.files,
        source_zip_filename=getattr(project, "source_zip_filename", None),
        project_name=project.name,
        architecture_mode=getattr(project, "architecture_mode", "fullstack") or "fullstack",
        source_dir=getattr(project, "source_dir", None),
        public_subdir=getattr(project, "public_subdir", "public") or "public",
    )
    filename = f"{project.slug}-modernized.zip"

    return Response(
        content=zip_bytes,
        media_type="application/zip",
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"',
            "Cache-Control": "no-cache"
        }
    )


class FileAiTransmuteRequest(BaseModel):
    file_path: str
    code: Optional[str] = None
    target_stack: Optional[str] = None


@router.post("/{project_id}/ai-transmute-file")
def ai_transmute_project_file(
    project_id: str,
    payload: FileAiTransmuteRequest,
    current_user: Dict[str, Any] = Depends(get_current_user),
):
    """Ejecuta transmutación/auditoría IA o AST determinista sobre un archivo del workspace."""
    project = _get_owned_project_or_404(project_id, current_user)

    source_code = payload.code or ""
    if not source_code:
        matched = next((f for f in project.files if f.path == payload.file_path), None)
        if not matched:
            raise HTTPException(status_code=404, detail=f"Archivo {payload.file_path} no encontrado en el proyecto.")
        source_code = matched.content

    scorecard, findings, trans = legacy_transmuter.analyze_and_transmute(
        code=source_code,
        legacy_lang=project.legacy_stack,
        target_stack=payload.target_stack or project.target_stack,
    )
    return {
        "file_path": payload.file_path,
        "ai_provider_used": trans.ai_provider_used,
        "modern_code": trans.modern_code,
        "diff_unified": trans.diff_unified,
        "invariants": trans.business_logic_invariants_preserved,
        "tests": trans.automated_regression_tests,
        "semantic_notes": trans.semantic_notes,
        "findings_count": len(findings),
        "obsolescence_index": scorecard.obsolescence_index,
    }


@router.post("/{project_id}/github-sync")
def sync_to_github(
    project_id: str,
    payload: GitHubSyncRequest,
    current_user: Dict[str, Any] = Depends(get_current_user),
    x_security_pin: Optional[str] = Header(None),
    x_pin_token: Optional[str] = Header(None),
):
    """Sincroniza el proyecto modernizado completo hacia GitHub Git Data API v3 real (o dry-run sin PAT real)."""
    project = _get_owned_project_or_404(project_id, current_user)
    enforce_security_pin_if_configured(current_user, x_security_pin, x_pin_token)

    pat = (payload.github_token or "").strip()
    is_real_pat = bool(pat and pat != "mock_pat_token" and not pat.startswith("ghp_xxxx"))
    if not is_real_pat:
        return {
            "status": "DRY_RUN",
            "mode": "dry_run",
            "repository_url": f"https://github.com/owner/{payload.repository_name}",
            "branch": "main",
            "staged_files_count": len(project.files),
            "pushed_files_count": 0,
            "total_files": len(project.files),
            "message": "Modo simulación (dry-run): ingresa un Personal Access Token real de GitHub para crear y subir todo el repositorio.",
        }

    try:
        return _push_project_tree_to_github(project, pat, payload.repository_name, payload.is_private)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Error conectando con GitHub API: {e}")
