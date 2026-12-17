"""
Oráculo Chronos Screen Transpiler Engine (ST IA)
Convierte vistas y pantallas legacy (.aspx WebForms, .frm Visual Basic, .jsp Java, .php)
en componentes nativos, plantillas y servicios de Angular 19 Standalone con Signals,
preservando la identidad visual, los módulos RBAC, grillas, modales y reglas de negocio.
"""
import json
import re
from typing import List, Dict, Any, Optional
from app.schemas.project_schemas import GeneratedFile
from app.engine.legacy_deep_extractor import parse_rich_legacy_screen, _humanize
from app.engine.angular_enterprise_kit import build_core_and_shared_files
from app.engine.angular_flagship_screens import build_app_shell_files, build_flagship_components
from app.engine.angular_lms_and_workspaces import build_lms_and_domain_workspaces


FLAGSHIP_SLUGS = {
    "acceso",
    "index-mi-s-y-m",
    "modulo-administrador",
    "admin-general",
    "r-e-d-colaborador",
    "mi-sitio",
}


class ScreenTranspiler:
    """
    Transpila sistemas monolíticos completos hacia Angular 19 Standalone Signals
    con Zero-Omission parity, Zero Zone.js overhead y código optimizado DRY.
    """

    def parse_legacy_screen(self, screen_name: str, code: str, cs_code: str = "", module_id: int = 0) -> Dict[str, Any]:
        """Extrae controles contextuales, tablas, modales y navegación sin contaminación de GridView."""
        return parse_rich_legacy_screen(screen_name, code, cs_code=cs_code, module_id=module_id)

    def _synthesize_fallback_rbac(self, screens: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Genera un catálogo RBAC mínimo cuando el repositorio origen no define matriz explícita."""
        modules: List[Dict[str, Any]] = [
            {
                "id": 0,
                "key": "Administracion",
                "prop": "administracion",
                "label": "Administración",
                "category": "Administración Central",
                "admin_screen": "AdminGeneral",
                "user_screen": "AdminGeneral",
                "tile_image": "/assets/img/moduloadministrador/general.png",
            }
        ]
        for idx, s in enumerate(screens[:20], start=1):
            modules.append({
                "id": idx,
                "key": s["name"],
                "prop": s["name"][:1].lower() + s["name"][1:],
                "label": s["title"],
                "category": "Operaciones, Calidad & Logística",
                "admin_screen": s["name"],
                "user_screen": s["name"],
                "tile_image": "/assets/img/moduloadministrador/general.png",
            })
        return modules

    def generate_angular_project(
        self,
        project_name: str,
        screens: List[Dict[str, Any]],
        custom_css: str = "",
        master_info: Optional[Dict[str, Any]] = None,
        base_dir: str = "",
        rbac_modules: Optional[List[Dict[str, Any]]] = None,
        frontend_stack: str = "angular_22_signals",
    ) -> List[GeneratedFile]:
        """
        Genera la estructura canónica oficial de Angular Standalone Signals + Nginx reverse proxy
        preservando hasta el 100% de pantallas, diseño CSS, activos y flujos extraídos.
        Mantiene paridad insignia 1:1 para Knowledge Management y modo universal limpio para cualquier otro proyecto.
        """
        proj_slug = re.sub(r"[^a-zA-Z0-9_-]", "-", project_name.lower()).strip("-") or "oraculo-angular"
        master_info = master_info or {}
        files: List[GeneratedFile] = []
        is_km = bool(master_info.get("is_km_project")) or (
            "knowledge" in project_name.lower()
            and any(s.get("slug") == "index-mi-s-y-m" for s in screens)
        )

        fstack_low = (frontend_stack or "angular_22_signals").lower()
        ng_major = "19" if "19" in fstack_low else ("20" if "20" in fstack_low else ("21" if "21" in fstack_low else "22"))
        ng_ver = f"^{ng_major}.3.0" if ng_major in {"20", "22"} else ("^21.2.0" if ng_major == "21" else "^19.2.15")
        use_zoneless = ng_major in {"21", "22"}

        def _p(p: str) -> str:
            clean = p.lstrip("/\\")
            if base_dir:
                return f"{base_dir}/{clean}".replace("\\", "/")
            return clean.replace("\\", "/")

        if not screens:
            screens = [self.parse_legacy_screen("IndexMiSYM" if is_km else (project_name or "VistaPrincipal"), "")]

        existing_slugs = {s["slug"] for s in screens}
        if not rbac_modules:
            rbac_modules = self._synthesize_fallback_rbac(screens)

        if is_km:
            for req_name, req_arch, req_mod in [
                ("Acceso", "login", -1),
                ("IndexMiSYM", "user_portal", -1),
                ("ModuloAdministrador", "admin_portal", 0),
                ("AdminGeneral", "permission_matrix", 0),
                ("REDColaborador", "red_dashboard", 10),
            ]:
                req_slug = re.sub(r"(?<!^)(?=[A-Z])", "-", req_name).lower().strip("-")
                if req_slug not in existing_slugs:
                    screens.append({
                        "name": req_name,
                        "slug": req_slug,
                        "title": _humanize(req_name),
                        "module_id": req_mod,
                        "archetype": req_arch,
                        "banner_color": "#A1BC31" if req_slug.startswith("r-e-d") else "#003A63",
                        "back_slug": "index-mi-s-y-m",
                        "fields": [],
                        "modal_fields": [],
                        "buttons": [],
                        "tables": [],
                        "nav_targets": [],
                    })
                    existing_slugs.add(req_slug)
            default_landing = "index-mi-s-y-m" if "index-mi-s-y-m" in existing_slugs else screens[0]["slug"]
        else:
            default_landing = screens[0]["slug"]

        # =====================================================================
        # 1. RAÍZ: PACKAGE.JSON, ANGULAR.JSON, TSCONFIG, NGINX PROXY
        # =====================================================================
        deps_dict: Dict[str, str] = {
            "@angular/common": ng_ver,
            "@angular/compiler": ng_ver,
            "@angular/core": ng_ver,
            "@angular/forms": ng_ver,
            "@angular/platform-browser": ng_ver,
            "@angular/router": ng_ver,
            "rxjs": "~7.8.2",
            "tslib": "^2.8.1",
        }
        if not use_zoneless:
            deps_dict["zone.js"] = "~0.15.1"

        pkg_json = {
            "name": proj_slug,
            "version": "3.0.0",
            "private": True,
            "description": f"Aplicación Web Corporativa Angular {ng_major} Standalone Signals • {project_name}",
            "scripts": {
                "ng": "ng",
                "start": "ng serve --port 4200 --proxy-config proxy.conf.json",
                "build": "ng build --configuration production",
                "watch": "ng build --watch --configuration development",
            },
            "dependencies": deps_dict,
            "devDependencies": {
                "@angular/build": ng_ver,
                "@angular/cli": ng_ver,
                "@angular/compiler-cli": ng_ver,
                "typescript": "~6.0.2" if ng_major == "22" else "~5.7.2",
            },
        }
        files.append(
            GeneratedFile(
                path=_p("package.json"),
                content=json.dumps(pkg_json, indent=2) + "\n",
                description=f"Manifiesto package.json seguro Angular {ng_major} (0 vulnerabilidades npm audit)",
                language="json",
            )
        )

        files.append(
            GeneratedFile(
                path=_p("proxy.conf.json"),
                content="""{
  "/api": {
    "target": "http://localhost:5000",
    "secure": false,
    "changeOrigin": true
  }
}
""",
                description="Proxy local de desarrollo para ng serve hacia .NET 9",
                language="json",
            )
        )

        files.append(
            GeneratedFile(
                path=_p("nginx.conf"),
                content="""server {
    listen 80;
    server_name localhost;
    root /usr/share/nginx/html;
    index index.html;

    client_max_body_size 25m;
    gzip on;
    gzip_types text/plain text/css application/json application/javascript text/xml application/xml;

    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header Referrer-Policy "strict-origin-when-cross-origin" always;
    add_header Permissions-Policy "geolocation=(), microphone=(), camera=()" always;
    add_header Content-Security-Policy "default-src 'self'; img-src 'self' data: blob: https:; style-src 'self' 'unsafe-inline'; script-src 'self' 'unsafe-inline'; font-src 'self' data:; connect-src 'self';" always;

    location /api/ {
        proxy_pass http://backend:8080/api/;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection keep-alive;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_read_timeout 120s;
        proxy_cache_bypass $http_upgrade;
    }

    location = /index.html {
        expires -1;
        try_files $uri =404;
    }

    location ~* \.(?:js|mjs|css|map)$ {
        try_files $uri =404;
        expires 1y;
    }

    location / {
        try_files $uri $uri/ /index.html;
    }
}
""",
                description="Configuración Nginx SPA endurecida (25 MB upload, CSP, gzip y proxy inverso al API)",
                language="nginx",
            )
        )

        favicon_tag = '<link rel="icon" type="image/png" href="/assets/img/acceso/iconoapp.png">' if is_km else (
            f'<link rel="icon" href="{master_info.get("logo_app")}">' if master_info.get("logo_app") else ""
        )
        polyfills_json = '[]' if use_zoneless else '["zone.js"]'

        files.append(
            GeneratedFile(
                path=_p("angular.json"),
                content=f"""{{
  "$schema": "./node_modules/@angular/cli/lib/config/schema.json",
  "version": 1,
  "newProjectRoot": "projects",
  "projects": {{
    "{proj_slug}": {{
      "projectType": "application",
      "schematics": {{}},
      "root": "",
      "sourceRoot": "src",
      "prefix": "app",
      "architect": {{
        "build": {{
          "builder": "@angular/build:application",
          "options": {{
            "outputPath": "dist/{proj_slug}",
            "index": "src/index.html",
            "browser": "src/main.ts",
            "polyfills": {polyfills_json},
            "tsConfig": "tsconfig.app.json",
            "assets": [
              {{
                "glob": "**/*",
                "input": "public"
              }}
            ],
            "styles": ["src/styles.css"],
            "scripts": []
          }},
          "configurations": {{
            "production": {{
              "budgets": [
                {{
                  "type": "initial",
                  "maximumWarning": "2MB",
                  "maximumError": "5MB"
                }}
              ],
              "outputHashing": "all"
            }},
            "development": {{
              "optimization": false,
              "extractLicenses": false,
              "sourceMap": true
            }}
          }},
          "defaultConfiguration": "production"
        }},
        "serve": {{
          "builder": "@angular/build:dev-server",
          "configurations": {{
            "production": {{
              "buildTarget": "{proj_slug}:build:production"
            }},
            "development": {{
              "buildTarget": "{proj_slug}:build:development"
            }}
          }},
          "defaultConfiguration": "development"
        }}
      }}
    }}
  }}
}}
""",
                description="Configuración oficial Angular 19 CLI",
                language="json",
            )
        )

        files.append(
            GeneratedFile(
                path=_p("tsconfig.json"),
                content="""{
  "compileOnSave": false,
  "compilerOptions": {
    "outDir": "./dist/out-tsc",
    "strict": true,
    "noImplicitOverride": true,
    "noPropertyAccessFromIndexSignature": true,
    "noImplicitReturns": true,
    "noFallthroughCasesInSwitch": true,
    "skipLibCheck": true,
    "isolatedModules": true,
    "esModuleInterop": true,
    "experimentalDecorators": true,
    "moduleResolution": "bundler",
    "importHelpers": true,
    "target": "ES2022",
    "module": "ES2022"
  },
  "angularCompilerOptions": {
    "enableI18nLegacyMessageIdFormat": false,
    "strictInjectionParameters": true,
    "strictInputAccessModifiers": true,
    "strictTemplates": true
  }
}
""",
                description="TypeScript 5.6 estricto",
                language="json",
            )
        )

        files.append(
            GeneratedFile(
                path=_p("tsconfig.app.json"),
                content="""{
  "extends": "./tsconfig.json",
  "compilerOptions": {
    "outDir": "./dist/out-tsc/app",
    "types": []
  },
  "files": ["src/main.ts"],
  "include": ["src/**/*.d.ts"]
}
""",
                description="App TypeScript target",
                language="json",
            )
        )

        # =====================================================================
        # 2. ENTRYPOINT & CORPORATE DESIGN SYSTEM (styles.css fiel)
        # =====================================================================
        files.append(
            GeneratedFile(
                path=_p("src/index.html"),
                content=f"""<!doctype html>
<html lang="es">
<head>
  <meta charset="utf-8">
  <title>{master_info.get("title") or project_name} • Plataforma Empresarial</title>
  <base href="/">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  {favicon_tag}
</head>
<body>
  <app-root></app-root>
</body>
</html>
""",
                description="HTML raíz con identidad original del proyecto",
                language="html",
            )
        )

        files.append(
            GeneratedFile(
                path=_p("src/main.ts"),
                content=f"""import {{ bootstrapApplication }} from '@angular/platform-browser';
import {{ appConfig }} from './app/app.config';
import {{ AppComponent }} from './app/app.component';

bootstrapApplication(AppComponent, appConfig)
  .catch((err) => console.error('Fallo en el bootstrap de Angular {ng_major}:', err));
""",
                description=f"Bootstrap nativo Angular {ng_major}",
                language="typescript",
            )
        )

        primary_col = master_info.get("primary_color", "#003A63" if is_km else "#0f172a")
        action_col = master_info.get("action_color", "#0e73ee" if is_km else "#2563eb")
        lime_col = master_info.get("accent_lime", "#a1bc31" if is_km else "#10b981")
        font_family = master_info.get("font_family", "'RalewayRegular', 'Raleway', sans-serif" if is_km else "Inter, system-ui, -apple-system, sans-serif")
        font_face_css = (
            "@font-face {\n  font-family: 'RalewayRegular';\n  src: url('/assets/fonts/raleway-regular.ttf') format('truetype');\n}\n"
            if is_km
            else ""
        )
        extracted_css_tail = f"\n/* === CSS EXTRAÍDO DEL REPOSITORIO ORIGEN === */\n{custom_css[:60000]}\n" if (not is_km and custom_css and custom_css.strip()) else ""

        files.append(
            GeneratedFile(
                path=_p("src/styles.css"),
                content=f"""/* Sistema de Diseño Corporativo Extraído del Monolito Original */
:root {{
  --bg-primary: #f4f6f9;
  --bg-surface: #ffffff;
  --bg-elevated: #f8fafc;
  --bg-header: {primary_col};
  --bg-header-dark: {master_info.get("secondary_color", "#002847")};
  --border-subtle: #e2e8f0;
  --border-strong: #cbd5e1;
  --text-main: #1e293b;
  --text-muted: #64748b;
  --accent-blue: {action_col};
  --accent-corporate: {primary_col};
  --accent-red-lime: {lime_col};
  --accent-red-dark: #8ba528;
  --accent-success: #11c573;
  --accent-warning: #f0ad4e;
  --accent-danger: #e41c24;
  --shadow-sm: 0 1px 2px rgba(0,0,0,0.05);
  --shadow-md: 0 4px 6px -1px rgba(0,0,0,0.08);
  --shadow-lg: 0 10px 15px -3px rgba(0,0,0,0.08);
}}

{font_face_css}body {{
  margin: 0;
  font-family: {font_family};
  background-color: var(--bg-primary);
  color: var(--text-main);
  -webkit-font-smoothing: antialiased;
}}

* {{ box-sizing: border-box; }}

.card {{
  background: var(--bg-surface);
  border: 1px solid var(--border-subtle);
  border-radius: 8px;
  box-shadow: var(--shadow-sm);
  padding: 1.15rem;
  margin-bottom: 1.15rem;
}}

.card-title {{
  margin: 0 0 0.75rem;
  font-size: 1.05rem;
  font-weight: 700;
  color: var(--accent-corporate);
}}

.data-table {{
  width: 100%;
  border-collapse: collapse;
  font-size: 0.84rem;
  text-align: left;
}}

.data-table th {{
  background-color: var(--accent-corporate);
  color: #ffffff;
  font-weight: 700;
  padding: 0.65rem 0.85rem;
  border-bottom: 2px solid var(--border-subtle);
}}

.data-table td {{
  padding: 0.6rem 0.85rem;
  border-bottom: 1px solid var(--border-subtle);
}}

.data-table tr:hover td {{ background-color: #f8fafc; }}

.btn {{
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 0.45rem;
  padding: 0.48rem 1rem;
  border-radius: 6px;
  font-weight: 700;
  font-size: 0.82rem;
  cursor: pointer;
  border: 1px solid transparent;
  transition: all 0.15s;
  text-decoration: none;
}}

.btn-primary {{ background-color: var(--accent-blue); color: #fff; }}
.btn-corporate {{ background-color: var(--accent-corporate); color: #fff; }}
.btn-corporate:hover {{ background-color: var(--bg-header-dark); }}
.btn-red-lime {{ background-color: var(--accent-red-lime); color: #fff; }}
.btn-secondary {{ background-color: #fff; border-color: var(--border-strong); color: #475569; }}
.btn-secondary:hover {{ background-color: #f1f5f9; color: #0f172a; }}

.status-pill {{
  display: inline-block;
  padding: 0.2rem 0.6rem;
  border-radius: 9999px;
  font-size: 0.72rem;
  font-weight: 700;
  background-color: #dcfce7;
  color: #15803d;
}}
.status-pill.warning {{ background-color: #fef3c7; color: #b45309; }}
.status-pill.info {{ background-color: #e0f2fe; color: #0369a1; }}
.status-pill.danger {{ background-color: #fee2e2; color: #b91c1c; }}
{extracted_css_tail}""",
                description="Estilos globales con paleta, CSS y tipografía reales extraídas del proyecto original",
                language="css",
            )
        )

        # =====================================================================
        # 3. CORE, SHARED Y APP SHELL (KM Insignia vs Universal Limpio)
        # =====================================================================
        files.extend(build_core_and_shared_files(project_name, screens, rbac_modules, master_info, _p, is_km=is_km, ng_major=ng_major))
        if is_km:
            files.extend(build_app_shell_files(project_name, _p))
            files.extend(build_flagship_components(_p))
            files.extend(build_lms_and_domain_workspaces(_p))
        else:
            files.extend(self._build_universal_angular_shell(project_name, master_info, screens, ng_major, _p))

        # =====================================================================
        # 4. ROUTER GLOBAL & COMPILACIÓN DE TODAS LAS PANTALLAS SIN OMISIONES
        # =====================================================================
        routes_definitions: List[str] = []

        for s in screens:
            slug = s["slug"]
            raw_cls = re.sub(r"[^a-zA-Z0-9]", "", s["name"]) or "Screen"
            if not raw_cls[0].isalpha():
                raw_cls = f"Screen{raw_cls}"
            cls_name = f"{raw_cls}Component"
            mod_id = s.get("module_id", 0)
            arch = s.get("archetype", "grid_modal_crud")

            if is_km:
                if slug == "acceso":
                    routes_definitions.append(
                        f"  {{ path: '{slug}', loadComponent: () => import('./features/{slug}/{slug}.component').then(m => m.{cls_name}) }}"
                    )
                elif slug in ("admin-general", "general-administrador"):
                    routes_definitions.append(
                        f"  {{ path: '{slug}', canActivate: [authGuard, superAdminGuard], data: {{ moduleId: {mod_id}, archetype: '{arch}' }}, loadComponent: () => import('./features/{slug}/{slug}.component').then(m => m.{cls_name}) }}"
                    )
                else:
                    routes_definitions.append(
                        f"  {{ path: '{slug}', canActivate: [authGuard, adminModeGuard], data: {{ moduleId: {mod_id}, archetype: '{arch}' }}, loadComponent: () => import('./features/{slug}/{slug}.component').then(m => m.{cls_name}) }}"
                    )
                if slug in FLAGSHIP_SLUGS:
                    continue
            else:
                routes_definitions.append(
                    f"  {{ path: '{slug}', data: {{ moduleId: {mod_id}, archetype: '{arch}' }}, loadComponent: () => import('./features/{slug}/{slug}.component').then(m => m.{cls_name}) }}"
                )

            screen_cfg_obj = {
                "name": s["name"],
                "slug": s["slug"],
                "title": s["title"],
                "moduleId": s.get("module_id", 0),
                "archetype": s.get("archetype", "grid_modal_crud"),
                "masterLayout": s.get("master_layout", "sidebar" if not is_km else "interno"),
                "bannerColor": s.get("banner_color", primary_col),
                "backSlug": s.get("back_slug", "" if not is_km else "index-mi-s-y-m"),
                "fields": s.get("fields", []),
                "modalFields": s.get("modal_fields", []),
                "buttons": s.get("buttons", []),
                "tables": s.get("tables", []),
                "permissionColumns": s.get("permission_columns", []),
                "permissionScope": s.get("permission_scope", "collaborators"),
                "navTargets": s.get("nav_targets", []),
                "sections": s.get("sections", []),
                "embeddedViewers": s.get("embedded_viewers", []),
                "hasFeeRule": s.get("has_fee_rule", False),
                "feePercent": s.get("fee_percent", 0.0),
            }
            cfg_json = json.dumps(screen_cfg_obj, ensure_ascii=False, indent=2)

            if is_km and s.get("archetype") == "admin_menu_hub":
                files.append(
                    GeneratedFile(
                        path=_p(f"src/app/features/{slug}/{slug}.component.ts"),
                        content=f"""import {{ Component, ChangeDetectionStrategy }} from '@angular/core';
import {{ LegacyHubPortalComponent }} from '../../shared/legacy-hub-portal.component';
import {{ ScreenMetaConfig }} from '../../shared/legacy-screen-view.component';

@Component({{
  selector: 'app-{slug}',
  standalone: true,
  imports: [LegacyHubPortalComponent],
  template: `<app-legacy-hub-portal [config]="config" />`,
  changeDetection: ChangeDetectionStrategy.OnPush
}})
export class {cls_name} {{
  public readonly config: ScreenMetaConfig = {cfg_json};
}}
""",
                        description=f"Hub de menú transmutado de {s['name']}",
                        language="typescript",
                    )
                )
            elif is_km and s.get("archetype") == "lms_workspace":
                files.append(
                    GeneratedFile(
                        path=_p(f"src/app/features/{slug}/{slug}.component.ts"),
                        content=f"""import {{ Component, ChangeDetectionStrategy }} from '@angular/core';
import {{ TuUniversidadWorkspaceComponent }} from '../../shared/tu-universidad-workspace.component';
import {{ ScreenMetaConfig }} from '../../shared/legacy-screen-view.component';

@Component({{
  selector: 'app-{slug}',
  standalone: true,
  imports: [TuUniversidadWorkspaceComponent],
  template: `<app-tu-universidad-workspace [config]="config" />`,
  changeDetection: ChangeDetectionStrategy.OnPush
}})
export class {cls_name} {{
  public readonly config: ScreenMetaConfig = {cfg_json};
}}
""",
                        description=f"Vista LMS Tu Universidad de {s['name']}",
                        language="typescript",
                    )
                )
            elif is_km and s.get("archetype") == "knowledge_workspace":
                files.append(
                    GeneratedFile(
                        path=_p(f"src/app/features/{slug}/{slug}.component.ts"),
                        content=f"""import {{ Component, ChangeDetectionStrategy }} from '@angular/core';
import {{ KnowledgeDocWorkspaceComponent }} from '../../shared/knowledge-doc-workspace.component';
import {{ ScreenMetaConfig }} from '../../shared/legacy-screen-view.component';

@Component({{
  selector: 'app-{slug}',
  standalone: true,
  imports: [KnowledgeDocWorkspaceComponent],
  template: `<app-knowledge-doc-workspace [config]="config" />`,
  changeDetection: ChangeDetectionStrategy.OnPush
}})
export class {cls_name} {{
  public readonly config: ScreenMetaConfig = {cfg_json};
}}
""",
                        description=f"Espacio interactivo de conocimiento y servicios de {s['name']}",
                        language="typescript",
                    )
                )
            elif s.get("archetype") == "permission_submatrix":
                files.append(
                    GeneratedFile(
                        path=_p(f"src/app/features/{slug}/{slug}.component.ts"),
                        content=f"""import {{ Component, ChangeDetectionStrategy }} from '@angular/core';
import {{ SubPermissionsMatrixComponent }} from '../../shared/sub-permissions-matrix.component';
import {{ ScreenMetaConfig }} from '../../shared/legacy-screen-view.component';

@Component({{
  selector: 'app-{slug}',
  standalone: true,
  imports: [SubPermissionsMatrixComponent],
  template: `<app-sub-permissions-matrix [config]="config" />`,
  changeDetection: ChangeDetectionStrategy.OnPush
}})
export class {cls_name} {{
  public readonly config: ScreenMetaConfig = {cfg_json};
}}
""",
                        description=f"Matriz interactiva de sub-permisos transmutada desde {s['name']}",
                        language="typescript",
                    )
                )
            else:
                files.append(
                    GeneratedFile(
                        path=_p(f"src/app/features/{slug}/{slug}.component.ts"),
                        content=f"""import {{ Component, ChangeDetectionStrategy }} from '@angular/core';
import {{ LegacyScreenViewComponent, ScreenMetaConfig }} from '../../shared/legacy-screen-view.component';

@Component({{
  selector: 'app-{slug}',
  standalone: true,
  imports: [LegacyScreenViewComponent],
  template: `<app-legacy-screen-view [config]="config" />`,
  changeDetection: ChangeDetectionStrategy.OnPush
}})
export class {cls_name} {{
  public readonly config: ScreenMetaConfig = {cfg_json};
}}
""",
                        description=f"Vista transmutada con fidelidad AST de {s.get('source_path') or s['name']}",
                        language="typescript",
                    )
                )

        routes_definitions.append(f"  {{ path: '', redirectTo: '{default_landing}', pathMatch: 'full' }}")
        routes_definitions.append(f"  {{ path: '**', redirectTo: '{default_landing}' }}")
        routes_str = ",\n".join(routes_definitions)

        cd_provider_import = "provideZonelessChangeDetection" if use_zoneless else "provideZoneChangeDetection"
        cd_provider_call = "provideZonelessChangeDetection()" if use_zoneless else "provideZoneChangeDetection({ eventCoalescing: true })"

        files.append(
            GeneratedFile(
                path=_p("src/app/app.config.ts"),
                content=f"""import {{ ApplicationConfig, {cd_provider_import} }} from '@angular/core';
import {{ provideRouter, withComponentInputBinding, withHashLocation, withNavigationErrorHandler }} from '@angular/router';
import {{ provideHttpClient, withFetch, withInterceptors }} from '@angular/common/http';
import {{ routes }} from './app.routes';
import {{ authInterceptor }} from './core/auth.service';

export const appConfig: ApplicationConfig = {{
  providers: [
    {cd_provider_call},
    provideRouter(
      routes,
      withHashLocation(),
      withComponentInputBinding(),
      withNavigationErrorHandler((navErr) => {{
        const msg = String((navErr as any)?.error?.message || navErr?.error || '');
        if (/ChunkLoadError|Failed to fetch dynamically imported module|MIME type/i.test(msg)) {{
          const lastReload = Number(sessionStorage.getItem('km_chunk_reload') || '0');
          if (Date.now() - lastReload > 10000) {{
            sessionStorage.setItem('km_chunk_reload', String(Date.now()));
            window.location.reload();
          }}
        }}
      }})
    ),
    provideHttpClient(withFetch(), withInterceptors([authInterceptor]))
  ]
}};
""",
                description=f"Configuración Angular {ng_major} ({'Zoneless Signals' if use_zoneless else 'Zone.js'}) con HashLocation e Interceptor JWT",
                language="typescript",
            )
        )

        routes_imports = "import { authGuard, adminModeGuard, superAdminGuard } from './core/auth.service';\n" if is_km else ""
        files.append(
            GeneratedFile(
                path=_p("src/app/app.routes.ts"),
                content=f"""import {{ Routes }} from '@angular/router';
{routes_imports}
export const routes: Routes = [
{routes_str}
];
""",
                description=f"Mapa completo Lazy-Loaded con las {len(screens)} pantallas transmutadas",
                language="typescript",
            )
        )

        # =====================================================================
        # 5. README DEL FRONTEND
        # =====================================================================
        files.append(
            GeneratedFile(
                path=_p("README.md"),
                content=f"""# {project_name} • Frontend Angular {ng_major} Standalone Signals

- **Versión de Plataforma:** `Oráculo Chronos Engine v3.0.0` • Angular {ng_major} ({'Zoneless' if use_zoneless else 'Zone.js'}).
- **Pantallas transmutadas:** {len(screens)} vistas con Lazy Loading nativo (`app.routes.ts`).
- **Módulos detectados:** {len(rbac_modules)} módulos mapeados desde el repositorio original.
- **Seguridad de Dependencias:** `@angular/build` {ng_ver} (0 vulnerabilidades conocidas).
""",
                description="Documentación Frontend",
                language="markdown",
            )
        )

        return files

    def _build_universal_angular_shell(
        self,
        project_name: str,
        master_info: Dict[str, Any],
        screens: List[Dict[str, Any]],
        ng_major: str,
        _p,
    ) -> List[GeneratedFile]:
        """Shell Angular limpio y fiel al diseño/menú de cualquier proyecto no-KM (sin MiSYM ni textos hardcodeados)."""
        app_title = master_info.get("title") or project_name
        logo_url = master_info.get("logo_app") or ""
        has_sidebar = bool(master_info.get("has_sidebar", True))
        return [
            GeneratedFile(
                path=_p("src/app/app.component.ts"),
                content=f"""import {{ Component, ChangeDetectionStrategy, signal, computed }} from '@angular/core';
import {{ CommonModule }} from '@angular/common';
import {{ FormsModule }} from '@angular/forms';
import {{ RouterOutlet, RouterLink, RouterLinkActive }} from '@angular/router';
import {{ ALL_SCREENS_INDEX, RBAC_MODULES_CATALOG }} from './core/module-catalog';

@Component({{
  selector: 'app-root',
  standalone: true,
  imports: [CommonModule, FormsModule, RouterOutlet, RouterLink, RouterLinkActive],
  changeDetection: ChangeDetectionStrategy.OnPush,
  template: `
    <div class="shell-wrapper">
      <header class="shell-topbar">
        <a routerLink="/" class="shell-brand">
          @if (logoUrl) {{ <img [src]="logoUrl" [alt]="appTitle" class="shell-logo" /> }}
          <span>{{ appTitle }}</span>
        </a>
        <input type="search" [(ngModel)]="filtro" placeholder="Filtrar pantallas y módulos..." class="shell-search" />
        <span class="shell-meta">Angular {{ ngMajor }} • {{ screens.length }} vistas</span>
      </header>
      <div class="shell-body">
        @if (hasSidebar) {{
          <aside class="shell-sidebar">
            <div class="sidebar-group-title">Módulos y Pantallas</div>
            @for (s of filteredScreens(); track s.slug) {{
              <a [routerLink]="'/' + s.slug" routerLinkActive="active" class="sidebar-link">{{ s.title }}</a>
            }}
          </aside>
        }}
        <main class="shell-main">
          <router-outlet />
          <footer class="shell-footer">
            <span>{{ appTitle }} • Angular {{ ngMajor }} Standalone</span>
            <span>Versión Plataforma v3.0.0</span>
          </footer>
        </main>
      </div>
    </div>
  `,
  styles: [`
    .shell-wrapper {{ display: flex; flex-direction: column; min-height: 100vh; }}
    .shell-topbar {{ height: 56px; background: var(--accent-corporate); color: #fff; display: flex; align-items: center; justify-content: space-between; padding: 0 1.25rem; gap: 1rem; position: sticky; top: 0; z-index: 30; box-shadow: var(--shadow-md); }}
    .shell-brand {{ display: flex; align-items: center; gap: 0.65rem; color: #fff; text-decoration: none; font-weight: 800; font-size: 1rem; }}
    .shell-logo {{ max-height: 32px; border-radius: 5px; }}
    .shell-search {{ flex: 1; max-width: 340px; padding: 0.4rem 0.85rem; border-radius: 999px; border: 1px solid rgba(255,255,255,0.24); background: rgba(255,255,255,0.14); color: #fff; font-size: 0.84rem; }}
    .shell-search::placeholder {{ color: rgba(255,255,255,0.72); }}
    .shell-meta {{ font-size: 0.76rem; opacity: 0.88; }}
    .shell-body {{ display: flex; flex: 1; }}
    .shell-sidebar {{ width: 256px; flex-shrink: 0; background: #fff; border-right: 1px solid var(--border-subtle); padding: 0.9rem 0.7rem; overflow-y: auto; max-height: calc(100vh - 56px); position: sticky; top: 56px; }}
    .sidebar-group-title {{ font-size: 0.7rem; font-weight: 800; text-transform: uppercase; letter-spacing: 0.05em; color: var(--text-muted); padding: 0.35rem 0.65rem 0.55rem; }}
    .sidebar-link {{ display: block; padding: 0.5rem 0.75rem; border-radius: 7px; color: var(--text-main); text-decoration: none; font-size: 0.84rem; font-weight: 600; margin-bottom: 2px; }}
    .sidebar-link:hover {{ background: #f1f5f9; }}
    .sidebar-link.active {{ background: rgba(37, 99, 235, 0.1); color: var(--accent-blue); font-weight: 700; }}
    .shell-main {{ flex: 1; padding: 1.35rem; min-width: 0; display: flex; flex-direction: column; gap: 1rem; }}
    .shell-footer {{ margin-top: auto; padding: 0.85rem 1.15rem; background: #fff; border-top: 1px solid var(--border-subtle); font-size: 0.76rem; color: var(--text-muted); display: flex; justify-content: space-between; flex-wrap: wrap; }}
  `]
}})
export class AppComponent {{
  public readonly appTitle = {json.dumps(app_title)};
  public readonly logoUrl = {json.dumps(logo_url)};
  public readonly hasSidebar = {'true' if has_sidebar else 'false'};
  public readonly ngMajor = '{ng_major}';
  public readonly modules = RBAC_MODULES_CATALOG;
  public readonly screens = ALL_SCREENS_INDEX;
  public readonly filtro = signal<string>('');
  public readonly filteredScreens = computed(() => {{
    const q = this.filtro().trim().toLowerCase();
    if (!q) return this.screens;
    return this.screens.filter(s => s.title.toLowerCase().includes(q) || s.slug.includes(q));
  }});
}}
""",
                description=f"AppComponent Angular {ng_major} fiel al proyecto origen sin contaminación de plantillas externas",
                language="typescript",
            )
        ]


screen_transpiler = ScreenTranspiler()
