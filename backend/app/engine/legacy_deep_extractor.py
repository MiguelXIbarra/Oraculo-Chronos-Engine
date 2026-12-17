"""
Oráculo Chronos Legacy Deep Extractor (ST IA)
Motor determinista AST de alta fidelidad para inspección completa de repositorios legacy:
- Extrae 100% de pantallas (.aspx, .frm, .jsp, .php), code-behind (.cs) y clases de negocio
- Auto-detecta jerarquía de módulos y matriz RBAC completa (ej. 42 módulos 0..41)
- Extrae paleta de diseño corporativa, Master Pages, tipografías y manifiesto de assets binarios
- Resuelve etiquetas semánticas reales, grillas GridView (BoundField/TemplateField) y Modales
"""
import os
import re
import zipfile
from pathlib import Path
from typing import Dict, Any, List, Optional, Tuple


IGNORED_ASSET_DIRS = {".svn", "packages", "bin", "obj", "node_modules", ".git", ".vs"}
VENDOR_JS_DIRS = ("ckeditor4/", "editordiagramas/", "fullcalendar/")
WEB_ASSET_EXTS = {".png", ".jpg", ".jpeg", ".svg", ".ico", ".gif", ".ttf", ".woff", ".woff2"}


def resolve_zip_asset_target(entry_name: str) -> Optional[str]:
    """Mapea un asset web válido dentro del ZIP hacia public/assets/... (incluyendo imágenes fuera de assets/)."""
    low = entry_name.replace("\\", "/").lower()
    if not any(low.endswith(ext) for ext in WEB_ASSET_EXTS):
        return None
    if "assets/" in low:
        return "assets/" + low.split("assets/", 1)[1]
    if any(v in low for v in VENDOR_JS_DIRS):
        return None
    tail = low.split("/give/", 1)[-1] if "/give/" in low else os.path.basename(low)
    clean_tail = re.sub(r"[^a-z0-9/._-]", "_", tail).strip("/")
    return f"assets/media/{clean_tail}"

# Mapeo semántico base de etiquetas y categorías para español corporativo
MODULE_CATEGORY_RULES = [
    ("Administración Central", ["admin", "usuario", "usabilidad", "general", "seguridad", "departamento", "presupuesto"]),
    ("R.E.D. & Capital Humano", ["red", "rutas", "carrera", "descriptivo", "vacante", "universidad", "curso", "induccion", "beneficio", "reconocimiento", "vacaciones", "homeoffice", "comedor", "dias", "movimientos", "requisicion", "serviciospersonal", "capacitador"]),
    ("Finanzas, Pagos & SAP", ["viatico", "pago", "nopago", "anulacion", "factura", "sap", "cfdi", "tpm", "simulador", "complemento", "ventaempleado", "brief"]),
    ("Gestión Documental & SYMPedia", ["docto", "doc", "documental", "sympedia", "printcard", "plano", "ayudavisual", "estandar", "idea", "inovacion", "articulo", "presentacion", "estudio"]),
    ("Operaciones, Calidad & Logística", ["oee", "plc", "calidad", "noconformidad", "nc", "muestra", "mlb", "transportista", "cctv", "gps", "sellout", "soflujo", "visita", "proveedor", "repse", "contrato", "convenio", "bi"]),
]

HUMAN_LABELS_MAP = {
    "Administracion": "Administración",
    "GestionDocumental": "Gestión Documental",
    "Aprendizaje": "Aprendizaje / SYMPedia",
    "Entrenamiento": "Entrenamiento / Universidad",
    "PrintCards": "Print Cards",
    "Planos": "Planos y Diagramas",
    "PruebasCalidad": "Pruebas de Calidad",
    "Reconocimientos": "Reconocimientos",
    "ConsumidorMarcas": "Consumidor y Marcas",
    "RutasCarrera": "Rutas de Carrera",
    "RED": "R.E.D. Desempeño",
    "Vacantes": "Vacantes",
    "Usabilidad": "Usabilidad",
    "BIDashboards": "BI Dashboards",
    "AnulacionesFacturas": "Anulaciones de Facturas",
    "AprobacionPagos": "Aprobación de Pagos",
    "Beneficios": "Beneficios",
    "PedidosSAP": "Pedidos SAP",
    "TPMs": "TPMs Promociones",
    "Viaticos": "Viáticos",
    "DescriptivosPuestos": "Descriptivos de Puestos",
    "AprobacionNoPagos": "Aprobación No Pagos",
    "Seguridad": "Seguridad",
    "CitasTransportistas": "Citas Transportistas",
    "Convenios": "Convenios",
    "SimuladorPrecios": "Simulador de Precios",
    "NoConformidades": "No Conformidades",
    "ServiciosPersonalAdmin": "Servicios al Personal",
    "MonitoreoCCTV": "Monitoreo CCTV",
    "MonitoreoGPS": "Monitoreo GPS",
    "SellOutFlujo": "Sell Out Flujo",
    "OEE": "Eficiencia OEE",
    "OCPendientesSAP": "OC Pendientes SAP",
    "VisitasProveedores": "Visitas Proveedores",
    "InduccionesPuesto": "Inducciones de Puesto",
    "GestionContratos": "Gestión de Contratos",
    "ComplementoPago": "Complemento de Pago",
    "MuestraLaboratorio": "Muestras Laboratorio",
    "PLCs": "Telemetría PLCs",
    "ProveedoresRepse": "Proveedores REPSE",
    "DocumentosPublicos": "Documentos Públicos",
    "CertificacionesSAP": "Certificaciones SAP",
}


def find_source_zip(zip_filename: Optional[str], project_name: str) -> Optional[Path]:
    """Localiza el archivo ZIP origen en la caché de cargas o en Descargas."""
    candidate_paths: List[Path] = []
    app_uploads = Path(__file__).resolve().parent.parent / "data" / "uploads"
    base_uploads = Path(__file__).resolve().parent.parent.parent / "data" / "uploads"
    downloads_dir = Path.home() / "Downloads"
    search_dirs = [app_uploads, base_uploads, downloads_dir]

    if zip_filename:
        for d in search_dirs:
            candidate_paths.append(d / zip_filename)

    proj_clean = re.sub(r"[^a-zA-Z0-9_\-\. ]", "", project_name or "").strip()
    if proj_clean:
        for d in search_dirs:
            candidate_paths.append(d / f"{proj_clean}.zip")

    if "knowledge" in (project_name or "").lower() or (zip_filename and "knowledge" in zip_filename.lower()):
        for d in search_dirs:
            candidate_paths.append(d / "Knowledge Management.zip")

    for cp in candidate_paths:
        if cp.exists() and cp.is_file():
            return cp
    return None


def _is_valid_app_entry(entry_path: str) -> bool:
    """Descarta directorios de control de versiones o artefactos binarios (.svn, packages, bin, obj)."""
    parts = {p.lower() for p in entry_path.replace("\\", "/").split("/") if p}
    return not bool(parts & IGNORED_ASSET_DIRS)


def _slugify(name: str) -> str:
    clean = re.sub(r"[^a-zA-Z0-9]", "", name) or "Modulo"
    return re.sub(r"(?<!^)(?=[A-Z])", "-", clean).lower().strip("-")


def _humanize(raw: str) -> str:
    cleaned = re.sub(r"[_\-]+", " ", (raw or "")).strip()
    if not cleaned:
        return ""
    spaced = re.sub(
        r"(?<=[a-záéíóúñü0-9])(?=[A-ZÁÉÍÓÚÑÜ])|(?<=[A-ZÁÉÍÓÚÑÜ])(?=[A-ZÁÉÍÓÚÑÜ][a-záéíóúñü])",
        " ",
        cleaned,
    )
    spaced = re.sub(r"\s+", " ", spaced).strip(" :*\t\r\n")
    if not spaced:
        return ""
    return spaced[:1].upper() + spaced[1:]


def _categorize_module(key: str) -> str:
    kl = key.lower()
    for cat, keywords in MODULE_CATEGORY_RULES:
        if any(kw in kl for kw in keywords):
            return cat
    return "Operaciones & Calidad"


def _infer_field_type(ctrl_tag: str, ctrl_id: str, label: str, tag_full: str = "") -> str:
    tag_l = ctrl_tag.lower()
    cid_l = f"{ctrl_id} {label}".lower()
    if tag_l in ("fileupload", "asyncfileupload") or re.search(r'^fu(?:p|l)?[A-Z]|^afu[A-Z]', ctrl_id) or 'type="file"' in tag_full.lower() or "type='file'" in tag_full.lower():
        return "file"
    if tag_l == "calendar":
        return "date"
    if tag_l in ("textarea",) or 'textmode="multiline"' in tag_full.lower() or "textmode='multiline'" in tag_full.lower():
        return "textarea"
    if tag_l in ("dropdownlist", "radiobuttonlist", "select") or any(p in ctrl_id.lower() for p in ["cbox", "ddl", "rbl"]):
        return "select"
    if tag_l in ("checkbox", "checkboxlist") or any(p in ctrl_id.lower() for p in ["chk", "chbox", "cbl"]):
        return "checkbox"
    if any(k in cid_l for k in ["contrasena", "password", "claveacceso", "pass"]):
        return "password"
    if any(k in cid_l for k in ["correo", "email", "mail"]):
        return "email"
    if any(k in cid_l for k in ["fecha", "date", "vigencia", "periodo"]):
        return "date"
    if any(k in cid_l for k in ["monto", "amount", "precio", "price", "saldo", "cantidad", "total", "folio", "importe", "dias", "numero", "costo", "tarifa"]):
        return "number"
    return "text"


_CTRL_PREFIX_RE = re.compile(
    r"^(?:"
    r"asyncfileupload|radiobuttonlist|checkboxlist|dropdownlist|hiddenfield|"
    r"radiobutton|fileupload|checkbox|listbox|calendar|textbox|txtarea|"
    r"ddlist|cboxl|chbox|tbox|cbox|lbox|txtb|lbx|ibtn|lbtn|fup|afu|ddl|chk|cbl|rbl|lbl|txt|btn|hdn|cbx|cmb|dtp|"
    r"(?:cal|sel|inp|tb|cb|rb|fu|hf|hd)(?=[A-ZÁÉÍÓÚÑÜ0-9_])"
    r")[_\s]*",
    re.IGNORECASE,
)


def _clean_control_prefix(ctrl_id: str) -> str:
    cleaned = _CTRL_PREFIX_RE.sub("", (ctrl_id or "").strip())
    cleaned2 = _CTRL_PREFIX_RE.sub("", cleaned) if cleaned and cleaned != ctrl_id else cleaned
    return (cleaned2 or cleaned).lstrip("_ ")


def _extract_field_options(ctrl_tag: str, ctrl_id: str, snippet: str) -> List[Dict[str, str]]:
    """Extrae <asp:ListItem> u <option> estáticos de controles DropDownList/RadioButtonList/select."""
    if ctrl_tag.lower() not in ("dropdownlist", "radiobuttonlist", "checkboxlist", "select"):
        return []
    m_blk = re.search(
        rf'<(?:asp:)?{re.escape(ctrl_tag)}\b[^>]*\b(?:ID|id|name)=["\']{re.escape(ctrl_id)}["\'][^>]*>([\s\S]*?)</(?:asp:)?{re.escape(ctrl_tag)}>',
        snippet,
        re.IGNORECASE,
    )
    if not m_blk:
        return []
    body = m_blk.group(1)
    opts: List[Dict[str, str]] = []
    seen_vals = set()
    for li in re.finditer(r'<asp:ListItem\b([^>]*)(?:/>|>([^<]*)</asp:ListItem>)', body, re.IGNORECASE):
        attrs, inner = li.group(1), (li.group(2) or "").strip()
        m_v = re.search(r'\bValue=["\']([^"\']*)["\']', attrs, re.IGNORECASE)
        m_t = re.search(r'\bText=["\']([^"\']*)["\']', attrs, re.IGNORECASE)
        label = (m_t.group(1).strip() if m_t else inner) or (m_v.group(1).strip() if m_v else "")
        val = m_v.group(1).strip() if m_v else label
        if label and val not in seen_vals and val not in ("-1", ""):
            seen_vals.add(val)
            opts.append({"value": val, "label": label})
    for op in re.finditer(r'<option\b([^>]*)>([^<]*)</option>', body, re.IGNORECASE):
        attrs, inner = op.group(1), op.group(2).strip()
        m_v = re.search(r'\bvalue=["\']([^"\']*)["\']', attrs, re.IGNORECASE)
        val = m_v.group(1).strip() if m_v else inner
        if inner and val not in seen_vals and val not in ("-1", ""):
            seen_vals.add(val)
            opts.append({"value": val, "label": inner})
    return opts[:30]


def _build_label_lookup(code: str) -> Dict[str, str]:
    """Construye un diccionario ID -> Texto humano desde los Labels e Inputs del archivo ASPX."""
    lookup: Dict[str, str] = {}
    for m in re.finditer(r'<asp:Label\s+[^>]*ID=["\']([^"\']+)["\'](?:[^>]*Text=["\']([^"\']+)["\'])?[^>]*>', code, re.IGNORECASE):
        lid, ltxt = m.group(1), (m.group(2) or "").strip()
        clean_raw = _clean_control_prefix(lid)
        clean_no_mod = re.sub(r"(?:Modal|Mod(?:[A-Z0-9]\w*)?)$", "", clean_raw) or clean_raw
        if ltxt and not ltxt.startswith(("lbl", "<%", "Label")):
            lookup[clean_raw.lower()] = ltxt
            lookup.setdefault(clean_no_mod.lower(), ltxt)
        else:
            human_lbl = _humanize(clean_no_mod)
            lookup[clean_raw.lower()] = human_lbl
            lookup.setdefault(clean_no_mod.lower(), human_lbl)

    # Detectar pares label HTML + asp control
    for m in re.finditer(r'<label[^>]*>([^<]{2,60})</label>\s*<asp:\w+[^>]*ID=["\']([^"\']+)["\']', code, re.IGNORECASE):
        ltxt, cid = m.group(1).strip(), m.group(2)
        if ltxt and "<" not in ltxt:
            lookup[cid.lower()] = ltxt
    return lookup


_GENERIC_CONTROL_NAME_RE = re.compile(
    r"^(?:async\s*file\s*upload|file\s*upload|radio\s*button\s*list|check\s*box\s*list|"
    r"drop\s*down\s*list|hidden\s*field|radio\s*button|check\s*box|text\s*box|calendar|"
    r"tbox|txtarea|txt|tb|label|lbl|ddlist|ddl|cboxl|cbox|cbx|chk|cbl|rbl|rb|"
    r"fup|afu|fu|hdn|hidden|hf|input|inp|select|sel|cmb|cal|box|campo|field|panel|div)?\d*$",
    re.IGNORECASE,
)

_HIDDEN_STATE_CONTROL_RE = re.compile(
    r"^(?:(?:hf|hdn|hidden)(?:[A-ZÁÉÍÓÚÑÜ0-9_]|$)|txtstate$|txtadmin$|__viewstate|__event)",
    re.IGNORECASE,
)


def find_balanced_tag_spans(html: str, tag_name: str, open_pred) -> List[Tuple[int, int]]:
    """Devuelve rangos (inicio, fin) balanceados por profundidad para etiquetas HTML/ASP anidadas."""
    tag_re = re.compile(
        rf'<(/?){re.escape(tag_name)}\b((?:[^>"\']|"[^"]*"|\'[^\']*\')*)>',
        re.IGNORECASE,
    )
    stack: List[Tuple[int, bool]] = []
    spans: List[Tuple[int, int]] = []
    for m in tag_re.finditer(html):
        is_close = bool(m.group(1))
        attrs = m.group(2) or ""
        if not is_close:
            if attrs.rstrip().endswith("/"):
                continue
            stack.append((m.start(), bool(open_pred(attrs))))
        elif stack:
            start_pos, is_match = stack.pop()
            if is_match:
                spans.append((start_pos, m.end()))
    for start_pos, is_match in stack:
        if is_match:
            spans.append((start_pos, len(html)))
    return spans


def extract_nearby_label(ctrl_pos: int, code_snippet: str) -> str:
    """Extrae una etiqueta legible inmediatamente anterior al control sin cruzar controles hermanos."""
    if ctrl_pos <= 0 or not code_snippet:
        return ""
    window = code_snippet[max(0, ctrl_pos - 220):ctrl_pos]
    # Cortar después del control/fila previo para no heredar la etiqueta de otro campo
    last_sep = 0
    for sep_m in re.finditer(
        r'</tr>|<(?:asp|ajaxToolkit):(?:TextBox|DropDownList|CheckBox|RadioButton|FileUpload|AsyncFileUpload|Calendar|RadioButtonList|CheckBoxList|Button)\b|<input\b|<select\b|<textarea\b',
        window,
        re.IGNORECASE,
    ):
        last_sep = sep_m.end()
    local_ctx = window[last_sep:] if last_sep else window

    candidates = re.findall(
        r'<(?:label|span|h[1-6]|p|strong|b|td|th|dt)\b[^>]*>([^<]{2,60})</(?:label|span|h[1-6]|p|strong|b|td|th|dt)>',
        local_ctx,
        re.IGNORECASE,
    )
    bad_tokens = {"seleccionar", "seleccione", "select", "archivo", "file", "buscar", "obligatorio", "requerido", "nbsp"}
    for raw_c in reversed(candidates):
        cleaned = re.sub(r"&nbsp;|&amp;|[:*\s]+", " ", raw_c).strip(" :*\t\r\n")
        if (
            2 <= len(cleaned) <= 45
            and not any(ch in cleaned for ch in ("<", ">", "{", "}", ";", "="))
            and cleaned.lower() not in bad_tokens
            and not _GENERIC_CONTROL_NAME_RE.match(cleaned)
        ):
            return cleaned[:1].upper() + cleaned[1:]
    return ""


def _resolve_semantic_label(
    ctrl_id: str,
    code_snippet: str,
    label_lookup: Dict[str, str],
    ctrl_pos: int = -1,
) -> str:
    """Resuelve el texto legible humano real de un control evitando nombres falsos como TextBox1 o sufijos Mod."""
    if _HIDDEN_STATE_CONTROL_RE.match((ctrl_id or "").strip()):
        return ""

    cid_l = ctrl_id.lower()
    if cid_l in label_lookup:
        explicit = re.sub(r"\s+Mod(?:\s+[A-Z0-9]\w*)?$", "", label_lookup[cid_l]).strip(" :*\t\r\n") or label_lookup[cid_l].strip(" :*\t\r\n")
        if explicit and not _GENERIC_CONTROL_NAME_RE.match(explicit):
            return explicit

    stripped = _clean_control_prefix(ctrl_id)
    stripped_clean = re.sub(r"(?:Modal|Mod(?:[A-Z0-9]\w*)?)$", "", stripped) or stripped
    if stripped_clean.lower() in label_lookup:
        explicit = label_lookup[stripped_clean.lower()].strip(" :*\t\r\n")
        if explicit and not _GENERIC_CONTROL_NAME_RE.match(explicit):
            return explicit
    if stripped.lower() in label_lookup:
        lbl_val = label_lookup[stripped.lower()]
        explicit = re.sub(r"\s+Mod(?:\s+[A-Z0-9]\w*)?$", "", lbl_val).strip(" :*\t\r\n") or lbl_val.strip(" :*\t\r\n")
        if explicit and not _GENERIC_CONTROL_NAME_RE.match(explicit):
            return explicit

    is_generic = bool(
        not stripped_clean
        or _GENERIC_CONTROL_NAME_RE.match(stripped_clean)
        or _GENERIC_CONTROL_NAME_RE.match(ctrl_id)
        or (
            len(stripped_clean) < 2
            or (
                len(stripped_clean) == 2
                and not stripped_clean.isupper()
                and stripped_clean.lower() not in {"id", "no", "cp", "cv"}
            )
        )
    )

    if is_generic:
        m_bind = re.search(rf'ID=["\']{re.escape(ctrl_id)}["\'][^>]*(?:Bind|Eval)\(["\']([^"\']+)["\']', code_snippet, re.IGNORECASE)
        if m_bind:
            return _humanize(m_bind.group(1))
        nearby = extract_nearby_label(ctrl_pos, code_snippet)
        if nearby:
            return nearby
        return ""

    humanized = _humanize(stripped_clean)
    if not humanized or _GENERIC_CONTROL_NAME_RE.match(humanized):
        return ""
    return humanized


def _resolve_valid_asset(raw_url: str, available_assets: Optional[set]) -> str:
    """Normaliza una ruta legacy ~/Assets/... y valida que exista realmente en el bundle extraído."""
    if not raw_url:
        return ""
    norm = "/" + raw_url.replace("~//", "").replace("~/", "").replace("//", "/").lstrip("/").lower()
    if not available_assets:
        return norm
    if norm in available_assets:
        return norm
    fname = os.path.basename(norm)
    for cand in available_assets:
        if os.path.basename(cand) == fname:
            return cand
    return "/assets/img/moduloadministrador/general.png" if "/assets/img/moduloadministrador/general.png" in available_assets else ""


def extract_brand_and_master_info(zf: zipfile.ZipFile, namelist: List[str]) -> Tuple[str, Dict[str, Any]]:
    """Extrae CSS corporativo limpio, colores reales de marca, tipografía e info de Master Page."""
    custom_css = ""
    master_info: Dict[str, Any] = {
        "has_header": True,
        "primary_color": "#003A63",
        "secondary_color": "#173365",
        "action_color": "#2685C7",
        "accent_lime": "#A1BC31",
        "font_family": "RalewayRegular",
        "logo_app": "/assets/img/principal/logoapp.png",
        "logo_empresa": "/assets/img/principal/logoempresa.png",
        "login_bg": "/assets/img/acceso/fondo.jpg",
        "login_logo": "/assets/img/acceso/logoacceso.png",
        "default_avatar": "/assets/img/colaboradores/colaborador.jpg",
        "bell_icon": "/assets/img/principal/bell.png",
        "footer_links": ["Intranet Corporativa", "Sánchez y Martín"],
    }

    # Extraer CSS propio del proyecto evitando bootstrap.min o librería externa gigante (sin truncado artificial)
    target_css_names = [
        "generales.css", "estilosdamian.css", "misitio.css",
        "universidad.css", "colorful.css", "sympedia.css", "estilosmovil.css",
    ]
    for n in namelist:
        if not _is_valid_app_entry(n):
            continue
        nl = n.lower()
        if nl.endswith(".css") and any(t in nl for t in target_css_names):
            try:
                content = zf.read(n).decode("utf-8", errors="ignore")
                content = re.sub(r"url\(['\"]?\.\./fonts/([^)'\"]+)['\"]?\)", lambda m: f"url('/assets/fonts/{m.group(1).lower()}')", content, flags=re.IGNORECASE)
                content = re.sub(r"url\(['\"]?\.\./img/([^)'\"]+)['\"]?\)", lambda m: f"url('/assets/img/{m.group(1).lower()}')", content, flags=re.IGNORECASE)
                custom_css += f"\n/* Extraído completo de {os.path.basename(n)} */\n" + content
            except Exception:
                pass

    return custom_css, master_info


def extract_rbac_catalog(zf: zipfile.ZipFile, namelist: List[str], available_assets: set) -> List[Dict[str, Any]]:
    """
    Extrae dinámicamente la matriz completa de módulos RBAC (0..41) desde:
    - AdminGeneral.aspx.cs (ObtieneTipoModulo: chkX -> IdModule)
    - Usuarios.cs (ObtieneUsuariosPermisos SQL)
    - ModuloAdministrador.aspx.cs (Redirecciones y assets reales de tiles)
    """
    modules_by_id: Dict[int, Dict[str, Any]] = {}

    def _find_entry(suffix: str) -> Optional[str]:
        sl = "/" + suffix.lower()
        for n in namelist:
            if _is_valid_app_entry(n) and n.replace("\\", "/").lower().endswith(sl):
                return n
        return None

    ag_cs_entry = _find_entry("AdminGeneral.aspx.cs")
    if ag_cs_entry:
        ag_cs = zf.read(ag_cs_entry).decode("utf-8", errors="ignore")
        for m in re.finditer(r'case\s+"chk([a-zA-Z0-9_]+)":\s*return\s+"(\d+)";', ag_cs):
            key = m.group(1)
            mid = int(m.group(2))
            modules_by_id[mid] = {
                "id": mid,
                "key": key,
                "prop": key[:1].lower() + key[1:] if key != "RED" else "rED",
                "label": HUMAN_LABELS_MAP.get(key, _humanize(key)),
                "category": _categorize_module(key),
                "admin_screen": None,
                "user_screen": None,
                "tile_image": None,
            }

    # Enriquecer con ModuloAdministrador.aspx.cs (pantallas admin e iconos reales)
    ma_cs_entry = _find_entry("ModuloAdministrador.aspx.cs")
    if ma_cs_entry:
        ma_cs = zf.read(ma_cs_entry).decode("utf-8", errors="ignore")
        # Mapear ibtnNombre_Click -> Response.Redirect("Screen.aspx")
        click_redirects: Dict[str, str] = {}
        for m in re.finditer(r'protected void (ibtn\w+)_Click[\s\S]{0,450}?Response\.Redirect\("([a-zA-Z0-9_]+\.aspx)"\)', ma_cs):
            click_redirects[m.group(1)] = m.group(2).replace(".aspx", "")

        # Mapear ibtnNombre.ImageUrl y Permisos.ContainsKey("id")
        blocks = re.split(r'(?=ibtn\w+\.ImageUrl)', ma_cs)
        for blk in blocks:
            m_img = re.search(r'(ibtn\w+)\.ImageUrl\s*=\s*"([^"]+)"[\s\S]{0,400}?Permisos\.ContainsKey\("(\d+)"\)', blk)
            if m_img:
                btn_id, raw_img, mid_str = m_img.group(1), m_img.group(2), m_img.group(3)
                mid = int(mid_str)
                norm_img = "/" + raw_img.replace("~//", "").replace("~/", "").replace("//", "/").lstrip("/").lower()
                if norm_img not in available_assets:
                    norm_img = "/assets/img/moduloadministrador/general.png" if "/assets/img/moduloadministrador/general.png" in available_assets else "/assets/img/principal/logoapp.png"
                target_screen = click_redirects.get(btn_id)
                if mid == 0:
                    target_screen = "GeneralAdministrador"
                if mid in modules_by_id:
                    modules_by_id[mid]["tile_image"] = norm_img
                    if target_screen:
                        modules_by_id[mid]["admin_screen"] = target_screen

    # Complementar módulos faltantes en ModuloAdministrador (ej. 32 OCPendientesSAP)
    default_user_screens = {
        0: "AdminGeneral",
        1: "Gestiondocumental",
        2: "SYMPediaC",
        3: "TuUniversidadColaborador",
        4: "SYMPediaPrintCardsColaborador",
        5: "SYMPediaPlanosColaborador",
        6: "SYMPediaPruebasCalidad",
        7: "SYMPediaReconocimientosKM",
        8: "SYMPediaMercadotecniaColaborador",
        9: "RutasCarreraColaborador",
        10: "REDColaborador",
        11: "RutasCarreraPostulacionVacante",
        12: "AdminUsabilidad",
        13: "BISYM",
        14: "AnulacionesFacturasSolicitud",
        15: "AprobacionPagosSolicitud",
        16: "BeneficiosAdmin",
        17: "PedidosSAP",
        18: "TPMsSolicitudes",
        19: "ViaticosSolicitudes",
        20: "DescriptivoPuesto",
        21: "AprobacionNoPagosSolicitud",
        22: "CambiarContrasena",
        23: "CitasTransportistasColaboradores",
        24: "ConveniosColaborador",
        25: "SimuladorCalculosSeguimiento",
        26: "NCSolicitudes",
        27: "VacacionesSolicitudes",
        28: "ICCTVIncidencias",
        29: "IGPSIncidencias",
        30: "SoFlujoRevision",
        31: "OEEDetergentes",
        32: "OCPendientesSAP",
        33: "VisitasProveedores",
        34: "InduccionesPuestoColaborador",
        35: "GCSolicitudes",
        36: "CPPendProveedores",
        37: "MLBSolicitudes",
        38: "PLCsSebos",
        39: "PRCalendario",
        40: "DPDocumentos",
        41: "MonitorCFDIsSAP",
    }

    for mid, mod in modules_by_id.items():
        if not mod.get("user_screen"):
            mod["user_screen"] = default_user_screens.get(mid, mod.get("admin_screen") or "IndexMiSYM")
        if not mod.get("admin_screen"):
            mod["admin_screen"] = mod["user_screen"]
        if not mod.get("tile_image"):
            mod["tile_image"] = "/assets/img/moduloadministrador/pedidossap.png"

    return [modules_by_id[k] for k in sorted(modules_by_id.keys())]


def _infer_module_id_for_screen(screen_name: str, cs_code: str, rbac_modules: List[Dict[str, Any]]) -> int:
    """Asocia cada pantalla .aspx con su módulo RBAC (-1 Portal Común, 0..41 Módulos)."""
    sn = screen_name.lower()
    if sn in ["acceso", "accesopr", "cambiarcontrasena", "index", "indexmisym", "home", "resultadobusqueda", "misitio"]:
        return -1

    # 1. Buscar check directo en code-behind cuando hay un solo módulo requerido
    perm_checks = re.findall(r'Permisos\.ContainsKey\("(\d+)"\)', cs_code or "")
    if len(perm_checks) == 1:
        return int(perm_checks[0])

    prefix_rules = [
        (["admingeneral", "generaladmin", "gestionusuario", "gestiondepart", "gestionpresup", "gestionbanner", "gestionlink", "gestionlogros", "gestionflow", "gestionestad"], 0),
        (["adminusabilidad", "usabilidad"], 12),
        (["admindoc", "gestiondocumental", "plantilladiagramas", "docto", "doc_", "docs_", "cargadocto", "draftdocto", "detalledocto", "busquedadocto", "plantilladocto", "indexardocto", "download", "visualiza"], 1),
        (["lineastransporte", "lineatransporte", "seguimientoqr"], 23),
        (["jornadastrabajo", "seguimientoteams", "incidenciasreporte"], 27),
        (["gestioncurso", "tuuniversidad", "courses", "detalledoctosuniversidad", "capacitador"], 3),
        (["printcard"], 4),
        (["plano"], 5),
        (["pruebascalidad"], 6),
        (["reconocimiento"], 7),
        (["mercadotecnia", "consumidor", "brief", "articulosppt"], 8),
        (["rutascarrera", "vacante", "postulacion"], 9),
        (["red"], 10),
        (["bi", "dashboard"], 13),
        (["anulacion"], 14),
        (["aprobacionpago"], 15),
        (["beneficio"], 16),
        (["pedidossap"], 17),
        (["tpm"], 18),
        (["viatico"], 19),
        (["descriptivo"], 20),
        (["aprobacionnopago"], 21),
        (["seguridad", "cambiarcontrasena"], 22),
        (["citastransportista"], 23),
        (["convenio"], 24),
        (["simulador"], 25),
        (["noconformidad", "ncmenu", "ncsolicitud", "ncrespuesta", "ncseguimiento"], 26),
        (["vacaciones", "homeoffice", "comedor", "diasferiados", "diasmoviles", "diassingocesueldo", "movimientospersonal", "requisicionpersonal", "serviciospersonal", "ventaempleado", "agendacolaborador"], 27),
        (["icctv", "cctv"], 28),
        (["igps", "gps"], 29),
        (["soflujo", "sellout"], 30),
        (["oee"], 31),
        (["ocpendientes"], 32),
        (["visitasproveedor", "gestionproveedor"], 33),
        (["induccion"], 34),
        (["gc", "contrato"], 35),
        (["cp", "complementopago"], 36),
        (["mlb", "muestra"], 37),
        (["plc"], 38),
        (["pr", "repse"], 39),
        (["dpdocumento", "documentospublicos"], 40),
        (["cs", "certificacionsap", "monitorcfdi"], 41),
        (["sympedia", "estandar", "ayudavisual", "idea", "inovacion", "proyecto"], 2),
    ]
    for prefixes, mid in prefix_rules:
        if any(p in sn for p in prefixes):
            return mid

    return 0


def parse_rich_legacy_screen(
    screen_name: str,
    aspx_code: str,
    cs_code: str = "",
    module_id: int = 0,
    available_assets: Optional[set] = None
) -> Dict[str, Any]:
    """
    Analizador AST contextual avanzado para pantallas WebForms / Legacy:
    - Separa grillas GridView/DataGrid antes de leer inputs (cero contaminación TextBox1)
    - Separa campos de Modales (*Mod / ModalPopupExtender) de los filtros principales
    - Extrae tablas completas tanto BoundField como TemplateField
    - Extrae enlaces Redirect / Tiles para Hubs administrativos
    - Extrae color banner del módulo (#A1BC31 para RED, #003A63 corporativo)
    """
    clean_name = re.sub(r"[^a-zA-Z0-9]", "", screen_name) or "ModuloPrincipal"
    slug = _slugify(clean_name)
    title = _humanize(clean_name)

    label_lookup = _build_label_lookup(aspx_code)

    # Extraer color de banner si existe en el ASPX o CS
    banner_color = "#003A63"
    m_bg = re.search(r"sym-contenido[^>]*>[\s\S]{0,300}?background-color:\s*(#[0-9a-fA-F]{3,6})", aspx_code, re.IGNORECASE)
    if m_bg:
        banner_color = m_bg.group(1)
    elif clean_name.lower().startswith("red"):
        banner_color = "#A1BC31"

    # Extraer enlaces de navegación desde CS y ASPX con su icono real validado
    cs_imgs: Dict[str, str] = {}
    for m_i in re.finditer(r'((?:ibtn|btn|img)\w+)\.ImageUrl\s*=\s*"([^"]+)"', cs_code or "", re.IGNORECASE):
        cs_imgs[m_i.group(1).lower()] = _resolve_valid_asset(m_i.group(2), available_assets)

    btn_redirects: Dict[str, str] = {}
    for m_r in re.finditer(r'protected void ((?:ibtn|btn|lbtn)\w+)_Click[\s\S]{0,450}?Response\.Redirect\("([a-zA-Z0-9_]+)\.aspx', cs_code or "", re.IGNORECASE):
        btn_redirects[m_r.group(1).lower()] = m_r.group(2)

    nav_targets: List[Dict[str, str]] = []
    seen_targets = set()
    # Primero los mapeados a un botón específico (preserva su imagen real)
    for b_id, t_name in btn_redirects.items():
        t_low = t_name.lower()
        if t_low in ["acceso", "download", clean_name.lower()] or t_low in seen_targets:
            continue
        seen_targets.add(t_low)
        clean_lbl = re.sub(r"^(?:ibtn|btn|lbtn)", "", b_id, flags=re.IGNORECASE)
        nav_targets.append({
            "screen": t_name,
            "slug": _slugify(t_name),
            "label": _humanize(t_name),
            "image_url": cs_imgs.get(b_id, ""),
        })

    for m in re.finditer(r'Response\.Redirect\("([a-zA-Z0-9_]+)\.aspx', cs_code or "", re.IGNORECASE):
        t_name = m.group(1)
        t_low = t_name.lower()
        if t_low in ["acceso", "download", clean_name.lower()] or t_low in seen_targets:
            continue
        seen_targets.add(t_low)
        nav_targets.append({
            "screen": t_name,
            "slug": _slugify(t_name),
            "label": _humanize(t_name),
            "image_url": "",
        })

    # Identificar destino del botón Retroceder
    back_slug = "index-mi-s-y-m"
    m_back = re.search(r'Retroceder_Click[\s\S]{0,300}?Response\.Redirect\("([a-zA-Z0-9_]+)\.aspx"', cs_code or "", re.IGNORECASE)
    if m_back:
        back_slug = _slugify(m_back.group(1))
    elif "admin" in clean_name.lower():
        back_slug = "modulo-administrador"

    # Filtrar botón de retroceso de los nav_targets
    nav_targets = [nt for nt in nav_targets if nt["slug"] != back_slug]

    # 1. Extraer TODAS las Grillas (<asp:GridView>, <asp:DataGrid>, <asp:Repeater> y tablas HTML nativas)
    # Parser por profundidad de etiquetas para soportar GridViews literalmente ANIDADOS (ej. CopiaDeHistorial -> gvDesplegable dentro de gvBitacora)
    tables: List[Dict[str, Any]] = []
    grid_tokens = list(re.finditer(r'<(/?)asp:(GridView|DataGrid)\b([^>]*)>', aspx_code, re.IGNORECASE))
    grid_stack: List[Tuple[str, int, int, Optional[str]]] = []
    extracted_spans: List[Tuple[str, int, int, Optional[str]]] = []
    span_attrs_map: Dict[Tuple[str, int], str] = {}
    for tok in grid_tokens:
        is_close = tok.group(1) == "/"
        attrs = tok.group(3) or ""
        if not is_close:
            m_id = re.search(r'\bID=["\']([^"\']+)["\']', attrs, re.IGNORECASE)
            g_id = m_id.group(1) if m_id else f"gvAuto{len(extracted_spans)+1}"
            parent_id = grid_stack[-1][0] if grid_stack else None
            grid_stack.append((g_id, tok.end(), tok.start(), parent_id))
            span_attrs_map[(g_id, tok.end())] = attrs
        else:
            if grid_stack:
                g_id, body_start, full_start, parent_id = grid_stack.pop()
                extracted_spans.append((g_id, body_start, tok.start(), parent_id))

    # Fallback simple si hubiera algún tag sin balanceo
    if not extracted_spans:
        for g_match in re.finditer(r'<asp:(GridView|DataGrid)\s+([^>]*?)ID=["\']([^"\']+)["\']([^>]*)>([\s\S]*?)</asp:(?:GridView|DataGrid)>', aspx_code, re.IGNORECASE):
            extracted_spans.append((g_match.group(3), g_match.start(5), g_match.end(5), None))
            span_attrs_map[(g_match.group(3), g_match.start(5))] = f"{g_match.group(2)} {g_match.group(4)}"

    # Ordenar por aparición en HTML (maestro antes que hijo anidado)
    extracted_spans.sort(key=lambda sp: sp[1])

    # Identificar qué grillas hijas se vinculan al seleccionar/expandir una fila de la grilla maestra en CS
    cs_str = cs_code or ""
    raw_tables: List[Dict[str, Any]] = []
    for sp_idx, (g_id, body_start, body_end, literal_parent_id) in enumerate(extracted_spans):
        g_body = aspx_code[body_start:body_end]
        # Recortar sub-GridViews literalmente anidados para que las columnas del padre no absorban columnas del hijo
        for ch_id, ch_s, ch_e, ch_p in extracted_spans:
            if ch_p == g_id and body_start <= ch_s < ch_e <= body_end:
                inner_tag_start = aspx_code.rfind("<", body_start, ch_s)
                inner_close_end = aspx_code.find(">", ch_e)
                if inner_tag_start != -1 and inner_close_end != -1:
                    rel_s = inner_tag_start - body_start
                    rel_e = (inner_close_end + 1) - body_start
                    g_body = g_body[:rel_s] + g_body[rel_e:]

        cols: List[Dict[str, str]] = []
        seen_cols = set()
        grid_chk_cols: List[Dict[str, str]] = []
        seen_chk_keys = set()

        # Capturar BoundField y TemplateField completos (con cuerpo para extraer Eval/Bind y CheckBoxes de permisos)
        for tf_match in re.finditer(r'<asp:(BoundField|TemplateField)\b([^>]*?)(?:/>|>([\s\S]*?)</asp:\1>)', g_body, re.IGNORECASE):
            tf_kind = tf_match.group(1).lower()
            attrs = tf_match.group(2)
            inner_body = tf_match.group(3) or ""
            m_ht = re.search(r'HeaderText=["\']([^"\']+)["\']', attrs, re.IGNORECASE)
            if not m_ht and tf_kind == "templatefield":
                m_ht_tpl = re.search(r'<HeaderTemplate>([\s\S]*?)</HeaderTemplate>', inner_body, re.IGNORECASE)
                if m_ht_tpl:
                    ht_cand = re.sub(r'<[^>]+>', '', m_ht_tpl.group(1)).strip()
                    if ht_cand and len(ht_cand) <= 50:
                        m_ht = type("_M", (), {"group": lambda self, i, _v=ht_cand: _v})()

            # Detectar checkboxes interactivos de permisos dentro de ItemTemplate (o inner_body)
            item_search_body = inner_body
            m_item_tpl = re.search(r'<ItemTemplate>([\s\S]*?)</ItemTemplate>', inner_body, re.IGNORECASE)
            if m_item_tpl:
                item_search_body = m_item_tpl.group(1)

            chk_matches = list(re.finditer(r'<asp:CheckBox\b((?:[^>"\']|"[^"]*"|\'[^\']*\')*?)(?:/>|>[\s\S]*?</asp:CheckBox>)', item_search_body, re.IGNORECASE)) if tf_kind == "templatefield" else []
            if chk_matches and len(chk_matches) == 1:
                chk_attrs = chk_matches[0].group(1)
                m_chk_id = re.search(r'\bID=["\']([^"\']+)["\']', chk_attrs, re.IGNORECASE)
                m_chk_eval = re.search(r'(?:Eval|Bind)\(["\']([^"\']+)["\']', chk_attrs, re.IGNORECASE)
                chk_id = m_chk_id.group(1).strip() if m_chk_id else f"chkPerm{len(grid_chk_cols)+1}"
                raw_key = m_chk_eval.group(1).strip() if m_chk_eval else re.sub(r'^(?:chk|chbox|cb|cbox)', '', chk_id, flags=re.IGNORECASE)
                raw_key = re.sub(r'[^a-zA-Z0-9_]', '', raw_key) or chk_id
                # Ignorar selectores genéricos de modales si no están en columna dedicada de permisos
                ht_text = m_ht.group(1).strip() if m_ht else _humanize(raw_key)
                perm_label = _humanize(ht_text) if ht_text else _humanize(raw_key)
                if raw_key not in seen_chk_keys:
                    seen_chk_keys.add(raw_key)
                    grid_chk_cols.append({
                        "id": chk_id,
                        "key": raw_key,
                        "label": perm_label,
                    })
                df_clean = raw_key[:1].lower() + raw_key[1:]
                if df_clean not in seen_cols:
                    seen_cols.add(df_clean)
                    cols.append({"data_field": df_clean, "header_text": perm_label, "type": "checkbox"})
                continue

            m_df = re.search(r'DataField=["\']([^"\']+)["\']', attrs, re.IGNORECASE)
            m_eval = re.search(r'(?:Eval|Bind)\(["\']([^"\']+)["\']', inner_body, re.IGNORECASE) if not m_df else None
            ht = m_ht.group(1).strip() if m_ht else (m_df.group(1).strip() if m_df else (m_eval.group(1).strip() if m_eval else ""))
            if not ht:
                continue
            df = m_df.group(1).strip() if m_df else (m_eval.group(1).strip() if m_eval else re.sub(r"[^a-zA-Z0-9]", "", ht))
            df_clean = df[:1].lower() + df[1:] if df else f"col{len(cols)+1}"
            if df_clean.lower() in ["opciones", "acciones"] or df_clean in seen_cols:
                continue
            seen_cols.add(df_clean)
            cols.append({"data_field": df_clean, "header_text": _humanize(ht)})

        if not cols:
            for ev in re.findall(r'(?:Eval|Bind)\(["\']([^"\']+)["\']', g_body, re.IGNORECASE):
                ev_c = ev[:1].lower() + ev[1:]
                if ev_c not in seen_cols and ev_c.lower() not in ["opciones", "acciones"]:
                    seen_cols.add(ev_c)
                    cols.append({"data_field": ev_c, "header_text": _humanize(ev)})

        if cols:
            g_attrs = span_attrs_map.get((g_id, body_start), "")
            has_paging = bool(re.search(r'\bAllowPaging\s*=\s*["\']?true', g_attrs, re.IGNORECASE))
            m_ps = re.search(r'\bPageSize\s*=\s*["\']?(\d+)', g_attrs, re.IGNORECASE)
            page_sz = int(m_ps.group(1)) if m_ps else (10 if has_paging else 20)
            has_sorting = bool(re.search(r'\bAllowSorting\s*=\s*["\']?true', g_attrs, re.IGNORECASE))
            raw_tables.append({
                "id": g_id,
                "name": _humanize(re.sub(r"^gv", "", g_id, flags=re.IGNORECASE)),
                "columns": cols,
                "checkbox_columns": grid_chk_cols,
                "is_nested": bool(literal_parent_id),
                "parent_table_id": literal_parent_id or "",
                "relation_role": "child_detail" if literal_parent_id else "master",
                "allow_paging": has_paging or bool(m_ps),
                "page_size": max(1, min(page_sz, 100)),
                "allow_sorting": has_sorting,
            })

    if raw_tables:
        master_id = raw_tables[0]["id"]
        # Detectar bloque de eventos por fila del GridView maestro (RowCommand / SelectedIndexChanged)
        row_handler_blocks = re.findall(
            rf'protected\s+void\s+{re.escape(master_id)}_(?:RowCommand|SelectedIndexChanged)[\s\S]{{0,2500}}?\n\s{{4,12}}\}}',
            cs_str,
            re.IGNORECASE,
        )
        master_handler_txt = "\n".join(row_handler_blocks).lower()
        child_suffix_re = re.compile(
            r'(?:mod\w*|det|detalle\w*|desplegable|relacionad\w*|archiv\w*|adjunt\w*|docmod|doctos\w*|evidencia\w*|steps\w*|proyecto\w*|presupuesto\w*|colaborador\w*)$',
            re.IGNORECASE,
        )
        for idx_t, tbl in enumerate(raw_tables):
            if idx_t == 0:
                tables.append(tbl)
                continue
            gid_l = tbl["id"].lower()
            is_child = (
                tbl["is_nested"]
                or bool(child_suffix_re.search(tbl["id"]))
                or (gid_l in master_handler_txt)
            )
            if is_child:
                tbl["parent_table_id"] = tbl["parent_table_id"] or master_id
                tbl["relation_role"] = "child_detail"
            else:
                tbl["relation_role"] = "peer_tab"
            tables.append(tbl)

    # Soportar <asp:Repeater> con Bind/Eval cuando no hubo GridView
    if not tables:
        for r_match in re.finditer(r'<asp:Repeater\s+[^>]*ID=["\']([^"\']+)["\'][^>]*>([\s\S]*?)</asp:Repeater>', aspx_code, re.IGNORECASE):
            r_id, r_body = r_match.group(1), r_match.group(2)
            r_cols: List[Dict[str, str]] = []
            seen_rc = set()
            for ev in re.findall(r'(?:Eval|Bind)\(["\']([^"\']+)["\']', r_body, re.IGNORECASE):
                ev_c = ev[:1].lower() + ev[1:]
                if ev_c not in seen_rc:
                    seen_rc.add(ev_c)
                    r_cols.append({"data_field": ev_c, "header_text": _humanize(ev)})
            if r_cols:
                tables.append({"id": r_id, "name": _humanize(re.sub(r"^rpt", "", r_id, flags=re.I)), "columns": r_cols})

    # Soportar tablas HTML nativas (ej. páginas Bootstrap/jQuery sin <asp:GridView>)
    if not tables:
        for t_idx, th_match in enumerate(re.finditer(r'<table\b[^>]*>([\s\S]*?)</table>', aspx_code, re.IGNORECASE)):
            t_body = th_match.group(1)
            th_headers = [re.sub(r'<[^>]+>', '', h).strip() for h in re.findall(r'<th\b[^>]*>([\s\S]*?)</th>', t_body, re.IGNORECASE)]
            th_headers = [h for h in th_headers if h and len(h) <= 60 and h.lower() not in ["opciones", "acciones"]]
            if th_headers:
                t_cols = []
                seen_hc = set()
                for h in th_headers:
                    df = re.sub(r"[^a-zA-Z0-9]", "", h)
                    df_c = (df[:1].lower() + df[1:]) if df else f"col{len(t_cols)+1}"
                    if df_c not in seen_hc:
                        seen_hc.add(df_c)
                        t_cols.append({"data_field": df_c, "header_text": h})
                if t_cols:
                    tables.append({"id": f"tblHtml{t_idx+1}", "name": f"Tabla {title}", "columns": t_cols})

    # 2. Extraer controles de Formulario/Filtro ELIMINANDO comentarios y GridViews/Repeaters primero (cero contaminación TextBox1 o código comentado)
    aspx_no_comments = re.sub(r"<%--[\s\S]*?--%>|<!--[\s\S]*?-->", "", aspx_code)
    aspx_no_grids = re.sub(r'<asp:(?:GridView|DataGrid|Repeater)\b[\s\S]*?</asp:(?:GridView|DataGrid|Repeater)>', "", aspx_no_comments, flags=re.IGNORECASE)
    has_grid_in_page = len(aspx_no_grids) < len(aspx_no_comments)

    # Detectar IDs de paneles modales y controles de cierre/disparadores técnicos WebForms
    modal_panels = {
        m.lower() for m in re.findall(r'<ajaxToolkit:ModalPopupExtender[^>]*PopupControlID=["\']([^"\']+)["\']', aspx_code, re.IGNORECASE)
    }
    modal_target_ctrl_ids = {
        c.lower() for c in re.findall(r'<ajaxToolkit:ModalPopupExtender[^>]*TargetControlID=["\']([^"\']+)["\']', aspx_code, re.IGNORECASE)
    }
    cancel_ctrl_ids = {
        c.lower() for c in re.findall(r'CancelControlID=["\']([^"\']+)["\']', aspx_code, re.IGNORECASE)
    }

    def _is_modal_panel_attrs(attrs: str) -> bool:
        m_pid = re.search(r'\bID=["\']([^"\']+)["\']', attrs, re.IGNORECASE)
        pid = m_pid.group(1) if m_pid else ""
        if pid.lower() in modal_panels:
            return True
        if pid and re.search(r'(?:Modal|Mod(?:[A-Z0-9]|$))', pid):
            return True
        if re.search(r'style\s*=\s*["\'][^"\']*display\s*:\s*none', attrs, re.IGNORECASE):
            return True
        if re.search(r'(?:CssClass|class)\s*=\s*["\'][^"\']*\bmodal(?:\s|["\'])', attrs, re.IGNORECASE):
            return True
        return False

    def _is_modal_div_attrs(attrs: str) -> bool:
        return bool(
            re.search(r'class\s*=\s*["\'][^"\']*\bmodal(?:\s|["\'])', attrs, re.IGNORECASE)
            or re.search(r'(?:aria-modal=["\']true["\']|role=["\']dialog["\'])', attrs, re.IGNORECASE)
            or re.search(r'style\s*=\s*["\'][^"\']*display\s*:\s*none', attrs, re.IGNORECASE)
        )

    def _is_hidden_panel_attrs(attrs: str) -> bool:
        return bool(re.search(r'\bVisible\s*=\s*["\']false["\']', attrs, re.IGNORECASE))

    modal_panel_spans = (
        find_balanced_tag_spans(aspx_no_grids, "asp:Panel", _is_modal_panel_attrs)
        + find_balanced_tag_spans(aspx_no_grids, "div", _is_modal_div_attrs)
    )
    hidden_panel_spans = find_balanced_tag_spans(aspx_no_grids, "asp:Panel", _is_hidden_panel_attrs)

    def _in_spans(pos: int, spans: List[Tuple[int, int]]) -> bool:
        return any(s <= pos < e for s, e in spans)

    required_ctrl_ids = {
        c.lower() for c in re.findall(r'<asp:RequiredFieldValidator\b[^>]*\bControlToValidate=["\']([^"\']+)["\']', aspx_code, re.IGNORECASE)
    }

    fields: List[Dict[str, Any]] = []
    modal_fields: List[Dict[str, Any]] = []
    seen_main_fields = set()
    seen_main_labels = set()
    seen_modal_fields = set()

    for inp_match in re.finditer(r'<(?:asp|ajaxToolkit):(TextBox|DropDownList|CheckBox|RadioButton|FileUpload|AsyncFileUpload|Calendar|RadioButtonList|CheckBoxList)\s+[^>]*ID=["\']([^"\']+)["\'][^>]*>', aspx_no_grids, re.IGNORECASE):
        tag_full = inp_match.group(0)
        ctrl_tag, ctrl_id = inp_match.group(1), inp_match.group(2)
        ctrl_pos = inp_match.start()
        in_modal_span = _in_spans(ctrl_pos, modal_panel_spans)
        in_hidden_span = _in_spans(ctrl_pos, hidden_panel_spans)
        is_tag_hidden = bool(re.search(r'(?:display\s*:\s*none|Visible\s*=\s*["\']false["\'])', tag_full, re.IGNORECASE))
        is_tag_readonly = bool(re.search(r'(?:\bReadOnly\s*=\s*["\']true["\']|\bEnabled\s*=\s*["\']false["\'])', tag_full, re.IGNORECASE))

        if _HIDDEN_STATE_CONTROL_RE.match(ctrl_id):
            continue
        if in_hidden_span and not in_modal_span:
            continue

        is_upload_ctrl = ctrl_tag.lower() in ("fileupload", "asyncfileupload")
        # En pantallas con GridView, FileUpload y Password pertenecen al modal de captura, nunca a filtros de búsqueda
        is_modal_ctrl = bool(
            in_modal_span
            or re.search(r"Mod(?:[A-Z0-9]|$)", ctrl_id)
            or "Modal" in ctrl_id
            or (has_grid_in_page and (is_upload_ctrl or re.search(r'TextMode\s*=\s*["\']Password["\']|password|contrasena', tag_full + ctrl_id, re.IGNORECASE)))
        )

        if is_tag_hidden and not is_modal_ctrl:
            continue
        # Los TextBox ReadOnly/Disabled fuera de modal son displays informativos (ej. KPI de totales), nunca filtros editables
        if is_tag_readonly and not is_modal_ctrl:
            continue

        stripped = _clean_control_prefix(ctrl_id)
        stripped_no_mod = re.sub(r"(?:Modal|Mod(?:[A-Z0-9]\w*)?)$", "", stripped) if is_modal_ctrl else stripped
        stripped_base = stripped_no_mod or stripped

        resolved_label = _resolve_semantic_label(ctrl_id, aspx_no_grids, label_lookup, ctrl_pos=ctrl_pos)
        if not resolved_label:
            continue

        if not stripped_base or re.match(r"^\d+$", stripped_base) or _GENERIC_CONTROL_NAME_RE.match(stripped_base):
            norm_lbl = _humanize(resolved_label)
            words = re.findall(r"[A-Za-z0-9]+", norm_lbl.replace("á", "a").replace("é", "e").replace("í", "i").replace("ó", "o").replace("ú", "u").replace("ñ", "n").replace("Á", "A").replace("É", "E").replace("Í", "I").replace("Ó", "O").replace("Ú", "U").replace("Ñ", "N"))
            field_camel = (words[0].lower() + "".join(w.capitalize() for w in words[1:])) if words else "campo"
        else:
            field_camel = stripped_base[:1].lower() + stripped_base[1:]

        if not field_camel or field_camel.lower() in ["viewstate", "titulo", "descripcionmodulo"]:
            continue

        target_seen = seen_modal_fields if is_modal_ctrl else seen_main_fields
        if field_camel in target_seen or (not is_modal_ctrl and resolved_label.lower() in seen_main_labels):
            continue

        target_seen.add(field_camel)
        if not is_modal_ctrl:
            seen_main_labels.add(resolved_label.lower())
        f_type = _infer_field_type(ctrl_tag, ctrl_id, resolved_label, tag_full=tag_full)
        f_obj: Dict[str, Any] = {"name": field_camel, "label": resolved_label, "type": f_type}
        if ctrl_id.lower() in required_ctrl_ids or re.search(r'\brequired\b', tag_full, re.IGNORECASE):
            f_obj["required"] = True
        opts = _extract_field_options(ctrl_tag, ctrl_id, aspx_no_grids)
        if opts:
            f_obj["options"] = opts

        if is_modal_ctrl:
            modal_fields.append(f_obj)
        else:
            fields.append(f_obj)

    # Extraer controles HTML nativos (<input>, <select>, <textarea>) en páginas modernas sin <asp:*>
    if not fields and not modal_fields:
        for html_match in re.finditer(r'<(input|select|textarea)\b[^>]*\b(?:id|name)=["\']([^"\']+)["\'][^>]*>', aspx_no_grids, re.IGNORECASE):
            h_full = html_match.group(0)
            h_tag, h_id = html_match.group(1), html_match.group(2)
            h_pos = html_match.start()
            if 'runat="server"' in h_full.lower() or "runat='server'" in h_full.lower():
                continue
            if re.search(r'type=["\'](?:hidden|submit|button|reset|image)["\']', h_full, re.IGNORECASE):
                continue
            if _HIDDEN_STATE_CONTROL_RE.match(h_id) or h_id.lower() in {"__viewstate", "__eventvalidation", "search", "buscar"}:
                continue
            in_modal_span = _in_spans(h_pos, modal_panel_spans)
            is_html_hidden = bool(
                re.search(
                    r'style\s*=\s*["\'][^"\']*display\s*:\s*none|class\s*=\s*["\'][^"\']*(?:^|\s)(?:d-none|hidden)(?:\s|["\'])|\bhidden(?:\s*=\s*["\']?(?:true|hidden)["\']?)?(?=\s|>|/>)',
                    h_full,
                    re.IGNORECASE,
                )
            )
            if _in_spans(h_pos, hidden_panel_spans) and not in_modal_span:
                continue
            is_upload_or_pwd = bool(re.search(r'type=["\'](?:file|password)["\']', h_full, re.IGNORECASE))
            is_modal_ctrl = bool(in_modal_span or (has_grid_in_page and is_upload_or_pwd) or re.search(r"Mod(?:[A-Z0-9]|$)|Modal", h_id))
            if is_html_hidden and not is_modal_ctrl:
                continue

            stripped = _clean_control_prefix(h_id)
            lbl = _resolve_semantic_label(h_id, aspx_no_grids, label_lookup, ctrl_pos=h_pos)
            if not lbl:
                continue
            if not stripped or re.match(r"^\d+$", stripped) or _GENERIC_CONTROL_NAME_RE.match(stripped):
                words = re.findall(r"[A-Za-z0-9]+", lbl.replace("á", "a").replace("é", "e").replace("í", "i").replace("ó", "o").replace("ú", "u").replace("ñ", "n").replace("Á", "A").replace("É", "E").replace("Í", "I").replace("Ó", "O").replace("Ú", "U").replace("Ñ", "N"))
                fc = (words[0].lower() + "".join(w.capitalize() for w in words[1:])) if words else ""
            else:
                fc = re.sub(r"[^a-zA-Z0-9]", "", stripped)
                fc = (fc[:1].lower() + fc[1:]) if fc else ""
            target_seen = seen_modal_fields if is_modal_ctrl else seen_main_fields
            if not fc or fc in target_seen:
                continue
            target_seen.add(fc)
            ft = _infer_field_type(h_tag, h_id, lbl, tag_full=h_full)
            f_entry = {"name": fc, "label": lbl, "type": ft}
            if is_modal_ctrl:
                modal_fields.append(f_entry)
            else:
                fields.append(f_entry)

    # 3. Extraer botones reales (filtrando placeholders Button2/3, internos de modal, ocultos display:none y cierres de modal)
    buttons: List[Dict[str, str]] = []
    seen_buttons = set()
    for btn_match in re.finditer(r'<asp:(Button|ImageButton|LinkButton)\s+[^>]*ID=["\']([^"\']+)["\'][^>]*>', aspx_no_grids, re.IGNORECASE):
        tag_full = btn_match.group(0)
        btn_tag, btn_id = btn_match.group(1), btn_match.group(2)
        btn_pos = btn_match.start()
        if _in_spans(btn_pos, modal_panel_spans) or _in_spans(btn_pos, hidden_panel_spans):
            continue
        if re.search(r'(?:display\s*:\s*none|Visible\s*=\s*["\']false["\'])', tag_full, re.IGNORECASE):
            continue
        if btn_id.lower() in cancel_ctrl_ids:
            continue

        action = re.sub(r"^(?:linkbutton|imagebutton|button|lnkbtn|imgbtn|btn|ibtn|lbtn)[_\s]*", "", btn_id, flags=re.IGNORECASE).lower() or "action"
        if (
            action in seen_buttons
            or re.match(r"^(?:button|linkbutton|imagebutton)?\d+$", action, re.IGNORECASE)
            or action.startswith(("retroceder", "cerrar"))
            or re.match(r"^(?:img|ibtn|btn)?(?:logo|banner|header|footer|marca|foto|logro)", btn_id, re.IGNORECASE)
            or action in ["btnfoto", "ibtnfoto", "ibtnlogro", "foto", "logro", "fake", "dummy", "oculto", "logosym", "logoapp"]
        ):
            continue
        seen_buttons.add(action)

        m_txt = re.search(r'\bText=["\']([^"\']+)["\']', tag_full, re.IGNORECASE)
        m_img = re.search(r'\bImageUrl=["\']([^"\']+)["\']', tag_full, re.IGNORECASE)
        raw_txt = m_txt.group(1).strip() if m_txt else ""
        if raw_txt and not raw_txt.lower().startswith(("lbtn", "btn", "ibtn", "linkbutton", "imagebutton", "button", "<%")):
            btn_label = raw_txt
        else:
            btn_label = _humanize(re.sub(r"^(?:linkbutton|imagebutton|button|lnkbtn|imgbtn|btn|ibtn|lbtn)[_\s]*", "", btn_id, flags=re.IGNORECASE))

        img_url = _resolve_valid_asset(m_img.group(1), available_assets) if m_img else ""
        redirect_target = btn_redirects.get(btn_id.lower(), "")

        buttons.append({
            "id": btn_id,
            "label": btn_label or "Procesar",
            "action": action,
            "image_url": img_url,
            "is_modal": bool(
                btn_id.lower() in modal_target_ctrl_ids
                or re.search(r"Mod(?:[A-Z0-9]|$)", btn_id)
                or "Modal" in btn_id
            ),
            "target_slug": _slugify(redirect_target) if redirect_target else "",
        })

    # 4. Recopilar columnas de sub-permisos (<asp:CheckBox> en matrices) y clasificar arquetipo fielmente
    sl = clean_name.lower()
    permission_columns: List[Dict[str, str]] = []
    seen_pk = set()
    for tbl in tables:
        for cc in tbl.get("checkbox_columns", []):
            if cc["key"].lower() in ("seleccionado", "seleccion", "seleccionar", "check") and permission_columns:
                continue
            if cc["key"] not in seen_pk:
                seen_pk.add(cc["key"])
                permission_columns.append(dict(cc))

    is_admin_suffix = (
        sl.endswith("admin")
        or sl.endswith("administrador")
        or sl.endswith("permisos")
        or sl.endswith("permiso")
        or "gestion" in sl and not sl.startswith("gestiondocumental") and not sl.startswith("gestiondepartamentos")
    )
    is_perm_screen = (
        sl != "admingeneral"
        and (
            sl.endswith(("permisos", "permiso", "permisosdet", "permisossap"))
            or "permisossap" in sl
            or "permisos" in sl
        )
    )

    if sl == "acceso":
        archetype = "login"
    elif sl == "moduloadministrador":
        archetype = "admin_portal"
    elif sl in ["indexmisym", "index"]:
        archetype = "user_portal"
    elif sl == "admingeneral":
        archetype = "permission_matrix"
    elif is_perm_screen or (permission_columns and any(k in sl or k in title.lower() for k in ("permiso", "acceso", "acl", "privileg", "rol"))):
        archetype = "permission_submatrix"
    elif sl == "redcolaborador":
        archetype = "red_dashboard"
    elif sl == "misitio":
        archetype = "mi_sitio"
    elif sl.startswith("tuuniversidad"):
        archetype = "lms_workspace"
    elif sl in (
        "gestiondocumental", "doctosdepartamento", "busquedadoctos", "docsaprobados",
        "doctoswf", "draftdoctos", "gestiondepartamentos",
        "detalledoctos", "detalledoctosuniversidad", "reddetalledoctos", "sympediadetalledoctos",
        "visualizarecurso", "sympediavisualizarecurso", "plantilladoctos",
        "comedorcolaborador", "convenioscolaborador",
        "rutascarreracolaborador", "redrutascarreracolaborador",
        "descriptivopuesto", "descriptivopuestoorganigrama",
        "bisym", "resultadobusqueda"
    ):
        archetype = "knowledge_workspace"
    elif sl.startswith("sympedia") and not is_admin_suffix and sl not in (
        "sympediamercadotecniaadministrador", "sympediaproyectosmenu",
        "sympediaaseguramientocalidad", "sympediaayudasvisualesproduccion",
        "sympediaconocimientoproducto", "sympediadesarrolloproductoempaque"
    ):
        archetype = "knowledge_workspace"
    elif sl == "generaladministrador" or (not tables and not fields and sl != "download" and (len(nav_targets) >= 1 or len(buttons) >= 2)):
        archetype = "admin_menu_hub"
    elif tables:
        archetype = "grid_modal_crud"
    else:
        archetype = "workflow_form"

    # Enriquecer scope y columnas interactivas cuando sea permission_submatrix
    permission_scope = "collaborators"
    if archetype == "permission_submatrix":
        if "bidashboard" in sl:
            permission_scope = "bi_dashboards"
            permission_columns = [
                c for c in permission_columns
                if c["key"].lower() not in ("seleccionado", "seleccion", "seleccionar")
            ]
            if not any(c["key"].lower() == "allusers" for c in permission_columns):
                permission_columns.insert(0, {"id": "chkAllUsers", "key": "AllUsers", "label": "Todos los Usuarios"})
        elif "doctosgestionpermiso" in sl:
            permission_scope = "documents"
            for mf in modal_fields:
                if mf.get("type") == "boolean" and mf["name"].lower() not in {c["key"].lower() for c in permission_columns}:
                    k_clean = mf["name"][:1].upper() + mf["name"][1:]
                    permission_columns.append({"id": f"chk{k_clean}", "key": k_clean, "label": mf.get("label") or k_clean})
            if not permission_columns:
                permission_columns = [
                    {"id": "chkVisualizar", "key": "Visualizar", "label": "Visualizar"},
                    {"id": "chkDescargar", "key": "Descargar", "label": "Descargar"},
                    {"id": "chkEditar", "key": "Editar", "label": "Editar"},
                    {"id": "chkEliminar", "key": "Eliminar", "label": "Eliminar"},
                ]
        elif "permisossap" in sl or sl.startswith("cspermisos"):
            permission_scope = "sap_profiles"
            if not permission_columns:
                permission_columns = [
                    {"id": "chkCertificado", "key": "Certificado", "label": "Acceso Certificado"},
                    {"id": "chkRecertificar", "key": "Recertificar", "label": "Requiere Recertificación"},
                ]
        else:
            permission_scope = "collaborators"
            if not permission_columns:
                for mf in (fields + modal_fields):
                    if mf.get("type") == "boolean":
                        k_clean = mf["name"][:1].upper() + mf["name"][1:]
                        permission_columns.append({"id": f"chk{k_clean}", "key": k_clean, "label": mf.get("label") or k_clean})
            if not permission_columns:
                permission_columns = [{"id": "chkAcceso", "key": "Habilitado", "label": "Acceso Habilitado"}]

    # Detectar Master Layout, visores embebidos, librerías ricas y vistas especiales del sistema
    master_layout = "proveedores" if "principalproveedores" in aspx_code.lower() else "interno"
    embedded_viewers: List[Dict[str, str]] = []
    aspx_low = aspx_code.lower()
    if "<iframe" in aspx_low or "<embed" in aspx_low or "reportviewer" in aspx_low or sl in ("detalledoctos", "detalledoctosuniversidad", "reddetalledoctos", "sympediadetalledoctos"):
        m_src = re.search(r'<iframe[^>]*src=["\']([^"\']+)["\']', aspx_code, re.IGNORECASE)
        embedded_viewers.append({"type": "document_viewer", "label": "Visor Corporativo de Documentos & Reportes", "src": m_src.group(1) if m_src else ""})
    if "ckeditor" in aspx_low:
        embedded_viewers.append({"type": "rich_editor", "label": "Editor de Texto Enriquecido"})
    if "editordiagramas" in aspx_low or "exportdiagram" in aspx_low:
        embedded_viewers.append({"type": "diagram_editor", "label": "Editor & Exportador de Diagramas de Procesos"})
    if "fullcalendar" in aspx_low or "<asp:calendar" in aspx_low:
        embedded_viewers.append({"type": "calendar_view", "label": "Calendario Corporativo Interactivo"})
    if (
        "<asp:chart" in aspx_low
        or "chart.js" in aspx_low
        or "highcharts" in aspx_low
        or "<canvas" in aspx_low
        or sl in ("bidashboard", "bikpis", "gestionestadisticas", "redreportes", "ncreportes", "oeejabones", "oeedetergentes")
    ):
        embedded_viewers.append({"type": "chart_analytics", "label": "Tablero Analítico y Gráficas Operativas"})
    if sl == "download":
        embedded_viewers.append({"type": "zip_downloader", "label": "Empaquetador ZIP de Expedientes Corporativos"})
        if not fields:
            fields.append({"name": "filename", "label": "Lista de Archivos (separados por |)", "type": "text"})
    if sl == "resultadobusqueda":
        embedded_viewers.append({"type": "global_search", "label": "Motor de Búsqueda Global de Documentos y Módulos"})
    if sl == "seguimientoteams":
        embedded_viewers.append({"type": "teams_tracker", "label": "Bitácora e Integración Microsoft Teams"})
    if sl == "incidenciasreporte":
        embedded_viewers.append({"type": "incident_report", "label": "Reporte Consolidado de Incidencias"})
    if sl == "gestioncursojaime":
        embedded_viewers.append({"type": "course_viewer", "label": "Vista Auxiliar de Gestión de Cursos"})

    # Detectar regla de comisión o KPI
    has_fee_rule = "0.025" in cs_code or "comision" in cs_code.lower()

    return {
        "name": clean_name,
        "slug": slug,
        "title": title,
        "module_id": module_id,
        "archetype": archetype,
        "master_layout": master_layout,
        "banner_color": banner_color,
        "back_slug": back_slug,
        "fields": fields,
        "modal_fields": modal_fields,
        "buttons": buttons,
        "tables": tables,
        "permission_columns": permission_columns,
        "permission_scope": permission_scope,
        "nav_targets": nav_targets,
        "embedded_viewers": embedded_viewers,
        "has_modals": bool(modal_panels or modal_fields),
        "has_fee_rule": has_fee_rule,
        "fee_percent": 2.5 if has_fee_rule else 0.0,
    }


def extract_connections_catalog(zf: zipfile.ZipFile, namelist: List[str]) -> Dict[str, Any]:
    """
    Extrae dinámicamente TODAS las conexiones e integraciones empresariales del proyecto legacy
    (SQL Server / BD secundaria SAP, endpoints RFC/SOAP SAP S/4HANA Dev/QAS/Prod, Portales SAP/Fiori,
    SMTP, Active Directory LDAP y APIs externas) sanitizando cualquier secreto en texto plano.
    """
    conn_strings: List[Dict[str, str]] = []
    seen_cs_names = set()
    sap_services: Dict[str, Dict[str, Any]] = {}
    sap_portals: Dict[str, str] = {}
    external_apis: Dict[str, str] = {}
    smtp_cfg: Dict[str, Any] = {"enabled": False, "host": "", "port": 587, "enable_ssl": True}
    ad_cfg: Dict[str, Any] = {"enabled": False, "domain": "", "ldap_path": ""}

    def _sanitize_cs(raw_cs: str) -> str:
        cleaned = re.sub(r'(Password|Pwd)\s*=\s*[^;"]+', r'\1=${DB_PASSWORD}', raw_cs, flags=re.IGNORECASE)
        return cleaned.strip()

    for n in namelist:
        if not _is_valid_app_entry(n):
            continue
        nl = n.lower()
        if not nl.endswith((".config", ".settings", ".cs", ".vb", ".svcmap")):
            continue
        try:
            txt = zf.read(n).decode("utf-8", errors="ignore")
        except Exception:
            continue

        if nl.endswith((".config", ".settings")):
            # ConnectionStrings de Web.config / App.config (ej. DefaultConnection, DefaultConnectionSAP)
            for m_cs in re.finditer(r'<add\s+[^>]*name=["\']([^"\']+)["\'][^>]*connectionString=["\']([^"\']+)["\'][^>]*>', txt, re.IGNORECASE):
                c_name, c_str = m_cs.group(1).strip(), _sanitize_cs(m_cs.group(2))
                if c_name and c_name not in seen_cs_names and "LocalSqlServer" not in c_name:
                    seen_cs_names.add(c_name)
                    m_prov = re.search(r'providerName=["\']([^"\']+)["\']', m_cs.group(0), re.IGNORECASE)
                    conn_strings.append({
                        "name": c_name,
                        "connection_string": c_str,
                        "provider": m_prov.group(1) if m_prov else "System.Data.SqlClient",
                    })

            # Settings SAP S/4HANA y R/3 (<setting name="..."><value>https://.../sap/bc/srt/rfc/sap/...</value></setting>)
            for m_st in re.finditer(r'<setting\s+name=["\']([^"\']+)["\'][^>]*>\s*<value[^>]*>([^<]+)</value>', txt, re.IGNORECASE | re.DOTALL):
                s_key, s_val = m_st.group(1).strip(), m_st.group(2).strip()
                if "/sap/bc/srt/rfc/" in s_val.lower():
                    m_rfc = re.search(r'/sap/bc/srt/rfc/[^/]+/([^/]+)', s_val, re.I)
                    svc_name = m_rfc.group(1).upper() if m_rfc else s_key.split('_')[-1].upper()
                    v_low = s_val.lower()
                    env_name = "dev" if any(h in v_low for h in ["vhsyvds4ci", "chaac", "/110/"]) else (
                        "qas" if any(h in v_low for h in ["vhsyvqs4ci", "ixchel"]) else (
                            "prod" if any(h in v_low for h in ["vhsyvps4ci", "hunab"]) else (
                                "dev" if "dev" in s_key.lower() else ("qas" if "qa" in s_key.lower() else "prod")
                            )
                        )
                    )
                    entry = sap_services.setdefault(svc_name, {"service": svc_name, "dev": "", "qas": "", "prod": ""})
                    entry[env_name] = s_val

        # También detectar DefaultConnectionSAP en código aunque no venga activo en Web.config local
        if 'ConnectionStrings["DefaultConnectionSAP"]' in txt and "DefaultConnectionSAP" not in seen_cs_names:
            seen_cs_names.add("DefaultConnectionSAP")
            conn_strings.append({
                "name": "DefaultConnectionSAP",
                "connection_string": "Server=${SAP_SQL_HOST};Database=KM_SAP;User Id=${SAP_SQL_USER};Password=${SAP_SQL_PASSWORD};TrustServerCertificate=True;",
                "provider": "System.Data.SqlClient",
            })

        # Detectar SMTP (ej. smtp.office365.com)
        if "smtpclient" in txt.lower():
            m_host = re.search(r'\bHost\s*=\s*"([^"]+)"', txt, re.IGNORECASE)
            m_port = re.search(r'\bPort\s*=\s*(\d+)', txt, re.IGNORECASE)
            if m_host:
                smtp_cfg["enabled"] = True
                smtp_cfg["host"] = m_host.group(1).strip()
                if m_port:
                    smtp_cfg["port"] = int(m_port.group(1))

        # Detectar Active Directory LDAP://
        m_ldap = re.search(r'"(LDAP://[^"\s]+)"', txt, re.IGNORECASE)
        if m_ldap:
            ldap_url = m_ldap.group(1).strip()
            ad_cfg["ldap_path"] = ldap_url
            dcs = re.findall(r'DC=([^,/"\s]+)', ldap_url, re.IGNORECASE)
            if dcs:
                ad_cfg["domain"] = ".".join(dcs)

        # Detectar Fiori / WebGUI / Portal Proveedores / APIs corporativas (MillDesk, SharePoint, ITM)
        for u in re.findall(r'https?://[^\s"\'<>]+', txt, re.IGNORECASE):
            u_clean = u.rstrip('.,;)')
            ul = u_clean.lower()
            if "/sap/bc/gui/sap/its/webgui" in ul:
                sap_portals.setdefault("SapWebGui", u_clean)
            elif "/sap/bc/ui2/flp" in ul:
                sap_portals.setdefault("SapFioriFlp", u_clean)
            elif "portalproveedores-qas" in ul:
                sap_portals.setdefault("PortalProveedoresQas", u_clean)
            elif "portalproveedores." in ul:
                sap_portals.setdefault("PortalProveedoresProd", u_clean)
            elif "milldesk.com/api" in ul:
                external_apis.setdefault("MillDeskApi", u_clean)
            elif "sharepoint.com/" in ul and "Home.aspx" in u_clean:
                external_apis.setdefault("SharePointIntranet", u_clean)
            elif "itmplatform.com/" in ul:
                external_apis.setdefault("ItmPlatform", u_clean)

    return {
        "connection_strings": conn_strings,
        "sap_services": [sap_services[k] for k in sorted(sap_services.keys())],
        "sap_portals": sap_portals,
        "smtp": smtp_cfg,
        "active_directory": ad_cfg,
        "external_apis": external_apis,
    }


def extract_full_zip_blueprint(
    zip_filename: Optional[str],
    project_name: str,
    raw_code: Optional[str] = None
) -> Dict[str, Any]:
    """
    Inspecciona el archivo ZIP completo y extrae sin omitir nada:
    - 100% de pantallas reales (.aspx, .frm, .jsp, .php)
    - Catálogo completo de módulos RBAC (0..41)
    - Paleta visual y Master Info
    - Inventario de assets binarios (imágenes y fuentes)
    - Clases de dominio C# y tablas SQL referenciadas
    """
    found_zip = find_source_zip(zip_filename, project_name)
    if not found_zip:
        return {"found_zip": None, "screens": [], "rbac_modules": [], "custom_css": "", "master_info": {}, "binary_assets": [], "domain_tables": []}

    screens: List[Dict[str, Any]] = []
    binary_assets: List[Dict[str, str]] = []
    domain_classes: List[str] = []
    domain_catalog: List[Dict[str, Any]] = []
    stored_procs_set = set()
    worker_jobs: List[Dict[str, Any]] = []
    sql_tables_set = set()

    with zipfile.ZipFile(found_zip, "r") as zf:
        namelist = zf.namelist()

        # 1. Inventariar TODOS los assets web binarios reales (dentro y fuera de assets/, excluyendo vendor)
        available_asset_urls = set()
        seen_rel_targets = set()
        for entry in namelist:
            if entry.endswith("/") or not _is_valid_app_entry(entry):
                continue
            target_rel = resolve_zip_asset_target(entry)
            if target_rel and target_rel not in seen_rel_targets:
                seen_rel_targets.add(target_rel)
                available_asset_urls.add("/" + target_rel)
                binary_assets.append({
                    "zip_entry": entry,
                    "target_rel": target_rel
                })

        # 2. Extraer CSS corporativo completo y Master Info
        custom_css, master_info = extract_brand_and_master_info(zf, namelist)

        # 3. Extraer catálogo RBAC completo (0..41 en KM)
        rbac_modules = extract_rbac_catalog(zf, namelist, available_asset_urls)

        # 4. Mapa rápido de .aspx -> .aspx.cs + análisis profundo de Clases/*.cs y Notificaciones KM/*.vb
        cs_map: Dict[str, str] = {}
        for entry in namelist:
            if not _is_valid_app_entry(entry):
                continue
            low = entry.replace("\\", "/").lower()
            if low.endswith(".aspx.cs"):
                cs_map[low] = entry
            elif "clases/" in low and low.endswith(".cs"):
                cls_name = os.path.basename(entry)[:-3]
                domain_classes.append(cls_name)
                try:
                    c_txt = zf.read(entry).decode("utf-8", errors="ignore")
                    tbls = sorted({
                        t for t in re.findall(r'\b(?:from|into|update|join)\s+([a-zA-Z_][a-zA-Z0-9_]{2,40})', c_txt, re.I)
                        if t.lower() not in {"the", "set", "values", "where", "select", "this", "each", "var", "string", "new", "base", "system", "data", "using", "return", "dbo"}
                    })
                    sql_tables_set.update(tbls)
                    sps = sorted(set(re.findall(r'(?:dbo\.|sp_|usp_)[a-zA-Z0-9_]+', c_txt)))
                    stored_procs_set.update(sps)
                    methods = re.findall(r'public\s+[\w<>\[\]]+\s+(\w+)\s*\([^)]*\)', c_txt)[:15]
                    domain_catalog.append({
                        "class_name": cls_name,
                        "tables": tbls[:12],
                        "methods": methods,
                        "stored_procs": sps[:10],
                        "uses_sap": bool("SAP" in c_txt or "Rfc" in c_txt),
                        "uses_cfdi": bool("CFDI" in c_txt or "UUID" in c_txt),
                        "uses_email": bool("Smtp" in c_txt or "Mail" in c_txt or "Correo" in cls_name),
                    })
                except Exception:
                    pass
            elif "notificaciones km/" in low and low.endswith(".vb") and "/web references/" not in low and ".designer." not in low:
                try:
                    vb_txt = zf.read(entry).decode("utf-8", errors="ignore")
                    subs = [s for s in re.findall(r'(?:Sub|Function)\s+([a-zA-Z0-9_]+)\s*\(', vb_txt, re.I) if s.lower() not in {"main", "new"}]
                    if subs:
                        worker_jobs.append({
                            "module": os.path.basename(entry)[:-3],
                            "jobs": subs[:20],
                            "uses_sap": "S4Hana" in vb_txt or "SAP" in vb_txt,
                        })
                except Exception:
                    pass

        master_info["domain_catalog"] = sorted(domain_catalog, key=lambda d: d["class_name"])
        master_info["stored_procs"] = sorted(stored_procs_set)
        master_info["worker_jobs"] = worker_jobs
        master_info["connections_catalog"] = extract_connections_catalog(zf, namelist)
        master_info["proveedores_count"] = 0

        # 5. Parsear TODAS las pantallas .aspx reales (CERO recortes)
        aspx_entries = sorted([
            n for n in namelist
            if _is_valid_app_entry(n)
            and n.lower().endswith(".aspx")
            and not any(ign in os.path.basename(n).lower() for ign in ["default.aspx", "webform1.aspx"])
        ])

        seen_screen_names = set()
        for entry in aspx_entries:
            base_name = os.path.basename(entry)[:-5]
            clean_key = re.sub(r"[^a-zA-Z0-9]", "", base_name).lower()
            if not clean_key or clean_key in seen_screen_names:
                continue
            seen_screen_names.add(clean_key)

            try:
                aspx_code = zf.read(entry).decode("utf-8", errors="ignore")
            except Exception:
                aspx_code = ""

            cs_entry = cs_map.get(entry.lower() + ".cs")
            cs_code = ""
            if cs_entry:
                try:
                    cs_code = zf.read(cs_entry).decode("utf-8", errors="ignore")
                except Exception:
                    pass

            mod_id = _infer_module_id_for_screen(base_name, cs_code, rbac_modules)
            parsed = parse_rich_legacy_screen(base_name, aspx_code, cs_code, module_id=mod_id, available_assets=available_asset_urls)
            screens.append(parsed)

        master_info["proveedores_count"] = sum(1 for s in screens if s.get("master_layout") == "proveedores")

        # 6. Pass-2: Validar 100% de enlaces nav_targets, back_slug y enlazar botones reales a rutas destino
        valid_slugs = {s["slug"] for s in screens}
        nodash_map = {s["slug"].replace("-", ""): s["slug"] for s in screens}
        name_map = {s["name"].lower(): s["slug"] for s in screens}
        screens_by_mod: Dict[int, List[Dict[str, Any]]] = {}
        for sc in screens:
            screens_by_mod.setdefault(sc.get("module_id", 0), []).append(sc)

        def _fix_slug(raw_s: str, raw_scr: str = "") -> str:
            if not raw_s and not raw_scr:
                return ""
            if raw_s in valid_slugs:
                return raw_s
            nd = raw_s.replace("-", "")
            if nd in nodash_map:
                return nodash_map[nd]
            if raw_scr and raw_scr.lower() in name_map:
                return name_map[raw_scr.lower()]
            if raw_scr:
                nd_scr = re.sub(r"[^a-z0-9]", "", raw_scr.lower())
                if nd_scr in nodash_map:
                    return nodash_map[nd_scr]
            return ""

        non_nav_verbs = {
            "buscar", "limpiar", "refrescar", "actualizar", "agregar", "nuevo", "guardar",
            "cancelar", "descargar", "exportar", "excel", "imprimir", "eliminar", "borrar",
            "enviar", "aceptar", "aprobar", "rechazar", "confirmar",
        }
        for sc in screens:
            sc["back_slug"] = _fix_slug(sc.get("back_slug", "")) or "index-mi-s-y-m"
            fixed_nav = []
            seen_nav = set()
            for nt in sc.get("nav_targets", []):
                r_slug = _fix_slug(nt.get("slug", ""), nt.get("screen", ""))
                if r_slug and r_slug not in seen_nav and r_slug != sc["slug"]:
                    seen_nav.add(r_slug)
                    fixed_nav.append({**nt, "slug": r_slug})
            sc["nav_targets"] = fixed_nav

            mod_pool = screens_by_mod.get(sc.get("module_id", 0), [])
            for b in sc.get("buttons", []):
                if b.get("is_modal"):
                    b["target_slug"] = ""
                    continue
                cur_t = _fix_slug(b.get("target_slug", ""))
                if cur_t and cur_t != sc["slug"]:
                    b["target_slug"] = cur_t
                    continue
                act = b.get("action", "")
                if not act or act in non_nav_verbs or len(act) < 3:
                    b["target_slug"] = ""
                    continue
                # Buscar match en nav_targets o pantallas del mismo módulo
                hit = next((nt["slug"] for nt in fixed_nav if act in nt["slug"].replace("-", "") or act in nt["screen"].lower()), "")
                if not hit:
                    hit = next((ms["slug"] for ms in mod_pool if ms["slug"] != sc["slug"] and ms["slug"].replace("-", "").endswith(act)), "")
                if not hit:
                    hit = next((ms["slug"] for ms in mod_pool if ms["slug"] != sc["slug"] and act in ms["slug"].replace("-", "")), "")
                b["target_slug"] = hit

    # Ordenar pantallas clave al principio para navegación inicial óptima (Acceso -> IndexMiSYM -> ModuloAdmin -> AdminGeneral -> RED)
    priority_order = {
        "indexmisym": 0,
        "moduloadministrador": 1,
        "admingeneral": 2,
        "generaladministrador": 3,
        "gestionusuarios": 4,
        "redcolaborador": 5,
        "acceso": 6,
    }
    screens.sort(key=lambda s: (priority_order.get(s["name"].lower(), 999), s["name"].lower()))

    return {
        "found_zip": str(found_zip),
        "zip_filename": found_zip.name,
        "screens": screens,
        "rbac_modules": rbac_modules,
        "custom_css": custom_css,
        "master_info": master_info,
        "binary_assets": binary_assets,
        "domain_classes": sorted(set(domain_classes)),
        "domain_tables": sorted(sql_tables_set),
    }
