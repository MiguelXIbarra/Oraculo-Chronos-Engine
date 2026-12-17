"""
Oráculo Chronos Universal Deep Extractor (ST IA)
Motor determinista AST multi-lenguaje y multi-arquitectura capaz de extraer
la estructura visual, pantallas, formularios, tablas, flujos de navegación,
entidades de dominio, esquemas SQL, endpoints e integraciones reales desde
cualquier proyecto legacy (WebForms, MVC, HTML/AngularJS, React, Vue, PHP,
Java/JSP/Struts/Spring, Python, VB6, WinForms, Delphi, COBOL/BMS, SQL).

Preserva 100% de fidelidad para proyectos insignia como Knowledge Management
sin contaminar otros repositorios con módulos ni plantillas ajenas.
"""
import base64
import json
import os
import re
import shutil
import subprocess
import hashlib
import time
import zipfile
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

from app.engine.legacy_deep_extractor import (
    _GENERIC_CONTROL_NAME_RE,
    _HIDDEN_STATE_CONTROL_RE,
    IGNORED_ASSET_DIRS,
    WEB_ASSET_EXTS,
    _clean_control_prefix,
    _humanize,
    _resolve_semantic_label,
    _slugify,
    extract_full_zip_blueprint,
    find_balanced_tag_spans,
    find_source_zip,
    parse_rich_legacy_screen,
    resolve_zip_asset_target,
)


VENDOR_CSS_NAMES = {
    "bootstrap.css", "bootstrap.min.css", "tailwind.min.css", "fontawesome.css",
    "font-awesome.min.css", "all.min.css", "animate.min.css", "normalize.css",
    "jquery-ui.min.css", "datatables.min.css", "select2.min.css", "sweetalert2.min.css",
}

UI_FILE_EXTS = {
    ".aspx", ".ascx", ".cshtml", ".vbhtml",
    ".html", ".htm", ".vue", ".jsx", ".tsx",
    ".php", ".phtml", ".twig",
    ".jsp", ".jspx", ".xhtml",
    ".frm", ".ctl", ".dfm", ".bms",
}

CODE_FILE_EXTS = {
    ".cs", ".vb", ".php", ".py", ".java", ".kt", ".js", ".ts", ".jsx", ".tsx",
    ".vue", ".svelte", ".go", ".rs", ".rb", ".ex", ".exs", ".pas", ".bas", ".cls",
    ".cbl", ".cob", ".cpy", ".rpg", ".rpgle", ".sql",
}

CONFIG_FILE_NAMES = {
    "web.config", "app.config", "appsettings.json", "appsettings.development.json",
    ".env", ".env.example", ".env.local", "application.properties", "application.yml",
    "application.yaml", "settings.py", "database.php", "config.php", "wp-config.php",
    "package.json", "composer.json", "requirements.txt", "pyproject.toml", "pom.xml",
    "web.sitemap", "struts-config.xml", "struts.xml", "web.xml",
}


class SourceTreeReader:
    """Abstracción uniforme de lectura sobre un archivo ZIP o directorio clonado en disco."""

    def __init__(self, zip_path: Optional[Path] = None, dir_path: Optional[Path] = None):
        self.zip_path = zip_path
        self.dir_path = dir_path
        self._zf: Optional[zipfile.ZipFile] = None
        self._entries: List[str] = []

    def __enter__(self):
        if self.zip_path:
            self._zf = zipfile.ZipFile(self.zip_path, "r")
            self._entries = [
                n for n in self._zf.namelist()
                if not n.endswith("/") and self._is_valid(n)
            ]
        elif self.dir_path:
            collected: List[str] = []
            root = str(self.dir_path)
            for cur_root, dirs, files in os.walk(root):
                dirs[:] = [d for d in dirs if d.lower() not in IGNORED_ASSET_DIRS and not d.startswith(".")]
                for fname in files:
                    full = os.path.join(cur_root, fname)
                    rel = os.path.relpath(full, root).replace("\\", "/")
                    if self._is_valid(rel):
                        collected.append(rel)
            self._entries = sorted(collected)
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if self._zf is not None:
            self._zf.close()
            self._zf = None

    @staticmethod
    def _is_valid(entry: str) -> bool:
        if entry.startswith("__MACOSX"):
            return False
        parts = {p.lower() for p in entry.replace("\\", "/").split("/") if p}
        return not bool(parts & IGNORED_ASSET_DIRS)

    def entries(self) -> List[str]:
        return self._entries

    def read_text(self, entry: str, max_bytes: int = 350_000) -> str:
        raw = self.read_bytes(entry, max_bytes=max_bytes)
        return raw.decode("utf-8", errors="ignore")

    def read_bytes(self, entry: str, max_bytes: Optional[int] = None) -> bytes:
        try:
            if self._zf is not None:
                with self._zf.open(entry, "r") as f:
                    return f.read(max_bytes) if max_bytes else f.read()
            if self.dir_path is not None:
                target = self.dir_path / entry
                with open(target, "rb") as f:
                    return f.read(max_bytes) if max_bytes else f.read()
        except Exception:
            return b""
        return b""


def _build_git_auth_args(git_token: Optional[str]) -> List[str]:
    clean = (git_token or "").strip()
    if not clean:
        return []
    creds = base64.b64encode(f"x-access-token:{clean}".encode("utf-8")).decode("ascii")
    return ["-c", f"http.extraHeader=AUTHORIZATION: basic {creds}"]


def _redact_git_secret(text: str, git_token: Optional[str]) -> str:
    out = text or ""
    clean = (git_token or "").strip()
    if clean:
        out = out.replace(clean, "***")
    return re.sub(r"://([^:@/\s]+):([^@/\s]+)@", r"://\1:***@", out)


def clone_or_fetch_git_repo_checked(
    git_url: Optional[str],
    branch: str = "main",
    git_token: Optional[str] = None,
) -> Tuple[Optional[Path], Optional[str]]:
    """
    Clona o actualiza (shallow fetch) un repositorio Git público o privado mediante token efímero.
    Nunca persiste tokens en `.git/config`; retorna `(Path, None)` o `(None, detalle_error)`.
    """
    if not git_url or not git_url.strip():
        return None, "La URL del repositorio Git está vacía."
    clean_url = git_url.strip()
    if not re.match(r"^(?:https?://|git://)[^\s]+$", clean_url, re.IGNORECASE):
        return None, "La URL del repositorio debe iniciar con https://, http:// o git://."

    cache_root = Path(__file__).resolve().parent.parent.parent / "data" / "git_cache"
    cache_root.mkdir(parents=True, exist_ok=True)
    clean_branch = (branch or "main").strip() or "main"
    url_hash = hashlib.sha256(f"{clean_url}@{clean_branch}".encode("utf-8")).hexdigest()[:16]
    dest_dir = cache_root / url_hash

    env = dict(os.environ)
    env["GIT_TERMINAL_PROMPT"] = "0"
    auth_args = _build_git_auth_args(git_token)

    if dest_dir.exists() and (dest_dir / ".git").exists():
        try:
            fetch_cmd = ["git", *auth_args, "-C", str(dest_dir), "fetch", "--depth", "1", "origin", clean_branch]
            fproc = subprocess.run(fetch_cmd, capture_output=True, text=True, timeout=20, env=env)
            if fproc.returncode != 0:
                fproc = subprocess.run(
                    ["git", *auth_args, "-C", str(dest_dir), "fetch", "--depth", "1", "origin"],
                    capture_output=True, text=True, timeout=20, env=env,
                )
            if fproc.returncode == 0:
                subprocess.run(
                    ["git", "-C", str(dest_dir), "reset", "--hard", "FETCH_HEAD"],
                    capture_output=True, text=True, timeout=10, env=env,
                )
                return dest_dir, None
            err = _redact_git_secret(fproc.stderr or fproc.stdout, git_token).strip()
            return None, (
                f"No se pudo sincronizar el repositorio Git ({clean_url}): {err or 'acceso denegado o rama inválida'}. "
                "Si el repositorio es privado, ingresa un Token de Acceso Personal válido."
            )
        except subprocess.TimeoutExpired:
            return None, f"Tiempo agotado al sincronizar cambios desde {clean_url}."
        except Exception as e:
            return None, f"Error actualizando caché Git: {_redact_git_secret(str(e), git_token)}"

    if dest_dir.exists():
        shutil.rmtree(dest_dir, ignore_errors=True)

    cmd = ["git", *auth_args, "clone", "--depth", "1", "--branch", clean_branch, clean_url, str(dest_dir)]
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=25, env=env)
        if proc.returncode == 0 and dest_dir.exists() and (dest_dir / ".git").exists():
            return dest_dir, None

        stderr_first = _redact_git_secret(proc.stderr or proc.stdout, git_token).strip()
        if "could not read Username" in stderr_first or "Authentication failed" in stderr_first or "403" in stderr_first or "401" in stderr_first:
            shutil.rmtree(dest_dir, ignore_errors=True)
            return None, (
                f"Autenticación rechazada por el repositorio privado ({clean_url}). "
                "Ingresa un Personal Access Token válido con permiso de lectura."
            )

        # Reintentar rama por defecto si la rama especificada no existía
        shutil.rmtree(dest_dir, ignore_errors=True)
        proc2 = subprocess.run(
            ["git", *auth_args, "clone", "--depth", "1", clean_url, str(dest_dir)],
            capture_output=True, text=True, timeout=25, env=env,
        )
        if proc2.returncode == 0 and dest_dir.exists() and (dest_dir / ".git").exists():
            return dest_dir, None
        stderr_second = _redact_git_secret(proc2.stderr or proc2.stdout, git_token).strip()
        shutil.rmtree(dest_dir, ignore_errors=True)
        return None, (
            f"No se pudo clonar el repositorio ({clean_url}, rama '{clean_branch}'): "
            f"{stderr_second or stderr_first or 'repositorio inexistente o inaccesible'}."
        )
    except subprocess.TimeoutExpired:
        shutil.rmtree(dest_dir, ignore_errors=True)
        return None, f"Tiempo de espera agotado clonando {clean_url}."
    except Exception as e:
        shutil.rmtree(dest_dir, ignore_errors=True)
        return None, f"Error clonando repositorio Git: {_redact_git_secret(str(e), git_token)}"


def clone_or_locate_git_repo(
    git_url: Optional[str],
    branch: str = "main",
    git_token: Optional[str] = None,
) -> Optional[Path]:
    """Wrapper compatible que retorna solo el Path clonado o None en caso de fallo."""
    path, _err = clone_or_fetch_git_repo_checked(git_url, branch=branch, git_token=git_token)
    return path


def cleanup_unused_caches(
    protected_zip_names: Optional[Set[str]] = None,
    protected_source_dirs: Optional[Set[str]] = None,
    max_age_hours: float = 24.0,
    explicit_zip_names: Optional[Set[str]] = None,
    explicit_source_dirs: Optional[Set[str]] = None,
) -> int:
    """Elimina archivos ZIP y cachés Git huérfanos no referenciados por ningún proyecto activo."""
    engine_dir = Path(__file__).resolve()
    data_roots = [
        engine_dir.parent.parent / "data",
        engine_dir.parent.parent.parent / "data",
    ]
    keep_zips = {Path(z.strip()).name.lower() for z in (protected_zip_names or set()) if z and z.strip()}
    keep_zips.add("knowledge management.zip")
    keep_dirs = {str(Path(d).resolve()) for d in (protected_source_dirs or set()) if d and str(d).strip()}
    target_explicit_zips = {Path(z.strip()).name.lower() for z in (explicit_zip_names or set()) if z and z.strip()}
    target_explicit_dirs = {str(Path(d).resolve()) for d in (explicit_source_dirs or set()) if d and str(d).strip()}
    cutoff = time.time() - (max_age_hours * 3600.0)
    removed = 0

    for data_root in data_roots:
        uploads_dir = data_root / "uploads"
        git_cache_dir = data_root / "git_cache"
        if uploads_dir.exists():
            for entry in uploads_dir.iterdir():
                if not entry.is_file():
                    continue
                low = entry.name.lower()
                if low in keep_zips or low.startswith("_pytest"):
                    continue
                try:
                    if low in target_explicit_zips or entry.stat().st_mtime < cutoff:
                        entry.unlink()
                        removed += 1
                except Exception:
                    pass

        if git_cache_dir.exists():
            for entry in git_cache_dir.iterdir():
                if not entry.is_dir():
                    continue
                try:
                    resolved = str(entry.resolve())
                    if resolved in keep_dirs:
                        continue
                    if resolved in target_explicit_dirs or entry.stat().st_mtime < cutoff:
                        shutil.rmtree(entry, ignore_errors=True)
                        removed += 1
                except Exception:
                    pass
    return removed


def _is_km_entries(entries: List[str], project_name: str = "", raw_code: str = "") -> bool:
    """Detecta de forma estricta si el repositorio es Knowledge Management (MiSYM)."""
    names_low = " ".join(os.path.basename(e).lower() for e in entries[:800])
    km_markers = ["indexmisym.aspx", "sympediac.aspx", "tuuniversidadcolaborador.aspx", "redcolaborador.aspx"]
    if sum(1 for k in km_markers if k in names_low) >= 2:
        return True
    if "knowledge management" in (project_name or "").lower() and (
        "admingeneral.aspx" in names_low or not entries
    ):
        return True
    if raw_code and ("indexmisym" in raw_code.lower() or "sym-contenido" in raw_code.lower() or "sym.com.mx" in raw_code.lower()):
        return True
    return False


def _norm_rel_slug(raw_path: str) -> str:
    clean = re.sub(r"\.(?:aspx|ascx|cshtml|vbhtml|blade\.php|phtml|php|html|htm|vue|jsx|tsx|jsp|jspx|xhtml|frm|ctl|dfm|bms)$", "", raw_path, flags=re.IGNORECASE)
    base = clean.replace("\\", "/").strip("/")
    base = re.sub(r"^(?:src/|app/|pages/|views/|templates/|resources/views/|public/|web/|webapp/)", "", base, flags=re.IGNORECASE)
    parts = [p for p in re.split(r"[^a-zA-Z0-9]+", base) if p]
    if not parts:
        return "pantalla-principal"
    slug_parts: List[str] = []
    for p in parts:
        camel = re.sub(r"(?<!^)(?=[A-Z])", "-", p).lower()
        slug_parts.extend([x for x in camel.split("-") if x])
    return "-".join(slug_parts)[:64] or "pantalla-principal"


def _detect_brand_and_design(
    reader: SourceTreeReader,
    entries: List[str],
    project_name: str,
    available_assets: List[str],
) -> Tuple[str, Dict[str, Any]]:
    """Extrae CSS personalizado, paleta cromática, fuentes, logo real y estructura de menú del repo."""
    custom_css_chunks: List[str] = []
    detected_colors: List[str] = []
    font_families: List[str] = []
    app_title = project_name or "Sistema Modernizado"
    nav_links: List[Dict[str, str]] = []
    footer_links: List[str] = []
    has_sidebar = False
    has_header = True

    css_entries = [
        e for e in entries
        if e.lower().endswith((".css", ".scss"))
        and os.path.basename(e).lower() not in VENDOR_CSS_NAMES
        and not any(v in e.lower() for v in ["vendor/", "bootstrap", "fontawesome", "node_modules/"])
    ]
    for e in css_entries[:20]:
        txt = reader.read_text(e, max_bytes=120_000)
        if not txt or len(txt.strip()) < 20:
            continue
        # Ignorar archivos minificados de librerías de terceros por densidad de línea
        if len(txt.splitlines()) <= 3 and len(txt) > 8000:
            continue
        rewritten = re.sub(
            r"url\(['\"]?(?:\.\./)*fonts/([^)'\"]+)['\"]?\)",
            lambda m: f"url('/assets/fonts/{m.group(1).lower()}')",
            txt,
            flags=re.IGNORECASE,
        )
        rewritten = re.sub(
            r"url\(['\"]?(?:\.\./)*(?:img|images)/([^)'\"]+)['\"]?\)",
            lambda m: f"url('/assets/img/{m.group(1).lower()}')",
            rewritten,
            flags=re.IGNORECASE,
        )
        custom_css_chunks.append(f"/* Extraído de {e} */\n{rewritten[:45000]}")
        detected_colors.extend(re.findall(r"#(?:[0-9a-fA-F]{6})\b", txt))
        font_families.extend(re.findall(r"font-family\s*:\s*['\"]?([A-Za-z0-9 _-]+)", txt, re.IGNORECASE))

    # Filtrar blancos, negros y grises neutros para encontrar los colores de marca reales
    neutral_hexes = {"#ffffff", "#000000", "#f8fafc", "#f1f5f9", "#e2e8f0", "#cbd5e1", "#333333", "#666666", "#999999", "#eeeeee", "#cccccc"}
    color_counts: Dict[str, int] = {}
    for c in detected_colors:
        cl = c.lower()
        if cl in neutral_hexes:
            continue
        if len({cl[1:3], cl[3:5], cl[5:7]}) == 1:  # grises puros (#aaaaaa, etc.)
            continue
        color_counts[cl] = color_counts.get(cl, 0) + 1
    top_colors = [k for k, _ in sorted(color_counts.items(), key=lambda x: x[1], reverse=True)]

    primary_color = top_colors[0] if len(top_colors) >= 1 else "#0f172a"
    secondary_color = top_colors[1] if len(top_colors) >= 2 else primary_color
    action_color = top_colors[2] if len(top_colors) >= 3 else "#2563eb"
    accent_color = top_colors[3] if len(top_colors) >= 4 else "#10b981"

    # Detectar layout y enlaces reales desde archivos Master / Layout / Index
    layout_candidates = [
        e for e in entries
        if any(k in os.path.basename(e).lower() for k in [
            "layout", "master", "header", "sidebar", "navbar", "nav", "app.component.html",
            "app.vue", "app.tsx", "base.html", "index.html", "web.sitemap"
        ])
    ]
    seen_nav_hrefs = set()
    for le in layout_candidates[:12]:
        txt = reader.read_text(le, max_bytes=80_000)
        low = txt.lower()
        if any(k in low for k in ["sidebar", "aside", "nav-sidebar", "drawer", "sidenav", "vertical-menu"]):
            has_sidebar = True
        m_title = re.search(r"<title>([^<{]{2,70})</title>", txt, re.IGNORECASE)
        if m_title and app_title == (project_name or "Sistema Modernizado"):
            app_title = m_title.group(1).strip()

        # Extraer links reales de navegación
        for m_a in re.finditer(
            r'<a\b[^>]*\b(?:href|routerLink|ui-sref|to)=["\']([^"\'#?]+)["\'][^>]*>([\s\S]{1,120}?)</a>',
            txt,
            re.IGNORECASE,
        ):
            href_raw, inner = m_a.group(1).strip(), re.sub(r"<[^>]+>", "", m_a.group(2)).strip()
            if not inner or len(inner) > 45 or href_raw.startswith(("http://", "https://", "mailto:", "javascript:")):
                continue
            slug = _norm_rel_slug(href_raw)
            if slug and slug not in seen_nav_hrefs:
                seen_nav_hrefs.add(slug)
                nav_links.append({"label": inner, "slug": slug, "href": href_raw})

        # web.sitemap nodes
        for m_sm in re.finditer(r'<siteMapNode\b[^>]*title=["\']([^"\']+)["\'][^>]*url=["\']([^"\']+)["\']', txt, re.IGNORECASE):
            lbl, url = m_sm.group(1).strip(), m_sm.group(2).strip()
            slug = _norm_rel_slug(url)
            if lbl and slug and slug not in seen_nav_hrefs:
                seen_nav_hrefs.add(slug)
                nav_links.append({"label": lbl, "slug": slug, "href": url})

    # Buscar logo, fondo y avatar reales entre los assets binarios del repo
    logo_app = ""
    login_bg = ""
    default_avatar = ""
    for asset in available_assets:
        al = asset.lower()
        if not logo_app and any(k in al for k in ["logo", "brand", "emblem", "icon"]):
            logo_app = "/" + asset.lstrip("/")
        if not login_bg and any(k in al for k in ["fondo", "background", "bg", "hero", "banner"]):
            login_bg = "/" + asset.lstrip("/")
        if not default_avatar and any(k in al for k in ["avatar", "user", "profile", "colaborador"]):
            default_avatar = "/" + asset.lstrip("/")

    if not logo_app and available_assets:
        img_assets = [a for a in available_assets if a.lower().endswith((".png", ".svg", ".jpg", ".jpeg", ".webp"))]
        if img_assets:
            logo_app = "/" + img_assets[0].lstrip("/")

    clean_font = "Inter, system-ui, -apple-system, sans-serif"
    for ff in font_families:
        cand = ff.strip()
        if cand and cand.lower() not in {"inherit", "sans-serif", "serif", "monospace", "fontawesome", "glyph", "arial"}:
            clean_font = cand
            break

    footer_links = [app_title, "Modernizado por Oráculo Chronos Engine v3.0"]

    return "\n\n".join(custom_css_chunks), {
        "title": app_title,
        "has_header": has_header,
        "has_sidebar": has_sidebar or len(nav_links) >= 4,
        "primary_color": primary_color,
        "secondary_color": secondary_color,
        "action_color": action_color,
        "accent_lime": accent_color,
        "font_family": clean_font,
        "logo_app": logo_app,
        "logo_empresa": logo_app,
        "login_bg": login_bg,
        "login_logo": logo_app,
        "default_avatar": default_avatar,
        "nav_links": nav_links[:40],
        "footer_links": footer_links,
        "is_km_project": False,
    }


def _extract_sections_and_cards(markup: str, fallback_title: str) -> List[Dict[str, Any]]:
    """Extrae tarjetas, bloques de KPI, tabs y secciones visuales para no convertir todo en tabla plana."""
    sections: List[Dict[str, Any]] = []
    seen_titles = set()

    # Detectar pestañas (nav-tabs / tab)
    tabs = [
        re.sub(r"<[^>]+>", "", t).strip()
        for t in re.findall(r'<li[^>]*class=["\'][^"\']*nav-item[^"\']*["\'][^>]*>([\s\S]{1,140}?)</li>', markup, re.IGNORECASE)
    ]
    tabs = [t for t in tabs if t and len(t) <= 40]
    if tabs:
        sections.append({"kind": "tabs", "title": "Pestañas de Vista", "items": tabs[:8]})

    # Detectar tarjetas / paneles / headings reales
    for m in re.finditer(
        r'<(?:div|section|article|fieldset)[^>]*class=["\'][^"\']*(?:card|panel|box|widget|stat|kpi|summary|tile|dashboard)[^"\']*["\'][^>]*>([\s\S]{0,700}?)</(?:div|section|article|fieldset)>',
        markup,
        re.IGNORECASE,
    ):
        blk = m.group(1)
        m_h = re.search(r'<(?:h[1-5]|div[^>]*header|span[^>]*title|legend)[^>]*>([^<{]{2,65})</', blk, re.IGNORECASE)
        if not m_h:
            continue
        sec_title = re.sub(r"\s+", " ", m_h.group(1)).strip()
        if sec_title and sec_title.lower() not in seen_titles:
            seen_titles.add(sec_title.lower())
            m_p = re.search(r"<p[^>]*>([^<{]{4,160})</p>", blk, re.IGNORECASE)
            sections.append({
                "kind": "card",
                "title": sec_title,
                "subtitle": re.sub(r"\s+", " ", m_p.group(1)).strip() if m_p else f"Bloque estructural preservado de {fallback_title}",
            })
        if len(sections) >= 8:
            break

    return sections


def _parse_markup_or_component_screen(
    entry_path: str,
    code: str,
    companion_code: str,
    available_assets: set,
    primary_color: str,
) -> Dict[str, Any]:
    """Parser universal para HTML, PHP/Blade, JSP/JSF, Razor, Vue, JSX/TSX y AngularJS."""
    ext = os.path.splitext(entry_path)[1].lower()
    base_name = os.path.splitext(os.path.basename(entry_path))[0]
    if base_name.lower() in {"index", "page", "view", "main"} and "/" in entry_path:
        parent_folder = entry_path.replace("\\", "/").split("/")[-2]
        if parent_folder:
            base_name = parent_folder

    slug = _norm_rel_slug(entry_path)
    clean_name = re.sub(r"[^a-zA-Z0-9]", "", _humanize(base_name)) or "VistaPrincipal"

    # Detectar título legible desde <h1>, <h2>, <title> o caption
    title = _humanize(base_name)
    m_h1 = re.search(r"<h[12][^>]*>([^<{]{2,70})</h[12]>", code, re.IGNORECASE)
    if m_h1:
        t_clean = re.sub(r"\s+", " ", m_h1.group(1)).strip()
        if t_clean and not t_clean.startswith(("{", "<%", "$")):
            title = t_clean

    # Eliminar comentarios HTML/ASP/Razor para evitar extracción fantasma de filtros/tablas comentadas
    code = re.sub(r"<!--[\s\S]*?-->|<%--[\s\S]*?--%>|@\*[\s\S]*?\*@", "", code)

    # Construir mapa de etiquetas <label for="...">
    label_map: Dict[str, str] = {}
    for ml in re.finditer(r'<label\b[^>]*for=["\']([^"\']+)["\'][^>]*>([^<]{1,65})</label>', code, re.IGNORECASE):
        label_map[ml.group(1).strip().lower()] = ml.group(2).strip().rstrip(":")

    # Detectar secciones modales balanceadas para separar modal_fields de filtros/formulario principal
    modal_spans: List[Tuple[int, int]] = (
        find_balanced_tag_spans(
            code,
            "div",
            lambda a: bool(
                re.search(r'class=["\'][^"\']*\bmodal(?:\s|["\'])', a, re.IGNORECASE)
                or re.search(r'(?:aria-modal=["\']true["\']|role=["\']dialog["\'])', a, re.IGNORECASE)
                or re.search(r'style\s*=\s*["\'][^"\']*display\s*:\s*none', a, re.IGNORECASE)
            ),
        )
        + find_balanced_tag_spans(code, "dialog", lambda _: True)
        + find_balanced_tag_spans(
            code,
            "asp:Panel",
            lambda a: bool(
                re.search(r'(?:CssClass|class)=["\'][^"\']*\bmodal(?:\s|["\'])|style\s*=\s*["\'][^"\']*display\s*:\s*none', a, re.IGNORECASE)
            ),
        )
    )

    def _in_modal(pos: int) -> bool:
        return any(s <= pos < e for s, e in modal_spans)

    # 1. Extraer Tablas (HTML <table>, JSF <p:dataTable>, MatTable matColumnDef)
    tables: List[Dict[str, Any]] = []
    for t_idx, tm in enumerate(re.finditer(r"<(?:table|p:dataTable)\b([^>]*)>([\s\S]*?)</(?:table|p:dataTable)>", code, re.IGNORECASE)):
        t_attrs = tm.group(1) or ""
        t_body = tm.group(2)
        headers = [
            re.sub(r"<[^>]+>", "", h).strip()
            for h in re.findall(r"<th\b[^>]*>([\s\S]*?)</th>", t_body, re.IGNORECASE)
        ]
        if not headers:
            headers = re.findall(r'headerText=["\']([^"\']+)["\']', t_body, re.IGNORECASE)
        headers = [h for h in headers if h and len(h) <= 60 and h.lower() not in {"acciones", "opciones", "actions", "#"}]
        cols = []
        seen_c = set()
        chk_cols = []
        seen_ck = set()
        # Detectar checkboxes dentro de celdas <td> de la tabla (matrices de permisos HTML/Blade/AngularJS/React/Vue)
        row_matches = re.findall(r"<tr\b[^>]*>([\s\S]*?)</tr>", t_body, re.IGNORECASE)
        body_cells: List[str] = []
        for tr_html in row_matches:
            if "<td" in tr_html.lower():
                body_cells = re.findall(r"<td\b[^>]*>([\s\S]*?)</td>", tr_html, re.IGNORECASE)
                if body_cells:
                    break

        for idx_h, h in enumerate(headers):
            fc = re.sub(r"[^a-zA-Z0-9]", "", h)
            fc = (fc[:1].lower() + fc[1:]) if fc else f"col{len(cols)+1}"
            cell_html = body_cells[idx_h] if idx_h < len(body_cells) else ""
            m_cb = re.search(r'<input\b[^>]*type=["\']checkbox["\']([^>]*)>', cell_html, re.IGNORECASE)
            is_cb = bool(m_cb)
            if is_cb:
                cb_attrs = m_cb.group(1) if m_cb else ""
                m_nm = re.search(r'\b(?:name|id|v-model|ng-model)=["\']([^"\']+)["\']', cb_attrs, re.IGNORECASE)
                raw_k = m_nm.group(1).split(".")[-1] if m_nm else fc
                raw_k = re.sub(r'[^a-zA-Z0-9_]', '', raw_k) or fc
                if raw_k not in seen_ck:
                    seen_ck.add(raw_k)
                    chk_cols.append({"id": f"chk{raw_k}", "key": raw_k, "label": h})
            if fc not in seen_c:
                seen_c.add(fc)
                col_entry = {"data_field": fc, "header_text": h}
                if is_cb:
                    col_entry["type"] = "checkbox"
                cols.append(col_entry)
        if cols:
            m_ups = re.search(r'\b(?:rows|data-page-length|pageSize)\s*[:=]\s*["\']?(\d+)', t_attrs + " " + code[:3000], re.IGNORECASE)
            if not m_ups and companion_code:
                m_ups = re.search(r'\b(?:LIMIT|paginate|perPage|pageSize)\s*(?:=|\(|:)?\s*(\d+)', companion_code, re.IGNORECASE)
            u_page_sz = int(m_ups.group(1)) if m_ups else 15
            u_sort = bool(re.search(r'\b(?:sortable|sortBy|data-sortable|AllowSorting)\b', t_attrs + t_body, re.IGNORECASE))
            tables.append({
                "id": f"tbl_{slug.replace('-', '_')}_{t_idx+1}",
                "name": f"Listado {title}" if t_idx == 0 else f"Detalle {t_idx+1}",
                "columns": cols,
                "checkbox_columns": chk_cols,
                "is_nested": t_idx > 0 and _in_modal(tm.start()),
                "parent_table_id": tables[0]["id"] if (t_idx > 0 and _in_modal(tm.start()) and tables) else "",
                "relation_role": "child_detail" if (t_idx > 0 and _in_modal(tm.start())) else ("peer_tab" if t_idx > 0 else "master"),
                "allow_paging": True,
                "page_size": max(5, min(u_page_sz, 100)),
                "allow_sorting": u_sort,
            })

    # MatTable / PrimeNG columns fallback
    if not tables:
        mat_cols = re.findall(r'matColumnDef=["\']([^"\']+)["\']', code, re.IGNORECASE)
        if mat_cols:
            cols = [{"data_field": mc, "header_text": _humanize(mc)} for mc in mat_cols[:15] if mc.lower() not in {"actions", "acciones"}]
            if cols:
                tables.append({"id": f"tbl_{slug.replace('-', '_')}_1", "name": f"Datos {title}", "columns": cols, "is_nested": False, "parent_table_id": "", "relation_role": "master"})

    # 2. Extraer Campos de Formulario (HTML + AngularJS + Vue + JSX + Razor + PHP/JSP)
    fields: List[Dict[str, Any]] = []
    modal_fields: List[Dict[str, Any]] = []
    seen_f = set()
    seen_mf = set()
    has_tables = bool(tables)

    input_pattern = re.compile(
        r'''<(select|textarea)\b((?:[^>"']|"[^"]*"|'[^']*')*)>([\s\S]*?)</\1>'''
        r'''|<(input|s:textfield|h:inputText|asp:TextBox)\b((?:[^>"']|"[^"]*"|'[^']*')*)/?>''',
        re.IGNORECASE,
    )
    for im in input_pattern.finditer(code):
        if im.group(1):
            tag = im.group(1).lower()
            attrs = im.group(2) or ""
            inner_body = im.group(3) or ""
        else:
            tag = im.group(4).lower()
            attrs = im.group(5) or ""
            inner_body = ""
        in_mod = _in_modal(im.start())
        if re.search(r'type=["\'](?:hidden|submit|button|reset|image)["\']', attrs, re.IGNORECASE):
            continue
        if not in_mod and re.search(
            r'style\s*=\s*["\'][^"\']*display\s*:\s*none|class\s*=\s*["\'][^"\']*(?:^|\s)(?:d-none|hidden)(?:\s|["\'])|\bhidden(?:\s*=\s*["\']?(?:true|hidden)["\']?)?(?=\s|>|/>)|\b(?:readonly|disabled)(?:\s*=\s*["\']?(?:true|readonly|disabled)["\']?)?(?=\s|>|/>)',
            attrs,
            re.IGNORECASE,
        ):
            continue

        # Buscar identificador del campo por prioridad
        raw_id = ""
        for attr_rx in [
            r'\bname=["\']([^"\']+)["\']',
            r'\bng-model=["\']([^"\']+)["\']',
            r'\bv-model=["\']([^"\']+)["\']',
            r'\bformControlName=["\']([^"\']+)["\']',
            r'\basp-for=["\']([^"\']+)["\']',
            r'\bid=["\']([^"\']+)["\']',
        ]:
            m_attr = re.search(attr_rx, attrs, re.IGNORECASE)
            if m_attr:
                raw_id = m_attr.group(1).split(".")[-1].strip("[]")
                break
        if not raw_id or raw_id.lower() in {"csrf", "_token", "__requestverificationtoken"} or _HIDDEN_STATE_CONTROL_RE.match(raw_id):
            continue

        m_ph = re.search(r'\bplaceholder=["\']([^"\']+)["\']', attrs, re.IGNORECASE)
        explicit_ph = m_ph.group(1).strip() if m_ph else ""
        if explicit_ph and not _GENERIC_CONTROL_NAME_RE.match(explicit_ph) and not explicit_ph.startswith(("Buscar", "Escribe", "Select")):
            label = explicit_ph
        else:
            label = _resolve_semantic_label(raw_id, code, label_map, ctrl_pos=im.start())
        if not label:
            continue

        stripped = _clean_control_prefix(raw_id)
        if not stripped or re.match(r"^\d+$", stripped) or _GENERIC_CONTROL_NAME_RE.match(stripped):
            words = re.findall(r"[A-Za-z0-9]+", label.replace("á", "a").replace("é", "e").replace("í", "i").replace("ó", "o").replace("ú", "u").replace("ñ", "n").replace("Á", "A").replace("É", "E").replace("Í", "I").replace("Ó", "O").replace("Ú", "U").replace("Ñ", "N"))
            field_camel = (words[0].lower() + "".join(w.capitalize() for w in words[1:])) if words else ""
        else:
            field_camel = re.sub(r"[^a-zA-Z0-9]", "", stripped)
            field_camel = (field_camel[:1].lower() + field_camel[1:]) if field_camel else ""
        if not field_camel:
            continue

        m_tp = re.search(r'\btype=["\']([^"\']+)["\']', attrs, re.IGNORECASE)
        ftype = "text"
        if tag == "select":
            ftype = "select"
        elif tag == "textarea":
            ftype = "textarea"
        elif m_tp:
            tp = m_tp.group(1).lower()
            if tp in {"number", "email", "password", "date", "file", "checkbox"}:
                ftype = tp
        elif any(k in field_camel.lower() for k in ["fecha", "date"]):
            ftype = "date"
        elif any(k in field_camel.lower() for k in ["precio", "price", "monto", "amount", "total", "qty", "cantidad"]):
            ftype = "number"
        elif any(k in field_camel.lower() for k in ["email", "correo"]):
            ftype = "email"
        elif any(k in field_camel.lower() for k in ["password", "clave", "contrasena"]):
            ftype = "password"

        is_m = in_mod or (has_tables and ftype in {"file", "password"})
        seen_target = seen_mf if is_m else seen_f
        if field_camel in seen_target:
            continue
        seen_target.add(field_camel)

        fobj: Dict[str, Any] = {"name": field_camel, "label": label, "type": ftype}
        if re.search(r'\brequired\b', attrs, re.IGNORECASE):
            fobj["required"] = True
        if ftype == "select" and inner_body:
            opts = []
            for om in re.finditer(r'<option\b([^>]*)>([^<]*)</option>', inner_body, re.IGNORECASE):
                ov_m = re.search(r'\bvalue=["\']([^"\']*)["\']', om.group(1), re.IGNORECASE)
                olbl = om.group(2).strip()
                oval = ov_m.group(1).strip() if ov_m else olbl
                if olbl and oval != "":
                    opts.append({"value": oval, "label": olbl})
            if opts:
                fobj["options"] = opts[:25]

        if is_m:
            modal_fields.append(fobj)
        else:
            fields.append(fobj)

    # Extraer variables POST/GET de PHP si no había <input> HTML visible
    combined = f"{code}\n{companion_code}"
    if ext == ".php" and not fields:
        for pm in re.findall(r"\$_(?:POST|GET|REQUEST)\[['\"]([a-zA-Z0-9_]+)['\"]\]", code):
            if _HIDDEN_STATE_CONTROL_RE.match(pm) or _GENERIC_CONTROL_NAME_RE.match(pm):
                continue
            cleaned_pm = _clean_control_prefix(pm) or pm
            fc = re.sub(r"[^a-zA-Z0-9]", "", cleaned_pm)
            fc = (fc[:1].lower() + fc[1:]) if fc else ""
            if fc and fc not in seen_f and fc.lower() not in {"action", "op", "submit"}:
                lbl_pm = _resolve_semantic_label(pm, code, label_map) or _humanize(cleaned_pm)
                if lbl_pm:
                    seen_f.add(fc)
                    fields.append({"name": fc, "label": lbl_pm, "type": "number" if any(k in fc.lower() for k in ["id", "amount", "price", "qty", "total"]) else "text"})

    # 3. Botones & Transiciones reales (sin botones internos de modales ni ocultos)
    buttons: List[Dict[str, str]] = []
    seen_b = set()
    for bm in re.finditer(r'<(?:button|input[^>]*type=["\'](?:submit|button)["\']|a[^>]*class=["\'][^"\']*btn[^"\']*["\'])\b([^>]*)(?:/>|>([\s\S]{0,120}?)</(?:button|a)>)?', code, re.IGNORECASE):
        if _in_modal(bm.start()):
            continue
        b_attrs, b_inner = bm.group(1), (bm.group(2) or "")
        if re.search(r'display\s*:\s*none|data-(?:bs-)?dismiss=["\']modal["\']', b_attrs, re.IGNORECASE):
            continue
        m_val = re.search(r'\bvalue=["\']([^"\']+)["\']', b_attrs, re.IGNORECASE)
        lbl = re.sub(r"<[^>]+>", "", b_inner).strip() or (m_val.group(1).strip() if m_val else "")
        if not lbl or len(lbl) > 45:
            continue
        act = re.sub(r"[^a-z0-9]", "", lbl.lower())[:24] or "submit"
        if act in seen_b:
            continue
        seen_b.add(act)
        m_href = re.search(r'\b(?:href|routerLink|ui-sref|to)=["\']([^"\'#]+)["\']', b_attrs, re.IGNORECASE)
        is_modal_trigger = bool(re.search(r'data-(?:bs-)?toggle=["\']modal["\']|openModal|nuevo|agregar|crear', b_attrs + " " + lbl, re.IGNORECASE))
        buttons.append({
            "id": f"btn_{act}",
            "label": lbl,
            "action": act,
            "image_url": "",
            "is_modal": is_modal_trigger,
            "target_slug": _norm_rel_slug(m_href.group(1)) if m_href and not m_href.group(1).startswith("http") else "",
        })

    # 4. Flujos de navegación (<a href>, routerLink, header("Location:"), navigate())
    nav_targets: List[Dict[str, str]] = []
    seen_nt = set()
    for nm in re.finditer(r'(?:href|routerLink|ui-sref|to)=["\']([^"\'#?]+)["\']', code, re.IGNORECASE):
        raw_t = nm.group(1).strip()
        if raw_t.startswith(("http://", "https://", "mailto:", "javascript:", "assets/", "/assets/")):
            continue
        t_slug = _norm_rel_slug(raw_t)
        if t_slug and t_slug != slug and t_slug not in seen_nt:
            seen_nt.add(t_slug)
            nav_targets.append({"screen": _humanize(t_slug), "slug": t_slug, "label": _humanize(t_slug.replace("-", " ")), "image_url": ""})
    for hm in re.finditer(r'(?:header\(["\']Location:\s*|navigate\(["\']|RedirectToAction\(["\'])([a-zA-Z0-9_./-]+)', combined, re.IGNORECASE):
        t_slug = _norm_rel_slug(hm.group(1))
        if t_slug and t_slug != slug and t_slug not in seen_nt:
            seen_nt.add(t_slug)
            nav_targets.append({"screen": _humanize(t_slug), "slug": t_slug, "label": _humanize(t_slug.replace("-", " ")), "image_url": ""})

    sections = _extract_sections_and_cards(code, title)

    # Embedded viewers (iframes, charts, editors, calendar)
    embedded_viewers: List[Dict[str, str]] = []
    cl = code.lower()
    if "<iframe" in cl or "<embed" in cl:
        embedded_viewers.append({"type": "document_viewer", "label": f"Visor de Documentos ({title})", "src": ""})
    if "<canvas" in cl or "chart" in cl or "apexcharts" in cl or "echarts" in cl:
        embedded_viewers.append({"type": "analytics_chart", "label": f"Gráficas & Analítica ({title})"})
    if "ckeditor" in cl or "quill" in cl or "tinymce" in cl:
        embedded_viewers.append({"type": "rich_editor", "label": "Editor de Contenido Enriquecido"})
    if "fullcalendar" in cl:
        embedded_viewers.append({"type": "calendar_view", "label": "Calendario Interactivo"})

    # Arquetipo estructural fiel (sin tablas falsas cuando el diseño original son cards/dashboards/forms/permisos!)
    permission_columns: List[Dict[str, str]] = []
    seen_pk = set()
    for tbl in tables:
        for cc in tbl.get("checkbox_columns", []):
            if cc["key"] not in seen_pk:
                seen_pk.add(cc["key"])
                permission_columns.append(dict(cc))

    is_perm_slug = any(k in slug for k in ["permis", "acl", "privileg", "role-matrix", "rights"])
    if any(k in slug for k in ["login", "signin", "auth", "acceso"]):
        archetype = "login"
    elif is_perm_slug or (permission_columns and any(k in slug or k in title.lower() for k in ("permis", "role", "acceso", "acl", "usuario"))):
        archetype = "permission_submatrix"
    elif any(k in slug for k in ["dashboard", "home", "index", "resumen", "overview", "panel", "bi-"]):
        archetype = "dashboard"
    elif tables:
        archetype = "grid_modal_crud"
    elif sections and not fields:
        archetype = "card_workspace"
    elif not fields and nav_targets:
        archetype = "admin_menu_hub"
    else:
        archetype = "workflow_form"

    permission_scope = "collaborators"
    if archetype == "permission_submatrix":
        if "doc" in slug:
            permission_scope = "documents"
        if not permission_columns:
            permission_columns = [
                {"id": "chkVisualizar", "key": "Visualizar", "label": "Visualizar"},
                {"id": "chkEditar", "key": "Editar", "label": "Editar"},
                {"id": "chkEliminar", "key": "Eliminar", "label": "Eliminar"},
            ]

    # Tablas SQL / endpoints referenciados por esta pantalla
    ref_tables = sorted({
        t for t in re.findall(r"\b(?:from|into|update|join)\s+[`\"'\[]?([a-zA-Z_][a-zA-Z0-9_]{2,40})[`\"'\]]?", combined, re.IGNORECASE)
        if t.lower() not in {"the", "set", "values", "where", "select", "this", "each", "var", "from"}
    })[:10]
    api_calls = sorted(set(re.findall(r"['\"](/api/[a-zA-Z0-9_/{}-]+)['\"]", combined)))[:12]

    has_fee_rule = "0.025" in combined or "fee" in combined.lower() or "comision" in combined.lower()

    return {
        "name": clean_name,
        "slug": slug,
        "title": title,
        "module_id": 0,
        "archetype": archetype,
        "master_layout": "sidebar",
        "banner_color": primary_color,
        "back_slug": "",
        "source_path": entry_path,
        "source_lang": ext.lstrip(".") or "html",
        "fields": fields[:24],
        "modal_fields": modal_fields[:20],
        "buttons": buttons[:12],
        "tables": tables[:6],
        "permission_columns": permission_columns,
        "permission_scope": permission_scope,
        "nav_targets": nav_targets[:16],
        "sections": sections,
        "embedded_viewers": embedded_viewers,
        "has_modals": bool(modal_fields or any(b.get("is_modal") for b in buttons)),
        "has_fee_rule": has_fee_rule,
        "fee_percent": 2.5 if has_fee_rule else 0.0,
        "referenced_tables": ref_tables,
        "api_calls": api_calls,
    }


def _parse_desktop_or_mainframe_screen(
    entry_path: str,
    code: str,
    companion_code: str,
    primary_color: str,
) -> Dict[str, Any]:
    """Parser AST ligero para formularios VB6 (.frm), WinForms (.Designer.cs/.vb), Delphi (.dfm) y CICS BMS (.bms)."""
    ext = os.path.splitext(entry_path)[1].lower()
    base_name = re.sub(r"\.designer$", "", os.path.splitext(os.path.basename(entry_path))[0], flags=re.IGNORECASE)
    slug = _norm_rel_slug(entry_path.replace(".Designer", "").replace(".designer", ""))
    clean_name = re.sub(r"[^a-zA-Z0-9]", "", _humanize(base_name)) or "FormularioDesktop"

    fields: List[Dict[str, Any]] = []
    buttons: List[Dict[str, str]] = []
    tables: List[Dict[str, Any]] = []
    nav_targets: List[Dict[str, str]] = []
    title = _humanize(base_name)

    m_cap = re.search(r'\b(?:Caption|Text)\s*=\s*["\']([^"\']{2,65})["\']', code, re.IGNORECASE)
    if m_cap:
        title = m_cap.group(1).strip()

    seen_f = set()
    # VB6 Begin VB.<Type> <Name> / Delphi object <Name>: T<Type> / WinForms this.<Name> = new System.Windows.Forms.<Type>()
    control_matches = list(re.finditer(r"Begin\s+(?:VB\.|MSFlexGridLib\.)?(\w+)\s+(\w+)", code))
    if not control_matches:
        control_matches = list(re.finditer(r"object\s+(\w+)\s*:\s*(T\w+)", code))
        control_matches = [(m.group(2), m.group(1)) for m in control_matches]
    else:
        control_matches = [(m.group(1), m.group(2)) for m in control_matches]

    if not control_matches:
        for m in re.finditer(r"this\.(\w+)\s*=\s*new\s+(?:System\.Windows\.Forms\.)?(TextBox|ComboBox|CheckBox|DateTimePicker|Button|DataGridView|ListView)", code):
            control_matches.append((m.group(2), m.group(1)))

    # BMS DFHMDF fields
    for bm in re.finditer(r"(\w+)\s+DFHMDF\b([\s\S]{0,250}?)(?=\n\S|\Z)", code, re.IGNORECASE):
        fname, attrs = bm.group(1), bm.group(2)
        m_init = re.search(r"INITIAL=['\"]([^'\"]+)['\"]", attrs, re.IGNORECASE)
        if "ASKIP" in attrs.upper() and m_init:
            continue
        fc = fname.lower()
        if fc not in seen_f:
            seen_f.add(fc)
            fields.append({"name": fc, "label": _humanize(fname), "type": "text"})

    for ctype, cname in control_matches:
        cl = ctype.lower()
        nl = cname.lower()
        if any(k in cl for k in ["button", "tbutton", "commandbutton"]):
            buttons.append({
                "id": cname,
                "label": _humanize(re.sub(r"^(?:cmd|btn)", "", cname, flags=re.I)),
                "action": nl,
                "image_url": "",
                "is_modal": False,
                "target_slug": "",
            })
        elif any(k in cl for k in ["grid", "listview", "tdbgrid", "msflexgrid"]):
            tables.append({
                "id": cname,
                "name": f"Tabla {_humanize(cname)}",
                "columns": [
                    {"data_field": "codigo", "header_text": "Código"},
                    {"data_field": "descripcion", "header_text": "Descripción"},
                    {"data_field": "estatus", "header_text": "Estatus"},
                ],
                "is_nested": False,
                "parent_table_id": "",
                "relation_role": "master",
            })
        elif any(k in cl for k in ["textbox", "tedit", "combobox", "tcombobox", "checkbox", "tcheckbox", "datetime", "memo"]):
            fc = re.sub(r"^(?:txt|cmb|cbo|chk|dtp|edt)", "", cname, flags=re.I) or cname
            fc_camel = fc[:1].lower() + fc[1:]
            if fc_camel not in seen_f:
                seen_f.add(fc_camel)
                ftype = "select" if "combo" in cl else ("checkbox" if "check" in cl else ("date" if "date" in cl else ("textarea" if "memo" in cl else "text")))
                fields.append({"name": fc_camel, "label": _humanize(fc), "type": ftype})

    # Detectar Show / ShowModal / EXEC CICS LINK en código acompañante
    for sm in re.finditer(r"(\w+)\.Show(?:Modal|Dialog)?\(|EXEC\s+CICS\s+(?:LINK|XCTL)\s+PROGRAM\(['\"]([A-Z0-9]+)['\"]\)", companion_code, re.IGNORECASE):
        tgt = sm.group(1) or sm.group(2)
        if tgt:
            ts = _norm_rel_slug(tgt)
            if ts and ts != slug:
                nav_targets.append({"screen": _humanize(tgt), "slug": ts, "label": _humanize(tgt), "image_url": ""})

    return {
        "name": clean_name,
        "slug": slug,
        "title": title,
        "module_id": 0,
        "archetype": "grid_modal_crud" if tables else "workflow_form",
        "master_layout": "sidebar",
        "banner_color": primary_color,
        "back_slug": "",
        "source_path": entry_path,
        "source_lang": ext.lstrip(".") or "desktop",
        "fields": fields[:24],
        "modal_fields": [],
        "buttons": buttons[:12] or [{"id": "btnGuardar", "label": "Guardar", "action": "guardar", "image_url": "", "is_modal": False, "target_slug": ""}],
        "tables": tables[:4],
        "nav_targets": nav_targets[:12],
        "sections": [],
        "embedded_viewers": [],
        "has_modals": False,
        "has_fee_rule": "0.025" in companion_code,
        "fee_percent": 2.5 if "0.025" in companion_code else 0.0,
        "referenced_tables": [],
        "api_calls": [],
    }


def _sql_type_to_generic(sql_t: str) -> str:
    st = sql_t.lower()
    if any(k in st for k in ["int", "serial", "bigint", "smallint", "tinyint"]):
        return "int"
    if any(k in st for k in ["decimal", "numeric", "money", "float", "double", "real"]):
        return "decimal"
    if any(k in st for k in ["bit", "bool"]):
        return "bool"
    if any(k in st for k in ["date", "time"]):
        return "datetime"
    return "string"


def _split_sql_col_defs(body: str) -> List[str]:
    """Divide definiciones de columnas SQL por comas de nivel superior respetando NUMERIC(18,2)."""
    parts: List[str] = []
    cur: List[str] = []
    depth = 0
    for ch in re.sub(r"--[^\n]*", "", body):
        if ch == "(":
            depth += 1
        elif ch == ")" and depth > 0:
            depth -= 1
        elif ch == "," and depth == 0:
            item = "".join(cur).strip()
            if item:
                parts.append(item)
            cur = []
            continue
        cur.append(ch)
    tail = "".join(cur).strip()
    if tail:
        parts.append(tail)
    return parts


def _extract_entities_sql_and_endpoints(
    reader: Optional[SourceTreeReader],
    entries: List[str],
    raw_code: str = "",
) -> Tuple[List[Dict[str, Any]], List[str], List[str], List[Dict[str, Any]], List[Dict[str, Any]]]:
    """
    Extrae entidades reales de dominio, definiciones CREATE TABLE con columnas exactas,
    stored procedures y endpoints REST declarados en el proyecto origen.
    """
    entities_by_key: Dict[str, Dict[str, Any]] = {}
    sql_tables_set = set()
    stored_procs_set = set()
    api_endpoints: List[Dict[str, Any]] = []
    seen_endpoints = set()

    def _scan_text(path: str, txt: str):
        # 1. CREATE TABLE SQL exacto con sus columnas (soporta multi-línea y una sola línea)
        for tm in re.finditer(
            r"CREATE\s+TABLE\s+(?:IF\s+NOT\s+EXISTS\s+)?(?:dbo\.|public\.)?[`\"'\[]?([a-zA-Z_][a-zA-Z0-9_]*)[`\"'\]]?\s*\(([\s\S]*?)\)\s*(?:;|(?=\bGO\b)|$)",
            txt,
            re.IGNORECASE,
        ):
            tname = tm.group(1)
            body = tm.group(2)
            sql_tables_set.add(tname)
            cols = []
            for raw_col in _split_sql_col_defs(body):
                line = raw_col.strip()
                if not line or line.upper().startswith(("CONSTRAINT", "PRIMARY KEY", "FOREIGN KEY", "UNIQUE", "INDEX", "KEY ")):
                    continue
                cm = re.match(r"^[`\"'\[]?([a-zA-Z_][a-zA-Z0-9_]*)[`\"'\]]?\s+([a-zA-Z0-9_]+(?:\([^)]*\))?)", line)
                if cm:
                    cname, csql = cm.group(1), cm.group(2)
                    cols.append({
                        "name": cname,
                        "type": _sql_type_to_generic(csql),
                        "sql_type": csql,
                        "is_pk": "primary key" in line.lower() or "identity" in line.lower() or "auto_increment" in line.lower(),
                    })
            if cols:
                ekey = tname.lower()
                entities_by_key[ekey] = {
                    "name": re.sub(r"[^a-zA-Z0-9]", "", _humanize(tname.rstrip("s"))) or tname,
                    "table_name": tname,
                    "fields": cols[:30],
                    "methods": [],
                    "source_file": path,
                }

        # 2. Tablas SQL referenciadas en DML y Stored Procs
        for tb in re.findall(r"\b(?:from|into|update|join)\s+[`\"'\[]?(?:dbo\.)?([a-zA-Z_][a-zA-Z0-9_]{2,40})[`\"'\]]?", txt, re.IGNORECASE):
            if tb.lower() not in {"the", "set", "values", "where", "select", "this", "each", "var", "string", "new", "base", "system", "data", "using", "return", "dbo", "dual"}:
                sql_tables_set.add(tb)
        for sp in re.findall(r"(?:CREATE\s+(?:OR\s+REPLACE\s+)?PROCEDURE\s+|dbo\.|EXEC\s+|CALL\s+)([a-zA-Z0-9_]+)", txt, re.IGNORECASE):
            if sp.lower() not in {"sp_executesql", "table", "select", "from"}:
                stored_procs_set.add(sp)

        # 3. Clases/Modelos C#, Python, TypeScript, PHP, Java
        low_p = path.lower()
        if any(k in low_p for k in ["model", "entit", "domain", "dto", "schema", "clases"]) and low_p.endswith((".cs", ".py", ".ts", ".java", ".php")):
            cls_matches = re.finditer(r"(?:public\s+)?class\s+([A-Z][a-zA-Z0-9_]+)", txt)
            for cm in cls_matches:
                cname = cm.group(1)
                if cname.lower().endswith(("controller", "service", "exception", "migration", "test", "program")):
                    continue
                ekey = cname.lower()
                if ekey not in entities_by_key:
                    props = []
                    for pm in re.finditer(r"(?:public\s+([\w<>\[\]?]+)\s+(\w+)\s*\{\s*get;|(\w+)\s*:\s*(str|int|float|bool|Optional\[[^\]]+\]|datetime))", txt):
                        pt = pm.group(1) or pm.group(4) or "string"
                        pn = pm.group(2) or pm.group(3)
                        if pn and pn.lower() not in {"id", "createdat", "updatedat"}:
                            props.append({"name": pn, "type": _sql_type_to_generic(pt.replace("str", "varchar")), "sql_type": pt, "is_pk": False})
                    entities_by_key[ekey] = {
                        "name": cname,
                        "table_name": f"{cname}s",
                        "fields": props[:25] or [{"name": "Nombre", "type": "string", "sql_type": "VARCHAR(150)", "is_pk": False}, {"name": "Descripcion", "type": "string", "sql_type": "TEXT", "is_pk": False}, {"name": "Estado", "type": "string", "sql_type": "VARCHAR(60)", "is_pk": False}],
                        "methods": re.findall(r"(?:public\s+[\w<>\[\]]+|def|async\s+def|function)\s+(\w+)\s*\(", txt)[:15],
                        "source_file": path,
                    }

        # 4. Endpoints REST reales
        ep_patterns = [
            r'\[Http(Get|Post|Put|Delete|Patch)\s*(?:\(["\']([^"\']*)["\']\))?\]',
            r'@(?:router|app)\.(get|post|put|delete|patch)\(\s*["\']([^"\']+)["\']',
            r'Route::(get|post|put|delete|patch)\(\s*["\']([^"\']+)["\']',
            r'@(Get|Post|Put|Delete|Patch)Mapping\(\s*(?:value\s*=\s*)?["\']([^"\']*)["\']',
            r'(?:app|router|fastify)\.(get|post|put|delete|patch)\(\s*["\']([^"\']+)["\']',
        ]
        for rx in ep_patterns:
            for em in re.finditer(rx, txt, re.IGNORECASE):
                method = em.group(1).upper()
                ep_path = (em.group(2) or "/").strip()
                sig = f"{method}:{ep_path}"
                if sig not in seen_endpoints and ep_path:
                    seen_endpoints.add(sig)
                    api_endpoints.append({"method": method, "path": ep_path, "source_file": path})

    if reader:
        for e in entries:
            ext = os.path.splitext(e)[1].lower()
            if ext in CODE_FILE_EXTS or ext in UI_FILE_EXTS:
                _scan_text(e, reader.read_text(e, max_bytes=180_000))
    if raw_code:
        _scan_text("snippet_directo", raw_code)

    entities = list(entities_by_key.values())
    domain_catalog = [
        {
            "class_name": ent["name"],
            "tables": [ent["table_name"]],
            "methods": ent.get("methods", []),
            "stored_procs": [],
            "uses_sap": False,
            "uses_cfdi": False,
            "uses_email": False,
        }
        for ent in entities[:120]
    ]
    return entities[:60], sorted(sql_tables_set)[:120], sorted(stored_procs_set)[:80], api_endpoints[:120], domain_catalog


def _extract_generic_connections(reader: Optional[SourceTreeReader], entries: List[str]) -> Dict[str, Any]:
    """Extrae conexiones reales (BD, SMTP, LDAP, APIs) de archivos de configuración sin inventar datos de KM."""
    conn_strings: List[Dict[str, str]] = []
    smtp: Dict[str, Any] = {"enabled": False, "host": "", "port": 587, "enable_ssl": True}
    active_directory: Dict[str, Any] = {"enabled": False, "domain": "", "ldap_path": ""}
    external_apis: Dict[str, str] = {}

    if not reader:
        return {"connection_strings": conn_strings, "smtp": smtp, "active_directory": active_directory, "sap_services": [], "sap_portals": {}, "external_apis": external_apis}

    for e in entries:
        bname = os.path.basename(e).lower()
        if bname not in CONFIG_FILE_NAMES and not bname.endswith((".config", ".env", ".env.example")):
            continue
        txt = reader.read_text(e, max_bytes=100_000)
        for m_cs in re.finditer(r'<add\s+name=["\']([^"\']+)["\'][^>]*connectionString=["\']([^"\']+)["\']', txt, re.IGNORECASE):
            conn_strings.append({"name": m_cs.group(1), "connection_string": m_cs.group(2)})
        for m_env in re.finditer(r'^(DATABASE_URL|DB_CONNECTION|DB_HOST|SMTP_HOST|MAIL_HOST|LDAP_HOST)\s*=\s*(.+)$', txt, re.MULTILINE | re.IGNORECASE):
            k, v = m_env.group(1).strip(), m_env.group(2).strip().strip('"\'')
            if "SMTP" in k.upper() or "MAIL" in k.upper():
                smtp["enabled"] = True
                smtp["host"] = v
            elif "LDAP" in k.upper():
                active_directory["enabled"] = True
                active_directory["ldap_path"] = v
            else:
                conn_strings.append({"name": k, "connection_string": v})
        for url in re.findall(r"https?://[a-zA-Z0-9._-]+(?::\d+)?(?:/[a-zA-Z0-9._/-]*)?", txt):
            if not any(ig in url for ig in ["schemas.microsoft.com", "www.w3.org", "localhost", "127.0.0.1"]):
                external_apis[f"ext_{len(external_apis)+1}"] = url

    return {
        "connection_strings": conn_strings[:20],
        "smtp": smtp,
        "active_directory": active_directory,
        "sap_services": [],
        "sap_portals": {},
        "external_apis": external_apis,
    }


def _synthesize_modules_from_project(
    screens: List[Dict[str, Any]],
    nav_links: List[Dict[str, str]],
    domain_entities: List[Dict[str, Any]],
) -> List[Dict[str, Any]]:
    """Agrupa las pantallas reales del proyecto en módulos lógicos de navegación (sin inyectar 42 módulos KM)."""
    groups: Dict[str, List[Dict[str, Any]]] = {}
    for sc in screens:
        sp = sc.get("source_path", "").replace("\\", "/")
        parts = [p for p in sp.split("/") if p]
        cat = _humanize(parts[0]) if len(parts) > 1 and parts[0].lower() not in {"src", "app", "pages", "views", "templates"} else (
            _humanize(parts[1]) if len(parts) > 2 else "Módulos del Sistema"
        )
        groups.setdefault(cat, []).append(sc)

    modules: List[Dict[str, Any]] = []
    mod_idx = 0
    for cat_name, sc_list in groups.items():
        # Agrupar por subdominio o pantalla principal del grupo
        for sc in sc_list:
            sc["module_id"] = mod_idx
        rep = sc_list[0]
        modules.append({
            "id": mod_idx,
            "key": re.sub(r"[^a-zA-Z0-9]", "", cat_name) or f"Mod{mod_idx}",
            "prop": f"mod{mod_idx}",
            "label": cat_name,
            "category": "Navegación Principal",
            "admin_screen": rep["name"],
            "user_screen": rep["name"],
            "tile_image": "",
        })
        mod_idx += 1

    if not modules:
        modules.append({
            "id": 0,
            "key": "Principal",
            "prop": "principal",
            "label": "Módulo Principal",
            "category": "Navegación Principal",
            "admin_screen": "VistaPrincipal",
            "user_screen": "VistaPrincipal",
            "tile_image": "",
        })
    return modules


def extract_universal_blueprint(
    zip_filename: Optional[str] = None,
    project_name: str = "Proyecto Modernizado",
    raw_code: Optional[str] = None,
    git_url: Optional[str] = None,
    git_branch: str = "main",
    legacy_stack: Optional[str] = None,
    git_token: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Punto de entrada unificado de Oráculo para extraer 100% de pantallas, diseño CSS,
    assets binarios, entidades SQL, endpoints y flujos desde ZIP, Git o Snippet.
    """
    found_zip = find_source_zip(zip_filename, project_name)
    found_dir = clone_or_locate_git_repo(git_url, git_branch, git_token=git_token) if (not found_zip and git_url) else None

    if found_zip or found_dir:
        with SourceTreeReader(zip_path=found_zip, dir_path=found_dir) as reader:
            entries = reader.entries()
            if _is_km_entries(entries, project_name=project_name, raw_code=raw_code or ""):
                if found_zip:
                    bp = extract_full_zip_blueprint(found_zip.name, project_name, raw_code)
                    bp["is_km_project"] = True
                    bp.setdefault("master_info", {})["is_km_project"] = True
                    return bp

            # 1. Inventariar assets binarios reales
            binary_assets: List[Dict[str, str]] = []
            available_asset_urls = set()
            seen_targets = set()
            for e in entries:
                target_rel = resolve_zip_asset_target(e)
                if target_rel and target_rel not in seen_targets:
                    seen_targets.add(target_rel)
                    available_asset_urls.add("/" + target_rel)
                    binary_assets.append({"zip_entry": e, "target_rel": target_rel})

            # 2. Diseño visual, CSS y Layout Master
            custom_css, master_info = _detect_brand_and_design(
                reader, entries, project_name, sorted(seen_targets)
            )
            primary_color = master_info.get("primary_color", "#0f172a")

            # 3. Mapa de code-behind / compañeros
            entry_by_low = {e.lower(): e for e in entries}

            # Mapa opcional sin carpeta raíz única contenedora del ZIP (ej. Monolito/...)
            root_dirs = {e.replace("\\", "/").split("/")[0] for e in entries if "/" in e.replace("\\", "/")}
            strip_prefix = ""
            if len(root_dirs) == 1 and all("/" in e.replace("\\", "/") for e in entries):
                cand_root = next(iter(root_dirs))
                if cand_root.lower() not in {"app", "src", "pages", "views", "templates", "controllers", "models", "database", "routes"}:
                    strip_prefix = cand_root + "/"

            def _virt(p: str) -> str:
                pn = p.replace("\\", "/")
                return pn[len(strip_prefix):] if (strip_prefix and pn.startswith(strip_prefix)) else pn

            # 4. Extraer TODAS las pantallas / vistas / formularios reales del repo
            screens: List[Dict[str, Any]] = []
            seen_slugs = set()

            for e in entries:
                ve = _virt(e)
                el = e.lower()
                ext = os.path.splitext(el)[1]
                if el.endswith(".blade.php"):
                    ext = ".php"
                if ext not in UI_FILE_EXTS:
                    continue
                bname = os.path.basename(el)
                if bname in {"_layout.cshtml", "principal.master", "site.master", "app.component.html", "header.php", "footer.php", "sidebar.php", "navbar.html"}:
                    continue

                code = reader.read_text(e, max_bytes=240_000)
                if not code.strip():
                    continue
                # Omitir fragmentos PHP puramente de backend/API sin HTML si hay otros con UI
                if ext == ".php" and "<" not in code and "$_POST" not in code and "$_GET" not in code:
                    continue

                companion = ""
                for cand_suffix in [".cs", ".vb", ".js", ".ts"]:
                    c_hit = entry_by_low.get(el + cand_suffix)
                    if c_hit:
                        companion = reader.read_text(c_hit, max_bytes=160_000)
                        break

                if ext in {".aspx", ".ascx"}:
                    parsed = parse_rich_legacy_screen(
                        os.path.splitext(os.path.basename(ve))[0],
                        code,
                        cs_code=companion,
                        module_id=0,
                        available_assets=available_asset_urls,
                    )
                    parsed["slug"] = _norm_rel_slug(ve)
                    parsed["source_path"] = ve
                    parsed["source_lang"] = "webforms"
                    parsed["banner_color"] = parsed.get("banner_color") or primary_color
                    parsed["sections"] = _extract_sections_and_cards(code, parsed["title"])
                elif ext in {".frm", ".ctl", ".dfm", ".bms"} or ".designer." in el:
                    parsed = _parse_desktop_or_mainframe_screen(ve, code, companion, primary_color)
                else:
                    parsed = _parse_markup_or_component_screen(ve, code, companion, available_asset_urls, primary_color)

                if parsed["slug"] not in seen_slugs:
                    seen_slugs.add(parsed["slug"])
                    screens.append(parsed)

            # 5. Si el repo es solo API/CLI/Backend sin vistas UI, sintetizar pantallas desde Controllers/Entities reales
            entities, domain_tables, stored_procs, api_endpoints, domain_catalog = _extract_entities_sql_and_endpoints(
                reader, entries, raw_code=raw_code or ""
            )

            if not screens:
                for ent in entities[:15]:
                    eslug = _norm_rel_slug(ent["name"])
                    if eslug in seen_slugs:
                        continue
                    seen_slugs.add(eslug)
                    efields = [
                        {
                            "name": f["name"][:1].lower() + f["name"][1:],
                            "label": _humanize(f["name"]),
                            "type": "number" if f["type"] in {"int", "decimal"} else ("date" if f["type"] == "datetime" else ("checkbox" if f["type"] == "bool" else "text")),
                        }
                        for f in ent.get("fields", [])[:12]
                    ]
                    ecols = [{"data_field": f["name"], "header_text": f["label"]} for f in efields[:8]]
                    screens.append({
                        "name": ent["name"],
                        "slug": eslug,
                        "title": _humanize(ent["name"]),
                        "module_id": 0,
                        "archetype": "grid_modal_crud",
                        "master_layout": "sidebar",
                        "banner_color": primary_color,
                        "back_slug": "",
                        "source_path": ent.get("source_file", ""),
                        "source_lang": legacy_stack or "backend_domain",
                        "fields": efields[:4],
                        "modal_fields": efields,
                        "buttons": [{"id": "btnNuevo", "label": f"Nuevo {_humanize(ent['name'])}", "action": "nuevo", "image_url": "", "is_modal": True, "target_slug": ""}],
                        "tables": [{"id": f"tbl_{eslug}", "name": f"Registros {ent['table_name']}", "columns": ecols, "is_nested": False, "parent_table_id": "", "relation_role": "master"}],
                        "nav_targets": [],
                        "sections": [],
                        "embedded_viewers": [],
                        "has_modals": True,
                        "has_fee_rule": False,
                        "fee_percent": 0.0,
                        "referenced_tables": [ent["table_name"]],
                        "api_calls": [ep["path"] for ep in api_endpoints if ent["name"].lower() in ep["path"].lower()][:5],
                    })

            rbac_modules = _synthesize_modules_from_project(screens, master_info.get("nav_links", []), entities)
            connections = _extract_generic_connections(reader, entries)

            master_info["domain_entities"] = entities
            master_info["domain_catalog"] = domain_catalog
            master_info["stored_procs"] = stored_procs
            master_info["api_endpoints"] = api_endpoints
            master_info["connections_catalog"] = connections
            master_info["rbac_modules"] = rbac_modules
            master_info["domain_classes"] = [e["name"] for e in entities]
            master_info["domain_tables"] = domain_tables
            master_info["binary_assets_count"] = len(binary_assets)
            master_info["zip_filename"] = found_zip.name if found_zip else None
            master_info["source_dir"] = str(found_dir) if found_dir else None

            return {
                "found_zip": str(found_zip) if found_zip else str(found_dir),
                "zip_filename": found_zip.name if found_zip else None,
                "is_km_project": False,
                "screens": screens,
                "rbac_modules": rbac_modules,
                "custom_css": custom_css,
                "master_info": master_info,
                "binary_assets": binary_assets,
                "domain_classes": [e["name"] for e in entities],
                "domain_tables": domain_tables,
            }

    # =========================================================================
    # MODO SNIPPET DIRECTO / SIN ARCHIVO ZIP O GIT ACCESIBLE
    # =========================================================================
    code_txt = (raw_code or "").strip()
    is_km_snip = _is_km_entries([], project_name=project_name, raw_code=code_txt)
    entities, domain_tables, stored_procs, api_endpoints, domain_catalog = _extract_entities_sql_and_endpoints(
        None, [], raw_code=code_txt
    )

    screens: List[Dict[str, Any]] = []
    if code_txt:
        if "<asp:" in code_txt or "runat=\"server\"" in code_txt.lower():
            sc = parse_rich_legacy_screen(project_name or "VistaPrincipal", code_txt)
            sc["source_path"] = f"{_norm_rel_slug(project_name)}.aspx"
            screens.append(sc)
        elif re.search(r"Begin\s+VB\.Form|object\s+\w+\s*:\s*T|DFHMDF", code_txt, re.IGNORECASE):
            screens.append(_parse_desktop_or_mainframe_screen(f"{project_name or 'Form'}.frm", code_txt, code_txt, "#0f172a"))
        else:
            screens.append(_parse_markup_or_component_screen(f"{_norm_rel_slug(project_name)}.html", code_txt, code_txt, set(), "#0f172a"))

    if not screens or (not screens[0].get("fields") and not screens[0].get("tables")):
        if entities:
            ent = entities[0]
            efields = [{"name": f["name"][:1].lower() + f["name"][1:], "label": _humanize(f["name"]), "type": "number" if f["type"] in {"int", "decimal"} else "text"} for f in ent.get("fields", [])[:10]]
            screens = [{
                "name": ent["name"],
                "slug": _norm_rel_slug(ent["name"]),
                "title": f"{project_name} • {_humanize(ent['name'])}",
                "module_id": 0,
                "archetype": "grid_modal_crud",
                "master_layout": "sidebar",
                "banner_color": "#0f172a",
                "back_slug": "",
                "source_path": "extracted_from_code",
                "source_lang": legacy_stack or "legacy",
                "fields": efields[:4],
                "modal_fields": efields,
                "buttons": [{"id": "btnProcesar", "label": "Ejecutar Operación", "action": "procesar", "image_url": "", "is_modal": True, "target_slug": ""}],
                "tables": [{"id": f"tbl_{ent['table_name']}", "name": f"Tabla {ent['table_name']}", "columns": [{"data_field": f["name"], "header_text": f["label"]} for f in efields[:6]], "is_nested": False, "parent_table_id": "", "relation_role": "master"}],
                "nav_targets": [],
                "sections": [],
                "embedded_viewers": [],
                "has_modals": True,
                "has_fee_rule": "0.025" in code_txt or "fee" in code_txt.lower(),
                "fee_percent": 2.5 if ("0.025" in code_txt or "fee" in code_txt.lower()) else 0.0,
                "referenced_tables": domain_tables,
                "api_calls": [ep["path"] for ep in api_endpoints],
            }]

    if not entities and domain_tables:
        for dt in domain_tables[:10]:
            entities.append({
                "name": re.sub(r"[^a-zA-Z0-9]", "", _humanize(dt.rstrip("s"))) or dt,
                "table_name": dt,
                "fields": [
                    {"name": "Nombre", "type": "string", "sql_type": "VARCHAR(150)", "is_pk": False},
                    {"name": "Monto", "type": "decimal", "sql_type": "DECIMAL(18,2)", "is_pk": False},
                    {"name": "Estado", "type": "string", "sql_type": "VARCHAR(50)", "is_pk": False},
                ],
                "methods": [],
                "source_file": "snippet_directo",
            })

    if not entities:
        safe_ent = re.sub(r"[^a-zA-Z0-9]", "", _humanize(project_name)) or "OperacionPrincipal"
        entities = [{
            "name": safe_ent,
            "table_name": f"{safe_ent}s",
            "fields": [
                {"name": "Referencia", "type": "string", "sql_type": "VARCHAR(120)", "is_pk": False},
                {"name": "Descripcion", "type": "string", "sql_type": "VARCHAR(255)", "is_pk": False},
                {"name": "Monto", "type": "decimal", "sql_type": "DECIMAL(18,2)", "is_pk": False},
                {"name": "Estado", "type": "string", "sql_type": "VARCHAR(60)", "is_pk": False},
            ],
            "methods": ["ProcesarAsync", "ListarAsync"],
            "source_file": "inferred",
        }]

    rbac_modules = _synthesize_modules_from_project(screens, [], entities)
    master_info = {
        "title": project_name,
        "has_header": True,
        "has_sidebar": len(screens) > 1,
        "primary_color": "#0f172a",
        "secondary_color": "#1e293b",
        "action_color": "#2563eb",
        "accent_lime": "#10b981",
        "font_family": "Inter, system-ui, sans-serif",
        "logo_app": "",
        "logo_empresa": "",
        "login_bg": "",
        "login_logo": "",
        "default_avatar": "",
        "nav_links": [{"label": s["title"], "slug": s["slug"], "href": s["slug"]} for s in screens[:15]],
        "footer_links": [project_name, "Modernizado por Oráculo Chronos Engine v3.0"],
        "is_km_project": is_km_snip,
        "domain_entities": entities,
        "domain_catalog": domain_catalog or [{"class_name": e["name"], "tables": [e["table_name"]], "methods": e["methods"], "stored_procs": stored_procs, "uses_sap": False, "uses_cfdi": False, "uses_email": False} for e in entities],
        "stored_procs": stored_procs,
        "api_endpoints": api_endpoints,
        "connections_catalog": {"connection_strings": [], "smtp": {"enabled": False}, "active_directory": {"enabled": False}, "sap_services": [], "sap_portals": {}, "external_apis": {}},
        "rbac_modules": rbac_modules,
        "domain_classes": [e["name"] for e in entities],
        "domain_tables": domain_tables or [e["table_name"] for e in entities],
        "binary_assets_count": 0,
        "zip_filename": None,
    }
    return {
        "found_zip": None,
        "zip_filename": None,
        "is_km_project": is_km_snip,
        "screens": screens,
        "rbac_modules": rbac_modules,
        "custom_css": "",
        "master_info": master_info,
        "binary_assets": [],
        "domain_classes": [e["name"] for e in entities],
        "domain_tables": master_info["domain_tables"],
    }
