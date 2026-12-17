"""
Oráculo Chronos Universal Frontend Code Builder (ST IA)
Genera frontends completos, ejecutables y fieles 1:1 al diseño, CSS, assets,
pantallas, formularios, tablas maestro-detalle, modales y flujos del proyecto
origen en React 19 / Next.js 16, React Vite / Router v7, Vue 3.5 / Nuxt,
Svelte 5, Astro 5, SolidJS 1.9, Blazor .NET 9, Flutter 3.27 y HTMX 2.
"""
import json
import re
from typing import Any, Dict, List, Optional
from app.schemas.project_schemas import GeneratedFile


def _pascal_ident(raw: str, prefix: str = "Screen") -> str:
    parts = [p for p in re.split(r"[^a-zA-Z0-9]+", raw) if p]
    name = "".join(p[:1].upper() + p[1:] for p in parts)
    if not name or not name[0].isalpha():
        name = f"{prefix}{name}"
    return name


def _safe_proj_slug(project_name: str) -> str:
    return re.sub(r"[^a-zA-Z0-9_-]", "-", (project_name or "oraculo-app").lower()).strip("-") or "oraculo-app"


def _build_legacy_theme_css(project_name: str, master_info: Dict[str, Any], custom_css: str) -> str:
    primary = master_info.get("primary_color") or "#0f172a"
    secondary = master_info.get("secondary_color") or "#1e293b"
    action = master_info.get("action_color") or "#2563eb"
    accent = master_info.get("accent_lime") or "#10b981"
    font_family = master_info.get("font_family") or "Inter, system-ui, -apple-system, sans-serif"

    base_css = f"""/* Sistema de Diseño y Estilos Preservados • {project_name} */
:root {{
  --brand-primary: {primary};
  --brand-secondary: {secondary};
  --brand-action: {action};
  --brand-accent: {accent};
  --brand-bg: #f4f6f9;
  --brand-surface: #ffffff;
  --brand-border: #e2e8f0;
  --brand-text: #0f172a;
  --brand-muted: #64748b;
  --brand-font: {font_family};
}}

* {{ box-sizing: border-box; }}
body {{
  margin: 0;
  font-family: var(--brand-font);
  background: var(--brand-bg);
  color: var(--brand-text);
  -webkit-font-smoothing: antialiased;
}}

.oraculo-shell {{ display: flex; flex-direction: column; min-height: 100vh; }}
.oraculo-topbar {{
  height: 58px; background: var(--brand-primary); color: #fff;
  display: flex; align-items: center; justify-content: space-between;
  padding: 0 1.25rem; box-shadow: 0 2px 10px rgba(0,0,0,0.14); position: sticky; top: 0; z-index: 40;
}}
.oraculo-brand {{ display: flex; align-items: center; gap: 0.75rem; font-weight: 800; font-size: 1rem; color: #fff; text-decoration: none; }}
.oraculo-logo {{ max-height: 34px; border-radius: 6px; background: rgba(255,255,255,0.12); padding: 2px; }}
.oraculo-search {{
  flex: 1; max-width: 360px; margin: 0 1rem;
  background: rgba(255,255,255,0.14); border: 1px solid rgba(255,255,255,0.22);
  border-radius: 999px; padding: 0.42rem 0.9rem; color: #fff; outline: none; font-size: 0.85rem;
}}
.oraculo-search::placeholder {{ color: rgba(255,255,255,0.72); }}
.oraculo-body {{ display: flex; flex: 1; }}
.oraculo-sidebar {{
  width: 268px; flex-shrink: 0; background: #fff; border-right: 1px solid var(--brand-border);
  padding: 1rem 0.75rem; overflow-y: auto; max-height: calc(100vh - 58px); position: sticky; top: 58px;
}}
.oraculo-nav-group {{ font-size: 0.7rem; text-transform: uppercase; letter-spacing: 0.06em; color: var(--brand-muted); font-weight: 800; padding: 0.75rem 0.65rem 0.35rem; }}
.oraculo-nav-link {{
  display: flex; align-items: center; justify-content: space-between; gap: 0.5rem;
  padding: 0.52rem 0.75rem; border-radius: 7px; font-size: 0.84rem; font-weight: 600;
  color: #334155; text-decoration: none; cursor: pointer; margin-bottom: 2px; transition: all 0.14s;
  border: none; background: transparent; width: 100%; text-align: left;
}}
.oraculo-nav-link:hover {{ background: #f1f5f9; color: var(--brand-primary); }}
.oraculo-nav-link.active {{ background: rgba(37, 99, 235, 0.1); color: var(--brand-action); font-weight: 700; }}
.oraculo-main {{ flex: 1; padding: 1.5rem; min-width: 0; display: flex; flex-direction: column; gap: 1.15rem; }}
.oraculo-banner {{
  background: var(--brand-primary); color: #fff; border-radius: 10px;
  padding: 1.15rem 1.4rem; display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 0.75rem;
}}
.oraculo-banner h1 {{ margin: 0; font-size: 1.3rem; font-weight: 800; }}
.oraculo-banner p {{ margin: 0.25rem 0 0; font-size: 0.82rem; opacity: 0.86; }}
.oraculo-card {{
  background: var(--brand-surface); border: 1px solid var(--brand-border);
  border-radius: 10px; padding: 1.15rem; box-shadow: 0 1px 3px rgba(0,0,0,0.05);
}}
.oraculo-grid-cards {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(230px, 1fr)); gap: 0.9rem; }}
.oraculo-form-grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(220px, 1fr)); gap: 0.9rem; align-items: end; }}
.oraculo-field {{ display: flex; flex-direction: column; gap: 0.35rem; }}
.oraculo-field label {{ font-size: 0.78rem; font-weight: 700; color: #334155; }}
.oraculo-input {{
  padding: 0.5rem 0.75rem; border: 1px solid #cbd5e1; border-radius: 6px;
  font-size: 0.85rem; color: #0f172a; background: #fff; width: 100%;
}}
.oraculo-btn {{
  display: inline-flex; align-items: center; gap: 0.45rem; padding: 0.5rem 0.95rem;
  border-radius: 7px; font-weight: 700; font-size: 0.82rem; cursor: pointer;
  border: 1px solid transparent; transition: all 0.15s; text-decoration: none;
}}
.oraculo-btn-primary {{ background: var(--brand-action); color: #fff; }}
.oraculo-btn-corporate {{ background: var(--brand-primary); color: #fff; }}
.oraculo-btn-secondary {{ background: #fff; color: #334155; border-color: #cbd5e1; }}
.oraculo-btn-danger {{ background: #ef4444; color: #fff; }}
.oraculo-table-wrap {{ overflow-x: auto; }}
.oraculo-table {{ width: 100%; border-collapse: collapse; font-size: 0.84rem; }}
.oraculo-table th {{ background: var(--brand-primary); color: #fff; text-align: left; padding: 0.65rem 0.85rem; font-weight: 700; }}
.oraculo-table td {{ padding: 0.6rem 0.85rem; border-bottom: 1px solid var(--brand-border); }}
.oraculo-table tr:hover td {{ background: #f8fafc; }}
.oraculo-nested-row td {{ background: #f8fafc; padding: 0.9rem 1.25rem; }}
.oraculo-modal-backdrop {{
  position: fixed; inset: 0; background: rgba(15,23,42,0.62); backdrop-filter: blur(2px);
  display: flex; align-items: center; justify-content: center; padding: 1rem; z-index: 90;
}}
.oraculo-modal {{
  background: #fff; border-radius: 10px; width: 100%; max-width: 620px; max-height: 90vh;
  overflow-y: auto; box-shadow: 0 24px 48px rgba(0,0,0,0.28);
}}
.oraculo-modal-header {{
  display: flex; align-items: center; justify-content: space-between;
  padding: 0.9rem 1.2rem; background: var(--brand-primary); color: #fff; font-weight: 700;
}}
.oraculo-footer {{
  margin-top: auto; padding: 0.85rem 1.4rem; background: #fff;
  border-top: 1px solid var(--brand-border); font-size: 0.76rem; color: var(--brand-muted);
  display: flex; justify-content: space-between; flex-wrap: wrap; gap: 0.5rem;
}}
@media (max-width: 900px) {{ .oraculo-sidebar {{ display: none; }} }}
"""
    if custom_css and custom_css.strip():
        return base_css + "\n/* === CSS EXTRAÍDO DIRECTAMENTE DEL PROYECTO ORIGINAL === */\n" + custom_css[:65000]
    return base_css


def _catalog_payload(project_name: str, screens: List[Dict[str, Any]], rbac_modules: List[Dict[str, Any]], master_info: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "projectName": project_name,
        "title": master_info.get("title") or project_name,
        "hasSidebar": bool(master_info.get("has_sidebar", True)),
        "primaryColor": master_info.get("primary_color", "#0f172a"),
        "secondaryColor": master_info.get("secondary_color", "#1e293b"),
        "actionColor": master_info.get("action_color", "#2563eb"),
        "logoApp": master_info.get("logo_app", ""),
        "navLinks": master_info.get("nav_links", []),
        "modules": rbac_modules,
        "screens": screens,
    }


def _react_family(
    project_name: str,
    frontend_stack: str,
    screens: List[Dict[str, Any]],
    rbac_modules: List[Dict[str, Any]],
    master_info: Dict[str, Any],
    custom_css: str,
    _p,
) -> List[GeneratedFile]:
    slug = _safe_proj_slug(project_name)
    is_next = "next" in frontend_stack
    is_router_v7 = "router" in frontend_stack or "remix" in frontend_stack
    catalog_json = json.dumps(_catalog_payload(project_name, screens, rbac_modules, master_info), ensure_ascii=False, indent=2)
    files: List[GeneratedFile] = []

    deps = {
        "react": "^19.3.0",
        "react-dom": "^19.3.0",
        "lucide-react": "^1.72.0",
    }
    dev_deps = {
        "@types/react": "^19.0.0",
        "@types/react-dom": "^19.0.0",
        "typescript": "^5.7.0",
    }
    scripts: Dict[str, str] = {}
    if is_next:
        deps["next"] = "16.4.6"
        scripts = {"dev": "next dev -p 4200", "build": "next build", "start": "next start -p 4200"}
    else:
        deps["react-router-dom"] = "^7.5.0" if is_router_v7 else "^7.4.0"
        dev_deps["vite"] = "^6.2.0"
        dev_deps["@vitejs/plugin-react"] = "^4.3.4"
        scripts = {"dev": "vite --port 4200", "build": "vite build", "preview": "vite preview --port 4200"}

    files.append(GeneratedFile(
        path=_p("package.json"),
        content=json.dumps({"name": slug, "version": "3.0.0", "private": True, "scripts": scripts, "dependencies": deps, "devDependencies": dev_deps}, indent=2),
        description=f"Manifiesto React 19 ({frontend_stack})",
        language="json",
    ))

    files.append(GeneratedFile(
        path=_p("tsconfig.json"),
        content=json.dumps({
            "compilerOptions": {
                "target": "ES2022",
                "lib": ["DOM", "DOM.Iterable", "ES2022"],
                "module": "ESNext",
                "moduleResolution": "bundler",
                "jsx": "preserve" if is_next else "react-jsx",
                "strict": True,
                "esModuleInterop": True,
                "skipLibCheck": True,
                "noEmit": True,
            },
            "include": ["src", "next-env.d.ts"] if is_next else ["src"],
        }, indent=2),
        description="Configuración TypeScript React 19",
        language="json",
    ))

    files.append(GeneratedFile(
        path=_p("src/styles/legacy-theme.css"),
        content=_build_legacy_theme_css(project_name, master_info, custom_css),
        description="CSS y paleta de marca preservados 1:1 del proyecto origen",
        language="css",
    ))

    files.append(GeneratedFile(
        path=_p("src/catalog/screensCatalog.ts"),
        content=f"""export interface FieldOption {{ value: string; label: string; }}
export interface ScreenField {{ name: string; label: string; type: string; required?: boolean; options?: FieldOption[]; }}
export interface ScreenTableColumn {{ data_field: string; header_text: string; type?: string; [extra: string]: any; }}
export interface ScreenTable {{ id: string; name: string; columns: ScreenTableColumn[]; checkbox_columns?: PermissionColumn[]; is_nested?: boolean; parent_table_id?: string; relation_role?: string; allow_paging?: boolean; page_size?: number; allow_sorting?: boolean; [extra: string]: any; }}
export interface ScreenSection {{ kind: string; title: string; subtitle?: string; items?: string[]; }}
export interface ScreenButton {{ id: string; label: string; action: string; is_modal?: boolean; target_slug?: string; [extra: string]: any; }}
export interface NavTarget {{ screen: string; slug: string; label: string; image_url?: string; [extra: string]: any; }}
export interface PermissionColumn {{ id: string; key: string; label: string; }}

export interface ScreenDefinition {{
  name: string;
  slug: string;
  title: string;
  module_id: number;
  archetype: string;
  master_layout?: string;
  banner_color: string;
  back_slug: string;
  source_path?: string;
  fields: ScreenField[];
  modal_fields: ScreenField[];
  buttons: ScreenButton[];
  tables: ScreenTable[];
  permission_columns?: PermissionColumn[];
  permission_scope?: string;
  nav_targets: NavTarget[];
  sections?: ScreenSection[];
  embedded_viewers?: {{ type: string; label: string; src?: string }}[];
  has_modals?: boolean;
  [extra: string]: any;
}}

export interface ProjectCatalog {{
  projectName: string;
  title: string;
  hasSidebar: boolean;
  primaryColor: string;
  secondaryColor: string;
  actionColor: string;
  logoApp: string;
  navLinks: {{ label: string; slug: string; href: string }}[];
  modules: {{ id: number; key: string; label: string; category: string; admin_screen?: string; user_screen?: string; prop?: string; [extra: string]: any }}[];
  screens: ScreenDefinition[];
}}

export const PROJECT_CATALOG: ProjectCatalog = {catalog_json};
""",
        description=f"Catálogo AST completo con {len(screens)} pantallas y metadata original",
        language="typescript",
    ))

    files.append(GeneratedFile(
        path=_p("src/services/apiClient.ts"),
        content="""export const API_BASE = typeof window !== 'undefined' ? (((globalThis as any).process?.env?.NEXT_PUBLIC_API_URL) || '') : '';

export async function fetchScreenRecords(slug: string, tableId: string): Promise<Record<string, any>[]> {
  try {
    const res = await fetch(`${API_BASE}/api/screens/${encodeURIComponent(slug)}/records?tableId=${encodeURIComponent(tableId)}`);
    if (res.ok) return await res.json();
  } catch { /* fallback local state */ }
  return [];
}

export async function createScreenRecord(slug: string, tableId: string, payload: Record<string, any>, parentRecordId?: number) {
  try {
    const res = await fetch(`${API_BASE}/api/screens/${encodeURIComponent(slug)}/records`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ tableId, parentRecordId, payload }),
    });
    if (res.ok) return await res.json();
  } catch { /* offline optimistic */ }
  return { id: Date.now(), ...payload };
}

export async function updateScreenRecord(slug: string, id: number, payload: Record<string, any>) {
  try {
    const res = await fetch(`${API_BASE}/api/screens/${encodeURIComponent(slug)}/records/${id}`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ payload }),
    });
    if (res.ok) return await res.json();
  } catch { /* offline optimistic */ }
  return { id, ...payload };
}

export async function deleteScreenRecord(slug: string, id: number): Promise<boolean> {
  try {
    const res = await fetch(`${API_BASE}/api/screens/${encodeURIComponent(slug)}/records/${id}`, { method: 'DELETE' });
    return res.ok;
  } catch {
    return false;
  }
}
""",
        description="Cliente REST completo (GET/POST/PUT/DELETE) conectado al backend modernizado",
        language="typescript",
    ))

    use_client = "'use client';\n\n" if is_next else ""
    nav_import = "import Link from 'next/link';\nimport { useRouter } from 'next/navigation';" if is_next else "import { Link, useNavigate } from 'react-router-dom';"
    nav_hook = "const router = useRouter();" if is_next else "const navigate = useNavigate();"
    go_call = "router.push(`/${target}`)" if is_next else "navigate(`/${target}`)"
    link_prop = "href" if is_next else "to"

    files.append(GeneratedFile(
        path=_p("src/components/DynamicScreenView.tsx"),
        content=f"""{use_client}import React, {{ useEffect, useState }} from 'react';
{nav_import}
import {{ ScreenDefinition }} from '../catalog/screensCatalog';
import {{ API_BASE, createScreenRecord, deleteScreenRecord, fetchScreenRecords, updateScreenRecord }} from '../services/apiClient';

export function DynamicScreenView({{ screen }}: {{ screen: ScreenDefinition }}) {{
  {nav_hook}
  const [filterValues, setFilterValues] = useState<Record<string, string>>({{}});
  const [modalValues, setModalValues] = useState<Record<string, string>>({{}});
  const [rowsByTable, setRowsByTable] = useState<Record<string, Record<string, any>[]>>({{}});
  const [expandedRowId, setExpandedRowId] = useState<number | null>(null);
  const [modalOpen, setModalOpen] = useState(false);
  const [editingId, setEditingId] = useState<number | null>(null);
  const [toast, setToast] = useState('');
  const [permRows, setPermRows] = useState<any[]>([]);
  const [permCols, setPermCols] = useState<any[]>([]);
  const [page, setPage] = useState(1);
  const [sortCol, setSortCol] = useState<string>('');
  const [sortDir, setSortDir] = useState<'asc' | 'desc'>('asc');

  const isPermMatrix = screen.archetype === 'permission_submatrix';
  const masterTable = screen.tables.find((t) => !t.is_nested && t.relation_role !== 'child_detail') || screen.tables[0];
  const childTables = screen.tables.filter((t) => t.id !== masterTable?.id);
  const masterRows = masterTable ? (rowsByTable[masterTable.id] || []) : [];
  const sortedMasterRows = sortCol
    ? [...masterRows].sort((a, b) => {{
        const av = String(a[sortCol] ?? '');
        const bv = String(b[sortCol] ?? '');
        return (sortDir === 'asc' ? 1 : -1) * av.localeCompare(bv, 'es', {{ numeric: true, sensitivity: 'base' }});
      }})
    : masterRows;
  const pageSize = Math.max(1, masterTable?.page_size || 15);
  const totalPages = Math.max(1, Math.ceil(sortedMasterRows.length / pageSize));
  const currentPage = Math.min(page, totalPages);
  const pagedMasterRows = masterTable?.allow_paging === false
    ? sortedMasterRows
    : sortedMasterRows.slice((currentPage - 1) * pageSize, currentPage * pageSize);

  const toggleSort = (field: string) => {{
    if (!masterTable?.allow_sorting) return;
    if (sortCol === field) setSortDir((d) => (d === 'asc' ? 'desc' : 'asc'));
    else {{ setSortCol(field); setSortDir('asc'); }}
    setPage(1);
  }};

  useEffect(() => {{
    let active = true;
    setPage(1);
    setSortCol('');
    setSortDir('asc');
    (async () => {{
      if (isPermMatrix) {{
        const cols = screen.permission_columns || [];
        const keys = cols.map((c) => c.key).join(',');
        try {{
          const r = await fetch(`${{API_BASE}}/api/v1/sub-permissions/${{encodeURIComponent(screen.slug)}}?keys=${{encodeURIComponent(keys)}}&scope=${{encodeURIComponent(screen.permission_scope || 'collaborators')}}`);
          if (r.ok) {{
            const data = await r.json();
            if (active) {{
              setPermCols(data.permissionColumns || cols);
              setPermRows(data.rows || []);
            }}
            return;
          }}
        }} catch {{}}
        if (active) {{
          setPermCols(cols);
          setPermRows([
            {{ targetId: 'USR-01', targetName: 'Administrador', email: 'admin@empresa.local', permissions: Object.fromEntries(cols.map((c) => [c.key, true])) }},
            {{ targetId: 'USR-02', targetName: 'Operador Estándar', email: 'operador@empresa.local', permissions: Object.fromEntries(cols.map((c) => [c.key, false])) }}
          ]);
        }}
        return;
      }}
      const loaded: Record<string, Record<string, any>[]> = {{}};
      for (const tbl of screen.tables) {{
        const serverRows = await fetchScreenRecords(screen.slug, tbl.id);
        if (serverRows.length > 0) {{
          loaded[tbl.id] = serverRows;
        }} else {{
          const sample: Record<string, any> = {{ id: 1 }};
          tbl.columns.forEach((c, idx) => {{
            sample[c.data_field] = idx === 0 ? `${{screen.title}} #101` : 'Operativo';
          }});
          loaded[tbl.id] = [sample];
        }}
      }}
      if (active) setRowsByTable(loaded);
    }})();
    return () => {{ active = false; }};
  }}, [screen.slug]);

  const handleSaveRecord = async (e: React.FormEvent) => {{
    e.preventDefault();
    const targetTable = masterTable?.id || 'main';
    if (editingId !== null) {{
      const updated = await updateScreenRecord(screen.slug, editingId, modalValues);
      setRowsByTable((prev) => ({{
        ...prev,
        [targetTable]: (prev[targetTable] || []).map((r) => (Number(r.id) === editingId ? {{ ...r, ...updated }} : r)),
      }}));
      setEditingId(null);
      setModalValues({{}});
      setModalOpen(false);
      setToast('Registro actualizado correctamente');
      setTimeout(() => setToast(''), 2500);
      return;
    }}
    const created = await createScreenRecord(screen.slug, targetTable, modalValues);
    setRowsByTable((prev) => ({{
      ...prev,
      [targetTable]: [created, ...(prev[targetTable] || [])],
    }}));
    setPage(1);
    setModalValues({{}});
    setModalOpen(false);
    setToast('Registro guardado correctamente');
    setTimeout(() => setToast(''), 2500);
  }};

  const handleDeleteRecord = async (id: number) => {{
    const targetTable = masterTable?.id || 'main';
    await deleteScreenRecord(screen.slug, id);
    setRowsByTable((prev) => ({{
      ...prev,
      [targetTable]: (prev[targetTable] || []).filter((r) => Number(r.id) !== id),
    }}));
    setToast(`Registro #${{id}} eliminado`);
    setTimeout(() => setToast(''), 2500);
  }};

  return (
    <div style={{{{ display: 'flex', flexDirection: 'column', gap: '1rem' }}}}>
      <div className="oraculo-banner" style={{{{ background: screen.banner_color || 'var(--brand-primary)' }}}}>
        <div>
          <h1>{{screen.title}}</h1>
          <p>{{screen.source_path ? `Origen: ${{screen.source_path}}` : screen.name}} • Arquetipo: {{screen.archetype}}</p>
        </div>
        <div style={{{{ display: 'flex', gap: '0.5rem', flexWrap: 'wrap' }}}}>
          {{!isPermMatrix && (screen.has_modals || screen.modal_fields.length > 0) && (
            <button type="button" className="oraculo-btn oraculo-btn-primary" onClick={{() => {{ setEditingId(null); setModalValues({{}}); setModalOpen(true); }}}}>
              + Nuevo Registro
            </button>
          )}}
          {{screen.buttons.map((b) => (
            <button
              key={{b.id}}
              type="button"
              className="oraculo-btn oraculo-btn-secondary"
              onClick={{() => {{
                if (b.is_modal) setModalOpen(true);
                else if (b.target_slug) {{ const target = b.target_slug; {go_call}; }}
                else setToast(`Acción "${{b.label}}" ejecutada`);
              }}}}
            >
              {{b.label}}
            </button>
          ))}}
        </div>
      </div>

      {{toast && (
        <div className="oraculo-card" style={{{{ borderColor: '#10b981', background: '#ecfdf5', color: '#065f46', fontWeight: 700 }}}}>
          {{toast}}
        </div>
      )}}

      {{screen.sections && screen.sections.length > 0 && (
        <div className="oraculo-grid-cards">
          {{screen.sections.map((sec, i) => (
            <div key={{i}} className="oraculo-card">
              <h3 style={{{{ margin: '0 0 0.4rem', fontSize: '0.98rem', color: 'var(--brand-primary)' }}}}>{{sec.title}}</h3>
              {{sec.subtitle && <p style={{{{ margin: 0, fontSize: '0.82rem', color: 'var(--brand-muted)' }}}}>{{sec.subtitle}}</p>}}
              {{sec.items && (
                <div style={{{{ display: 'flex', flexWrap: 'wrap', gap: '0.4rem', marginTop: '0.55rem' }}}}>
                  {{sec.items.map((it, idx) => (
                    <span key={{idx}} style={{{{ fontSize: '0.75rem', padding: '0.2rem 0.55rem', background: '#f1f5f9', borderRadius: 999 }}}}>{{it}}</span>
                  ))}}
                </div>
              )}}
            </div>
          ))}}
        </div>
      )}}

      {{screen.nav_targets.length > 0 && (
        <div className="oraculo-card">
          <h3 style={{{{ margin: '0 0 0.7rem', fontSize: '0.92rem' }}}}>Navegación y Flujo Original</h3>
          <div style={{{{ display: 'flex', flexWrap: 'wrap', gap: '0.55rem' }}}}>
            {{screen.nav_targets.map((nt) => (
              <Link key={{nt.slug}} {link_prop}={{`/${{nt.slug}}`}} className="oraculo-btn oraculo-btn-secondary">
                {{nt.label}} →
              </Link>
            ))}}
          </div>
        </div>
      )}}

      {{screen.fields.length > 0 && (
        <div className="oraculo-card">
          <h3 style={{{{ margin: '0 0 0.85rem', fontSize: '0.95rem' }}}}>Campos y Filtros</h3>
          <div className="oraculo-form-grid">
            {{screen.fields.map((f) => (
              <div key={{f.name}} className="oraculo-field">
                <label htmlFor={{f.name}}>{{f.label}}</label>
                {{f.type === 'select' ? (
                  <select
                    id={{f.name}}
                    className="oraculo-input"
                    value={{filterValues[f.name] || ''}}
                    onChange={{(e) => setFilterValues((p) => ({{ ...p, [f.name]: e.target.value }}))}}
                  >
                    <option value="">Todos...</option>
                    {{(f.options || []).map((opt) => (
                      <option key={{opt.value}} value={{opt.value}}>{{opt.label}}</option>
                    ))}}
                  </select>
                ) : (
                  <input
                    id={{f.name}}
                    type={{f.type === 'number' || f.type === 'date' || f.type === 'email' || f.type === 'password' ? f.type : 'text'}}
                    className="oraculo-input"
                    value={{filterValues[f.name] || ''}}
                    onChange={{(e) => setFilterValues((p) => ({{ ...p, [f.name]: e.target.value }}))}}
                    placeholder={{f.label}}
                  />
                )}}
              </div>
            ))}}
          </div>
        </div>
      )}}

      {{isPermMatrix && (
        <div className="oraculo-card">
          <h3 style={{{{ margin: '0 0 0.8rem', fontSize: '0.95rem' }}}}>Matriz Interactiva de Sub-Permisos</h3>
          <div className="oraculo-table-wrap">
            <table className="oraculo-table">
              <thead>
                <tr>
                  <th>Usuario / Recurso</th>
                  <th>Detalle</th>
                  {{permCols.map((c: any) => <th key={{c.key}} style={{{{ textAlign: 'center' }}}}>{{c.label}}</th>)}}
                </tr>
              </thead>
              <tbody>
                {{permRows.map((row: any) => (
                  <tr key={{row.targetId}}>
                    <td><strong>{{row.targetName}}</strong></td>
                    <td>{{row.email || row.department || row.targetId}}</td>
                    {{permCols.map((c: any) => (
                      <td key={{c.key}} style={{{{ textAlign: 'center' }}}}>
                        <input
                          type="checkbox"
                          checked={{!!row.permissions?.[c.key]}}
                          onChange={{async (e) => {{
                            const allowed = e.target.checked;
                            setPermRows((prev) => prev.map((r) => r.targetId === row.targetId ? {{ ...r, permissions: {{ ...(r.permissions || {{}}), [c.key]: allowed }} }} : r));
                            try {{
                              await fetch(`${{API_BASE}}/api/v1/sub-permissions/${{encodeURIComponent(screen.slug)}}/toggle`, {{
                                method: 'POST', headers: {{ 'Content-Type': 'application/json' }},
                                body: JSON.stringify({{ targetId: row.targetId, targetName: row.targetName, permissionKey: c.key, allowed }}),
                              }});
                            }} catch {{}}
                            setToast(`${{row.targetName}}: "${{c.key}}" ${{allowed ? 'habilitado' : 'revocado'}}`);
                            setTimeout(() => setToast(''), 2500);
                          }}}}
                        />
                      </td>
                    ))}}
                  </tr>
                ))}}
              </tbody>
            </table>
          </div>
        </div>
      )}}

      {{!isPermMatrix && masterTable && (
        <div className="oraculo-card">
          <h3 style={{{{ margin: '0 0 0.8rem', fontSize: '0.95rem' }}}}>{{masterTable.name}}</h3>
          <div className="oraculo-table-wrap">
            <table className="oraculo-table">
              <thead>
                <tr>
                  {{childTables.length > 0 && <th style={{{{ width: 88 }}}}>Detalle</th>}}
                  {{masterTable.columns.map((c) => (
                    <th
                      key={{c.data_field}}
                      onClick={{() => toggleSort(c.data_field)}}
                      style={{{{ cursor: masterTable.allow_sorting ? 'pointer' : 'default' }}}}
                    >
                      {{c.header_text}}
                      {{sortCol === c.data_field ? (sortDir === 'asc' ? ' ▲' : ' ▼') : ''}}
                    </th>
                  ))}}
                  <th style={{{{ width: 130 }}}}>Acciones</th>
                </tr>
              </thead>
              <tbody>
                {{pagedMasterRows.map((row, rIdx) => {{
                  const rid = Number(row.id ?? rIdx);
                  const isExp = expandedRowId === rid;
                  return (
                    <React.Fragment key={{rid}}>
                      <tr>
                        {{childTables.length > 0 && (
                          <td>
                            <button
                              type="button"
                              className="oraculo-btn oraculo-btn-secondary"
                              onClick={{() => setExpandedRowId(isExp ? null : rid)}}
                            >
                              {{isExp ? 'Ocultar' : '+ Ver'}}
                            </button>
                          </td>
                        )}}
                        {{masterTable.columns.map((c) => <td key={{c.data_field}}>{{String(row[c.data_field] ?? '—')}}</td>)}}
                        <td style={{{{ display: 'flex', gap: '0.35rem' }}}}>
                          <button type="button" className="oraculo-btn oraculo-btn-secondary" style={{{{ padding: '0.25rem 0.5rem', fontSize: '0.72rem' }}}} onClick={{() => {{ setEditingId(rid); setModalValues({{ ...row }}); setModalOpen(true); }}}}>Editar</button>
                          <button type="button" className="oraculo-btn oraculo-btn-danger" style={{{{ padding: '0.25rem 0.5rem', fontSize: '0.72rem' }}}} onClick={{() => handleDeleteRecord(rid)}}>✕</button>
                        </td>
                      </tr>
                      {{isExp && childTables.length > 0 && (
                        <tr className="oraculo-nested-row">
                          <td colSpan={{masterTable.columns.length + 2}}>
                            {{childTables.map((ct) => (
                              <div key={{ct.id}} style={{{{ marginBottom: '0.65rem' }}}}>
                                <strong>{{ct.name}}</strong>
                                <table className="oraculo-table" style={{{{ marginTop: '0.35rem' }}}}>
                                  <thead><tr>{{ct.columns.map((cc) => <th key={{cc.data_field}}>{{cc.header_text}}</th>)}}</tr></thead>
                                  <tbody>
                                    {{(rowsByTable[ct.id] || []).map((cr, ci) => (
                                      <tr key={{ci}}>{{ct.columns.map((cc) => <td key={{cc.data_field}}>{{String(cr[cc.data_field] ?? '—')}}</td>)}}</tr>
                                    ))}}
                                  </tbody>
                                </table>
                              </div>
                            ))}}
                          </td>
                        </tr>
                      )}}
                    </React.Fragment>
                  );
                }})}}
              </tbody>
            </table>
          </div>
          {{masterTable.allow_paging !== false && (
            <div style={{{{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginTop: '0.75rem', fontSize: '0.78rem', color: 'var(--brand-muted)', flexWrap: 'wrap', gap: '0.5rem' }}}}>
              <span>
                Mostrando {{pagedMasterRows.length}} de {{sortedMasterRows.length}} registros • Pág. {{currentPage}} de {{totalPages}} (límite {{pageSize}} filas)
              </span>
              {{totalPages > 1 && (
                <div style={{{{ display: 'flex', gap: '0.4rem' }}}}>
                  <button type="button" className="oraculo-btn oraculo-btn-secondary" disabled={{currentPage <= 1}} onClick={{() => setPage((p) => Math.max(1, p - 1))}}>
                    ‹ Anterior
                  </button>
                  <button type="button" className="oraculo-btn oraculo-btn-secondary" disabled={{currentPage >= totalPages}} onClick={{() => setPage((p) => Math.min(totalPages, p + 1))}}>
                    Siguiente ›
                  </button>
                </div>
              )}}
            </div>
          )}}
        </div>
      )}}

      {{modalOpen && (
        <div className="oraculo-modal-backdrop" onClick={{() => setModalOpen(false)}}>
          <div className="oraculo-modal" onClick={{(e) => e.stopPropagation()}}>
            <div className="oraculo-modal-header">
              <span>Nuevo Registro • {{screen.title}}</span>
              <button type="button" className="oraculo-btn oraculo-btn-secondary" onClick={{() => setModalOpen(false)}}>✕</button>
            </div>
            <form onSubmit={{handleSaveRecord}} style={{{{ padding: '1.15rem', display: 'flex', flexDirection: 'column', gap: '0.85rem' }}}}>
              {{(screen.modal_fields.length > 0 ? screen.modal_fields : screen.fields).map((mf) => (
                <div key={{mf.name}} className="oraculo-field">
                  <label>{{mf.label}}{{mf.required && <span style={{{{ color: '#dc2626', marginLeft: 3 }}}}>*</span>}}</label>
                  <input
                    className="oraculo-input"
                    value={{modalValues[mf.name] || ''}}
                    onChange={{(e) => setModalValues((p) => ({{ ...p, [mf.name]: e.target.value }}))}}
                    required={{!!mf.required}}
                  />
                </div>
              ))}}
              <button type="submit" className="oraculo-btn oraculo-btn-primary">Guardar</button>
            </form>
          </div>
        </div>
      )}}
    </div>
  );
}}
""",
        description="Renderizador React 19 dinámico fiel a secciones, formularios, grillas maestro-detalle y modales",
        language="typescript",
    ))

    files.append(GeneratedFile(
        path=_p("src/components/AppShell.tsx"),
        content=f"""{use_client}import React, {{ useState }} from 'react';
{nav_import}
import {{ PROJECT_CATALOG }} from '../catalog/screensCatalog';

export function AppShell({{ children, activeSlug }}: {{ children: React.ReactNode; activeSlug?: string }}) {{
  const [search, setSearch] = useState('');
  const q = search.trim().toLowerCase();
  const filtered = q
    ? PROJECT_CATALOG.screens.filter((s) => s.title.toLowerCase().includes(q) || s.slug.includes(q))
    : PROJECT_CATALOG.screens;

  return (
    <div className="oraculo-shell">
      <header className="oraculo-topbar">
        <Link {link_prop}="/" className="oraculo-brand">
          {{PROJECT_CATALOG.logoApp && <img src={{PROJECT_CATALOG.logoApp}} alt={{PROJECT_CATALOG.title}} className="oraculo-logo" />}}
          <span>{{PROJECT_CATALOG.title}}</span>
        </Link>
        <input
          type="search"
          className="oraculo-search"
          placeholder="Buscar pantalla o módulo..."
          value={{search}}
          onChange={{(e) => setSearch(e.target.value)}}
        />
        <span style={{{{ fontSize: '0.78rem', opacity: 0.9 }}}}>{{PROJECT_CATALOG.screens.length}} vistas</span>
      </header>
      <div className="oraculo-body">
        {{PROJECT_CATALOG.hasSidebar && (
          <aside className="oraculo-sidebar">
            <div className="oraculo-nav-group">Navegación del Sistema</div>
            {{filtered.map((s) => (
              <Link
                key={{s.slug}}
                {link_prop}={{`/${{s.slug}}`}}
                className={{`oraculo-nav-link ${{activeSlug === s.slug ? 'active' : ''}}`}}
              >
                <span>{{s.title}}</span>
              </Link>
            ))}}
          </aside>
        )}}
        <main className="oraculo-main">
          {{children}}
          <footer className="oraculo-footer">
            <span>{{PROJECT_CATALOG.projectName}} • Portal Empresarial</span>
            <span>Versión Plataforma v3.0.0 • © Software Technologies</span>
          </footer>
        </main>
      </div>
    </div>
  );
}}
""",
        description="Shell maestro React preservando topbar/sidebar, logo, colores y navegación del repositorio",
        language="typescript",
    ))

    # Generar 1 componente de página real por cada pantalla extraída del proyecto
    if is_next:
        files.append(GeneratedFile(
            path=_p("next.config.ts"),
            content="""import type { NextConfig } from 'next';
const nextConfig: NextConfig = {
  async rewrites() {
    return [{ source: '/api/:path*', destination: `${process.env.BACKEND_INTERNAL_URL || 'http://backend:8080'}/api/:path*` }];
  },
};
export default nextConfig;
""",
            description="Next.js 16 proxy /api hacia el backend",
            language="typescript",
        ))
        files.append(GeneratedFile(
            path=_p("src/app/layout.tsx"),
            content=f"""import '../styles/legacy-theme.css';
import type {{ Metadata }} from 'next';
export const metadata: Metadata = {{ title: '{master_info.get("title") or project_name}' }};
export default function RootLayout({{ children }}: {{ children: React.ReactNode }}) {{
  return <html lang="es"><body>{{children}}</body></html>;
}}
""",
            description="Layout raíz Next.js 16 App Router",
            language="typescript",
        ))
        first_slug = screens[0]["slug"] if screens else "index"
        files.append(GeneratedFile(
            path=_p("src/app/page.tsx"),
            content=f"""import {{ redirect }} from 'next/navigation';
export default function HomePage() {{
  redirect('/{first_slug}');
}}
""",
            description="Redirección raíz hacia la pantalla inicial real",
            language="typescript",
        ))
        files.append(GeneratedFile(
            path=_p("src/app/[slug]/page.tsx"),
            content="""'use client';
import { useParams } from 'next/navigation';
import { AppShell } from '../../components/AppShell';
import { DynamicScreenView } from '../../components/DynamicScreenView';
import { PROJECT_CATALOG } from '../../catalog/screensCatalog';

export default function ScreenRoutePage() {
  const params = useParams<{ slug: string }>();
  const screen = PROJECT_CATALOG.screens.find((s) => s.slug === params?.slug) || PROJECT_CATALOG.screens[0];
  return (
    <AppShell activeSlug={screen.slug}>
      <DynamicScreenView screen={screen} />
    </AppShell>
  );
}
""",
            description="Enrutador App Router para todas las pantallas extraídas",
            language="typescript",
        ))
        for s in screens[:60]:
            p_cls = _pascal_ident(s["name"], "Screen")
            files.append(GeneratedFile(
                path=_p(f"src/pages-generated/{p_cls}Page.tsx"),
                content=f"""'use client';
import {{ PROJECT_CATALOG }} from '../catalog/screensCatalog';
import {{ AppShell }} from '../components/AppShell';
import {{ DynamicScreenView }} from '../components/DynamicScreenView';

export default function {p_cls}Page() {{
  const screen = PROJECT_CATALOG.screens.find((s) => s.slug === '{s["slug"]}') || PROJECT_CATALOG.screens[0];
  return (
    <AppShell activeSlug="{s['slug']}">
      <DynamicScreenView screen={{screen}} />
    </AppShell>
  );
}}
""",
                description=f"Página transmutada desde {s.get('source_path') or s['name']}",
                language="typescript",
            ))
    else:
        files.append(GeneratedFile(
            path=_p("index.html"),
            content=f"""<!doctype html>
<html lang="es">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>{master_info.get("title") or project_name}</title>
  </head>
  <body>
    <div id="root"></div>
    <script type="module" src="/src/main.tsx"></script>
  </body>
</html>
""",
            description="HTML raíz Vite React 19",
            language="html",
        ))
        files.append(GeneratedFile(
            path=_p("vite.config.ts"),
            content="""import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

export default defineConfig({
  plugins: [react()],
  server: { port: 4200, proxy: { '/api': 'http://localhost:5000' } },
});
""",
            description="Configuración Vite + proxy API",
            language="typescript",
        ))
        files.append(GeneratedFile(
            path=_p("src/main.tsx"),
            content="""import React from 'react';
import ReactDOM from 'react-dom/client';
import { BrowserRouter } from 'react-router-dom';
import './styles/legacy-theme.css';
import App from './App';

ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <BrowserRouter>
      <App />
    </BrowserRouter>
  </React.StrictMode>
);
""",
            description="Bootstrap React 19",
            language="typescript",
        ))
        route_imports = []
        route_items = []
        for s in screens:
            p_cls = _pascal_ident(s["name"], "Screen")
            route_imports.append(f"import {{ {p_cls}Page }} from './pages/{p_cls}Page';")
            route_items.append(f"        <Route path=\"/{s['slug']}\" element={{<{p_cls}Page />}} />")
            files.append(GeneratedFile(
                path=_p(f"src/pages/{p_cls}Page.tsx"),
                content=f"""import {{ PROJECT_CATALOG }} from '../catalog/screensCatalog';
import {{ AppShell }} from '../components/AppShell';
import {{ DynamicScreenView }} from '../components/DynamicScreenView';

export function {p_cls}Page() {{
  const screen = PROJECT_CATALOG.screens.find((s) => s.slug === '{s["slug"]}') || PROJECT_CATALOG.screens[0];
  return (
    <AppShell activeSlug="{s['slug']}">
      <DynamicScreenView screen={{screen}} />
    </AppShell>
  );
}}
""",
                description=f"Componente React 19 transmutado de {s.get('source_path') or s['name']}",
                language="typescript",
            ))
        default_slug = screens[0]["slug"] if screens else "inicio"
        files.append(GeneratedFile(
            path=_p("src/App.tsx"),
            content=f"""import {{ Navigate, Route, Routes }} from 'react-router-dom';
{chr(10).join(route_imports)}

export default function App() {{
  return (
    <Routes>
{chr(10).join(route_items)}
      <Route path="*" element={{<Navigate to="/{default_slug}" replace />}} />
    </Routes>
  );
}}
""",
            description=f"Router React con las {len(screens)} pantallas transmutadas",
            language="typescript",
        ))
        files.append(GeneratedFile(
            path=_p("nginx.conf"),
            content="""server {
    listen 80;
    root /usr/share/nginx/html;
    index index.html;
    client_max_body_size 25m;
    gzip on;
    gzip_types text/plain text/css application/json application/javascript text/xml application/xml;
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header Referrer-Policy "strict-origin-when-cross-origin" always;
    location /api/ { proxy_pass http://backend:8080/api/; proxy_set_header Host $host; proxy_set_header X-Real-IP $remote_addr; }
    location = /index.html { expires -1; try_files $uri =404; }
    location ~* \.(?:js|mjs|css|map)$ { try_files $uri =404; expires 1y; }
    location / { try_files $uri $uri/ /index.html; }
}
""",
            description="Configuración Nginx SPA endurecida con proxy al backend",
            language="nginx",
        ))

    dockerfile = (
        """FROM node:22-alpine AS builder
WORKDIR /app
COPY package*.json ./
RUN npm install
COPY . .
RUN npm run build
EXPOSE 4200
CMD ["npm", "run", "start"]
"""
        if is_next
        else """FROM node:22-alpine AS builder
WORKDIR /app
COPY package*.json ./
RUN npm install
COPY . .
RUN npm run build

FROM nginx:alpine
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=builder /app/dist /usr/share/nginx/html
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
"""
    )
    files.append(GeneratedFile(path=_p("Dockerfile"), content=dockerfile, description=f"Dockerfile React 19 ({frontend_stack})", language="dockerfile"))
    return files


def _vue_family(
    project_name: str,
    screens: List[Dict[str, Any]],
    rbac_modules: List[Dict[str, Any]],
    master_info: Dict[str, Any],
    custom_css: str,
    _p,
) -> List[GeneratedFile]:
    slug = _safe_proj_slug(project_name)
    catalog_json = json.dumps(_catalog_payload(project_name, screens, rbac_modules, master_info), ensure_ascii=False, indent=2)
    files: List[GeneratedFile] = [
        GeneratedFile(
            path=_p("package.json"),
            content=json.dumps({
                "name": slug,
                "version": "3.0.0",
                "private": True,
                "scripts": {"dev": "vite --port 4200", "build": "vite build", "preview": "vite preview --port 4200"},
                "dependencies": {"vue": "^3.5.13", "vue-router": "^4.5.0", "pinia": "^3.0.1"},
                "devDependencies": {"@vitejs/plugin-vue": "^5.2.1", "typescript": "^5.7.0", "vite": "^6.2.0"},
            }, indent=2),
            description="Manifiesto Vue 3.5 Composition API + Pinia + Router",
            language="json",
        ),
        GeneratedFile(
            path=_p("index.html"),
            content=f"""<!doctype html>
<html lang="es"><head><meta charset="UTF-8" /><meta name="viewport" content="width=device-width, initial-scale=1.0" /><title>{master_info.get("title") or project_name}</title></head><body><div id="app"></div><script type="module" src="/src/main.ts"></script></body></html>
""",
            description="HTML raíz Vue 3.5",
            language="html",
        ),
        GeneratedFile(
            path=_p("vite.config.ts"),
            content="""import { defineConfig } from 'vite';
import vue from '@vitejs/plugin-vue';
export default defineConfig({ plugins: [vue()], server: { port: 4200, proxy: { '/api': 'http://localhost:5000' } } });
""",
            description="Configuración Vite Vue 3.5",
            language="typescript",
        ),
        GeneratedFile(
            path=_p("src/assets/legacy-theme.css"),
            content=_build_legacy_theme_css(project_name, master_info, custom_css),
            description="Estilos CSS preservados del proyecto original",
            language="css",
        ),
        GeneratedFile(
            path=_p("src/catalog/screensCatalog.ts"),
            content=f"export const PROJECT_CATALOG = {catalog_json} as const;\n",
            description="Catálogo completo AST de pantallas y módulos",
            language="typescript",
        ),
        GeneratedFile(
            path=_p("src/components/DynamicScreenView.vue"),
            content="""<script setup lang="ts">
import { ref, watch } from 'vue';
import { useRouter } from 'vue-router';

const props = defineProps<{ screen: any }>();
const router = useRouter();
const rowsByTable = ref<Record<string, any[]>>({});
const permRows = ref<any[]>([]);
const permCols = ref<any[]>([]);
const expandedId = ref<number | null>(null);
const modalOpen = ref(false);
const modalData = ref<Record<string, string>>({});
const pageByTable = ref<Record<string, number>>({});
const sortByTable = ref<Record<string, { col: string; dir: 'asc' | 'desc' }>>({});

function pageSizeOf(tbl: any): number {
  return Math.max(1, tbl?.page_size || 15);
}

function sortedRowsOf(tbl: any): any[] {
  const list = [...(rowsByTable.value[tbl.id] || [])];
  const st = sortByTable.value[tbl.id];
  if (!st?.col) return list;
  const dir = st.dir === 'asc' ? 1 : -1;
  return list.sort((a, b) => String(a[st.col] ?? '').localeCompare(String(b[st.col] ?? ''), 'es', { numeric: true, sensitivity: 'base' }) * dir);
}

function totalPagesOf(tbl: any): number {
  return Math.max(1, Math.ceil(sortedRowsOf(tbl).length / pageSizeOf(tbl)));
}

function currentPageOf(tbl: any): number {
  return Math.min(pageByTable.value[tbl.id] || 1, totalPagesOf(tbl));
}

function pagedRowsOf(tbl: any): any[] {
  const all = sortedRowsOf(tbl);
  if (tbl?.allow_paging === false) return all;
  const p = currentPageOf(tbl);
  const sz = pageSizeOf(tbl);
  return all.slice((p - 1) * sz, p * sz);
}

function setPage(tbl: any, p: number) {
  pageByTable.value = { ...pageByTable.value, [tbl.id]: Math.max(1, Math.min(totalPagesOf(tbl), p)) };
}

function toggleSort(tbl: any, field: string) {
  if (!tbl?.allow_sorting) return;
  const cur = sortByTable.value[tbl.id];
  const dir: 'asc' | 'desc' = cur?.col === field && cur.dir === 'asc' ? 'desc' : 'asc';
  sortByTable.value = { ...sortByTable.value, [tbl.id]: { col: field, dir } };
  setPage(tbl, 1);
}

async function loadData() {
  pageByTable.value = {};
  sortByTable.value = {};
  if (props.screen.archetype === 'permission_submatrix') {
    const cols = props.screen.permission_columns || [];
    const keys = cols.map((c: any) => c.key).join(',');
    try {
      const r = await fetch(`/api/v1/sub-permissions/${encodeURIComponent(props.screen.slug)}?keys=${encodeURIComponent(keys)}`);
      if (r.ok) {
        const d = await r.json();
        permCols.value = d.permissionColumns || cols;
        permRows.value = d.rows || [];
        return;
      }
    } catch {}
    permCols.value = cols;
    permRows.value = [{ targetId: 'USR-01', targetName: 'Administrador', email: 'admin@empresa.local', permissions: {} }];
    return;
  }
  const loaded: Record<string, any[]> = {};
  for (const tbl of props.screen.tables || []) {
    try {
      const r = await fetch(`/api/screens/${encodeURIComponent(props.screen.slug)}/records?tableId=${encodeURIComponent(tbl.id)}`);
      if (r.ok) {
        const data = await r.json();
        if (data.length) { loaded[tbl.id] = data; continue; }
      }
    } catch {}
    const row: Record<string, any> = { id: 1 };
    (tbl.columns || []).forEach((c: any, idx: number) => { row[c.data_field] = idx === 0 ? `${props.screen.title} #101` : 'Operativo'; });
    loaded[tbl.id] = [row];
  }
  rowsByTable.value = loaded;
}

watch(() => props.screen.slug, loadData, { immediate: true });

async function deleteRecord(tbl: any, id: number) {
  try {
    await fetch(`/api/screens/${encodeURIComponent(props.screen.slug)}/records/${id}`, { method: 'DELETE' });
  } catch {}
  rowsByTable.value[tbl.id] = (rowsByTable.value[tbl.id] || []).filter((r: any) => Number(r.id) !== id);
}

async function saveRecord() {
  const tblId = props.screen.tables?.[0]?.id || 'main';
  const entry = { id: Date.now(), ...modalData.value };
  try {
    const res = await fetch(`/api/screens/${encodeURIComponent(props.screen.slug)}/records`, {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ tableId: tblId, payload: modalData.value }),
    });
    if (res.ok) {
      const saved = await res.json();
      rowsByTable.value[tblId] = [saved, ...(rowsByTable.value[tblId] || [])];
      pageByTable.value = { ...pageByTable.value, [tblId]: 1 };
      modalData.value = {};
      modalOpen.value = false;
      return;
    }
  } catch {}
  rowsByTable.value[tblId] = [entry, ...(rowsByTable.value[tblId] || [])];
  pageByTable.value = { ...pageByTable.value, [tblId]: 1 };
  modalData.value = {};
  modalOpen.value = false;
}
</script>

<template>
  <div style="display:flex;flex-direction:column;gap:1rem">
    <div class="oraculo-banner" :style="{ background: screen.banner_color || 'var(--brand-primary)' }">
      <div>
        <h1>{{ screen.title }}</h1>
        <p>{{ screen.source_path || screen.name }} • {{ screen.archetype }}</p>
      </div>
      <div style="display:flex;gap:0.5rem;flex-wrap:wrap">
        <button v-if="screen.archetype !== 'permission_submatrix' && (screen.has_modals || screen.modal_fields?.length)" class="oraculo-btn oraculo-btn-primary" @click="modalOpen = true">+ Nuevo Registro</button>
        <button v-for="b in screen.buttons" :key="b.id" class="oraculo-btn oraculo-btn-secondary" @click="b.is_modal ? (modalOpen = true) : (b.target_slug ? router.push('/' + b.target_slug) : null)">
          {{ b.label }}
        </button>
      </div>
    </div>

    <div v-if="screen.archetype === 'permission_submatrix'" class="oraculo-card">
      <h3 style="margin:0 0 0.75rem">Matriz Interactiva de Sub-Permisos</h3>
      <div class="oraculo-table-wrap">
        <table class="oraculo-table">
          <thead>
            <tr>
              <th>Usuario / Recurso</th>
              <th>Correo / Detalle</th>
              <th v-for="c in permCols" :key="c.key" style="text-align:center">{{ c.label }}</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="r in permRows" :key="r.targetId">
              <td><strong>{{ r.targetName }}</strong></td>
              <td>{{ r.email || r.targetId }}</td>
              <td v-for="c in permCols" :key="c.key" style="text-align:center">
                <input type="checkbox" :checked="!!r.permissions?.[c.key]" @change="(e: any) => { r.permissions[c.key] = e.target.checked; fetch('/api/v1/sub-permissions/' + encodeURIComponent(screen.slug) + '/toggle', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ targetId: r.targetId, targetName: r.targetName, permissionKey: c.key, allowed: e.target.checked }) }); }" />
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <div v-if="screen.sections?.length" class="oraculo-grid-cards">
      <div v-for="(sec, i) in screen.sections" :key="i" class="oraculo-card">
        <h3 style="margin:0 0 0.4rem">{{ sec.title }}</h3>
        <p v-if="sec.subtitle" style="margin:0;color:var(--brand-muted);font-size:0.84rem">{{ sec.subtitle }}</p>
      </div>
    </div>

    <div v-if="screen.fields?.length" class="oraculo-card">
      <div class="oraculo-form-grid">
        <div v-for="f in screen.fields" :key="f.name" class="oraculo-field">
          <label>{{ f.label }}</label>
          <select v-if="f.type === 'select'" class="oraculo-input">
            <option value="">Todos...</option>
            <option v-for="o in f.options || []" :key="o.value" :value="o.value">{{ o.label }}</option>
          </select>
          <input v-else :type="f.type || 'text'" class="oraculo-input" :placeholder="f.label" />
        </div>
      </div>
    </div>

    <template v-if="screen.archetype !== 'permission_submatrix'">
      <div v-for="tbl in screen.tables" :key="tbl.id" class="oraculo-card">
        <h3 style="margin:0 0 0.75rem">{{ tbl.name }}</h3>
        <div class="oraculo-table-wrap">
          <table class="oraculo-table">
            <thead>
              <tr>
                <th
                  v-for="c in tbl.columns"
                  :key="c.data_field"
                  :style="{ cursor: tbl.allow_sorting ? 'pointer' : 'default' }"
                  @click="toggleSort(tbl, c.data_field)"
                >
                  {{ c.header_text }}
                  <span v-if="sortByTable[tbl.id]?.col === c.data_field">{{ sortByTable[tbl.id].dir === 'asc' ? ' ▲' : ' ▼' }}</span>
                </th>
                <th style="width:85px">Acción</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="(r, ri) in pagedRowsOf(tbl)" :key="ri" @click="expandedId = expandedId === ri ? null : ri">
                <td v-for="c in tbl.columns" :key="c.data_field">{{ r[c.data_field] ?? '—' }}</td>
                <td><button type="button" class="oraculo-btn oraculo-btn-danger" style="padding:0.2rem 0.45rem;font-size:0.72rem" @click.stop="deleteRecord(tbl, Number(r.id ?? ri))">✕</button></td>
              </tr>
            </tbody>
          </table>
        </div>
        <div v-if="tbl.allow_paging !== false" style="display:flex;justify-content:space-between;align-items:center;margin-top:0.75rem;font-size:0.78rem;color:var(--brand-muted);flex-wrap:wrap;gap:0.5rem">
          <span>Mostrando {{ pagedRowsOf(tbl).length }} de {{ sortedRowsOf(tbl).length }} • Pág. {{ currentPageOf(tbl) }} de {{ totalPagesOf(tbl) }} (límite {{ pageSizeOf(tbl) }} filas)</span>
          <div v-if="totalPagesOf(tbl) > 1" style="display:flex;gap:0.4rem">
            <button type="button" class="oraculo-btn oraculo-btn-secondary" :disabled="currentPageOf(tbl) <= 1" @click="setPage(tbl, currentPageOf(tbl) - 1)">‹ Anterior</button>
            <button type="button" class="oraculo-btn oraculo-btn-secondary" :disabled="currentPageOf(tbl) >= totalPagesOf(tbl)" @click="setPage(tbl, currentPageOf(tbl) + 1)">Siguiente ›</button>
          </div>
        </div>
      </div>
    </template>

    <div v-if="modalOpen" class="oraculo-modal-backdrop" @click.self="modalOpen = false">
      <div class="oraculo-modal">
        <div class="oraculo-modal-header"><span>Nuevo Registro • {{ screen.title }}</span><button class="oraculo-btn oraculo-btn-secondary" @click="modalOpen = false">✕</button></div>
        <form @submit.prevent="saveRecord" style="padding:1rem;display:flex;flex-direction:column;gap:0.75rem">
          <div v-for="mf in (screen.modal_fields?.length ? screen.modal_fields : screen.fields)" :key="mf.name" class="oraculo-field">
            <label>{{ mf.label }}<span v-if="mf.required" style="color:#dc2626;margin-left:3px">*</span></label>
            <input v-model="modalData[mf.name]" class="oraculo-input" :required="!!mf.required" />
          </div>
          <button type="submit" class="oraculo-btn oraculo-btn-primary">Guardar</button>
        </form>
      </div>
    </div>
  </div>
</template>
""",
            description="Componente Vue 3.5 Composition API maestro-detalle dinámico",
            language="html",
        ),
        GeneratedFile(
            path=_p("src/App.vue"),
            content="""<script setup lang="ts">
import { ref, computed } from 'vue';
import { useRoute } from 'vue-router';
import { PROJECT_CATALOG } from './catalog/screensCatalog';

const route = useRoute();
const search = ref('');
const filteredScreens = computed(() => {
  const q = search.value.trim().toLowerCase();
  if (!q) return PROJECT_CATALOG.screens;
  return PROJECT_CATALOG.screens.filter((s: any) => s.title.toLowerCase().includes(q) || s.slug.includes(q));
});
</script>

<template>
  <div class="oraculo-shell">
    <header class="oraculo-topbar">
      <router-link to="/" class="oraculo-brand">
        <img v-if="PROJECT_CATALOG.logoApp" :src="PROJECT_CATALOG.logoApp" class="oraculo-logo" />
        <span>{{ PROJECT_CATALOG.title }}</span>
      </router-link>
      <input v-model="search" class="oraculo-search" placeholder="Buscar pantalla o módulo..." />
      <span style="font-size:0.78rem">{{ PROJECT_CATALOG.screens.length }} pantallas</span>
    </header>
    <div class="oraculo-body">
      <aside v-if="PROJECT_CATALOG.hasSidebar" class="oraculo-sidebar">
        <div class="oraculo-nav-group">Navegación del Sistema</div>
        <router-link v-for="s in filteredScreens" :key="s.slug" :to="'/' + s.slug" class="oraculo-nav-link" :class="{ active: route.path === '/' + s.slug }">
          {{ s.title }}
        </router-link>
      </aside>
      <main class="oraculo-main">
        <router-view />
        <footer class="oraculo-footer">
          <span>{{ PROJECT_CATALOG.projectName }} • Portal Empresarial</span>
          <span>Versión Plataforma v3.0.0 • © Software Technologies</span>
        </footer>
      </main>
    </div>
  </div>
</template>
""",
            description="Shell raíz Vue 3.5 preservando diseño y navegación original",
            language="html",
        ),
        GeneratedFile(
            path=_p("src/main.ts"),
            content="""import { createApp } from 'vue';
import { createPinia } from 'pinia';
import router from './router';
import './assets/legacy-theme.css';
import App from './App.vue';

createApp(App).use(createPinia()).use(router).mount('#app');
""",
            description="Bootstrap Vue 3.5",
            language="typescript",
        ),
    ]

    route_entries = []
    for s in screens:
        p_cls = _pascal_ident(s["name"], "View")
        route_entries.append(f"  {{ path: '/{s['slug']}', component: () => import('../views/{p_cls}View.vue') }},")
        files.append(GeneratedFile(
            path=_p(f"src/views/{p_cls}View.vue"),
            content=f"""<script setup lang="ts">
import DynamicScreenView from '../components/DynamicScreenView.vue';
import {{ PROJECT_CATALOG }} from '../catalog/screensCatalog';
const screen = PROJECT_CATALOG.screens.find((s: any) => s.slug === '{s["slug"]}') || PROJECT_CATALOG.screens[0];
</script>
<template><DynamicScreenView :screen="screen" /></template>
""",
            description=f"Vista Vue 3.5 transmutada de {s.get('source_path') or s['name']}",
            language="html",
        ))
    default_slug = screens[0]["slug"] if screens else "inicio"
    files.append(GeneratedFile(
        path=_p("src/router/index.ts"),
        content=f"""import {{ createRouter, createWebHistory }} from 'vue-router';
export default createRouter({{
  history: createWebHistory(),
  routes: [
{chr(10).join(route_entries)}
    {{ path: '/', redirect: '/{default_slug}' }},
    {{ path: '/:pathMatch(.*)*', redirect: '/{default_slug}' }},
  ],
}});
""",
        description=f"Router Vue con las {len(screens)} pantallas",
        language="typescript",
    ))
    files.append(GeneratedFile(
        path=_p("nginx.conf"),
        content="""server {
    listen 80;
    root /usr/share/nginx/html;
    index index.html;
    client_max_body_size 25m;
    gzip on;
    gzip_types text/plain text/css application/json application/javascript text/xml application/xml;
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header Referrer-Policy "strict-origin-when-cross-origin" always;
    location /api/ { proxy_pass http://backend:8080/api/; proxy_set_header Host $host; proxy_set_header X-Real-IP $remote_addr; }
    location = /index.html { expires -1; try_files $uri =404; }
    location ~* \.(?:js|mjs|css|map)$ { try_files $uri =404; expires 1y; }
    location / { try_files $uri $uri/ /index.html; }
}
""",
        description="Nginx SPA proxy Vue endurecido",
        language="nginx",
    ))
    files.append(GeneratedFile(
        path=_p("Dockerfile"),
        content="""FROM node:22-alpine AS builder
WORKDIR /app
COPY package*.json ./
RUN npm install
COPY . .
RUN npm run build
FROM nginx:alpine
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=builder /app/dist /usr/share/nginx/html
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
""",
        description="Dockerfile Vue 3.5 + Nginx",
        language="dockerfile",
    ))
    return files


def _build_lightweight_multi_screen_spa(
    project_name: str,
    frontend_stack: str,
    screens: List[Dict[str, Any]],
    rbac_modules: List[Dict[str, Any]],
    master_info: Dict[str, Any],
    custom_css: str,
    _p,
) -> List[GeneratedFile]:
    """
    Generador nativo para Svelte 5, Astro 5, SolidJS, Blazor .NET 9, Flutter 3.27 y HTMX 2.
    Preserva CSS, assets, shell y emite 1 página/ruta por cada pantalla extraída.
    """
    slug = _safe_proj_slug(project_name)
    catalog_json = json.dumps(_catalog_payload(project_name, screens, rbac_modules, master_info), ensure_ascii=False, indent=2)
    theme_css = _build_legacy_theme_css(project_name, master_info, custom_css)
    files: List[GeneratedFile] = []

    if "blazor" in frontend_stack:
        first_slug = screens[0]["slug"] if screens else ""
        files.append(GeneratedFile(
            path=_p("Frontend.csproj"),
            content="""<Project Sdk="Microsoft.NET.Sdk.Web">
  <PropertyGroup>
    <TargetFramework>net9.0</TargetFramework>
    <Nullable>enable</Nullable>
    <ImplicitUsings>enable</ImplicitUsings>
  </PropertyGroup>
</Project>
""",
            description="Proyecto Blazor WebApp .NET 9",
            language="xml",
        ))
        files.append(GeneratedFile(
            path=_p("Program.cs"),
            content="""var builder = WebApplication.CreateBuilder(args);
builder.Services.AddRazorComponents().AddInteractiveServerComponents();
var apiBase = Environment.GetEnvironmentVariable("API_BASE_URL") ?? "http://backend:8080";
builder.Services.AddScoped(_ => new HttpClient { BaseAddress = new Uri(apiBase) });
var app = builder.Build();
app.UseStaticFiles();
app.UseAntiforgery();
app.MapRazorComponents<Frontend.Components.App>().AddInteractiveServerRenderMode();
app.Run();
""",
            description="Bootstrap Blazor .NET 9 con HttpClient conectado a API",
            language="csharp",
        ))
        files.append(GeneratedFile(
            path=_p("Components/_Imports.razor"),
            content="""@using System.Net.Http
@using System.Net.Http.Json
@using System.Text.Json
@using Microsoft.AspNetCore.Components.Forms
@using Microsoft.AspNetCore.Components.Routing
@using Microsoft.AspNetCore.Components.Web
@using static Microsoft.AspNetCore.Components.Web.RenderMode
@using Frontend
@using Frontend.Components
@using Frontend.Components.Layout
@using Frontend.Components.Shared
""",
            description="Directivas globales Blazor .NET 9",
            language="html",
        ))
        files.append(GeneratedFile(
            path=_p("Components/App.razor"),
            content=f"""<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <base href="/" />
  <link rel="stylesheet" href="css/legacy-theme.css" />
  <title>{master_info.get("title") or project_name}</title>
  <HeadOutlet @rendermode="InteractiveServer" />
</head>
<body>
  <Routes @rendermode="InteractiveServer" />
  <script src="_framework/blazor.web.js"></script>
</body>
</html>
""",
            description="Documento raíz App.razor Blazor .NET 9",
            language="html",
        ))
        files.append(GeneratedFile(
            path=_p("Components/Routes.razor"),
            content="""<Router AppAssembly="typeof(Program).Assembly">
  <Found Context="routeData">
    <RouteView RouteData="routeData" DefaultLayout="typeof(MainLayout)" />
  </Found>
  <NotFound>
    <LayoutView Layout="typeof(MainLayout)">
      <div class="oraculo-card"><p>Pantalla no encontrada en catálogo.</p></div>
    </LayoutView>
  </NotFound>
</Router>
""",
            description="Router Blazor .NET 9",
            language="html",
        ))
        nav_links_razor = "\n".join(
            f'<a href="/{s["slug"]}" class="oraculo-nav-link">{s["title"]}</a>' for s in screens
        )
        files.append(GeneratedFile(
            path=_p("Components/Layout/MainLayout.razor"),
            content=f"""@inherits LayoutComponentBase
<div class="oraculo-shell">
  <header class="oraculo-topbar">
    <a href="/{first_slug}" class="oraculo-brand">{master_info.get("title") or project_name}</a>
    <span style="font-size:0.78rem">Blazor .NET 9 • {len(screens)} pantallas</span>
  </header>
  <div class="oraculo-body">
    <aside class="oraculo-sidebar">
      <div class="oraculo-nav-group">Navegación del Sistema</div>
      {nav_links_razor}
    </aside>
    <main class="oraculo-main">
      @Body
      <footer class="oraculo-footer">
        <span>{project_name} • Portal Empresarial</span>
        <span>Blazor .NET 9 • © Software Technologies</span>
      </footer>
    </main>
  </div>
</div>
""",
            description="Layout principal Blazor con sidebar fiel al proyecto original",
            language="html",
        ))
        files.append(GeneratedFile(
            path=_p("Components/Shared/DynamicScreenView.razor"),
            content="""@inject HttpClient Http
@inject IWebHostEnvironment Env

@if (_screen is null)
{
  <div class="oraculo-card">Cargando pantalla...</div>
}
else
{
  <div style="display:flex;flex-direction:column;gap:1rem">
    <div class="oraculo-banner" style="background:@(_screen.BannerColor)">
      <div>
        <h1>@_screen.Title</h1>
        <p>@_screen.SourcePath • @_screen.Archetype</p>
      </div>
      <div style="display:flex;gap:0.5rem;flex-wrap:wrap">
        @if (!_screen.IsPermMatrix)
        {
          <button type="button" class="oraculo-btn oraculo-btn-primary" @onclick="() => _modalOpen = true">+ Nuevo Registro</button>
        }
        @foreach (var b in _screen.Buttons)
        {
          <button type="button" class="oraculo-btn oraculo-btn-secondary" @onclick="() => OnAction(b)">@b.Label</button>
        }
      </div>
    </div>

    @if (!string.IsNullOrEmpty(_toast))
    {
      <div class="oraculo-card" style="border-color:#10b981;background:#ecfdf5;color:#065f46;font-weight:700">@_toast</div>
    }

    @if (_screen.Fields.Count > 0)
    {
      <div class="oraculo-card">
        <div class="oraculo-form-grid">
          @foreach (var f in _screen.Fields)
          {
            <div class="oraculo-field">
              <label>@f.Label @(f.Required ? "*" : "")</label>
              <input class="oraculo-input" @bind="_filterValues[f.Name]" placeholder="@f.Label" />
            </div>
          }
        </div>
      </div>
    }

    @foreach (var tbl in _screen.Tables)
    {
      var ordered = GetOrderedRows(tbl);
      var pageSz = Math.Max(1, tbl.PageSize);
      var totalPgs = Math.Max(1, (int)Math.Ceiling(ordered.Count / (double)pageSz));
      var curPg = Math.Min(_currentPage, totalPgs);
      var paged = tbl.AllowPaging ? ordered.Skip((curPg - 1) * pageSz).Take(pageSz).ToList() : ordered;
      <div class="oraculo-card">
        <h3 style="margin:0 0 0.75rem">@tbl.Name</h3>
        <div class="oraculo-table-wrap">
          <table class="oraculo-table">
            <thead>
              <tr>
                @foreach (var c in tbl.Columns)
                {
                  <th style="cursor:@(tbl.AllowSorting ? "pointer" : "default")" @onclick="() => ToggleSort(tbl, c.DataField)">
                    @c.HeaderText @(_sortCol == c.DataField ? (_sortAsc ? "▲" : "▼") : "")
                  </th>
                }
              </tr>
            </thead>
            <tbody>
              @foreach (var row in paged)
              {
                <tr>
                  @foreach (var c in tbl.Columns)
                  {
                    <td>@(row.TryGetValue(c.DataField, out var v) ? v?.ToString() : "—")</td>
                  }
                </tr>
              }
            </tbody>
          </table>
        </div>
        @if (tbl.AllowPaging)
        {
          <div style="display:flex;justify-content:space-between;align-items:center;margin-top:0.75rem;font-size:0.78rem;color:var(--brand-muted)">
            <span>Mostrando @paged.Count de @ordered.Count • Pág. @curPg de @totalPgs (límite @pageSz filas)</span>
            @if (totalPgs > 1)
            {
              <div style="display:flex;gap:0.4rem">
                <button type="button" class="oraculo-btn oraculo-btn-secondary" disabled="@(curPg <= 1)" @onclick="() => _currentPage = Math.Max(1, curPg - 1)">‹ Anterior</button>
                <button type="button" class="oraculo-btn oraculo-btn-secondary" disabled="@(curPg >= totalPgs)" @onclick="() => _currentPage = Math.Min(totalPgs, curPg + 1)">Siguiente ›</button>
              </div>
            }
          </div>
        }
      </div>
    }

    @if (_modalOpen)
    {
      <div class="oraculo-modal-backdrop" @onclick="() => _modalOpen = false">
        <div class="oraculo-modal" @onclick:stopPropagation="true">
          <div class="oraculo-modal-header">
            <span>Nuevo Registro • @_screen.Title</span>
            <button type="button" class="oraculo-btn oraculo-btn-secondary" @onclick="() => _modalOpen = false">✕</button>
          </div>
          <div style="padding:1.15rem;display:flex;flex-direction:column;gap:0.8rem">
            @foreach (var mf in _screen.EffectiveModalFields)
            {
              <div class="oraculo-field">
                <label>@mf.Label @(mf.Required ? "*" : "")</label>
                <input class="oraculo-input" @bind="_modalValues[mf.Name]" />
              </div>
            }
            @if (!string.IsNullOrEmpty(_modalError))
            {
              <div style="color:#b91c1c;font-size:0.8rem;font-weight:700">@_modalError</div>
            }
            <button type="button" class="oraculo-btn oraculo-btn-primary" @onclick="SaveRecordAsync">Guardar</button>
          </div>
        </div>
      </div>
    }
  </div>
}

@code {
  [Parameter, EditorRequired] public string Slug { get; set; } = "";
  private ScreenVm? _screen;
  private Dictionary<string, List<Dictionary<string, object?>>> _rows = new();
  private Dictionary<string, string> _filterValues = new();
  private Dictionary<string, string> _modalValues = new();
  private bool _modalOpen;
  private string _toast = "";
  private string _modalError = "";
  private int _currentPage = 1;
  private string _sortCol = "";
  private bool _sortAsc = true;

  protected override async Task OnParametersSetAsync()
  {
    _currentPage = 1;
    _sortCol = "";
    var catPath = Path.Combine(Env.WebRootPath, "catalog.json");
    if (File.Exists(catPath))
    {
      using var doc = JsonDocument.Parse(await File.ReadAllTextAsync(catPath));
      foreach (var el in doc.RootElement.GetProperty("screens").EnumerateArray())
      {
        if (el.GetProperty("slug").GetString() == Slug)
        {
          _screen = ScreenVm.FromJson(el);
          break;
        }
      }
    }
    if (_screen is not null)
    {
      foreach (var f in _screen.Fields) _filterValues.TryAdd(f.Name, "");
      foreach (var mf in _screen.EffectiveModalFields) _modalValues.TryAdd(mf.Name, "");
      foreach (var tbl in _screen.Tables)
      {
        try
        {
          var res = await Http.GetFromJsonAsync<List<Dictionary<string, object?>>>($"/api/screens/{Uri.EscapeDataString(Slug)}/records?tableId={Uri.EscapeDataString(tbl.Id)}");
          if (res is { Count: > 0 }) { _rows[tbl.Id] = res; continue; }
        }
        catch { }
        var sample = new Dictionary<string, object?> { ["id"] = 1 };
        for (int i = 0; i < tbl.Columns.Count; i++) sample[tbl.Columns[i].DataField] = i == 0 ? $"{_screen.Title} #101" : "Operativo";
        _rows[tbl.Id] = new() { sample };
      }
    }
  }

  private List<Dictionary<string, object?>> GetOrderedRows(TableVm tbl)
  {
    var list = _rows.TryGetValue(tbl.Id, out var r) ? new List<Dictionary<string, object?>>(r) : new();
    if (!string.IsNullOrEmpty(_sortCol))
    {
      list.Sort((a, b) => string.Compare(
        a.TryGetValue(_sortCol, out var va) ? va?.ToString() : "",
        b.TryGetValue(_sortCol, out var vb) ? vb?.ToString() : "",
        StringComparison.OrdinalIgnoreCase) * (_sortAsc ? 1 : -1));
    }
    return list;
  }

  private void ToggleSort(TableVm tbl, string field)
  {
    if (!tbl.AllowSorting) return;
    if (_sortCol == field) _sortAsc = !_sortAsc;
    else { _sortCol = field; _sortAsc = true; }
    _currentPage = 1;
  }

  private void OnAction(ButtonVm b)
  {
    if (b.IsModal) _modalOpen = true;
    else _toast = $"Acción '{b.Label}' ejecutada.";
  }

  private async Task SaveRecordAsync()
  {
    if (_screen is null) return;
    var missing = _screen.EffectiveModalFields.Where(f => f.Required && string.IsNullOrWhiteSpace(_modalValues.GetValueOrDefault(f.Name))).Select(f => f.Label).ToList();
    if (missing.Count > 0)
    {
      _modalError = $"Completa los campos obligatorios: {string.Join(", ", missing)}";
      return;
    }
    _modalError = "";
    var tblId = _screen.Tables.FirstOrDefault()?.Id ?? "main";
    var payload = _modalValues.ToDictionary(k => k.Key, v => (object?)v.Value);
    try
    {
      var resp = await Http.PostAsJsonAsync($"/api/screens/{Uri.EscapeDataString(Slug)}/records", new { tableId = tblId, payload });
      if (resp.IsSuccessStatusCode)
      {
        var saved = await resp.Content.ReadFromJsonAsync<Dictionary<string, object?>>();
        if (saved is not null) payload = saved;
      }
    }
    catch { }
    _rows.TryAdd(tblId, new());
    _rows[tblId].Insert(0, payload);
    _currentPage = 1;
    _modalOpen = false;
    _toast = "Registro guardado correctamente";
  }

  private sealed record FieldVm(string Name, string Label, bool Required);
  private sealed record ColVm(string DataField, string HeaderText);
  private sealed record ButtonVm(string Label, bool IsModal);
  private sealed record TableVm(string Id, string Name, bool AllowPaging, int PageSize, bool AllowSorting, List<ColVm> Columns);
  private sealed class ScreenVm
  {
    public string Slug { get; init; } = "";
    public string Title { get; init; } = "";
    public string SourcePath { get; init; } = "";
    public string Archetype { get; init; } = "";
    public string BannerColor { get; init; } = "var(--brand-primary)";
    public bool IsPermMatrix => Archetype == "permission_submatrix";
    public List<FieldVm> Fields { get; init; } = new();
    public List<FieldVm> ModalFields { get; init; } = new();
    public List<ButtonVm> Buttons { get; init; } = new();
    public List<TableVm> Tables { get; init; } = new();
    public List<FieldVm> EffectiveModalFields => ModalFields.Count > 0 ? ModalFields : Fields;

    public static ScreenVm FromJson(JsonElement el)
    {
      List<FieldVm> ReadFields(string prop) => el.TryGetProperty(prop, out var arr)
        ? arr.EnumerateArray().Select(f => new FieldVm(f.GetProperty("name").GetString() ?? "", f.GetProperty("label").GetString() ?? "", f.TryGetProperty("required", out var rq) && rq.GetBoolean())).ToList()
        : new();
      var tables = el.TryGetProperty("tables", out var tarr)
        ? tarr.EnumerateArray().Select(t => new TableVm(
            t.GetProperty("id").GetString() ?? "main",
            t.GetProperty("name").GetString() ?? "Registros",
            !t.TryGetProperty("allow_paging", out var ap) || ap.GetBoolean(),
            t.TryGetProperty("page_size", out var ps) ? Math.Max(1, ps.GetInt32()) : 15,
            t.TryGetProperty("allow_sorting", out var asort) && asort.GetBoolean(),
            t.TryGetProperty("columns", out var cols) ? cols.EnumerateArray().Select(c => new ColVm(c.GetProperty("data_field").GetString() ?? "", c.GetProperty("header_text").GetString() ?? "")).ToList() : new()
          )).ToList()
        : new();
      var btns = el.TryGetProperty("buttons", out var barr)
        ? barr.EnumerateArray().Select(b => new ButtonVm(b.GetProperty("label").GetString() ?? "Acción", b.TryGetProperty("is_modal", out var im) && im.GetBoolean())).ToList()
        : new();
      return new ScreenVm
      {
        Slug = el.GetProperty("slug").GetString() ?? "",
        Title = el.GetProperty("title").GetString() ?? "",
        SourcePath = el.TryGetProperty("source_path", out var sp) ? (sp.GetString() ?? "") : "",
        Archetype = el.TryGetProperty("archetype", out var ar) ? (ar.GetString() ?? "") : "",
        BannerColor = el.TryGetProperty("banner_color", out var bc) ? (bc.GetString() ?? "var(--brand-primary)") : "var(--brand-primary)",
        Fields = ReadFields("fields"),
        ModalFields = ReadFields("modal_fields"),
        Buttons = btns,
        Tables = tables,
      };
    }
  }
}
""",
            description="Renderizador Blazor .NET 9 interactivo con paginación PageSize, ordenamiento, modales y HttpClient CRUD",
            language="html",
        ))
        files.append(GeneratedFile(path=_p("wwwroot/css/legacy-theme.css"), content=theme_css, description="Estilos preservados Blazor", language="css"))
        files.append(GeneratedFile(path=_p("wwwroot/catalog.json"), content=catalog_json, description="Catálogo AST de pantallas", language="json"))
        for idx_s, s in enumerate(screens):
            p_cls = _pascal_ident(s["name"], "Page")
            route_line = f'@page "/"\n@page "/{s["slug"]}"' if idx_s == 0 else f'@page "/{s["slug"]}"'
            files.append(GeneratedFile(
                path=_p(f"Components/Pages/{p_cls}.razor"),
                content=f"""{route_line}
<DynamicScreenView Slug="{s['slug']}" />
""",
                description=f"Componente Blazor .razor transmutado de {s['name']}",
                language="html",
            ))
        files.append(GeneratedFile(
            path=_p("Dockerfile"),
            content="""FROM mcr.microsoft.com/dotnet/sdk:9.0 AS build
WORKDIR /src
COPY . .
RUN dotnet publish -c Release -o /app
FROM mcr.microsoft.com/dotnet/aspnet:9.0
WORKDIR /app
COPY --from=build /app .
EXPOSE 8080
ENTRYPOINT ["dotnet", "Frontend.dll"]
""",
            description="Dockerfile Blazor .NET 9",
            language="dockerfile",
        ))
        return files

    if "flutter" in frontend_stack:
        files.append(GeneratedFile(
            path=_p("pubspec.yaml"),
            content=f"""name: {slug.replace('-', '_')}
description: "{project_name} modernizado a Flutter 3.27 por Oráculo Chronos Engine"
version: 3.0.0+1
environment:
  sdk: ">=3.6.0 <4.0.0"
dependencies:
  flutter:
    sdk: flutter
  http: ^1.3.0
""",
            description="Manifiesto Flutter 3.27",
            language="yaml",
        ))
        primary_hex = (master_info.get("primary_color") or "#0f172a").lstrip("#")
        routes_dart = "\n    ".join(f"'/{s['slug']}': (_) => const ScreenViewPage(slug: '{s['slug']}')," for s in screens)
        first_s = screens[0]["slug"] if screens else "inicio"
        files.append(GeneratedFile(
            path=_p("lib/main.dart"),
            content=f"""import 'dart:convert';
import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;
import 'screens_catalog.dart';

const String kApiBase = String.fromEnvironment('API_BASE_URL', defaultValue: 'http://localhost:8080');

void main() => runApp(const OraculoApp());

class OraculoApp extends StatelessWidget {{
  const OraculoApp({{super.key}});
  @override
  Widget build(BuildContext context) {{
    return MaterialApp(
      title: '{project_name}',
      theme: ThemeData(colorScheme: ColorScheme.fromSeed(seedColor: const Color(0xFF{primary_hex})), useMaterial3: true),
      initialRoute: '/{first_s}',
      routes: {{
        {routes_dart}
      }},
    );
  }}
}}

class ScreenViewPage extends StatefulWidget {{
  final String slug;
  const ScreenViewPage({{super.key, required this.slug}});
  @override
  State<ScreenViewPage> createState() => _ScreenViewPageState();
}}

class _ScreenViewPageState extends State<ScreenViewPage> {{
  final _formKey = GlobalKey<FormState>();
  final Map<String, TextEditingController> _modalCtrls = {{}};
  List<Map<String, dynamic>> _rows = [];
  int _page = 1;
  String _sortCol = '';
  bool _sortAsc = true;

  Map<String, dynamic> get _screen => kScreensCatalog.firstWhere(
    (s) => s['slug'] == widget.slug,
    orElse: () => kScreensCatalog.first,
  );

  @override
  void initState() {{
    super.initState();
    _loadRows();
  }}

  Future<void> _loadRows() async {{
    final tables = (_screen['tables'] as List<dynamic>? ?? []);
    if (tables.isEmpty) return;
    final tbl = tables.first as Map<String, dynamic>;
    final tblId = tbl['id']?.toString() ?? 'main';
    try {{
      final uri = Uri.parse('$kApiBase/api/screens/${{widget.slug}}/records?tableId=$tblId');
      final res = await http.get(uri);
      if (res.statusCode == 200) {{
        final decoded = jsonDecode(res.body) as List<dynamic>;
        if (decoded.isNotEmpty) {{
          setState(() => _rows = decoded.cast<Map<String, dynamic>>());
          return;
        }}
      }}
    }} catch (_) {{}}
    final cols = (tbl['columns'] as List<dynamic>? ?? []);
    final sample = <String, dynamic>{{'id': 1}};
    for (int i = 0; i < cols.length; i++) {{
      sample[cols[i]['data_field'].toString()] = i == 0 ? '${{_screen['title']}} #101' : 'Operativo';
    }}
    setState(() => _rows = [sample]);
  }}

  void _openCreateDialog() {{
    final modalFields = (_screen['modal_fields'] as List<dynamic>? ?? []);
    final fields = modalFields.isNotEmpty ? modalFields : (_screen['fields'] as List<dynamic>? ?? []);
    showDialog(
      context: context,
      builder: (ctx) => AlertDialog(
        title: Text('Nuevo Registro • ${{_screen['title']}}'),
        content: Form(
          key: _formKey,
          child: SingleChildScrollView(
            child: Column(
              mainAxisSize: MainAxisSize.min,
              children: fields.map((f) {{
                final fname = f['name'].toString();
                final req = f['required'] == true;
                final ctrl = _modalCtrls.putIfAbsent(fname, () => TextEditingController());
                return Padding(
                  padding: const EdgeInsets.only(bottom: 10),
                  child: TextFormField(
                    controller: ctrl,
                    decoration: InputDecoration(labelText: '${{f['label']}}${{req ? " *" : ""}}', border: const OutlineInputBorder()),
                    validator: req ? (v) => (v == null || v.trim().isEmpty) ? 'Campo obligatorio' : null : null,
                  ),
                );
              }}).toList(),
            ),
          ),
        ),
        actions: [
          TextButton(onPressed: () => Navigator.pop(ctx), child: const Text('Cancelar')),
          FilledButton(
            onPressed: () async {{
              if (!(_formKey.currentState?.validate() ?? true)) return;
              final tables = (_screen['tables'] as List<dynamic>? ?? []);
              final tblId = tables.isNotEmpty ? tables.first['id'].toString() : 'main';
              final payload = _modalCtrls.map((k, v) => MapEntry(k, v.text));
              try {{
                await http.post(
                  Uri.parse('$kApiBase/api/screens/${{widget.slug}}/records'),
                  headers: {{'Content-Type': 'application/json'}},
                  body: jsonEncode({{'tableId': tblId, 'payload': payload}}),
                );
              }} catch (_) {{}}
              setState(() {{
                _rows = [{{'id': DateTime.now().millisecondsSinceEpoch, ...payload}}, ..._rows];
                _page = 1;
              }});
              if (ctx.mounted) Navigator.pop(ctx);
            }},
            child: const Text('Guardar'),
          ),
        ],
      ),
    );
  }}

  @override
  Widget build(BuildContext context) {{
    final fields = (_screen['fields'] as List<dynamic>? ?? []);
    final tables = (_screen['tables'] as List<dynamic>? ?? []);
    final tbl = tables.isNotEmpty ? tables.first as Map<String, dynamic> : null;
    final pageSize = (tbl?['page_size'] as int?) ?? 15;
    final allowSorting = tbl?['allow_sorting'] == true;
    final sorted = List<Map<String, dynamic>>.from(_rows);
    if (_sortCol.isNotEmpty) {{
      sorted.sort((a, b) => ('${{a[_sortCol] ?? ''}}').compareTo('${{b[_sortCol] ?? ''}}') * (_sortAsc ? 1 : -1));
    }}
    final totalPages = (sorted.length / pageSize).ceil().clamp(1, 9999);
    final curPage = _page.clamp(1, totalPages);
    final start = (curPage - 1) * pageSize;
    final paged = sorted.skip(start).take(pageSize).toList();
    final cols = (tbl?['columns'] as List<dynamic>? ?? []);

    return Scaffold(
      appBar: AppBar(
        title: Text(_screen['title'].toString()),
        actions: [FilledButton.tonalIcon(onPressed: _openCreateDialog, icon: const Icon(Icons.add), label: const Text('Nuevo')), const SizedBox(width: 12)],
      ),
      drawer: Drawer(
        child: ListView(
          children: kScreensCatalog.map((s) => ListTile(
            title: Text(s['title'].toString()),
            onTap: () => Navigator.pushReplacementNamed(context, '/${{s['slug']}}'),
          )).toList(),
        ),
      ),
      body: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          if (fields.isNotEmpty)
            Wrap(
              spacing: 12,
              runSpacing: 12,
              children: fields.map((f) => SizedBox(
                width: 240,
                child: TextField(decoration: InputDecoration(labelText: f['label'].toString(), border: const OutlineInputBorder())),
              )).toList(),
            ),
          const SizedBox(height: 16),
          if (tbl != null && cols.isNotEmpty)
            Card(
              child: Padding(
                padding: const EdgeInsets.all(12),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.stretch,
                  children: [
                    SingleChildScrollView(
                      scrollDirection: Axis.horizontal,
                      child: DataTable(
                        columns: cols.map((c) => DataColumn(
                          label: Text(c['header_text'].toString()),
                          onSort: allowSorting ? (_, __) => setState(() {{
                            final f = c['data_field'].toString();
                            _sortAsc = _sortCol == f ? !_sortAsc : true;
                            _sortCol = f;
                            _page = 1;
                          }}) : null,
                        )).toList(),
                        rows: paged.map((r) => DataRow(
                          cells: cols.map((c) => DataCell(Text('${{r[c['data_field'].toString()] ?? '—'}}'))).toList(),
                        )).toList(),
                      ),
                    ),
                    const SizedBox(height: 8),
                    Row(
                      mainAxisAlignment: MainAxisAlignment.spaceBetween,
                      children: [
                        Text('Pág. $curPage de $totalPages (límite $pageSize filas)'),
                        Row(children: [
                          TextButton(onPressed: curPage > 1 ? () => setState(() => _page = curPage - 1) : null, child: const Text('‹ Anterior')),
                          TextButton(onPressed: curPage < totalPages ? () => setState(() => _page = curPage + 1) : null, child: const Text('Siguiente ›')),
                        ]),
                      ],
                    ),
                  ],
                ),
              ),
            ),
        ],
      ),
    );
  }}
}}
""",
            description="Aplicación Flutter 3.27 interactiva con paginación PageSize, ordenamiento, modales y Http CRUD",
            language="dart",
        ))
        files.append(GeneratedFile(
            path=_p("lib/screens_catalog.dart"),
            content=f"final List<Map<String, dynamic>> kScreensCatalog = {json.dumps(screens, ensure_ascii=False, indent=2)};\n",
            description="Catálogo Dart con todas las pantallas extraídas",
            language="dart",
        ))
        files.append(GeneratedFile(
            path=_p("Dockerfile"),
            content="""FROM ghcr.io/cirruslabs/flutter:stable AS build
WORKDIR /app
COPY . .
RUN flutter pub get && flutter build web --release
FROM nginx:alpine
COPY --from=build /app/build/web /usr/share/nginx/html
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
""",
            description="Dockerfile Flutter Web",
            language="dockerfile",
        ))
        return files

    # Svelte 5 / Astro 5 / SolidJS / HTMX runtime interactivo unificado multi-pantalla con PageSize, Sorting y CRUD
    framework_label = (
        "Svelte 5 Runes" if "svelte" in frontend_stack else
        ("Astro 5 Islands" if "astro" in frontend_stack else
         ("SolidJS 1.9" if "solid" in frontend_stack else "HTMX 2 + Alpine.js"))
    )
    files.append(GeneratedFile(path=_p("assets/legacy-theme.css"), content=theme_css, description=f"Estilos preservados ({framework_label})", language="css"))
    files.append(GeneratedFile(path=_p("catalog.json"), content=catalog_json, description="Catálogo AST de pantallas y flujos", language="json"))
    files.append(GeneratedFile(
        path=_p("assets/app-runtime.js"),
        content="""window.OraculoRuntime = (() => {
  let catalog = null;
  const stateBySlug = {};

  async function ensureCatalog() {
    if (!catalog) {
      const r = await fetch('/catalog.json');
      catalog = await r.json();
    }
    return catalog;
  }

  async function hydrateScreen(slug) {
    const root = document.getElementById('workspace');
    if (!root) return;
    const cat = await ensureCatalog();
    const targetSlug = slug || root.getAttribute('data-current-slug') || cat.screens[0]?.slug;
    const scr = cat.screens.find((s) => s.slug === targetSlug);
    if (!scr) return;
    root.setAttribute('data-current-slug', scr.slug);
    const st = (stateBySlug[scr.slug] = stateBySlug[scr.slug] || { page: 1, sortCol: '', sortAsc: true, rows: {} });

    for (const tbl of scr.tables || []) {
      if (!st.rows[tbl.id]) {
        try {
          const r = await fetch(`/api/screens/${encodeURIComponent(scr.slug)}/records?tableId=${encodeURIComponent(tbl.id)}`);
          if (r.ok) {
            const data = await r.json();
            if (Array.isArray(data) && data.length) st.rows[tbl.id] = data;
          }
        } catch {}
        if (!st.rows[tbl.id]) {
          const sample = { id: 1 };
          (tbl.columns || []).forEach((c, i) => { sample[c.data_field] = i === 0 ? `${scr.title} #101` : 'Operativo'; });
          st.rows[tbl.id] = [sample];
        }
      }
      renderTable(scr, tbl, st);
    }
  }

  function renderTable(scr, tbl, st) {
    const tbody = document.querySelector(`[data-tbody="${tbl.id}"]`);
    const pager = document.querySelector(`[data-pager="${tbl.id}"]`);
    if (!tbody) return;
    let rows = [...(st.rows[tbl.id] || [])];
    if (st.sortCol) {
      rows.sort((a, b) => String(a[st.sortCol] ?? '').localeCompare(String(b[st.sortCol] ?? ''), 'es', { numeric: true }) * (st.sortAsc ? 1 : -1));
    }
    const pageSize = Math.max(1, Number(tbl.page_size || 15));
    const totalPages = Math.max(1, Math.ceil(rows.length / pageSize));
    const curPage = Math.min(st.page, totalPages);
    const slice = tbl.allow_paging === false ? rows : rows.slice((curPage - 1) * pageSize, curPage * pageSize);

    tbody.innerHTML = slice.map((row) => {
      const cells = (tbl.columns || []).map((c) => `<td>${String(row[c.data_field] ?? '—')}</td>`).join('');
      return `<tr>${cells}</tr>`;
    }).join('');

    if (pager) {
      pager.innerHTML = `<span>Mostrando ${slice.length} de ${rows.length} • Pág. ${curPage} de ${totalPages} (límite ${pageSize} filas)</span>` +
        (totalPages > 1 ? `<div><button type="button" class="oraculo-btn oraculo-btn-secondary" data-prev="${tbl.id}">‹ Anterior</button> <button type="button" class="oraculo-btn oraculo-btn-secondary" data-next="${tbl.id}">Siguiente ›</button></div>` : '');
      const prev = pager.querySelector(`[data-prev="${tbl.id}"]`);
      const next = pager.querySelector(`[data-next="${tbl.id}"]`);
      if (prev) prev.onclick = () => { st.page = Math.max(1, curPage - 1); renderTable(scr, tbl, st); };
      if (next) next.onclick = () => { st.page = Math.min(totalPages, curPage + 1); renderTable(scr, tbl, st); };
    }
  }

  return { hydrateScreen };
})();
""",
        description="Runtime dinámico con paginación PageSize, sorting y fetch CRUD para HTMX/Svelte/Astro",
        language="javascript",
    ))

    nav_html = "\n        ".join(f'<a href="/pages/{s["slug"]}.html" hx-get="/pages/{s["slug"]}.html" hx-target="#workspace" data-slug="{s["slug"]}" class="oraculo-nav-link">{s["title"]}</a>' for s in screens)
    first_slug = screens[0]["slug"] if screens else "index"
    files.append(GeneratedFile(
        path=_p("index.html"),
        content=f"""<!doctype html>
<html lang="es">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{master_info.get("title") or project_name}</title>
  <link rel="stylesheet" href="/assets/legacy-theme.css" />
  <script src="https://unpkg.com/htmx.org@2.0.4"></script>
  <script src="/assets/app-runtime.js" defer></script>
</head>
<body>
  <div class="oraculo-shell">
    <header class="oraculo-topbar">
      <span class="oraculo-brand">{master_info.get("title") or project_name}</span>
      <span style="font-size:0.78rem">{framework_label} • {len(screens)} pantallas</span>
    </header>
    <div class="oraculo-body">
      <aside class="oraculo-sidebar">
        <div class="oraculo-nav-group">Pantallas Extraídas</div>
        {nav_html}
      </aside>
      <main id="workspace" class="oraculo-main" data-current-slug="{first_slug}" hx-get="/pages/{first_slug}.html" hx-trigger="load" hx-on::after-swap="window.OraculoRuntime && window.OraculoRuntime.hydrateScreen(document.querySelector('[data-screen-slug]')?.getAttribute('data-screen-slug'))"></main>
    </div>
  </div>
</body>
</html>
""",
        description=f"Shell {framework_label} con navegación completa y runtime interactivo",
        language="html",
    ))

    for s in screens:
        ext_page = "svelte" if "svelte" in frontend_stack else ("astro" if "astro" in frontend_stack else "html")
        fields_html = "\n    ".join(
            f'<div class="oraculo-field"><label>{f["label"]}{" *" if f.get("required") else ""}</label><input class="oraculo-input" {"required" if f.get("required") else ""} placeholder="{f["label"]}" /></div>'
            for f in s.get("fields", [])
        )
        tables_html = ""
        for tbl in s.get("tables", []):
            ths = "".join(f"<th>{c['header_text']}</th>" for c in tbl.get("columns", []))
            tables_html += (
                f'<div class="oraculo-card"><h3>{tbl["name"]}</h3>'
                f'<div class="oraculo-table-wrap"><table class="oraculo-table"><thead><tr>{ths}</tr></thead>'
                f'<tbody data-tbody="{tbl["id"]}"></tbody></table></div>'
                f'<div data-pager="{tbl["id"]}" style="display:flex;justify-content:space-between;align-items:center;margin-top:0.75rem;font-size:0.78rem;color:var(--brand-muted)"></div>'
                f'</div>'
            )
        content_page = f"""<div class="oraculo-banner" data-screen-slug="{s['slug']}"><div><h1>{s['title']}</h1><p>{s.get('source_path') or s['name']} • {s['archetype']}</p></div></div>
<div class="oraculo-card"><div class="oraculo-form-grid">{fields_html}</div></div>
{tables_html}
"""
        if ext_page in {"svelte", "astro"}:
            files.append(GeneratedFile(path=_p(f"src/pages/{s['slug']}.{ext_page}"), content=content_page, description=f"Vista {ext_page} de {s['name']}", language="html"))
        files.append(GeneratedFile(path=_p(f"pages/{s['slug']}.html"), content=content_page, description=f"Vista HTML de {s['name']}", language="html"))

    if "svelte" in frontend_stack or "solid" in frontend_stack or "astro" in frontend_stack:
        files.append(GeneratedFile(
            path=_p("package.json"),
            content=json.dumps({
                "name": slug,
                "version": "3.0.0",
                "private": True,
                "scripts": {"dev": "vite --port 4200", "build": "vite build"},
                "devDependencies": {"vite": "^6.2.0"},
            }, indent=2),
            description=f"Manifiesto {framework_label}",
            language="json",
        ))

    files.append(GeneratedFile(
        path=_p("nginx.conf"),
        content="""server {
    listen 80;
    root /usr/share/nginx/html;
    index index.html;
    client_max_body_size 25m;
    gzip on;
    gzip_types text/plain text/css application/json application/javascript text/xml application/xml;
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header Referrer-Policy "strict-origin-when-cross-origin" always;
    location /api/ { proxy_pass http://backend:8080/api/; proxy_set_header Host $host; proxy_set_header X-Real-IP $remote_addr; }
    location = /index.html { expires -1; try_files $uri =404; }
    location ~* \.(?:js|mjs|css|map)$ { try_files $uri =404; expires 1y; }
    location / { try_files $uri $uri/ /index.html; }
}
""",
        description="Nginx proxy SPA endurecido",
        language="nginx",
    ))
    files.append(GeneratedFile(
        path=_p("Dockerfile"),
        content="""FROM nginx:alpine
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY . /usr/share/nginx/html
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
""",
        description=f"Dockerfile Nginx ({framework_label})",
        language="dockerfile",
    ))
    return files


def build_universal_frontend(
    project_name: str,
    frontend_stack: str,
    screens: List[Dict[str, Any]],
    rbac_modules: List[Dict[str, Any]],
    master_info: Dict[str, Any],
    custom_css: str = "",
    base_dir: str = "frontend",
) -> Tuple[List[GeneratedFile], str]:
    """
    Genera el Frontend completo en cualquier stack no-Angular elegido por el usuario,
    preservando 100% de pantallas, estructura, estilos CSS, assets y flujos extraídos.
    Retorna (files, public_subdir).
    """
    fs = (frontend_stack or "").lower()

    def _p(p: str) -> str:
        clean = p.lstrip("/\\")
        if base_dir:
            return f"{base_dir}/{clean}".replace("\\", "/")
        return clean.replace("\\", "/")

    if "react" in fs or "next" in fs or "remix" in fs:
        return _react_family(project_name, fs, screens, rbac_modules, master_info, custom_css, _p), "public"
    if "vue" in fs or "nuxt" in fs:
        return _vue_family(project_name, screens, rbac_modules, master_info, custom_css, _p), "public"
    if "blazor" in fs:
        return _build_lightweight_multi_screen_spa(project_name, fs, screens, rbac_modules, master_info, custom_css, _p), "wwwroot"
    return _build_lightweight_multi_screen_spa(project_name, fs, screens, rbac_modules, master_info, custom_css, _p), "public"
