"""
Oráculo Chronos Angular Enterprise Kit (ST IA)
Generadores modulares de alta fidelidad para Angular 19 Standalone Signals:
- Autenticación & RBAC completo (AuthService con Modo Administrador + Selector de Roles)
- Catálogo universal de módulos y pantallas (0..41 módulos y 100% de rutas transmutadas)
- Componentes compartidos optimizados DRY (LegacyScreenView, LegacyHubPortal)
- Pantallas emblemáticas fieles (Acceso, IndexMiSYM, ModuloAdministrador, AdminGeneral 42 módulos, REDColaborador)
- Master Layout corporativo (#003A63 / Raleway / Sidebar jerárquico + Búsqueda global)
"""
import json
from typing import Dict, Any, List
from app.schemas.project_schemas import GeneratedFile


def build_core_and_shared_files(
    project_name: str,
    screens: List[Dict[str, Any]],
    rbac_modules: List[Dict[str, Any]],
    master_info: Dict[str, Any],
    _p,
    is_km: bool = True,
    ng_major: str = "22",
) -> List[GeneratedFile]:
    files: List[GeneratedFile] = []

    # 1. JSON compacto de los 42 módulos RBAC y catálogo completo de pantallas
    rbac_json = json.dumps(
        [
            {
                "id": m["id"],
                "key": m["key"],
                "prop": m["prop"],
                "label": m["label"],
                "category": m["category"],
                "adminSlug": re_slug(m.get("admin_screen") or m["key"]),
                "userSlug": re_slug(m.get("user_screen") or m["key"]),
                "tileImage": m.get("tile_image") or "/assets/img/moduloadministrador/general.png",
            }
            for m in rbac_modules
        ],
        ensure_ascii=False,
        indent=2,
    )

    screens_index_json = json.dumps(
        [
            {
                "name": s["name"],
                "slug": s["slug"],
                "title": s["title"],
                "moduleId": s.get("module_id", 0),
                "archetype": s.get("archetype", "grid_modal_crud"),
            }
            for s in screens
        ],
        ensure_ascii=False,
    )

    files.append(
        GeneratedFile(
            path=_p("src/app/core/module-catalog.ts"),
            content=f"""export interface RbacModuleMeta {{
  id: number;
  key: string;
  prop: string;
  label: string;
  category: string;
  adminSlug: string;
  userSlug: string;
  tileImage: string;
}}

export interface ScreenIndexEntry {{
  name: string;
  slug: string;
  title: string;
  moduleId: number;
  archetype: string;
}}

export const RBAC_MODULES_CATALOG: RbacModuleMeta[] = {rbac_json};

export const ALL_SCREENS_INDEX: ScreenIndexEntry[] = {screens_index_json};
""",
            description="Catálogo completo de módulos RBAC (0..41) e índice maestro de todas las pantallas",
            language="typescript",
        )
    )

    # 2. AuthService con Autenticación Real JWT + Guards RBAC estrictos desde AdminGeneral
    files.append(
        GeneratedFile(
            path=_p("src/app/core/auth.service.ts"),
            content="""import { Injectable, signal, computed, inject } from '@angular/core';
import { HttpClient, HttpInterceptorFn } from '@angular/common/http';
import { CanActivateFn, Router } from '@angular/router';
import { firstValueFrom } from 'rxjs';
import { RBAC_MODULES_CATALOG } from './module-catalog';

export interface UserSession {
  idUser: string;
  nombre: string;
  email: string;
  puesto: string;
  role: string;
  departamento: string;
  area: string;
  avatarUrl: string;
  permisos: number[];
  subPermisos?: Record<string, string[]>;
  subPermisoSlugs?: string[];
}

export interface LoginResult {
  ok: boolean;
  error?: string;
}

const ANON_USER: UserSession = {
  idUser: '',
  nombre: '',
  email: '',
  puesto: '',
  role: 'Colaborador',
  departamento: 'Corporativo',
  area: 'General',
  avatarUrl: '/assets/img/colaboradores/colaborador.jpg',
  permisos: [],
  subPermisos: {},
  subPermisoSlugs: []
};

const STORAGE_USER_KEY = 'km_st_user';
const STORAGE_TOKEN_KEY = 'km_st_token';

@Injectable({
  providedIn: 'root'
})
export class AuthService {
  private readonly http = inject(HttpClient);

  public readonly currentUser = signal<UserSession>(this.loadStoredUser());
  public readonly isAuthenticated = signal<boolean>(__OPEN_AUTH__ || !!this.loadStoredToken());
  public readonly modoAdminActivo = signal<boolean>(false);
  public readonly authToken = signal<string>(this.loadStoredToken());
  public readonly alertaSeguridad = signal<string | null>(null);

  // Modales globales de Principal.Master (Foto Perfil, Cambiar Contraseña, Competencias)
  public readonly modalFotoAbierto = signal<boolean>(false);
  public readonly modalPasswordAbierto = signal<boolean>(false);
  public readonly modalCompetenciasAbierto = signal<boolean>(false);

  public readonly esSuperAdmin = computed(() =>
    this.isAuthenticated() && this.currentUser().permisos.includes(0)
  );

  // SOLO usuarios con al menos 1 módulo administrativo asignado en AdminGeneral (0..41) pueden entrar a Modo Administrador
  public readonly tieneAlgunPermisoAdmin = computed(() =>
    this.isAuthenticated() && this.currentUser().permisos.some(p => p >= 0 && p <= 41)
  );

  public readonly modulosPermitidos = computed(() => {
    if (!this.isAuthenticated()) return [];
    if (this.modoAdminActivo()) {
      const userPerms = new Set(this.currentUser().permisos);
      return RBAC_MODULES_CATALOG.filter(m => userPerms.has(0) || userPerms.has(m.id));
    }
    return RBAC_MODULES_CATALOG.filter(m => m.id > 0);
  });

  private loadStoredToken(): string {
    try {
      return sessionStorage.getItem(STORAGE_TOKEN_KEY) || '';
    } catch {
      return '';
    }
  }

  private loadStoredUser(): UserSession {
    try {
      const raw = sessionStorage.getItem(STORAGE_USER_KEY);
      if (!raw) return ANON_USER;
      return { ...ANON_USER, ...JSON.parse(raw) };
    } catch {
      return ANON_USER;
    }
  }

  private saveSession(token: string, user: UserSession): void {
    try {
      sessionStorage.setItem(STORAGE_TOKEN_KEY, token);
      sessionStorage.setItem(STORAGE_USER_KEY, JSON.stringify(user));
    } catch {}
  }

  public esRutaSoloAdmin(slug: string, moduleId: number, archetype: string): boolean {
    if (slug === 'admin-general' || slug === 'general-administrador' || slug === 'modulo-administrador') {
      return true;
    }
    if (archetype === 'permission_submatrix') return true;
    if (moduleId === 0) return true;
    if (
      slug.startsWith('admin-') ||
      slug.endsWith('-admin') ||
      slug.endsWith('-administrador') ||
      slug.endsWith('-permisos') ||
      slug.endsWith('-permiso') ||
      slug.endsWith('-permisos-det') ||
      slug.includes('permisos-s-a-p') ||
      slug.includes('-administrador-') ||
      slug.includes('-admin-')
    ) {
      return true;
    }
    if (archetype === 'admin_menu_hub' && !slug.includes('colaborador') && !slug.startsWith('tu-universidad-catalogo')) {
      return true;
    }
    return false;
  }

  public tieneAccesoModulo(moduloId: number): boolean {
    if (__OPEN_AUTH__) return true;
    if (!this.isAuthenticated()) return false;
    if (moduloId < 0) return true;
    const perms = this.currentUser().permisos;
    if (moduloId === 0) {
      return perms.includes(0);
    }
    if (this.modoAdminActivo()) {
      return perms.includes(0) || perms.includes(moduloId);
    }
    return true;
  }

  public tieneAccesoPantalla(slug: string, moduleId: number, archetype: string): boolean {
    if (__OPEN_AUTH__) return true;
    if (!this.isAuthenticated()) return false;
    const perms = this.currentUser().permisos;
    if (slug === 'admin-general' || slug === 'general-administrador' || moduleId === 0) {
      return perms.includes(0);
    }
    if (slug === 'modulo-administrador') {
      return this.tieneAlgunPermisoAdmin();
    }
    if (this.esRutaSoloAdmin(slug, moduleId, archetype)) {
      return perms.includes(0) || perms.includes(moduleId);
    }
    return true;
  }

  public tieneSubPermiso(permScreenSlug: string, permissionKey?: string): boolean {
    if (__OPEN_AUTH__) return true;
    if (!this.isAuthenticated()) return false;
    const u = this.currentUser();
    const map = u.subPermisos || {};
    const configured = u.subPermisoSlugs || Object.keys(map);
    const norm = (v: string) => v.toLowerCase().replace(/-/g, '');
    if (!permissionKey) {
      const needle = permScreenSlug.toLowerCase();
      if (configured.length === 0) return this.esSuperAdmin();
      return Object.values(map).some(list => (list || []).some(k => k.toLowerCase() === needle));
    }
    const slugKey = Object.keys(map).find(s => s.toLowerCase() === permScreenSlug.toLowerCase() || norm(s) === norm(permScreenSlug));
    if (slugKey) {
      return (map[slugKey] || []).some(k => k.toLowerCase() === permissionKey.toLowerCase());
    }
    const isConfigured = configured.some(s => s.toLowerCase() === permScreenSlug.toLowerCase() || norm(s) === norm(permScreenSlug));
    if (isConfigured) return false;
    return this.esSuperAdmin() || this.currentUser().permisos.includes(0);
  }

  public async refreshSubPermissions(): Promise<void> {
    if (!this.authToken()) return;
    try {
      const res = await firstValueFrom(this.http.get<any>('/api/v1/sub-permissions/mine'));
      if (res) {
        const updated: UserSession = {
          ...this.currentUser(),
          subPermisos: res.subPermisos || {},
          subPermisoSlugs: Array.isArray(res.subPermisoSlugs) ? res.subPermisoSlugs : []
        };
        this.currentUser.set(updated);
        this.saveSession(this.authToken(), updated);
      }
    } catch {}
  }

  public alternarModoAdmin(): boolean {
    if (!this.tieneAlgunPermisoAdmin()) {
      this.notificarBloqueo('No cuentas con permisos administrativos asignados en AdminGeneral.');
      return false;
    }
    this.modoAdminActivo.update(v => !v);
    return true;
  }

  public activarModoAdmin(): boolean {
    if (!this.tieneAlgunPermisoAdmin()) {
      this.notificarBloqueo('Acceso denegado: no cuentas con permisos de Administrador asignados en AdminGeneral.');
      return false;
    }
    this.modoAdminActivo.set(true);
    return true;
  }

  public notificarBloqueo(msg: string): void {
    this.alertaSeguridad.set(msg);
    setTimeout(() => this.alertaSeguridad.set(null), 4500);
  }

  public async iniciarSesion(usuario: string, contrasena: string): Promise<LoginResult> {
    const cleanUser = (usuario || '').trim();
    const cleanPass = contrasena || '';
    if (!cleanUser || !cleanPass) {
      return { ok: false, error: 'Debes capturar tu correo/usuario y contraseña.' };
    }
    try {
      const res = await firstValueFrom(
        this.http.post<any>('/api/v1/auth/login', { usuario: cleanUser, contrasena: cleanPass })
      );
      if (res && res.user && res.token) {
        const sessionUser: UserSession = {
          idUser: String(res.user.idUser || ''),
          nombre: String(res.user.name || res.user.nombre || ''),
          email: String(res.user.email || ''),
          puesto: String(res.user.workPlace || res.user.puesto || 'Colaborador'),
          role: String(res.user.role || 'Colaborador'),
          departamento: String(res.user.workPlace || 'Corporativo'),
          area: 'Knowledge Management',
          avatarUrl: String(res.user.avatarUrl || '/assets/img/colaboradores/colaborador.jpg'),
          permisos: Array.isArray(res.permisos) ? res.permisos : [],
          subPermisos: res.subPermisos || {},
          subPermisoSlugs: Array.isArray(res.subPermisoSlugs) ? res.subPermisoSlugs : []
        };
        this.currentUser.set(sessionUser);
        this.authToken.set(res.token);
        this.isAuthenticated.set(true);
        this.modoAdminActivo.set(false);
        this.saveSession(res.token, sessionUser);
        return { ok: true };
      }
      return { ok: false, error: 'Respuesta inválida del servidor de autenticación.' };
    } catch (err: any) {
      const msg = err?.error?.message || 'Credenciales incorrectas o servidor de autenticación no disponible.';
      return { ok: false, error: msg };
    }
  }

  public async refrescarSesion(): Promise<void> {
    if (!this.authToken()) return;
    try {
      const res = await firstValueFrom(this.http.get<any>('/api/v1/auth/me'));
      if (res && res.user) {
        const updated: UserSession = {
          ...this.currentUser(),
          nombre: String(res.user.name || this.currentUser().nombre),
          email: String(res.user.email || this.currentUser().email),
          puesto: String(res.user.workPlace || this.currentUser().puesto),
          role: String(res.user.role || this.currentUser().role),
          avatarUrl: String(res.user.avatarUrl || this.currentUser().avatarUrl),
          permisos: Array.isArray(res.permisos) ? res.permisos : [],
          subPermisos: res.subPermisos ?? this.currentUser().subPermisos ?? {},
          subPermisoSlugs: Array.isArray(res.subPermisoSlugs) ? res.subPermisoSlugs : (this.currentUser().subPermisoSlugs ?? [])
        };
        this.currentUser.set(updated);
        if (!this.tieneAlgunPermisoAdmin()) {
          this.modoAdminActivo.set(false);
        }
        this.saveSession(this.authToken(), updated);
      }
    } catch {}
  }

  public async cambiarContrasena(contrasenaActual: string, nuevaContrasena: string): Promise<LoginResult> {
    try {
      await firstValueFrom(this.http.post<any>('/api/v1/auth/change-password', { contrasenaActual, nuevaContrasena }));
      return { ok: true };
    } catch (err: any) {
      return { ok: false, error: err?.error?.message || 'No se pudo actualizar la contraseña.' };
    }
  }

  public async actualizarAvatar(avatarUrl: string): Promise<LoginResult> {
    try {
      const res = await firstValueFrom(this.http.post<any>('/api/v1/auth/avatar', { avatarUrl }));
      const nextUrl = res?.avatarUrl || avatarUrl;
      const updated = { ...this.currentUser(), avatarUrl: nextUrl };
      this.currentUser.set(updated);
      this.saveSession(this.authToken(), updated);
      return { ok: true };
    } catch (err: any) {
      return { ok: false, error: err?.error?.message || 'Error al guardar la foto de perfil.' };
    }
  }

  public cerrarSesion(): void {
    this.isAuthenticated.set(false);
    this.modoAdminActivo.set(false);
    this.authToken.set('');
    this.currentUser.set(ANON_USER);
    this.modalFotoAbierto.set(false);
    this.modalPasswordAbierto.set(false);
    this.modalCompetenciasAbierto.set(false);
    try {
      sessionStorage.removeItem(STORAGE_TOKEN_KEY);
      sessionStorage.removeItem(STORAGE_USER_KEY);
    } catch {}
  }
}

export const authInterceptor: HttpInterceptorFn = (req, next) => {
  let token = '';
  try {
    token = sessionStorage.getItem(STORAGE_TOKEN_KEY) || '';
  } catch {}
  if (token && req.url.startsWith('/api')) {
    return next(req.clone({ setHeaders: { Authorization: `Bearer ${token}` } }));
  }
  return next(req);
};

export const authGuard: CanActivateFn = (_route, state) => {
  const auth = inject(AuthService);
  const router = inject(Router);
  if (auth.isAuthenticated()) return true;
  return router.createUrlTree(['/acceso'], { queryParams: { returnUrl: state.url } });
};

export const adminModeGuard: CanActivateFn = (route) => {
  const auth = inject(AuthService);
  const router = inject(Router);
  if (!auth.isAuthenticated()) {
    return router.createUrlTree(['/acceso']);
  }
  const slug = String(route.routeConfig?.path || '');
  const modId = Number(route.data?.['moduleId'] ?? -1);
  const arch = String(route.data?.['archetype'] ?? '');
  if (!auth.tieneAccesoPantalla(slug, modId, arch)) {
    auth.notificarBloqueo('Acceso denegado: no tienes permisos administrativos asignados en AdminGeneral para este módulo.');
    return router.createUrlTree(['/index-mi-s-y-m']);
  }
  return true;
};

export const superAdminGuard: CanActivateFn = () => {
  const auth = inject(AuthService);
  const router = inject(Router);
  if (!auth.isAuthenticated()) {
    return router.createUrlTree(['/acceso']);
  }
  if (!auth.esSuperAdmin()) {
    auth.notificarBloqueo('Acceso denegado: esta sección es exclusiva de Administración General (Módulo 0).');
    return router.createUrlTree(['/index-mi-s-y-m']);
  }
  return true;
};
""".replace("__OPEN_AUTH__", "true" if not is_km else "false"),
            description="Servicio de Autenticación JWT real y Guards RBAC estrictos desde AdminGeneral",
            language="typescript",
        )
    )

    # 3. LegacyApiService (Persistencia viva contra /api/v1/modules/{slug} + exportación Excel)
    files.append(
        GeneratedFile(
            path=_p("src/app/core/legacy-api.service.ts"),
            content="""import { Injectable, inject, signal } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { firstValueFrom } from 'rxjs';

@Injectable({
  providedIn: 'root'
})
export class LegacyApiService {
  private readonly http = inject(HttpClient);
  public readonly lastApiError = signal<string>('');
  public readonly totalServerCount = signal<number>(0);

  public async obtenerRegistros(
    slug: string,
    seedFallback: Record<string, any>[] = [],
    tableId: string = '',
    parentRecordId?: number | string,
    search: string = '',
    page: number = 1,
    pageSize: number = 100
  ): Promise<Record<string, any>[]> {
    this.lastApiError.set('');
    try {
      const params: string[] = [`page=${page}`, `pageSize=${pageSize}`];
      if (tableId) params.push(`tableId=${encodeURIComponent(tableId)}`);
      if (parentRecordId !== undefined && parentRecordId !== null && parentRecordId !== '') {
        params.push(`parentRecordId=${encodeURIComponent(String(parentRecordId))}`);
      }
      if (search.trim()) {
        params.push(`search=${encodeURIComponent(search.trim())}`);
      }
      const qs = params.length > 0 ? `?${params.join('&')}` : '';
      const resp = await firstValueFrom(this.http.get<Record<string, any>[]>(`/api/v1/modules/${slug}${qs}`, { observe: 'response' }));
      const totalHdr = Number(resp.headers.get('X-Total-Count') || '0');
      const data = resp.body || [];
      this.totalServerCount.set(totalHdr > 0 ? totalHdr : data.length);
      if (Array.isArray(data) && data.length > 0) {
        return data;
      }
      return seedFallback;
    } catch (err: any) {
      const status = err?.status ?? 0;
      const msg = err?.error?.message || (status === 401 ? 'Sesión expirada.' : status === 403 ? 'Sin permisos suficientes para este módulo.' : 'No se pudo conectar con el servidor API.');
      this.lastApiError.set(msg);
      if (status === 401 || status === 403) {
        return [];
      }
      return seedFallback;
    }
  }

  public async guardarRegistro(
    slug: string,
    payload: Record<string, any>,
    tableId: string = '',
    parentRecordId?: number | string
  ): Promise<Record<string, any> | null> {
    this.lastApiError.set('');
    try {
      const body: Record<string, any> = { ...payload };
      if (tableId) body['_tableId'] = tableId;
      if (parentRecordId !== undefined && parentRecordId !== null && parentRecordId !== '') {
        body['_parentRecordId'] = Number(parentRecordId) || parentRecordId;
      }
      return await firstValueFrom(this.http.post<Record<string, any>>(`/api/v1/modules/${slug}`, body));
    } catch (err: any) {
      const status = err?.status ?? 0;
      this.lastApiError.set(err?.error?.message || `Error HTTP ${status || 'de red'} al guardar el registro.`);
      return null;
    }
  }

  public async actualizarRegistro(
    slug: string,
    id: string | number,
    payload: Record<string, any>
  ): Promise<Record<string, any> | null> {
    this.lastApiError.set('');
    try {
      return await firstValueFrom(this.http.put<Record<string, any>>(`/api/v1/modules/${slug}/${id}`, payload));
    } catch (err: any) {
      const status = err?.status ?? 0;
      this.lastApiError.set(err?.error?.message || `Error HTTP ${status || 'de red'} al actualizar el registro.`);
      return null;
    }
  }

  public async subirArchivo(file: File, moduleSlug: string): Promise<{ id: number; fileName: string; url: string; size: number } | null> {
    this.lastApiError.set('');
    try {
      const fd = new FormData();
      fd.append('file', file);
      fd.append('moduleSlug', moduleSlug);
      return await firstValueFrom(this.http.post<{ id: number; fileName: string; url: string; size: number }>('/api/v1/files/upload', fd));
    } catch (err: any) {
      const status = err?.status ?? 0;
      this.lastApiError.set(err?.error?.message || `Error HTTP ${status || 'de red'} al subir archivo.`);
      return null;
    }
  }

  public async descargarZip(filenames: string[]): Promise<void> {
    const clean = filenames.map(f => f.trim()).filter(Boolean).join('|');
    if (!clean) return;
    try {
      const blob = await firstValueFrom(
        this.http.get(`/api/v1/files/download-zip?filename=${encodeURIComponent(clean)}`, { responseType: 'blob' })
      );
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `Expediente_${new Date().toISOString().slice(0, 10)}.zip`;
      a.click();
      URL.revokeObjectURL(url);
    } catch (err: any) {
      this.lastApiError.set(err?.error?.message || 'No se pudo descargar el expediente ZIP.');
    }
  }

  public async eliminarRegistro(slug: string, id: string | number): Promise<boolean> {
    this.lastApiError.set('');
    try {
      await firstValueFrom(this.http.delete(`/api/v1/modules/${slug}/${id}`));
      return true;
    } catch (err: any) {
      const status = err?.status ?? 0;
      this.lastApiError.set(err?.error?.message || `No se pudo eliminar el registro #${id} (HTTP ${status || 'red'}).`);
      return false;
    }
  }

  public exportarCsv(nombreArchivo: string, headers: string[], rows: Record<string, any>[], keys: string[]): void {
    const escXml = (v: any) => String(v ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
    const hdrCells = headers.map(h => `<Cell ss:StyleID="hdr"><Data ss:Type="String">${escXml(h)}</Data></Cell>`).join('');
    const bodyRows = rows.map(r => {
      const cells = keys.map(k => {
        const raw = r[k] ?? '';
        const isNum = typeof raw === 'number' || (/^-?\d+(\.\d+)?$/.test(String(raw).trim()) && String(raw).trim().length <= 12);
        return `<Cell><Data ss:Type="${isNum ? 'Number' : 'String'}">${escXml(raw)}</Data></Cell>`;
      }).join('');
      return `<Row>${cells}</Row>`;
    }).join('\\n');
    const xml = `<?xml version="1.0" encoding="UTF-8"?>\\n<?mso-application progid="Excel.Sheet"?>\\n<Workbook xmlns="urn:schemas-microsoft-com:office:spreadsheet" xmlns:ss="urn:schemas-microsoft-com:office:spreadsheet">\\n<Styles><Style ss:ID="hdr"><Font ss:Bold="1" ss:Color="#FFFFFF"/><Interior ss:Color="#003A63" ss:Pattern="Solid"/></Style></Styles>\\n<Worksheet ss:Name="Datos"><Table>\\n<Row>${hdrCells}</Row>\\n${bodyRows}\\n</Table></Worksheet></Workbook>`;
    const blob = new Blob([xml], { type: 'application/vnd.ms-excel;charset=utf-8;' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `${nombreArchivo}_${new Date().toISOString().slice(0, 10)}.xls`;
    a.click();
    URL.revokeObjectURL(url);
  }
}
""",
            description="Servicio universal HTTP para los 372 módulos con respaldo SQL Server en .NET 9",
            language="typescript",
        )
    )

    # 4. Shared Enterprise Component: LegacyScreenViewComponent (para Grid/Modal CRUD & Workflow Forms)
    files.append(
        GeneratedFile(
            path=_p("src/app/shared/legacy-screen-view.component.ts"),
            content="""import { Component, ChangeDetectionStrategy, Input, OnInit, inject, signal, computed } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { HttpClient } from '@angular/common/http';
import { Router, RouterLink } from '@angular/router';
import { firstValueFrom } from 'rxjs';
import { LegacyApiService } from '../core/legacy-api.service';
import { AuthService } from '../core/auth.service';

export interface FieldOption {
  value: string;
  label: string;
}

export interface FieldMeta {
  name: string;
  label: string;
  type: string;
  required?: boolean;
  options?: FieldOption[];
}

export interface TableColMeta {
  data_field: string;
  header_text: string;
  type?: string;
}

export interface TableMeta {
  id: string;
  name: string;
  columns: TableColMeta[];
  checkbox_columns?: PermissionColumnMeta[];
  parent_table_id?: string;
  relation_role?: string;
  is_nested?: boolean;
  allow_paging?: boolean;
  page_size?: number;
  allow_sorting?: boolean;
}

export interface ButtonMeta {
  id?: string;
  label: string;
  action: string;
  image_url?: string;
  is_modal?: boolean;
  target_slug?: string;
}

export interface NavTargetMeta {
  screen: string;
  slug: string;
  label: string;
  image_url?: string;
}

export interface EmbeddedViewerMeta {
  type: string;
  label: string;
  src?: string;
}

export interface SectionMeta {
  kind: string;
  title: string;
  subtitle?: string;
  items?: string[];
}

export interface PermissionColumnMeta {
  id: string;
  key: string;
  label: string;
}

export interface ScreenMetaConfig {
  name: string;
  slug: string;
  title: string;
  moduleId: number;
  archetype: string;
  masterLayout?: string;
  bannerColor: string;
  backSlug: string;
  fields: FieldMeta[];
  modalFields: FieldMeta[];
  buttons: ButtonMeta[];
  tables: TableMeta[];
  permissionColumns?: PermissionColumnMeta[];
  permissionScope?: string;
  navTargets: NavTargetMeta[];
  sections?: SectionMeta[];
  embeddedViewers?: EmbeddedViewerMeta[];
  hasFeeRule?: boolean;
  feePercent?: number;
}

@Component({
  selector: 'app-legacy-screen-view',
  standalone: true,
  imports: [CommonModule, FormsModule, RouterLink],
  template: `
    <div class="km-screen-wrapper">
      <!-- Banner Corporativo Idéntico al Monolito -->
      <section class="km-banner" [style.background-color]="config.bannerColor || '#003A63'">
        <div class="km-banner-left">
          <a [routerLink]="'/' + (config.backSlug || 'index-mi-s-y-m')" class="km-btn-back">
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
              <polyline points="15 18 9 12 15 6"></polyline>
            </svg>
            <span>Regresar</span>
          </a>
        </div>
        <div class="km-banner-center">
          <h2 class="km-banner-title">{{ config.title }}</h2>
          <span class="km-banner-sub">Módulo {{ config.moduleId >= 0 ? '#' + config.moduleId : 'Portal' }} • Gestión Operativa Corporativa</span>
        </div>
        <div class="km-banner-right">
          @if (config.masterLayout === 'proveedores') {
            <span class="km-mode-pill provider">🚚 Portal Proveedores</span>
          }
          @if (auth.modoAdminActivo()) {
            <span class="km-mode-pill admin">👑 Vista Admin</span>
          } @else {
            <span class="km-mode-pill">Colaborador</span>
          }
        </div>
      </section>

      @if (!auth.tieneAccesoPantalla(config.slug, config.moduleId, config.archetype)) {
        <div class="card km-denied-card">
          <h3>🔒 Acceso Restringido por Permisos de AdminGeneral (Módulo {{ config.moduleId }})</h3>
          <p>Tu cuenta (<strong>{{ auth.currentUser().nombre }}</strong>) no cuenta con permiso administrativo asignado para este módulo.</p>
          <p style="margin-bottom:0.75rem;">Si requieres acceso, solicita al responsable de Administración General que habilite el módulo correspondiente.</p>
          <a routerLink="/index-mi-s-y-m" class="btn btn-corporate">← Regresar al Portal Principal</a>
        </div>
      } @else {
        @if (mensajeExito()) {
          <div class="km-alert success">✓ {{ mensajeExito() }}</div>
        }
        @if (mensajeError()) {
          <div class="km-alert error">⚠ {{ mensajeError() }}</div>
        }

        <!-- Bloques de Estructura Original (Tarjetas, KPIs, Pestañas) -->
        @if (config.sections && config.sections.length > 0) {
          <div style="display:grid; grid-template-columns:repeat(auto-fill,minmax(240px,1fr)); gap:0.85rem;">
            @for (sec of config.sections; track sec.title) {
              <div class="card" style="margin:0;">
                <h4 style="margin:0 0 0.35rem; color:var(--accent-corporate);">{{ sec.title }}</h4>
                @if (sec.subtitle) {
                  <p style="margin:0; font-size:0.82rem; color:var(--text-muted);">{{ sec.subtitle }}</p>
                }
                @if (sec.items && sec.items.length > 0) {
                  <div style="display:flex; flex-wrap:wrap; gap:0.35rem; margin-top:0.5rem;">
                    @for (it of sec.items; track it) {
                      <span class="status-pill info">{{ it }}</span>
                    }
                  </div>
                }
              </div>
            }
          </div>
        }

        <!-- Visores Embebidos Interactivos (Calendario, Analítica SVG, Diagramas, Documentos, ZIP, RichEditor, Incidencias) -->
        @if (config.embeddedViewers && config.embeddedViewers.length > 0) {
          <div class="card km-viewer-card">
            @for (ev of config.embeddedViewers; track ev.type) {
              <div class="km-viewer-box">
                <div class="card-header-row">
                  <h3 class="card-title">📊 {{ ev.label }}</h3>
                  <span class="km-viewer-badge">{{ ev.type }}</span>
                </div>
                @if (ev.type === 'zip_downloader') {
                  <div class="km-form-actions">
                    <button type="button" class="btn btn-corporate" (click)="descargarPaqueteZip()">
                      📦 Empaquetar y Descargar Expediente ZIP
                    </button>
                  </div>
                } @else if (ev.type === 'rich_editor') {
                  <textarea [(ngModel)]="formValues['contenidoEnriquecido']" name="contenidoEnriquecido" rows="4" class="km-input" placeholder="Captura el comunicado o contenido enriquecido..."></textarea>
                } @else if (ev.type === 'chart_analytics') {
                  <div class="viewer-analytics-panel">
                    <div class="viewer-kpis-row">
                      <div class="vk-card"><small>Total Registros</small><strong>{{ analyticsResumen().total }}</strong></div>
                      <div class="vk-card ok"><small>Activos / Aprobados</small><strong>{{ analyticsResumen().aprobados }}</strong></div>
                      <div class="vk-card warn"><small>Pendientes</small><strong>{{ analyticsResumen().pendientes }}</strong></div>
                      <div class="vk-card"><small>Cumplimiento</small><strong>{{ analyticsResumen().pct }}%</strong></div>
                    </div>
                    <svg viewBox="0 0 640 165" class="analytics-svg">
                      @for (bar of analyticsResumen().bars; track bar.label; let idx = $index) {
                        <g [attr.transform]="'translate(' + (26 + idx * 145) + ', 15)'">
                          <rect x="0" y="0" width="96" height="105" rx="6" fill="#e2e8f0"></rect>
                          <rect x="0" [attr.y]="105 - bar.h" width="96" [attr.height]="bar.h" rx="6" [attr.fill]="bar.color"></rect>
                          <text x="48" y="124" text-anchor="middle" font-size="11" font-weight="800" fill="#0f172a">{{ bar.value }}</text>
                          <text x="48" y="140" text-anchor="middle" font-size="10" fill="#475569">{{ bar.label }}</text>
                        </g>
                      }
                    </svg>
                  </div>
                } @else if (ev.type === 'calendar_view') {
                  <div class="viewer-calendar-panel">
                    <div class="cal-nav-bar">
                      <button type="button" class="btn-mini" (click)="moverMesCalendario(-1)">← Anterior</button>
                      <strong>{{ calendarioTitulo() }}</strong>
                      <button type="button" class="btn-mini" (click)="moverMesCalendario(1)">Siguiente →</button>
                    </div>
                    <div class="cal-weekdays">
                      <span>Dom</span><span>Lun</span><span>Mar</span><span>Mié</span><span>Jue</span><span>Vie</span><span>Sáb</span>
                    </div>
                    <div class="cal-days-grid">
                      @for (cel of calendarioCeldas(); track $index) {
                        <button type="button" class="cal-day-cell" [class.empty]="!cel.day" [class.has-events]="cel.count > 0" (click)="cel.day && agendarEnFecha(cel.iso)">
                          @if (cel.day) {
                            <span class="cal-num">{{ cel.day }}</span>
                            @if (cel.count > 0) {
                              <span class="cal-dot">{{ cel.count }} mov.</span>
                            }
                          }
                        </button>
                      }
                    </div>
                  </div>
                } @else if (ev.type === 'diagram_editor') {
                  <div class="viewer-diagram-panel">
                    <div class="diag-toolbar">
                      <input type="text" [(ngModel)]="nuevoNodoNombre" name="nuevoNodoNombre" class="km-input" style="max-width:240px;" placeholder="Nombre de nueva etapa..." />
                      <button type="button" class="btn btn-corporate btn-xs" (click)="agregarNodoDiagrama()">+ Agregar Etapa</button>
                      <button type="button" class="btn btn-secondary btn-xs" (click)="exportarDiagramaSvg()">📥 Exportar Diagrama SVG</button>
                    </div>
                    <svg id="kmDiagramCanvas" viewBox="0 0 720 130" class="analytics-svg">
                      @for (node of diagramNodes(); track node.id; let i = $index) {
                        <g [attr.transform]="'translate(' + (16 + i * 140) + ', 28)'">
                          @if (i < diagramNodes().length - 1) {
                            <line x1="116" y1="32" x2="140" y2="32" stroke="#003A63" stroke-width="2.5"></line>
                          }
                          <rect x="0" y="0" width="116" height="64" rx="8" fill="#ffffff" stroke="#003A63" stroke-width="2"></rect>
                          <text x="58" y="28" text-anchor="middle" font-size="11" font-weight="800" fill="#003A63">{{ node.title }}</text>
                          <text x="58" y="46" text-anchor="middle" font-size="9.5" fill="#475569">{{ node.role }}</text>
                        </g>
                      }
                    </svg>
                  </div>
                } @else if (ev.type === 'document_viewer') {
                  <div class="viewer-doc-panel">
                    <div class="doc-sheet-preview">
                      <div>
                        <strong>{{ config.title }}</strong>
                        <small>{{ ev.src ? 'Origen vinculado: ' + ev.src : 'Documento controlado listo para consulta, firma e impresión.' }}</small>
                      </div>
                      <div style="display:flex; gap:0.5rem; flex-wrap:wrap;">
                        @if (reporteCodigo()) {
                          <button type="button" class="btn btn-secondary btn-xs" (click)="abrirReporteVinculado()">🖨 Ver Reporte Nativo</button>
                        }
                        <button type="button" class="btn btn-corporate btn-xs" (click)="exportarExcel()">📥 Descargar Ficha</button>
                      </div>
                    </div>
                  </div>
                } @else {
                  <div class="viewer-doc-panel">
                    <div class="doc-sheet-preview">
                      <div>
                        <strong>{{ ev.label }}</strong>
                        <small>{{ registrosFiltrados().length }} elementos operativos activos en {{ config.title }}</small>
                      </div>
                      <button type="button" class="btn btn-secondary btn-xs" (click)="cargarDatos()">↻ Actualizar</button>
                    </div>
                  </div>
                }
              </div>
            }
          </div>
        }

        <!-- Sub-navegación rápida dentro del módulo si hay pantallas relacionadas -->
        @if (config.navTargets.length > 0) {
          <div class="km-subnav-bar">
            <span class="subnav-label">Vistas relacionadas:</span>
            @for (nav of config.navTargets; track nav.slug) {
              <a [routerLink]="'/' + nav.slug" class="subnav-chip">{{ nav.label }}</a>
            }
          </div>
        }

        <!-- Panel de Filtros y Búsqueda / Formulario Principal -->
        <div class="card km-filter-card">
          <div class="card-header-row">
            <h3 class="card-title">{{ config.tables.length > 0 ? 'Filtros de Consulta y Operación' : 'Formulario de Gestión y Flujo de Trabajo' }}</h3>
            <div class="toolbar-btns">
              @if (config.modalFields.length > 0 || (config.tables.length > 0 && auth.modoAdminActivo())) {
                <button type="button" class="btn btn-corporate" (click)="abrirModal()">
                  <span>+ Nuevo / Agregar</span>
                </button>
              }
              @if (config.tables.length > 0) {
                <button type="button" class="btn btn-secondary" (click)="exportarExcel()">
                  <span>📊 Descargar Excel</span>
                </button>
              }
            </div>
          </div>

          @if (config.fields.length > 0) {
            <form (ngSubmit)="onBuscarOGuardar()" class="km-form-grid">
              @for (f of config.fields; track f.name) {
                <div class="km-field">
                  <label [for]="f.name">{{ f.label }}</label>
                  @if (f.type === 'checkbox') {
                    <label class="km-check-wrap">
                      <input [id]="f.name" [name]="f.name" type="checkbox" [(ngModel)]="formValues[f.name]" />
                      <span>Activo</span>
                    </label>
                  } @else if (f.type === 'select') {
                    <select [id]="f.name" [name]="f.name" [(ngModel)]="formValues[f.name]" class="km-input">
                      <option value="">Todos / Seleccionar...</option>
                      @for (opt of opcionesCampo(f); track opt.value) {
                        <option [value]="opt.value">{{ opt.label }}</option>
                      }
                    </select>
                  } @else if (f.type === 'file') {
                    <div class="file-upload-wrap">
                      <input [id]="f.name" type="file" (change)="onFileSelected($event, f.name, false)" class="km-input" />
                      @if (formValues[f.name]) {
                        <span class="file-uploaded-pill">✓ {{ formValues[f.name] }}</span>
                      }
                    </div>
                  } @else if (f.type === 'textarea') {
                    <textarea [id]="f.name" [name]="f.name" [(ngModel)]="formValues[f.name]" rows="2" class="km-input" [placeholder]="'Ingresar ' + f.label"></textarea>
                  } @else {
                    <input
                      [id]="f.name"
                      [name]="f.name"
                      [type]="f.type === 'number' ? 'number' : (f.type === 'date' ? 'date' : (f.type === 'password' ? 'password' : 'text'))"
                      [(ngModel)]="formValues[f.name]"
                      class="km-input"
                      [placeholder]="'Ingresar ' + f.label" />
                  }
                </div>
              }

              <div class="km-form-actions">
                <button type="submit" class="btn btn-primary" [disabled]="cargando()">
                  {{ config.tables.length > 0 ? '🔍 Buscar / Filtrar' : '💾 Guardar Registro' }}
                </button>
                @for (b of mainButtons(); track b.action) {
                  <button
                    type="button"
                    class="btn btn-secondary"
                    [class.btn-nav-action]="!!b.target_slug"
                    (click)="ejecutarBoton(b)">
                    {{ b.label }}@if (b.target_slug) { <span> ↗</span> }
                  </button>
                }
                <button type="button" class="btn btn-secondary" (click)="limpiarFiltros()">Limpiar</button>
              </div>
            </form>
          } @else {
            <div class="km-form-actions">
              <button type="button" class="btn btn-primary" (click)="cargarDatos()">🔄 Actualizar Información</button>
              @for (b of mainButtons(); track b.action) {
                <button
                  type="button"
                  class="btn btn-secondary"
                  [class.btn-nav-action]="!!b.target_slug"
                  (click)="ejecutarBoton(b)">
                  {{ b.label }}@if (b.target_slug) { <span> ↗</span> }
                </button>
              }
            </div>
          }
        </div>

        @if (activeColumns().length === 0 && registros().length > 0) {
          <div class="card">
            <div class="card-header-row">
              <h3 class="card-title">📋 Envíos Recientes del Formulario</h3>
              <span class="rows-counter">{{ registros().length }} enviados</span>
            </div>
            <div style="display:flex; flex-direction:column; gap:0.55rem;">
              @for (item of registros(); track item['id']) {
                <div style="background:#f8fafc; border-left:4px solid #16a34a; border-radius:6px; padding:0.7rem 0.9rem; display:flex; justify-content:space-between; align-items:center; gap:0.75rem;">
                  <div>
                    <strong>Registro #{{ item['id'] }}</strong>
                    <div style="font-size:0.78rem; color:var(--text-muted); margin-top:0.15rem;">Solicitud registrada en {{ config.title }}</div>
                  </div>
                  <span class="status-pill">{{ item['estado'] || 'Enviado' }}</span>
                </div>
              }
            </div>
          </div>
        }

        <!-- Grillas de Datos (Soporte Multi-Grilla 1..N y Todas las Columnas sin Recorte) -->
        @if (activeColumns().length > 0) {
          <div class="card">
            <div class="card-header-row">
              <div>
                <h3 class="card-title">{{ activeTableTitle() }}</h3>
                @if (topLevelTables().length > 1 || childTablesForActive().length > 0) {
                  <span class="subnav-label">
                    @if (childTablesForActive().length > 0) {
                      Haz clic en + o en un registro para desplegar sus {{ childTablesForActive().length }} sub-grilla(s) de detalle
                    } @else {
                      {{ topLevelTables().length }} grillas del módulo detectadas
                    }
                  </span>
                }
              </div>
              <div class="selection-summary-bar">
                @if (selectedRowIds().length > 0) {
                  <span class="selected-badge">{{ selectedRowIds().length }} seleccionado(s)</span>
                  <button type="button" class="btn-mini success" (click)="aplicarEstadoSeleccionados('Aprobado')">✓ Aprobar</button>
                  <button type="button" class="btn-mini danger" (click)="eliminarSeleccionados()">🗑 Eliminar</button>
                }
                <span class="rows-counter">{{ registrosFiltrados().length }} registros • {{ activeColumns().length }} columnas</span>
              </div>
            </div>

            @if (topLevelTables().length > 1) {
              <div class="grid-tabs-bar">
                @for (tbl of topLevelTables(); track tbl.id; let idx = $index) {
                  <button
                    type="button"
                    class="grid-tab-btn"
                    [class.active]="activeTableIdx() === idx"
                    (click)="seleccionarTabla(idx)">
                    {{ tbl.name || ('Tabla #' + (idx + 1)) }} ({{ tbl.columns.length }})
                  </button>
                }
              </div>
            }

            <div class="table-responsive">
              <table class="data-table">
                <thead>
                  <tr>
                    <th class="col-check">
                      <input type="checkbox" [checked]="todasSeleccionadas()" (change)="alternarSeleccionTodas()" title="Seleccionar todos" />
                    </th>
                    <th>ID</th>
                    @for (col of activeColumns(); track col.data_field) {
                      @if (activeTable()?.allow_sorting) {
                        <th class="sortable-th" (click)="ordenarPor(col.data_field)" [title]="'Ordenar por ' + col.header_text">
                          {{ col.header_text }}
                          <span>{{ sortColumn() === col.data_field ? (sortDirection() === 'asc' ? ' ↑' : ' ↓') : ' ↕' }}</span>
                        </th>
                      } @else {
                        <th>{{ col.header_text }}</th>
                      }
                    }
                    <th>Estado</th>
                    <th>Opciones</th>
                  </tr>
                </thead>
                <tbody>
                  @for (row of registrosPaginados(); track row['id']) {
                    <tr
                      [class.row-selected]="estaSeleccionada(row['id']) || expandedRowId() === row['id']"
                      (click)="alClickearFila(row)"
                      style="cursor: pointer;">
                      <td class="col-check" (click)="$event.stopPropagation()">
                        <input type="checkbox" [checked]="estaSeleccionada(row['id'])" (change)="alternarSeleccionFila(row['id'])" />
                      </td>
                      <td class="id-expand-cell">
                        @if (childTablesForActive().length > 0) {
                          <button
                            type="button"
                            class="btn-expand-row"
                            [class.expanded]="expandedRowId() === row['id']"
                            (click)="toggleExpandirFila(row, $event)"
                            [title]="expandedRowId() === row['id'] ? 'Ocultar detalle' : 'Desplegar sub-registros'">
                            {{ expandedRowId() === row['id'] ? '−' : '+' }}
                          </button>
                        }
                        <strong>#{{ row['id'] }}</strong>
                      </td>
                      @for (col of activeColumns(); track col.data_field) {
                        <td>{{ cellValue(row, col.data_field) }}</td>
                      }
                      <td>
                        <span class="status-pill" [class.warning]="row['estado'] === 'Pendiente'" [class.danger]="row['estado'] === 'Rechazado'">
                          {{ row['estado'] || 'Activo' }}
                        </span>
                      </td>
                      <td class="actions-cell" (click)="$event.stopPropagation()">
                        @if (childTablesForActive().length > 0) {
                          <button
                            type="button"
                            class="btn-mini btn-detail-toggle"
                            (click)="toggleExpandirFila(row, $event)"
                            title="Ver sub-registros vinculados">
                            {{ expandedRowId() === row['id'] ? '▴ Ocultar' : '▾ Detalle' }}
                          </button>
                        }
                        <button type="button" class="btn-mini" (click)="verDetalle(row)" title="Editar / Ver detalle">✏️</button>
                        @if (auth.modoAdminActivo()) {
                          <button type="button" class="btn-mini success" (click)="cambiarEstado(row, 'Aprobado')" title="Autorizar (Modo Admin)">✓</button>
                          <button type="button" class="btn-mini danger" (click)="eliminar(row['id'])" title="Eliminar registro">🗑</button>
                        }
                      </td>
                    </tr>

                    @if (expandedRowId() === row['id'] && childTablesForActive().length > 0) {
                      <tr class="expanded-detail-row" (click)="$event.stopPropagation()">
                        <td [attr.colspan]="activeColumns().length + 4">
                          <div class="nested-detail-box">
                            <div class="nested-detail-header">
                              <div class="nested-title-group">
                                <span class="nested-badge">SUB-GRILLA DEL REGISTRO #{{ row['id'] }}</span>
                                <strong>{{ activeChildTable()?.name || 'Detalle Relacionado' }}</strong>
                                <span class="rows-counter">{{ childRows().length }} elementos</span>
                              </div>
                              <div class="nested-actions">
                                <button type="button" class="btn btn-corporate btn-xs" (click)="abrirModalHijo()">+ Agregar Detalle</button>
                                <button type="button" class="nested-close-x" (click)="expandedRowId.set(null)" title="Contraer detalle">&times;</button>
                              </div>
                            </div>

                            @if (childTablesForActive().length > 1) {
                              <div class="grid-tabs-bar" style="margin-bottom:0.65rem;">
                                @for (ct of childTablesForActive(); track ct.id; let cidx = $index) {
                                  <button
                                    type="button"
                                    class="grid-tab-btn"
                                    [class.active]="activeChildTableIdx() === cidx"
                                    (click)="seleccionarSubTabla(row, cidx)">
                                    {{ ct.name || ('Detalle #' + (cidx + 1)) }} ({{ ct.columns.length }})
                                  </button>
                                }
                              </div>
                            }

                            @if (cargandoDetalle()) {
                              <div class="text-muted" style="padding: 1rem; font-size:0.82rem;">Cargando sub-registros vinculados...</div>
                            } @else if (activeChildTable(); as childTbl) {
                              <div class="table-responsive">
                                <table class="data-table nested-subgrid">
                                  <thead>
                                    <tr>
                                      <th>ID Det.</th>
                                      @for (cc of childTbl.columns; track cc.data_field) {
                                        <th>{{ cc.header_text }}</th>
                                      }
                                      <th>Estado</th>
                                      <th>Acciones</th>
                                    </tr>
                                  </thead>
                                  <tbody>
                                    @for (crow of childRows(); track crow['id']) {
                                      <tr>
                                        <td><strong>#{{ crow['id'] }}</strong></td>
                                        @for (cc of childTbl.columns; track cc.data_field) {
                                          <td>{{ cellValue(crow, cc.data_field) }}</td>
                                        }
                                        <td><span class="status-pill">{{ crow['estado'] || 'Activo' }}</span></td>
                                        <td>
                                          @if (auth.modoAdminActivo()) {
                                            <button type="button" class="btn-mini danger" (click)="eliminarHijo(crow['id'])" title="Eliminar detalle">🗑</button>
                                          } @else {
                                            <span class="text-muted" style="font-size:0.72rem;">Vinculado</span>
                                          }
                                        </td>
                                      </tr>
                                    } @empty {
                                      <tr>
                                        <td [attr.colspan]="childTbl.columns.length + 3" class="text-center text-muted" style="padding: 1rem;">
                                          Sin sub-registros asociados a #{{ row['id'] }}.
                                        </td>
                                      </tr>
                                    }
                                  </tbody>
                                </table>
                              </div>
                            }
                          </div>
                        </td>
                      </tr>
                    }
                  } @empty {
                    <tr>
                      <td [attr.colspan]="activeColumns().length + 4" class="text-center text-muted" style="padding: 2rem;">
                        No se encontraron registros con los criterios actuales.
                      </td>
                    </tr>
                  }
                </tbody>
              </table>
            </div>
            <div class="km-pager-bar">
              <small>Mostrando {{ registrosPaginados().length }} de {{ registrosOrdenados().length }} (Límite original de tabla: {{ pageSizeActivo() }}/pág.)</small>
              <div style="display:flex; gap:0.45rem; align-items:center;">
                <button type="button" class="btn-mini" [disabled]="paginaActual() <= 1" (click)="paginaActual.set(paginaActual() - 1)">← Anterior</button>
                <span style="font-size:0.78rem; font-weight:700;">Pág. {{ paginaActual() }} / {{ totalPaginas() }}</span>
                <button type="button" class="btn-mini" [disabled]="paginaActual() >= totalPaginas()" (click)="paginaActual.set(paginaActual() + 1)">Siguiente →</button>
              </div>
            </div>
          </div>
        }

        @if (mensajeExito()) {
          <div class="km-floating-toast">✓ {{ mensajeExito() }}</div>
        }

        <!-- Modal de Alta / Edición (*Mod / ModalPopupExtender) -->
        @if (modalAbierto()) {
          <div class="modal-backdrop" (click)="cerrarModal()">
            <div class="modal-window" (click)="$event.stopPropagation()">
              <div class="modal-header" [style.background-color]="config.bannerColor || '#003A63'">
                <h4>{{ config.title }} • Registro</h4>
                <button type="button" class="modal-close-btn" (click)="cerrarModal()">&times;</button>
              </div>
              <form (ngSubmit)="guardarModal()" class="modal-body">
                <div class="km-form-grid">
                  @for (mf of modalFormFields(); track mf.name) {
                    <div class="km-field">
                      <label>{{ mf.label }}@if (mf.required) { <span style="color:#dc2626;">*</span> }</label>
                      @if (mf.type === 'file') {
                        <div class="file-upload-wrap">
                          <input type="file" (change)="onFileSelected($event, mf.name, true)" class="km-input" />
                          @if (modalValues[mf.name]) {
                            <span class="file-uploaded-pill">✓ {{ modalValues[mf.name] }}</span>
                          }
                        </div>
                      } @else if (mf.type === 'textarea') {
                        <textarea [name]="'mod_' + mf.name" [(ngModel)]="modalValues[mf.name]" rows="2" class="km-input"></textarea>
                      } @else if (mf.type === 'select') {
                        <select [name]="'mod_' + mf.name" [(ngModel)]="modalValues[mf.name]" class="km-input">
                          <option value="">Seleccionar...</option>
                          @for (opt of opcionesCampo(mf); track opt.value) {
                            <option [value]="opt.value">{{ opt.label }}</option>
                          }
                        </select>
                      } @else if (mf.type === 'checkbox') {
                        <label class="km-check-wrap">
                          <input [name]="'mod_' + mf.name" type="checkbox" [(ngModel)]="modalValues[mf.name]" />
                          <span>Activo</span>
                        </label>
                      } @else {
                        <input
                          [name]="'mod_' + mf.name"
                          [type]="mf.type === 'number' ? 'number' : (mf.type === 'date' ? 'date' : (mf.type === 'password' ? 'password' : (mf.type === 'email' ? 'email' : 'text')))"
                          [(ngModel)]="modalValues[mf.name]"
                          class="km-input" />
                      }
                    </div>
                  }
                </div>
                <div class="modal-footer-btns">
                  <button type="submit" class="btn btn-corporate">Guardar Registro</button>
                </div>
              </form>
            </div>
          </div>
        }

        <!-- Modal para agregar sub-registro vinculado a una fila maestra (Solo botón X, sin Cancelar) -->
        @if (modalHijoAbierto() && activeChildTable(); as childTbl) {
          <div class="modal-backdrop" (click)="cerrarModalHijo()">
            <div class="modal-window" (click)="$event.stopPropagation()">
              <div class="modal-header" [style.background-color]="config.bannerColor || '#003A63'">
                <h4>+ Agregar en {{ childTbl.name }} (Registro #{{ expandedRowId() }})</h4>
                <button type="button" class="modal-close-btn" (click)="cerrarModalHijo()" title="Cerrar">&times;</button>
              </div>
              <form (ngSubmit)="guardarModalHijo()" class="modal-body">
                <div class="km-form-grid">
                  @for (cc of childTbl.columns; track cc.data_field) {
                    <div class="km-field">
                      <label>{{ cc.header_text }}</label>
                      <input [name]="'child_' + cc.data_field" type="text" [(ngModel)]="childValues[cc.data_field]" class="km-input" [placeholder]="'Capturar ' + cc.header_text" />
                    </div>
                  }
                </div>
                <div class="modal-footer-btns">
                  <button type="submit" class="btn btn-corporate">Guardar Sub-registro</button>
                </div>
              </form>
            </div>
          </div>
        }
      }
    </div>
  `,
  styles: [`
    .km-screen-wrapper { display: flex; flex-direction: column; gap: 1rem; }
    .km-banner { color: #fff; border-radius: 8px; padding: 0.9rem 1.35rem; display: flex; align-items: center; justify-content: space-between; box-shadow: var(--shadow-sm); }
    .km-btn-back { display: inline-flex; align-items: center; gap: 0.35rem; color: #fff; text-decoration: none; font-weight: 700; font-size: 0.82rem; background: rgba(255,255,255,0.16); padding: 0.38rem 0.8rem; border-radius: 6px; }
    .km-btn-back:hover { background: rgba(255,255,255,0.28); }
    .km-banner-center { text-align: center; }
    .km-banner-title { margin: 0; font-size: 1.25rem; font-weight: 800; }
    .km-banner-sub { font-size: 0.76rem; opacity: 0.9; }
    .km-mode-pill { font-size: 0.72rem; font-weight: 700; padding: 0.3rem 0.75rem; border-radius: 9999px; background: rgba(255,255,255,0.2); white-space: nowrap; }
    .km-mode-pill.admin { background: #f59e0b; color: #fff; }
    .km-mode-pill.provider { background: #0284c7; color: #fff; margin-right: 0.35rem; }
    .km-viewer-card { border-left: 4px solid var(--accent-corporate); background: #f8fafc; }
    .km-viewer-box { display: flex; flex-direction: column; gap: 0.5rem; }
    .km-viewer-badge { font-size: 0.7rem; font-family: monospace; background: #e2e8f0; color: #334155; padding: 0.2rem 0.55rem; border-radius: 4px; }
    .grid-tabs-bar { display: flex; flex-wrap: wrap; gap: 0.4rem; margin-bottom: 0.85rem; padding-bottom: 0.65rem; border-bottom: 1px solid var(--border-subtle); }
    .grid-tab-btn { background: #f1f5f9; border: 1px solid var(--border-strong); color: #334155; padding: 0.35rem 0.75rem; border-radius: 6px; font-size: 0.78rem; font-weight: 700; cursor: pointer; }
    .grid-tab-btn.active { background: var(--accent-corporate); color: #fff; border-color: var(--accent-corporate); }
    .file-upload-wrap { display: flex; flex-direction: column; gap: 0.25rem; }
    .file-uploaded-pill { font-size: 0.74rem; color: #15803d; font-weight: 700; word-break: break-all; }
    .km-subnav-bar { display: flex; align-items: center; flex-wrap: wrap; gap: 0.5rem; background: #fff; padding: 0.65rem 1rem; border-radius: 8px; border: 1px solid var(--border-subtle); }
    .subnav-label { font-size: 0.75rem; font-weight: 700; color: var(--text-muted); margin-right: 0.25rem; }
    .subnav-chip { font-size: 0.76rem; font-weight: 600; color: var(--accent-corporate); background: #eff6ff; border: 1px solid #bfdbfe; padding: 0.25rem 0.65rem; border-radius: 9999px; text-decoration: none; }
    .subnav-chip:hover { background: var(--accent-corporate); color: #fff; }
    .card-header-row { display: flex; align-items: center; justify-content: space-between; margin-bottom: 1rem; gap: 1rem; flex-wrap: wrap; }
    .toolbar-btns { display: flex; gap: 0.5rem; }
    .km-form-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(220px, 1fr)); gap: 0.85rem; }
    .km-field { display: flex; flex-direction: column; gap: 0.3rem; }
    .km-field label { font-size: 0.78rem; font-weight: 700; color: #334155; }
    .km-input { padding: 0.48rem 0.7rem; border: 1px solid var(--border-strong); border-radius: 6px; font-size: 0.85rem; width: 100%; }
    .km-form-actions { grid-column: 1 / -1; display: flex; flex-wrap: wrap; gap: 0.5rem; padding-top: 0.35rem; }
    .rows-counter { font-size: 0.78rem; font-weight: 700; color: var(--text-muted); }
    .table-responsive { overflow-x: auto; }
    .actions-cell { display: flex; gap: 0.3rem; }
    .btn-mini { border: 1px solid var(--border-strong); background: #fff; border-radius: 4px; padding: 0.2rem 0.45rem; cursor: pointer; font-size: 0.78rem; }
    .btn-mini:hover { background: #f1f5f9; }
    .btn-mini.success { color: #15803d; border-color: #86efac; }
    .btn-mini.danger { color: #b91c1c; border-color: #fca5a5; }
    .km-alert { padding: 0.7rem 1rem; border-radius: 6px; font-size: 0.85rem; font-weight: 600; }
    .km-alert.success { background: #dcfce7; color: #15803d; border: 1px solid #bbf7d0; }
    .km-alert.error { background: #fee2e2; color: #b91c1c; border: 1px solid #fecaca; }
    .km-floating-toast { position: fixed; bottom: 1.5rem; right: 1.5rem; background: #003A63; color: #fff; padding: 0.75rem 1.2rem; border-radius: 8px; font-size: 0.85rem; font-weight: 700; box-shadow: 0 10px 25px rgba(0,0,0,0.22); z-index: 3000; border-left: 4px solid #11c573; }
    .btn-nav-action { border-color: #93c5fd !important; color: var(--accent-corporate) !important; background: #eff6ff !important; }
    .selection-summary-bar { display: flex; align-items: center; gap: 0.5rem; flex-wrap: wrap; }
    .selected-badge { font-size: 0.76rem; font-weight: 800; color: var(--accent-corporate); background: #dbeafe; padding: 0.22rem 0.55rem; border-radius: 9999px; }
    .col-check { width: 38px; text-align: center; }
    .row-selected td { background-color: #eff6ff !important; }
    .km-denied-card { border-left: 4px solid #ef4444; background: #fef2f2; }
    .modal-backdrop { position: fixed; inset: 0; background: rgba(0,0,0,0.5); display: flex; align-items: center; justify-content: center; z-index: 2000; }
    .modal-window { background: #fff; border-radius: 8px; width: 92%; max-width: 720px; box-shadow: var(--shadow-lg); overflow: hidden; }
    .modal-header { padding: 0.9rem 1.25rem; color: #fff; display: flex; align-items: center; justify-content: space-between; }
    .modal-header h4 { margin: 0; font-size: 1rem; }
    .modal-close-btn { background: transparent; border: none; color: #fff; font-size: 1.4rem; cursor: pointer; }
    .modal-body { padding: 1.25rem; max-height: 75vh; overflow-y: auto; }
    .modal-footer-btns { display: flex; justify-content: flex-end; gap: 0.75rem; margin-top: 1.25rem; padding-top: 1rem; border-top: 1px solid var(--border-subtle); }
    .id-expand-cell { display: flex; align-items: center; gap: 0.4rem; white-space: nowrap; }
    .btn-expand-row { width: 22px; height: 22px; border-radius: 4px; border: 1px solid var(--accent-corporate); background: #eff6ff; color: var(--accent-corporate); font-weight: 800; font-size: 0.85rem; line-height: 1; cursor: pointer; display: inline-flex; align-items: center; justify-content: center; }
    .btn-expand-row.expanded { background: var(--accent-corporate); color: #fff; }
    .btn-detail-toggle { color: var(--accent-corporate); border-color: #93c5fd; font-weight: 700; }
    .expanded-detail-row td { background: #f8fafc !important; padding: 0.85rem 1.25rem !important; border-bottom: 2px solid #cbd5e1; }
    .nested-detail-box { background: #fff; border: 1px solid #cbd5e1; border-left: 4px solid var(--accent-corporate); border-radius: 8px; padding: 0.85rem 1rem; box-shadow: 0 2px 8px rgba(0,58,99,0.06); }
    .nested-detail-header { display: flex; align-items: center; justify-content: space-between; gap: 0.75rem; flex-wrap: wrap; margin-bottom: 0.65rem; }
    .nested-title-group { display: flex; align-items: center; gap: 0.55rem; flex-wrap: wrap; font-size: 0.86rem; }
    .nested-badge { background: #003A63; color: #fff; font-size: 0.68rem; font-weight: 800; padding: 0.16rem 0.5rem; border-radius: 4px; letter-spacing: 0.02em; }
    .nested-actions { display: flex; align-items: center; gap: 0.5rem; }
    .btn-xs { padding: 0.28rem 0.65rem; font-size: 0.74rem; }
    .nested-close-x { background: #f1f5f9; border: 1px solid var(--border-strong); color: #334155; width: 24px; height: 24px; border-radius: 4px; font-size: 1rem; font-weight: 700; line-height: 1; cursor: pointer; }
    .nested-subgrid { font-size: 0.8rem; margin-top: 0.25rem; }
    .nested-subgrid thead th { background: #1e3a5f !important; font-size: 0.74rem; }
    .viewer-analytics-panel, .viewer-calendar-panel, .viewer-diagram-panel { display: flex; flex-direction: column; gap: 0.75rem; }
    .viewer-kpis-row { display: grid; grid-template-columns: repeat(auto-fit, minmax(130px, 1fr)); gap: 0.6rem; }
    .vk-card { background: #fff; border: 1px solid var(--border-subtle); border-top: 3px solid var(--accent-corporate); border-radius: 6px; padding: 0.6rem 0.75rem; }
    .vk-card.ok { border-top-color: #16a34a; }
    .vk-card.warn { border-top-color: #f59e0b; }
    .vk-card small { display: block; font-size: 0.7rem; color: var(--text-muted); font-weight: 700; }
    .vk-card strong { font-size: 1.25rem; color: #0f172a; }
    .analytics-svg { width: 100%; max-height: 185px; background: #fff; border: 1px solid var(--border-subtle); border-radius: 8px; }
    .cal-nav-bar { display: flex; align-items: center; justify-content: space-between; background: #fff; padding: 0.5rem 0.75rem; border-radius: 6px; border: 1px solid var(--border-subtle); }
    .cal-weekdays { display: grid; grid-template-columns: repeat(7, 1fr); gap: 0.3rem; text-align: center; font-size: 0.72rem; font-weight: 800; color: var(--accent-corporate); }
    .cal-days-grid { display: grid; grid-template-columns: repeat(7, 1fr); gap: 0.3rem; }
    .cal-day-cell { min-height: 46px; background: #fff; border: 1px solid var(--border-subtle); border-radius: 6px; padding: 0.25rem 0.4rem; display: flex; flex-direction: column; align-items: flex-start; justify-content: space-between; cursor: pointer; font-family: inherit; }
    .cal-day-cell.empty { background: transparent; border-color: transparent; cursor: default; }
    .cal-day-cell.has-events { border-color: #2685c7; background: #eff6ff; }
    .cal-num { font-size: 0.76rem; font-weight: 700; color: #334155; }
    .cal-dot { font-size: 0.65rem; font-weight: 800; color: #0369a1; background: #dbeafe; padding: 0.08rem 0.35rem; border-radius: 9999px; }
    .diag-toolbar { display: flex; flex-wrap: wrap; gap: 0.5rem; align-items: center; }
    .doc-sheet-preview { display: flex; align-items: center; justify-content: space-between; gap: 1rem; flex-wrap: wrap; background: #fff; border: 1px solid var(--border-subtle); border-radius: 6px; padding: 0.75rem 1rem; }
    .doc-sheet-preview strong { display: block; font-size: 0.88rem; color: #003A63; }
    .doc-sheet-preview small { font-size: 0.76rem; color: var(--text-muted); }
    .sortable-th { cursor: pointer; user-select: none; }
    .sortable-th:hover { background: #002847; }
    .km-pager-bar { display: flex; justify-content: space-between; align-items: center; padding: 0.65rem 0.9rem; border-top: 1px solid var(--border-subtle); background: #f8fafc; font-size: 0.78rem; color: var(--text-muted); flex-wrap: wrap; gap: 0.5rem; }
  `],
  changeDetection: ChangeDetectionStrategy.OnPush
})
export class LegacyScreenViewComponent implements OnInit {
  @Input({ required: true }) config!: ScreenMetaConfig;

  private readonly api = inject(LegacyApiService);
  private readonly http = inject(HttpClient);
  public readonly auth = inject(AuthService);
  private readonly router = inject(Router);

  public readonly cargando = signal<boolean>(false);
  public readonly cargandoDetalle = signal<boolean>(false);
  public readonly mensajeExito = signal<string | null>(null);
  public readonly mensajeError = signal<string | null>(null);
  public readonly registros = signal<Record<string, any>[]>([]);
  public readonly childRows = signal<Record<string, any>[]>([]);
  public readonly modalAbierto = signal<boolean>(false);
  public readonly modalHijoAbierto = signal<boolean>(false);
  public readonly activeTableIdx = signal<number>(0);
  public readonly expandedRowId = signal<string | number | null>(null);
  public readonly activeChildTableIdx = signal<number>(0);
  public readonly selectedRowIds = signal<(string | number)[]>([]);
  public readonly paginaActual = signal<number>(1);
  public readonly sortColumn = signal<string>('');
  public readonly sortDirection = signal<'asc' | 'desc'>('asc');

  public formValues: Record<string, any> = {};
  public modalValues: Record<string, any> = {};
  public childValues: Record<string, any> = {};

  public readonly mainButtons = computed(() =>
    (this.config.buttons || []).filter(b => !b.is_modal && b.action !== 'buscar' && b.action !== 'descargar' && b.action !== 'agregar').slice(0, 18)
  );

  public readonly subPermBlockedReason = computed<string | null>(() => {
    const sl = (this.config.slug || '').toLowerCase();
    if (sl === 'viaticos-solicitudes' && !this.auth.tieneSubPermiso('viaticos-permisos', 'SolicitarViaticos')) {
      return 'Tu cuenta no tiene habilitado el sub-permiso "SolicitarViaticos" en Permisos de Viáticos.';
    }
    if (sl.startsWith('pedidos-s-a-p') && !sl.includes('permiso') && !this.auth.tieneSubPermiso('pedidos-s-a-p-permisos', 'VerPedidos')) {
      return 'Tu cuenta no tiene habilitado el sub-permiso "VerPedidos" en Pedidos SAP Permisos.';
    }
    if (sl === 'anulaciones-facturas-solicitud' && !this.auth.tieneSubPermiso('anulaciones-facturas-permisos', 'SolicitarAnulacion')) {
      return 'Tu cuenta no tiene habilitado el sub-permiso "SolicitarAnulacion" en Permisos de Anulaciones.';
    }
    if ((sl === 'anulaciones-facturas-seguimiento' || sl === 'anulaciones-facturas-administrador') && !this.auth.tieneSubPermiso('anulaciones-facturas-permisos', 'ProcesarAnulacion')) {
      return 'Tu cuenta no tiene habilitado el sub-permiso "ProcesarAnulacion" en Permisos de Anulaciones.';
    }
    if (sl === 'aprobacion-pagos-solicitud' && !this.auth.tieneSubPermiso('aprobacion-pagos-permiso', 'SolicitarPagos')) {
      return 'Tu cuenta no tiene habilitado el sub-permiso "SolicitarPagos" en Aprobación de Pagos Permisos.';
    }
    if (sl === 'aprobacion-pagos-administrador' && !this.auth.tieneSubPermiso('aprobacion-pagos-permiso', 'AprobarPagos')) {
      return 'Tu cuenta no tiene habilitado el sub-permiso "AprobarPagos" en Aprobación de Pagos Permisos.';
    }
    if (sl.startsWith('planos-') && !sl.includes('permiso') && !this.auth.tieneSubPermiso('planos-permisos', 'VerPlanos')) {
      return 'Tu cuenta no tiene habilitado el sub-permiso "VerPlanos" en Permisos de Planos.';
    }
    return null;
  });

  public readonly topLevelTables = computed<TableMeta[]>(() => {
    const all = this.config.tables || [];
    if (all.length === 0) return [];
    const masters = all.filter(t => t.relation_role !== 'child_detail' && !t.parent_table_id);
    return masters.length > 0 ? masters : [all[0]];
  });

  public readonly activeTable = computed<TableMeta | null>(() => {
    const tops = this.topLevelTables();
    if (tops.length === 0) return null;
    return tops[this.activeTableIdx()] ?? tops[0] ?? null;
  });

  public readonly childTablesForActive = computed<TableMeta[]>(() => {
    const all = this.config.tables || [];
    const active = this.activeTable();
    if (!active || all.length <= 1) return [];
    return all.filter(t => t.relation_role === 'child_detail' && (!t.parent_table_id || t.parent_table_id === active.id));
  });

  public readonly activeChildTable = computed<TableMeta | null>(() => {
    const children = this.childTablesForActive();
    if (children.length === 0) return null;
    return children[this.activeChildTableIdx()] ?? children[0] ?? null;
  });

  public readonly activeColumns = computed<TableColMeta[]>(() => {
    const tbl = this.activeTable();
    if (tbl && tbl.columns.length > 0) {
      return tbl.columns;
    }
    return [];
  });

  public readonly activeTableTitle = computed(() => {
    const tbl = this.activeTable();
    if (tbl && tbl.name) {
      return tbl.name;
    }
    return 'Registros del Módulo';
  });

  public readonly modalFormFields = computed<FieldMeta[]>(() => {
    if (this.config.modalFields && this.config.modalFields.length > 0) {
      return this.config.modalFields;
    }
    if (this.config.fields && this.config.fields.length > 0) {
      return this.config.fields;
    }
    return this.activeColumns().map(c => ({ name: c.data_field, label: c.header_text, type: 'text', required: false }));
  });

  public readonly registrosFiltrados = computed(() => {
    const lista = this.registros();
    const activeFilters = Object.entries(this.formValues).filter(([, v]) => v !== null && v !== undefined && String(v).trim() !== '');
    if (activeFilters.length === 0 || this.config.tables.length === 0) return lista;

    return lista.filter(row => {
      return activeFilters.every(([, val]) => {
        const needle = String(val).toLowerCase();
        return Object.values(row).some(rv => String(rv ?? '').toLowerCase().includes(needle));
      });
    });
  });

  public readonly pageSizeActivo = computed<number>(() => Math.max(1, this.activeTable()?.page_size || 10));

  public readonly registrosOrdenados = computed(() => {
    const lista = [...this.registrosFiltrados()];
    const col = this.sortColumn();
    if (!col) return lista;
    const dir = this.sortDirection() === 'asc' ? 1 : -1;
    return lista.sort((a, b) => {
      const av = this.cellValue(a, col);
      const bv = this.cellValue(b, col);
      return dir * av.localeCompare(bv, 'es', { numeric: true, sensitivity: 'base' });
    });
  });

  public readonly totalPaginas = computed(() => Math.max(1, Math.ceil(this.registrosOrdenados().length / this.pageSizeActivo())));

  public readonly registrosPaginados = computed(() => {
    const p = Math.min(this.paginaActual(), this.totalPaginas());
    const start = (p - 1) * this.pageSizeActivo();
    return this.registrosOrdenados().slice(start, start + this.pageSizeActivo());
  });

  public readonly reporteCodigo = computed<string | null>(() => {
    const sl = (this.config.slug || '').toLowerCase();
    if (sl.includes('kpi') || sl.includes('reporte') || sl.includes('bidashboard')) return 'rResultadosKPIs';
    if (sl.includes('docto') || sl.includes('plantilla') || sl.includes('document')) return 'rDocPlantilla';
    if (sl.includes('puesto') || sl.includes('descriptivo')) return 'rDescriptivoPuesto';
    if (sl.includes('precio') || sl.includes('simulador')) return 'rListaPrecios';
    if (sl.includes('transportista') || sl.includes('tpm')) return 'rTPExterna';
    return null;
  });

  public ordenarPor(colField: string): void {
    if (this.sortColumn() === colField) {
      this.sortDirection.update(d => (d === 'asc' ? 'desc' : 'asc'));
    } else {
      this.sortColumn.set(colField);
      this.sortDirection.set('asc');
    }
    this.paginaActual.set(1);
  }

  public async abrirReporteVinculado(): Promise<void> {
    const code = this.reporteCodigo();
    if (!code) return;
    try {
      const html = await firstValueFrom(this.http.get(`/api/v1/operaciones/reportes/${encodeURIComponent(code)}/export`, { responseType: 'text' }));
      const url = URL.createObjectURL(new Blob([html], { type: 'text/html;charset=utf-8' }));
      window.open(url, '_blank');
    } catch {
      this.mensajeError.set('No se pudo generar el reporte desde el servidor.');
      setTimeout(() => this.mensajeError.set(null), 3500);
    }
  }

  async ngOnInit(): Promise<void> {
    await this.cargarDatos();
  }

  public async cargarDatos(): Promise<void> {
    const cols = this.activeColumns();
    if (cols.length === 0) {
      const existing = await this.api.obtenerRegistros(this.config.slug, [], '');
      this.registros.set(existing);
      if (this.api.lastApiError()) {
        this.mensajeError.set(this.api.lastApiError());
      }
      this.cargando.set(false);
      return;
    }
    this.cargando.set(true);
    const sample1: Record<string, any> = { id: 1001, estado: 'Aprobado', _isSample: true };
    const sample2: Record<string, any> = { id: 1002, estado: 'Pendiente', _isSample: true };
    cols.forEach((c, idx) => {
      sample1[c.data_field] = this.generarValorInicial(c, idx, 1);
      sample2[c.data_field] = this.generarValorInicial(c, idx, 2);
    });

    const tblId = this.activeTableIdx() > 0 ? (this.activeTable()?.id ?? '') : '';
    const data = await this.api.obtenerRegistros(this.config.slug, [sample1, sample2], tblId);
    this.registros.set(data);
    if (this.api.lastApiError()) {
      this.mensajeError.set(this.api.lastApiError());
    }
    this.cargando.set(false);
  }

  private generarValorInicial(col: TableColMeta, colIdx: number, rowNum: number): string {
    const k = `${col.data_field} ${col.header_text}`.toLowerCase();
    const prefix = (this.config.slug || 'km').split('-')[0].toUpperCase().slice(0, 4);
    if (k.includes('fecha') || k.includes('date') || k.includes('vigencia')) return rowNum === 1 ? '2026-11-28' : '2026-12-03';
    if (k.includes('monto') || k.includes('importe') || k.includes('total') || k.includes('costo') || k.includes('presupuesto')) return rowNum === 1 ? '$12,450.00' : '$4,800.00';
    if (k.includes('porcent') || k.includes('cumplimiento') || k.includes('oee') || k.includes('%')) return rowNum === 1 ? '96.4%' : '89.2%';
    if (k.includes('correo') || k.includes('email')) return rowNum === 1 ? 'amorales@sym.com.mx' : 'csolares@sym.com.mx';
    if (k.includes('uuid')) return rowNum === 1 ? 'A8492011-4A12-4F8B-9100-991029384756' : 'B4109283-1C22-4D90-A112-882019485712';
    if (k.includes('rfc')) return rowNum === 1 ? 'XAXX010101000' : 'SYM850101AAA';
    if (k.includes('estatus') || k.includes('estado') || k.includes('status')) return rowNum === 1 ? 'Aprobado' : 'Pendiente';
    if (k.includes('colaborador') || k.includes('nombre') || k.includes('solicitante') || k.includes('responsable') || k.includes('aprobador')) {
      return rowNum === 1 ? 'Ing. Alejandro Morales' : 'Lic. Claudia Solares';
    }
    if (k.includes('depto') || k.includes('departament') || k.includes('area')) return rowNum === 1 ? 'Operaciones y Calidad' : 'Finanzas y Contraloría';
    if (k.includes('proveedor') || k.includes('linea')) return rowNum === 1 ? 'Autotransportes del Norte' : 'Servicios Industriales Bajío';
    if (k.includes('version')) return rowNum === 1 ? 'v4.2' : 'v2.0';
    if (colIdx === 0 || k.includes('folio') || k.includes('solicitud') || k.includes('codigo') || k.includes('orden') || k.includes('pedido')) {
      return `${prefix}-2026-0${rowNum}`;
    }
    return `${col.header_text} • Reg. 0${rowNum}`;
  }

  public async seleccionarTabla(idx: number): Promise<void> {
    this.activeTableIdx.set(idx);
    this.paginaActual.set(1);
    this.sortColumn.set('');
    this.expandedRowId.set(null);
    this.childRows.set([]);
    await this.cargarDatos();
  }

  public async alClickearFila(row: Record<string, any>): Promise<void> {
    if (this.childTablesForActive().length > 0) {
      await this.toggleExpandirFila(row);
      return;
    }
    this.alternarSeleccionFila(row['id']);
  }

  public async toggleExpandirFila(row: Record<string, any>, ev?: Event): Promise<void> {
    if (ev) ev.stopPropagation();
    const id = row['id'];
    if (this.expandedRowId() === id) {
      this.expandedRowId.set(null);
      this.childRows.set([]);
      return;
    }
    this.expandedRowId.set(id);
    this.activeChildTableIdx.set(0);
    await this.cargarSubTablaDetalle(row);
  }

  public async seleccionarSubTabla(parentRow: Record<string, any>, childIdx: number): Promise<void> {
    this.activeChildTableIdx.set(childIdx);
    await this.cargarSubTablaDetalle(parentRow);
  }

  private async cargarSubTablaDetalle(parentRow: Record<string, any>): Promise<void> {
    const childTbl = this.activeChildTable();
    if (!childTbl) return;
    this.cargandoDetalle.set(true);
    const fallback1: Record<string, any> = { id: Number(`${parentRow['id']}01`) || 501, estado: 'Vinculado', _isSample: true };
    const fallback2: Record<string, any> = { id: Number(`${parentRow['id']}02`) || 502, estado: 'Vigente', _isSample: true };
    childTbl.columns.forEach((c, idx) => {
      fallback1[c.data_field] = idx === 0 ? `#${parentRow['id']}-D1` : this.generarValorInicial(c, idx, 1);
      fallback2[c.data_field] = idx === 0 ? `#${parentRow['id']}-D2` : this.generarValorInicial(c, idx, 2);
    });
    const rows = await this.api.obtenerRegistros(this.config.slug, [fallback1, fallback2], childTbl.id, parentRow['id']);
    this.childRows.set(rows);
    this.cargandoDetalle.set(false);
  }

  public abrirModalHijo(): void {
    this.childValues = {};
    this.modalHijoAbierto.set(true);
  }

  public cerrarModalHijo(): void {
    this.modalHijoAbierto.set(false);
  }

  public async guardarModalHijo(): Promise<void> {
    const parentId = this.expandedRowId();
    const childTbl = this.activeChildTable();
    if (!parentId || !childTbl) return;
    const saved = await this.api.guardarRegistro(this.config.slug, { ...this.childValues }, childTbl.id, parentId);
    if (!saved) {
      this.mensajeError.set(this.api.lastApiError() || `No se pudo guardar el sub-registro en ${childTbl.name}.`);
      setTimeout(() => this.mensajeError.set(null), 4500);
      return;
    }
    this.childRows.update(list => [saved, ...list]);
    this.cerrarModalHijo();
    this.mensajeExito.set(`Sub-registro guardado en ${childTbl.name} para #${parentId}.`);
    setTimeout(() => this.mensajeExito.set(null), 3500);
  }

  public async eliminarHijo(id: string | number): Promise<void> {
    const target = this.childRows().find(r => r['id'] === id);
    if (!target?.['_isSample']) {
      const ok = await this.api.eliminarRegistro(this.config.slug, id);
      if (!ok) {
        this.mensajeError.set(this.api.lastApiError() || `No se pudo eliminar el sub-registro #${id}.`);
        setTimeout(() => this.mensajeError.set(null), 4500);
        return;
      }
    }
    this.childRows.update(list => list.filter(r => r['id'] !== id));
    this.mensajeExito.set(`Sub-registro #${id} eliminado.`);
    setTimeout(() => this.mensajeExito.set(null), 3000);
  }

  public async onFileSelected(event: Event, fieldName: string, isModal: boolean): Promise<void> {
    const input = event.target as HTMLInputElement;
    const file = input.files?.[0];
    if (!file) return;
    const uploaded = await this.api.subirArchivo(file, this.config.slug);
    if (!uploaded) {
      this.mensajeError.set(this.api.lastApiError() || `Error al subir "${file.name}" al servidor.`);
      setTimeout(() => this.mensajeError.set(null), 4500);
      return;
    }
    if (isModal) {
      this.modalValues[fieldName] = uploaded.url;
    } else {
      this.formValues[fieldName] = uploaded.url;
    }
    this.mensajeExito.set(`Archivo "${uploaded.fileName}" cargado en servidor.`);
    setTimeout(() => this.mensajeExito.set(null), 3500);
  }

  public descargarPaqueteZip(): void {
    const raw = String(this.formValues['filename'] || '').trim();
    if (!raw) {
      this.mensajeError.set('Ingresa al menos un nombre de archivo separado por | para descargar ZIP.');
      setTimeout(() => this.mensajeError.set(null), 3000);
      return;
    }
    this.api.descargarZip(raw.split('|'));
  }

  public cellValue(row: Record<string, any>, field: string): string {
    const pick = (key: string): any => {
      if (row[key] !== undefined && row[key] !== null && String(row[key]).trim() !== '') return row[key];
      const lk = key.toLowerCase();
      const matched = Object.keys(row).find(k => k.toLowerCase() === lk);
      return matched && row[matched] !== undefined && row[matched] !== null && String(row[matched]).trim() !== ''
        ? row[matched]
        : undefined;
    };

    let val = pick(field);
    if (val === undefined) {
      const stripped = field.replace(/(?:Modal|Mod[A-Za-z0-9]*)$/i, '');
      val = pick(stripped) ?? pick(stripped + 'Mod');
    }

    if (val === undefined) {
      const fl = field.toLowerCase();
      const aliasGroups: string[][] = [
        ['idrequest', 'idsolicitud', 'idregistro', 'id'],
        ['nosolicitud', 'numerosolicitud', 'requestnumber', 'folio', 'codigo', 'cve'],
        ['nombresolicitante', 'solicitante', 'nombrecolaborador', 'colaborador', 'usuario', 'creadopor', 'nombre'],
        ['aprobador', 'autorizador', 'jefedirecto', 'responsable'],
        ['fecha', 'fecharegistro', 'fechasolicitud', 'fechaalta', 'fechaenvio', 'createdat'],
        ['objetivo', 'concept', 'concepto', 'descripcion', 'motivo', 'asunto', 'titulo'],
        ['comentarios', 'observaciones', 'notas', 'detalle'],
        ['monto', 'amount', 'importe', 'total', 'presupuesto', 'costo'],
        ['estatus', 'estado', 'status', 'situacion', 'idtypestate'],
        ['departamento', 'area', 'workplace', 'centrocosto'],
      ];
      for (const grp of aliasGroups) {
        if (grp.includes(fl)) {
          for (const alt of grp) {
            const candidate = pick(alt);
            if (candidate !== undefined) {
              val = candidate;
              break;
            }
          }
          if (val !== undefined) break;
        }
      }
    }

    if (val === undefined || val === null || String(val).trim() === '') return '—';
    const str = String(val);
    if (/^\\d{4}-\\d{2}-\\d{2}T\\d{2}:\\d{2}/.test(str)) {
      return str.slice(0, 10);
    }
    return str;
  }

  public async onBuscarOGuardar(): Promise<void> {
    if (this.config.tables.length > 0) {
      this.paginaActual.set(1);
      this.registros.update(l => [...l]);
      this.mensajeExito.set('Filtro aplicado sobre los registros.');
      setTimeout(() => this.mensajeExito.set(null), 2500);
    } else {
      if (this.subPermBlockedReason()) {
        this.mensajeError.set(this.subPermBlockedReason());
        setTimeout(() => this.mensajeError.set(null), 3500);
        return;
      }
      const saved = await this.api.guardarRegistro(this.config.slug, { ...this.formValues });
      if (!saved) {
        this.mensajeError.set(this.api.lastApiError() || 'No se pudo guardar el registro en base de datos.');
        setTimeout(() => this.mensajeError.set(null), 4500);
        return;
      }
      this.registros.update(l => [saved, ...l]);
      this.mensajeExito.set('Información guardada correctamente.');
      setTimeout(() => this.mensajeExito.set(null), 3500);
    }
  }

  public limpiarFiltros(): void {
    this.formValues = {};
    this.paginaActual.set(1);
    this.registros.update(l => [...l]);
  }

  public abrirModal(): void {
    if (this.subPermBlockedReason()) {
      this.mensajeError.set(this.subPermBlockedReason());
      setTimeout(() => this.mensajeError.set(null), 3500);
      return;
    }
    this.modalValues = {};
    this.modalAbierto.set(true);
  }

  public cerrarModal(): void {
    this.modalAbierto.set(false);
  }

  public verDetalle(row: Record<string, any>): void {
    this.modalValues = { ...row };
    this.modalAbierto.set(true);
  }

  public async guardarModal(): Promise<void> {
    const missingReq = this.modalFormFields().filter(mf =>
      mf.required && mf.type !== 'checkbox' &&
      (this.modalValues[mf.name] === undefined || this.modalValues[mf.name] === null || String(this.modalValues[mf.name]).trim() === '')
    );
    if (missingReq.length > 0) {
      this.mensajeError.set(`Completa los campos obligatorios: ${missingReq.map(m => m.label).join(', ')}.`);
      setTimeout(() => this.mensajeError.set(null), 4000);
      return;
    }
    const payload: Record<string, any> = { ...this.modalValues };
    for (const [k, v] of Object.entries(this.modalValues)) {
      const cleanKey = k.replace(/(?:Modal|Mod[A-Za-z0-9]*)$/i, '');
      if (cleanKey && (payload[cleanKey] === undefined || payload[cleanKey] === '')) {
        payload[cleanKey] = v;
      }
    }
    const tblId = this.activeTableIdx() > 0 ? (this.activeTable()?.id ?? '') : '';
    const existingId = this.modalValues['id'];
    const isSample = !!this.modalValues['_isSample'];
    if (existingId && !isSample) {
      const updated = await this.api.actualizarRegistro(this.config.slug, existingId, payload);
      if (!updated) {
        this.mensajeError.set(this.api.lastApiError() || `No se pudo actualizar el registro #${existingId}.`);
        setTimeout(() => this.mensajeError.set(null), 4500);
        return;
      }
      this.registros.update(list => list.map(r => (r['id'] === existingId ? { ...r, ...updated, _isSample: false } : r)));
    } else if (existingId && isSample) {
      delete payload['id'];
      delete payload['_isSample'];
      const persisted = await this.api.guardarRegistro(this.config.slug, payload, tblId);
      if (!persisted) {
        this.mensajeError.set(this.api.lastApiError() || 'No se pudo persistir el registro en base de datos.');
        setTimeout(() => this.mensajeError.set(null), 4500);
        return;
      }
      this.registros.update(list => list.map(r => (r['id'] === existingId ? { ...persisted, _isSample: false } : r)));
    } else {
      const saved = await this.api.guardarRegistro(this.config.slug, payload, tblId);
      if (!saved) {
        this.mensajeError.set(this.api.lastApiError() || 'No se pudo crear el registro en el servidor.');
        setTimeout(() => this.mensajeError.set(null), 4500);
        return;
      }
      this.registros.update(list => [saved, ...list]);
    }
    this.cerrarModal();
    this.mensajeExito.set('Los cambios fueron almacenados correctamente.');
    setTimeout(() => this.mensajeExito.set(null), 3500);
  }

  public async cambiarEstado(row: Record<string, any>, nuevoEstado: string): Promise<void> {
    const tblId = this.activeTableIdx() > 0 ? (this.activeTable()?.id ?? '') : '';
    if (row['_isSample']) {
      const cleanPayload: Record<string, any> = { ...row, estado: nuevoEstado };
      delete cleanPayload['id'];
      delete cleanPayload['_isSample'];
      const persisted = await this.api.guardarRegistro(this.config.slug, cleanPayload, tblId);
      if (!persisted) {
        this.mensajeError.set(this.api.lastApiError() || `No se pudo persistir el registro #${row['id']}.`);
        setTimeout(() => this.mensajeError.set(null), 4500);
        return;
      }
      this.registros.update(list => list.map(r => (r['id'] === row['id'] ? { ...persisted, _isSample: false } : r)));
      this.mensajeExito.set(`Registro guardado en base de datos como ${nuevoEstado}.`);
      setTimeout(() => this.mensajeExito.set(null), 3000);
      return;
    }
    const nextRow = { ...row, estado: nuevoEstado };
    const updated = await this.api.actualizarRegistro(this.config.slug, row['id'], nextRow);
    if (!updated) {
      this.mensajeError.set(this.api.lastApiError() || `No se pudo actualizar el registro #${row['id']}.`);
      setTimeout(() => this.mensajeError.set(null), 4500);
      return;
    }
    this.registros.update(list => list.map(r => (r['id'] === row['id'] ? { ...nextRow, ...updated, _isSample: false } : r)));
    this.mensajeExito.set(`Registro #${row['id']} actualizado a ${nuevoEstado}.`);
    setTimeout(() => this.mensajeExito.set(null), 3000);
  }

  public async eliminar(id: string | number): Promise<void> {
    const target = this.registros().find(r => r['id'] === id);
    if (!target?.['_isSample']) {
      const ok = await this.api.eliminarRegistro(this.config.slug, id);
      if (!ok) {
        this.mensajeError.set(this.api.lastApiError() || `No se pudo eliminar el registro #${id}.`);
        setTimeout(() => this.mensajeError.set(null), 4500);
        return;
      }
    }
    this.registros.update(list => list.filter(r => r['id'] !== id));
    this.mensajeExito.set(`Registro #${id} eliminado.`);
    setTimeout(() => this.mensajeExito.set(null), 3000);
  }

  public opcionesCampo(f: FieldMeta): FieldOption[] {
    if (f.options && f.options.length > 0) return f.options;
    const key = (f.name + ' ' + f.label).toLowerCase();
    if (key.includes('depto') || key.includes('departament')) {
      return [
        { value: 'TI / Sistemas', label: 'Tecnologías de Información' },
        { value: 'Capital Humano', label: 'Capital Humano' },
        { value: 'Finanzas y Contraloría', label: 'Finanzas y Contraloría' },
        { value: 'Operaciones y Calidad', label: 'Operaciones y Calidad' },
        { value: 'Mercadotecnia', label: 'Mercadotecnia y Ventas' },
        { value: 'Logística', label: 'Logística y Distribución' },
      ];
    }
    if (key.includes('area') || key.includes('planta') || key.includes('sucursal') || key.includes('ubicacion') || key.includes('zona')) {
      return [
        { value: 'Corporativo CDMX', label: 'Corporativo CDMX' },
        { value: 'Planta Norte', label: 'Planta Norte (Monterrey)' },
        { value: 'Planta Occidente', label: 'Planta Occidente (Guadalajara)' },
        { value: 'Cedis Bajío', label: 'Cedis Bajío' },
      ];
    }
    if (key.includes('colaborador') || key.includes('solicitante') || key.includes('usuario') || key.includes('analista') || key.includes('aprobador') || key.includes('responsable') || key.includes('capacitador') || key.includes('jefe')) {
      return [
        { value: 'Ing. Alejandro Morales', label: 'Ing. Alejandro Morales (TI)' },
        { value: 'Lic. Claudia Solares', label: 'Lic. Claudia Solares (Capital Humano)' },
        { value: 'Dir. Roberto Morales', label: 'Dir. Roberto Morales (Dirección)' },
        { value: 'Ing. Sofia Hernandez', label: 'Ing. Sofia Hernandez (Operaciones)' },
        { value: 'Lic. Fernando Garza', label: 'Lic. Fernando Garza (Finanzas)' },
      ];
    }
    if (key.includes('puesto') || key.includes('rol') || key.includes('perfil')) {
      return [
        { value: 'Director General', label: 'Director General' },
        { value: 'Gerente de Área', label: 'Gerente de Área' },
        { value: 'Coordinador', label: 'Coordinador' },
        { value: 'Analista Senior', label: 'Analista Senior' },
        { value: 'Especialista SAP', label: 'Especialista SAP' },
      ];
    }
    if (key.includes('gasto') || key.includes('concepto') || key.includes('tipo')) {
      return [
        { value: 'Operación Corporativa', label: 'Operación Corporativa' },
        { value: 'Hospedaje y Alimentos', label: 'Hospedaje y Alimentos' },
        { value: 'Transporte / Casetas', label: 'Transporte / Casetas' },
        { value: 'Solicitud Estándar', label: 'Solicitud Estándar' },
        { value: 'Urgente / Prioritaria', label: 'Urgente / Prioritaria' },
      ];
    }
    if (key.includes('anio') || key.includes('año') || key.includes('ejercicio')) {
      return [
        { value: '2026', label: '2026' },
        { value: '2025', label: '2025' },
        { value: '2024', label: '2024' },
      ];
    }
    if (key.includes('mes')) {
      return ['Enero', 'Febrero', 'Marzo', 'Abril', 'Mayo', 'Junio', 'Julio', 'Agosto', 'Septiembre', 'Octubre', 'Noviembre', 'Diciembre']
        .map(m => ({ value: m, label: m }));
    }
    return [
      { value: 'Activo', label: 'Activo / Aprobado' },
      { value: 'Pendiente', label: 'Pendiente de Autorización' },
      { value: 'En Proceso', label: 'En Proceso / Validación' },
      { value: 'Completado', label: 'Completado' },
      { value: 'Rechazado', label: 'Rechazado / Cancelado' },
    ];
  }

  public estaSeleccionada(id: string | number): boolean {
    return this.selectedRowIds().includes(id);
  }

  public alternarSeleccionFila(id: string | number): void {
    this.selectedRowIds.update(ids => ids.includes(id) ? ids.filter(x => x !== id) : [...ids, id]);
  }

  public todasSeleccionadas(): boolean {
    const rows = this.registrosPaginados();
    return rows.length > 0 && rows.every(r => this.selectedRowIds().includes(r['id']));
  }

  public alternarSeleccionTodas(): void {
    const pageIds = this.registrosPaginados().map(r => r['id']);
    if (this.todasSeleccionadas()) {
      this.selectedRowIds.update(sel => sel.filter(id => !pageIds.includes(id)));
    } else {
      this.selectedRowIds.update(sel => Array.from(new Set<string | number>([...sel, ...pageIds])));
    }
  }

  public async aplicarEstadoSeleccionados(nuevoEstado: string): Promise<void> {
    const sel = this.selectedRowIds();
    if (sel.length === 0) return;
    const tblId = this.activeTableIdx() > 0 ? (this.activeTable()?.id ?? '') : '';
    let updatedCount = 0;
    const replacedMap = new Map<string | number, Record<string, any>>();
    const rows = this.registros();
    for (const id of sel) {
      const target = rows.find(r => r['id'] === id);
      if (!target) continue;
      if (target['_isSample']) {
        const cleanPayload: Record<string, any> = { ...target, estado: nuevoEstado };
        delete cleanPayload['id'];
        delete cleanPayload['_isSample'];
        const persisted = await this.api.guardarRegistro(this.config.slug, cleanPayload, tblId);
        if (persisted) {
          replacedMap.set(id, { ...persisted, _isSample: false });
          updatedCount++;
        }
      } else {
        const res = await this.api.actualizarRegistro(this.config.slug, id, { ...target, estado: nuevoEstado });
        if (res) {
          replacedMap.set(id, { ...target, ...res, _isSample: false });
          updatedCount++;
        }
      }
    }
    if (updatedCount === 0) {
      this.mensajeError.set(this.api.lastApiError() || 'No se pudieron actualizar los registros seleccionados.');
      setTimeout(() => this.mensajeError.set(null), 4500);
      return;
    }
    this.registros.update(list => list.map(r => replacedMap.get(r['id']) ?? r));
    this.mensajeExito.set(`${updatedCount} registro(s) actualizado(s) a "${nuevoEstado}".`);
    setTimeout(() => this.mensajeExito.set(null), 3500);
  }

  public async eliminarSeleccionados(): Promise<void> {
    const sel = this.selectedRowIds();
    const deletedIds: (string | number)[] = [];
    const rows = this.registros();
    for (const id of sel) {
      const target = rows.find(r => r['id'] === id);
      if (target?.['_isSample']) {
        deletedIds.push(id);
        continue;
      }
      const ok = await this.api.eliminarRegistro(this.config.slug, id);
      if (ok) deletedIds.push(id);
    }
    if (deletedIds.length > 0) {
      this.registros.update(list => list.filter(r => !deletedIds.includes(r['id'])));
      this.selectedRowIds.set(sel.filter(id => !deletedIds.includes(id)));
      this.mensajeExito.set(`${deletedIds.length} registro(s) eliminado(s).`);
      setTimeout(() => this.mensajeExito.set(null), 3500);
    }
    if (deletedIds.length < sel.length) {
      this.mensajeError.set(this.api.lastApiError() || 'Algunos registros no pudieron eliminarse por falta de permisos o error de red.');
      setTimeout(() => this.mensajeError.set(null), 4500);
    }
  }

  public async ejecutarBoton(btn: ButtonMeta): Promise<void> {
    if (btn.target_slug) {
      this.router.navigate(['/' + btn.target_slug]);
      return;
    }
    const act = `${btn.action || ''} ${btn.label || ''}`.toLowerCase();
    if (/agregar|nuevo|crear|registrar|agendar|subir|comprobar/.test(act)) {
      this.abrirModal();
      return;
    }
    if (/refrescar|actualizar|consultar|filtrar|buscar/.test(act)) {
      await this.cargarDatos();
      this.mensajeExito.set(`Información actualizada (${btn.label}).`);
      setTimeout(() => this.mensajeExito.set(null), 3000);
      return;
    }
    if (/descargar|exportar|excel|reporte|generar/.test(act)) {
      this.exportarExcel();
      this.mensajeExito.set(`Exportación generada (${btn.label}).`);
      setTimeout(() => this.mensajeExito.set(null), 3000);
      return;
    }
    if (/aprobad|aprobar|autoriz/.test(act)) {
      if (this.selectedRowIds().length > 0) {
        this.aplicarEstadoSeleccionados('Aprobado');
      } else {
        this.formValues['estatus'] = 'Aprobado';
        this.registros.update(l => [...l]);
        this.mensajeExito.set(`Filtro aplicado: ${btn.label}.`);
        setTimeout(() => this.mensajeExito.set(null), 3000);
      }
      return;
    }
    if (/pendient|enflujo|validaci/.test(act)) {
      this.formValues['estatus'] = 'Pendiente';
      this.registros.update(l => [...l]);
      this.mensajeExito.set(`Vista filtrada por: ${btn.label}.`);
      setTimeout(() => this.mensajeExito.set(null), 3000);
      return;
    }
    if (/rechaz|noaprobad|cancelar/.test(act)) {
      if (this.selectedRowIds().length > 0) {
        this.aplicarEstadoSeleccionados('Rechazado');
      } else {
        this.mensajeExito.set(`Estado "${btn.label}" aplicado. Selecciona filas para modificación masiva.`);
        setTimeout(() => this.mensajeExito.set(null), 3000);
      }
      return;
    }
    this.mensajeExito.set(`Acción "${btn.label}" ejecutada correctamente.`);
    setTimeout(() => this.mensajeExito.set(null), 3500);
  }

  public exportarExcel(): void {
    const cols = this.activeColumns();
    this.api.exportarCsv(
      this.config.name,
      ['ID', ...cols.map(c => c.header_text), 'Estado'],
      this.registrosFiltrados(),
      ['id', ...cols.map(c => c.data_field), 'estado']
    );
  }

  public readonly calMesOffset = signal<number>(0);
  public nuevoNodoNombre = '';
  public readonly diagramNodes = signal([
    { id: 1, title: '1. Solicitud', role: 'Colaborador' },
    { id: 2, title: '2. Validación', role: 'Líder / Área' },
    { id: 3, title: '3. Aprobación', role: 'Finanzas / RH' },
    { id: 4, title: '4. Cierre SAP', role: 'ERP / Archivo' },
  ]);

  public readonly analyticsResumen = computed(() => {
    const rows = this.registrosFiltrados();
    const total = rows.length;
    const aprobados = rows.filter(r => /aprobad|activ|vigent|confirm|complet/i.test(String(r['estado'] || ''))).length;
    const pendientes = Math.max(0, total - aprobados);
    const pct = total > 0 ? Math.round((aprobados / total) * 100) : 0;
    const scale = Math.max(1, total);
    return {
      total,
      aprobados,
      pendientes,
      pct,
      bars: [
        { label: 'Total', value: total, h: Math.round((total / scale) * 95), color: '#003A63' },
        { label: 'Aprobados', value: aprobados, h: Math.round((aprobados / scale) * 95), color: '#16a34a' },
        { label: 'Pendientes', value: pendientes, h: Math.round((pendientes / scale) * 95), color: '#f59e0b' },
        { label: '% Cumplim.', value: `${pct}%`, h: Math.round((pct / 100) * 95), color: '#2685c7' },
      ],
    };
  });

  public readonly calendarioFechaBase = computed(() => {
    const now = new Date();
    return new Date(now.getFullYear(), now.getMonth() + this.calMesOffset(), 1);
  });

  public readonly calendarioTitulo = computed(() =>
    this.calendarioFechaBase().toLocaleDateString('es-MX', { month: 'long', year: 'numeric' }).replace(/^\w/, c => c.toUpperCase())
  );

  public readonly calendarioCeldas = computed(() => {
    const base = this.calendarioFechaBase();
    const year = base.getFullYear();
    const month = base.getMonth();
    const firstDow = base.getDay();
    const totalDays = new Date(year, month + 1, 0).getDate();
    const rows = this.registros();
    const cells: { day: number | null; iso: string; count: number }[] = [];
    for (let i = 0; i < firstDow; i++) cells.push({ day: null, iso: '', count: 0 });
    for (let d = 1; d <= totalDays; d++) {
      const iso = `${year}-${String(month + 1).padStart(2, '0')}-${String(d).padStart(2, '0')}`;
      const count = rows.filter(r => Object.values(r).some(v => String(v ?? '').includes(iso))).length;
      cells.push({ day: d, iso, count });
    }
    return cells;
  });

  public moverMesCalendario(delta: number): void {
    this.calMesOffset.update(v => v + delta);
  }

  public agendarEnFecha(iso: string): void {
    this.abrirModal();
    const dateField = this.modalFormFields().find(f => f.type === 'date' || f.name.toLowerCase().includes('fecha'));
    if (dateField) this.modalValues[dateField.name] = iso;
  }

  public agregarNodoDiagrama(): void {
    const t = (this.nuevoNodoNombre || '').trim();
    if (!t) return;
    this.diagramNodes.update(l => [...l, { id: Date.now(), title: `${l.length + 1}. ${t}`, role: 'Etapa Nueva' }]);
  }

  public exportarDiagramaSvg(): void {
    const el = document.getElementById('kmDiagramCanvas');
    if (!el) return;
    const blob = new Blob([el.outerHTML], { type: 'image/svg+xml;charset=utf-8' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `${this.config.name}_Diagrama.svg`;
    a.click();
    URL.revokeObjectURL(url);
  }
}
""".replace("__NG_MAJOR__", ng_major),
            description="Componente empresarial unificado Signal-driven para grillas, filtros y modales sin duplicación CSS",
            language="typescript",
        )
    )

    # 5. Shared Enterprise Component: LegacyHubPortalComponent (para los 48 Sub-Portales/Menús con Tiles PNG reales)
    files.append(
        GeneratedFile(
            path=_p("src/app/shared/legacy-hub-portal.component.ts"),
            content="""import { Component, ChangeDetectionStrategy, Input, inject } from '@angular/core';
import { CommonModule } from '@angular/common';
import { Router, RouterLink } from '@angular/router';
import { AuthService } from '../core/auth.service';
import { ALL_SCREENS_INDEX } from '../core/module-catalog';
import { ButtonMeta, ScreenMetaConfig } from './legacy-screen-view.component';

@Component({
  selector: 'app-legacy-hub-portal',
  standalone: true,
  imports: [CommonModule, RouterLink],
  template: `
    <div class="hub-container">
      <section class="hub-banner" [style.background-color]="config.bannerColor || '#003A63'">
        <a [routerLink]="'/' + (config.backSlug || 'index-mi-s-y-m')" class="hub-back-btn">
          ← Regresar
        </a>
        <div class="hub-banner-title">
          <h2>{{ config.title }}</h2>
          <span>Menú de Submódulos y Opciones Operativas • Módulo #{{ config.moduleId }}</span>
        </div>
        <div class="hub-banner-badge">
          @if (config.masterLayout === 'proveedores') {
            <span style="margin-right: 0.45rem;">🚚 Portal Proveedores •</span>
          }
          {{ auth.modoAdminActivo() ? '👑 Modo Administrador' : 'Vista Colaborador' }}
        </div>
      </section>

      @if (!auth.tieneAccesoPantalla(config.slug, config.moduleId, config.archetype)) {
        <div class="card" style="border-left: 4px solid #ef4444; background: #fef2f2;">
          <h3>🔒 Acceso Restringido por Permisos de AdminGeneral (Módulo {{ config.moduleId }})</h3>
          <p>No cuentas con permisos asignados en Administración General para abrir este panel.</p>
          <a routerLink="/index-mi-s-y-m" class="btn btn-corporate">← Regresar al Portal Principal</a>
        </div>
      } @else {
        @if (config.embeddedViewers && config.embeddedViewers.length > 0) {
          <div class="card" style="border-left: 4px solid var(--accent-corporate); background: #f8fafc;">
            @for (ev of config.embeddedViewers; track ev.type) {
              <div style="display:flex; align-items:center; justify-content:space-between; gap:1rem;">
                <div>
                  <h3 style="margin:0; font-size:0.95rem; color:var(--accent-corporate);">🧩 {{ ev.label }}</h3>
                  <p style="margin:0.25rem 0 0; font-size:0.82rem; color:var(--text-muted);">Herramienta operativa integrada para {{ config.title }}. Selecciona cualquiera de las vistas inferiores o adjunta un documento para operar.</p>
                </div>
                <span style="font-size:0.72rem; font-family:monospace; background:#e2e8f0; padding:0.2rem 0.5rem; border-radius:4px;">{{ ev.type }}</span>
              </div>
            }
          </div>
        }

        <div class="hub-tiles-grid">
          @for (item of config.navTargets; track item.slug) {
            @if (auth.tieneAccesoPantalla(item.slug, config.moduleId, '')) {
              <a [routerLink]="'/' + item.slug" class="card hub-tile-card">
                <div class="tile-icon-box">
                  @if (item.image_url) {
                    <img [src]="item.image_url" [alt]="item.label" class="tile-img" onerror="this.onerror=null;this.src='/assets/img/moduloadministrador/general.png'" />
                  } @else {
                    <div class="tile-fallback-icon">📁</div>
                  }
                </div>
                <div class="tile-label">{{ item.label }}</div>
                <span class="tile-route">/{{ item.slug }}</span>
              </a>
            }
          } @empty {
            @for (btn of config.buttons; track btn.action) {
              <button type="button" (click)="abrirDesdeHub(btn)" class="card hub-tile-card hub-tile-btn">
                <div class="tile-icon-box">
                  @if (btn.image_url) {
                    <img [src]="btn.image_url" [alt]="btn.label" class="tile-img" onerror="this.onerror=null;this.src='/assets/img/moduloadministrador/general.png'" />
                  } @else {
                    <div class="tile-fallback-icon">📁</div>
                  }
                </div>
                <div class="tile-label">{{ btn.label }}</div>
                <span class="tile-route">/{{ resolverRutaHub(btn) }}</span>
              </button>
            }
          }
        </div>
      }
    </div>
  `,
  styles: [`
    .hub-container { display: flex; flex-direction: column; gap: 1.5rem; }
    .hub-banner { color: #fff; border-radius: 8px; padding: 1rem 1.5rem; display: flex; align-items: center; justify-content: space-between; }
    .hub-back-btn { color: #fff; text-decoration: none; font-weight: 700; font-size: 0.85rem; background: rgba(255,255,255,0.16); padding: 0.4rem 0.85rem; border-radius: 6px; }
    .hub-banner-title { text-align: center; }
    .hub-banner-title h2 { margin: 0; font-size: 1.35rem; font-weight: 800; }
    .hub-banner-title span { font-size: 0.78rem; opacity: 0.88; }
    .hub-banner-badge { font-size: 0.75rem; font-weight: 700; background: rgba(255,255,255,0.2); padding: 0.35rem 0.85rem; border-radius: 9999px; }
    .hub-tiles-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(210px, 1fr)); gap: 1.25rem; }
    .hub-tile-card { display: flex; flex-direction: column; align-items: center; justify-content: center; text-align: center; gap: 0.75rem; padding: 1.5rem 1rem; text-decoration: none; color: var(--text-main); transition: transform 0.2s, box-shadow 0.2s, border-color 0.2s; }
    .hub-tile-btn { width: 100%; border: 1px solid var(--border-subtle); background: #fff; cursor: pointer; font-family: inherit; }
    .hub-tile-card:hover { transform: translateY(-4px); box-shadow: var(--shadow-lg); border-color: var(--accent-blue); }
    .tile-icon-box { width: 92px; height: 92px; display: flex; align-items: center; justify-content: center; }
    .tile-img { max-width: 100%; max-height: 100%; object-fit: contain; }
    .tile-fallback-icon { font-size: 2.5rem; }
    .tile-label { font-size: 0.92rem; font-weight: 700; color: var(--accent-corporate); }
    .tile-route { font-size: 0.7rem; color: var(--text-muted); font-family: monospace; }
  `],
  changeDetection: ChangeDetectionStrategy.OnPush
})
export class LegacyHubPortalComponent {
  @Input({ required: true }) config!: ScreenMetaConfig;
  public readonly auth = inject(AuthService);
  private readonly router = inject(Router);

  public resolverRutaHub(btn: ButtonMeta): string {
    if (btn.target_slug) return btn.target_slug;
    const act = (btn.action || '').toLowerCase();
    const modScreens = ALL_SCREENS_INDEX.filter(s => s.moduleId === this.config.moduleId && s.slug !== this.config.slug);
    const hit = modScreens.find(s => s.slug.replace(/-/g, '').includes(act)) ||
      ALL_SCREENS_INDEX.find(s => s.slug.replace(/-/g, '').includes(act)) ||
      modScreens[0];
    return hit ? hit.slug : 'index-mi-s-y-m';
  }

  public abrirDesdeHub(btn: ButtonMeta): void {
    this.router.navigate(['/' + this.resolverRutaHub(btn)]);
  }
}
""",
            description="Componente de Menú de Iconos fiel a los portales internos del monolito",
            language="typescript",
        )
    )

    # 6. SubPermissionsMatrixComponent (Diseño 1:1 idéntico a AdminGeneral para las 23+ pantallas *Permiso* / *Permisos*)
    files.append(
        GeneratedFile(
            path=_p("src/app/shared/sub-permissions-matrix.component.ts"),
            content="""import { Component, ChangeDetectionStrategy, Input, OnInit, OnChanges, SimpleChanges, inject, signal, computed } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { HttpClient } from '@angular/common/http';
import { RouterLink } from '@angular/router';
import { firstValueFrom } from 'rxjs';
import { AuthService } from '../core/auth.service';
import { ScreenMetaConfig, PermissionColumnMeta } from './legacy-screen-view.component';

@Component({
  selector: 'app-sub-permissions-matrix',
  standalone: true,
  imports: [CommonModule, FormsModule, RouterLink],
  template: `
    <div class="admin-page-container">
      <!-- Banner Corporativo Idéntico a AdminGeneral (#003A63) -->
      <section class="admin-banner" [style.background-color]="config.bannerColor || '#003A63'">
        <a [routerLink]="'/' + (config.backSlug || 'modulo-administrador')" class="btn-retroceder">← Regresar</a>
        <div class="banner-center">
          <h2 class="banner-title">{{ config.title }} • Matriz de Permisos</h2>
          <span class="banner-subtitle">Asignación Granular de Permisos por Colaborador (Módulo #{{ config.moduleId }} • {{ permColumns().length }} columnas)</span>
        </div>
        <span class="badge-role-admin">🔐 Permisos • Mód #{{ config.moduleId }}</span>
      </section>

      @if (!auth.tieneAccesoPantalla(config.slug, config.moduleId, config.archetype)) {
        <div class="card" style="border-left: 4px solid #ef4444; background: #fef2f2;">
          <h3 style="margin:0 0 0.4rem; color:#b91c1c;">🔒 Acceso Restringido a Permisos del Módulo {{ config.moduleId }}</h3>
          <p style="margin:0 0 0.85rem;">Solo administradores autorizados pueden consultar o modificar esta matriz de permisos.</p>
          <a routerLink="/index-mi-s-y-m" class="btn btn-corporate">← Regresar al Portal Principal</a>
        </div>
      } @else {
        @if (toastExito()) {
          <div class="alert alert-success">✓ {{ toastExito() }}</div>
        }
        @if (errorMsg()) {
          <div class="alert alert-warning">⚠ {{ errorMsg() }}</div>
        }
        @if (huboCambios()) {
          <div class="alert alert-warning">⚠ Tienes cambios pendientes sin guardar en esta matriz de permisos.</div>
        }

        <!-- Buscador Idéntico a AdminGeneral -->
        <div class="card filter-card">
          <form (ngSubmit)="cargarMatriz()" class="filter-form">
            @if (matrixScope() === 'documents' && viewMode() === 'documents') {
              <div class="filter-group">
                <label for="fDoc">Código / Documento:</label>
                <input id="fDoc" type="text" [(ngModel)]="filterDoc" name="filterDoc" placeholder="Ej. PR-ISO-001" class="form-control" />
              </div>
              <div class="filter-group">
                <label for="fDepto">Departamento:</label>
                <input id="fDepto" type="text" [(ngModel)]="filterDepto" name="filterDepto" placeholder="Ej. Finanzas, Calidad..." class="form-control" />
              </div>
            } @else if (matrixScope() === 'sap_profiles') {
              <div class="filter-group">
                <label for="fSap">Usuario SAP:</label>
                <input id="fSap" type="text" [(ngModel)]="filterSapUser" name="filterSapUser" placeholder="Ej. FGARZA_FIN" class="form-control" />
              </div>
              <div class="filter-group">
                <label for="fNomSap">Colaborador / Perfil SAP:</label>
                <input id="fNomSap" type="text" [(ngModel)]="filterNombre" name="filterNombre" placeholder="Buscar por nombre o perfil..." class="form-control" />
              </div>
            } @else if (matrixScope() === 'bi_dashboards') {
              <div class="filter-group">
                <label for="fDash">Dashboard BI:</label>
                <input id="fDash" type="text" [(ngModel)]="filterNombre" name="filterNombre" placeholder="Buscar tablero BI..." class="form-control" />
              </div>
            } @else {
              <div class="filter-group">
                <label for="fEmail">Correo Electrónico:</label>
                <input id="fEmail" type="text" [(ngModel)]="filterEmail" name="filterEmail" placeholder="colaborador&#64;sym.com.mx" class="form-control" />
              </div>
              <div class="filter-group">
                <label for="fNombre">Nombre Colaborador:</label>
                <input id="fNombre" type="text" [(ngModel)]="filterNombre" name="filterNombre" placeholder="Buscar por nombre..." class="form-control" />
              </div>
            }
            <div class="filter-actions">
              <button type="submit" class="btn btn-corporate" [disabled]="cargando()">🔍 Buscar</button>
              <button type="button" class="btn btn-secondary" (click)="limpiarFiltros()">Limpiar</button>
            </div>
          </form>
        </div>

        <!-- Toolbar Idéntico a AdminGeneral -->
        <div class="matrix-toolbar">
          <div class="cat-tabs">
            <span class="cat-tab active">
              Permisos del Módulo ({{ permColumns().length }})
            </span>
            @if (matrixScope() === 'documents' && viewMode() === 'documents') {
              <button type="button" class="cat-tab" (click)="abrirModalMasivo()">🔐 Permisos Masivos</button>
              <a routerLink="/doctos-gestion-permisos-det" class="cat-tab" style="text-decoration:none;">👥 Detalle por Colaborador</a>
            }
          </div>

          <div class="toolbar-actions">
            <button type="button" class="btn btn-corporate" [disabled]="guardando()" (click)="guardarCambios()">
              💾 {{ guardando() ? 'Guardando...' : 'Guardar Cambios' }}
            </button>
            <button type="button" class="btn btn-secondary" (click)="descargarExcel()">
              📊 Descargar Excel
            </button>
          </div>
        </div>

        <!-- Matriz Completa con Estilo Idéntico a AdminGeneral (IdUsuario, Nombre, Puesto, Correo + Casillas) -->
        <div class="card matrix-card">
          <div class="table-container">
            <table class="matrix-table">
              <thead>
                <tr>
                  @if (matrixScope() === 'bi_dashboards') {
                    <th class="col-sticky col-id">IdDash</th>
                    <th class="col-sticky col-colab">Dashboard</th>
                    <th class="col-sticky col-puesto">URL</th>
                    <th class="col-sticky col-email">Orden</th>
                  } @else if (matrixScope() === 'sap_profiles') {
                    <th class="col-sticky col-id">SAP</th>
                    <th class="col-sticky col-colab">Nombre</th>
                    <th class="col-sticky col-puesto">Perfil</th>
                    <th class="col-sticky col-email">Transacciones</th>
                  } @else if (matrixScope() === 'documents' && viewMode() === 'documents') {
                    <th class="col-sticky col-id">Código</th>
                    <th class="col-sticky col-colab">Documento</th>
                    <th class="col-sticky col-puesto">Departamento</th>
                    <th class="col-sticky col-email">Área</th>
                  } @else {
                    <th class="col-sticky col-id">IdUsuario</th>
                    <th class="col-sticky col-colab">Nombre</th>
                    <th class="col-sticky col-puesto">Puesto</th>
                    <th class="col-sticky col-email">CorreoElectronico</th>
                  }

                  @for (col of permColumns(); track col.key; let idx = $index) {
                    <th class="col-mod" [title]="col.key">
                      <div class="mod-th-id">#{{ idx + 1 }}</div>
                      <div class="mod-th-name">{{ col.label }}</div>
                    </th>
                  }

                  @if (config.slug === 'planos-permisos' || matrixScope() === 'bi_dashboards' || matrixScope() === 'sap_profiles') {
                    <th class="col-mod">Acción</th>
                  }
                </tr>
              </thead>
              <tbody>
                @for (row of pagedRows(); track row.targetId) {
                  <tr>
                    @if (matrixScope() === 'bi_dashboards') {
                      <td class="col-sticky col-id"><strong>{{ row.targetId }}</strong></td>
                      <td class="col-sticky col-colab" [title]="row.targetName">{{ row.targetName }}</td>
                      <td class="col-sticky col-puesto" [title]="row.url">{{ row.url }}</td>
                      <td class="col-sticky col-email text-center">{{ row.orden }}</td>
                    } @else if (matrixScope() === 'sap_profiles') {
                      <td class="col-sticky col-id"><strong>{{ row.sapUser }}</strong></td>
                      <td class="col-sticky col-colab" [title]="row.targetName">{{ row.targetName }}</td>
                      <td class="col-sticky col-puesto" [title]="row.perfil">{{ row.perfil }}</td>
                      <td class="col-sticky col-email" [title]="row.transaccion">{{ row.transaccion }}</td>
                    } @else if (matrixScope() === 'documents' && viewMode() === 'documents') {
                      <td class="col-sticky col-id"><strong>{{ row.code }}</strong></td>
                      <td class="col-sticky col-colab" [title]="row.targetName">{{ row.targetName }}</td>
                      <td class="col-sticky col-puesto" [title]="row.department">{{ row.department }}</td>
                      <td class="col-sticky col-email" [title]="row.area">{{ row.area }}</td>
                    } @else {
                      <td class="col-sticky col-id"><strong>{{ row.targetId }}</strong></td>
                      <td class="col-sticky col-colab" [title]="row.targetName">{{ row.targetName }}</td>
                      <td class="col-sticky col-puesto" [title]="row.workPlace">{{ row.workPlace }}</td>
                      <td class="col-sticky col-email" [title]="row.email">{{ row.email }}</td>
                    }

                    @for (col of permColumns(); track col.key) {
                      <td class="col-mod text-center">
                        <input
                          type="checkbox"
                          class="matrix-checkbox"
                          [checked]="!!row.permissions?.[col.key]"
                          (change)="togglePermisoLocal(row, col.key, $any($event.target).checked)"
                          [title]="row.targetName + ' → ' + col.label" />
                      </td>
                    }

                    @if (config.slug === 'planos-permisos') {
                      <td class="col-mod text-center">
                        <button type="button" class="btn-mini" (click)="abrirModalCategorias(row)">📂 ({{ (row.categories || []).length }})</button>
                      </td>
                    } @else if (matrixScope() === 'bi_dashboards') {
                      <td class="col-mod text-center">
                        <button type="button" class="btn-mini" (click)="abrirModalDashboardUsers(row)">👥 Usuarios</button>
                      </td>
                    } @else if (matrixScope() === 'sap_profiles') {
                      <td class="col-mod text-center">
                        <button type="button" class="btn-mini" (click)="abrirModalRecertificar(row)">🔄 Recertificar</button>
                      </td>
                    }
                  </tr>
                } @empty {
                  <tr>
                    <td [attr.colspan]="permColumns().length + 5" class="text-center" style="padding:2rem; color:var(--text-muted);">
                      {{ cargando() ? 'Cargando colaboradores y permisos...' : 'No se encontraron registros con ese filtro.' }}
                    </td>
                  </tr>
                }
              </tbody>
            </table>
          </div>
          <div class="km-pager-bar">
            <small>Mostrando {{ pagedRows().length }} de {{ filteredRows().length }} (Límite original: {{ pageSize() }} filas/pág.)</small>
            <div style="display:flex; gap:0.45rem; align-items:center;">
              <button type="button" class="btn-mini" [disabled]="paginaActual() <= 1" (click)="paginaActual.set(paginaActual() - 1)">← Anterior</button>
              <span style="font-size:0.78rem; font-weight:700;">Pág. {{ paginaActual() }} / {{ totalPaginas() }}</span>
              <button type="button" class="btn-mini" [disabled]="paginaActual() >= totalPaginas()" (click)="paginaActual.set(paginaActual() + 1)">Siguiente →</button>
            </div>
          </div>
        </div>
      }

      <!-- Modal Permisos Masivo Documentos (Solo botón X) -->
      @if (modalMasivoAbierto()) {
        <div class="modal-backdrop" (click)="modalMasivoAbierto.set(false)">
          <div class="modal-window" (click)="$event.stopPropagation()">
            <div class="modal-header">
              <h3>🔐 Asignación Masiva de Permisos Documentales</h3>
              <button type="button" class="modal-close-btn" (click)="modalMasivoAbierto.set(false)" title="Cerrar">&times;</button>
            </div>
            <div class="modal-body">
              <div style="display:grid; grid-template-columns:repeat(2,1fr); gap:0.65rem;">
                @for (col of permColumns(); track col.key) {
                  <label style="display:flex; align-items:center; gap:0.5rem; padding:0.55rem; background:#f8fafc; border-radius:6px; cursor:pointer; font-weight:600;">
                    <input type="checkbox" [(ngModel)]="masivoPerms[col.key]" class="matrix-checkbox" />
                    <span>{{ col.label }}</span>
                  </label>
                }
              </div>
              <div style="display:flex; justify-content:flex-end; margin-top:1rem;">
                <button type="button" class="btn btn-corporate" (click)="aplicarPermisosMasivos()" [disabled]="guardando()">
                  💾 Aplicar a {{ filteredRows().length }} Documento(s)
                </button>
              </div>
            </div>
          </div>
        </div>
      }

      <!-- Modal BI Dashboards Usuarios Asignados (Solo botón X) -->
      @if (modalAsignarDashAbierto() && selectedDashboard(); as dash) {
        <div class="modal-backdrop" (click)="modalAsignarDashAbierto.set(false)">
          <div class="modal-window" (click)="$event.stopPropagation()">
            <div class="modal-header">
              <h3>👥 Usuarios Autorizados • {{ dash.targetName }}</h3>
              <button type="button" class="modal-close-btn" (click)="modalAsignarDashAbierto.set(false)" title="Cerrar">&times;</button>
            </div>
            <div class="modal-body">
              <div style="display:flex; justify-content:flex-end; margin-bottom:0.75rem;">
                <button type="button" class="btn-mini" (click)="habilitarTodosDashboard(dash)">✓ Habilitar Todos</button>
              </div>
              <div style="display:flex; flex-direction:column; gap:0.5rem; max-height:340px; overflow-y:auto;">
                @for (u of collaborators(); track u.idUser) {
                  <label style="display:flex; justify-content:space-between; align-items:center; padding:0.5rem 0.75rem; background:#f8fafc; border-radius:6px; cursor:pointer;">
                    <div><strong>{{ u.name }}</strong><small style="display:block; color:#64748b;">{{ u.email }}</small></div>
                    <input type="checkbox" class="matrix-checkbox" [checked]="!!dash.assignedUsers?.[u.idUser]" (change)="toggleDashboardUser(dash, u, $any($event.target).checked)" />
                  </label>
                }
              </div>
            </div>
          </div>
        </div>
      }

      <!-- Modal Planos Categorías (Solo botón X) -->
      @if (modalCategoriasAbierto() && selectedCollaborator(); as colab) {
        <div class="modal-backdrop" (click)="modalCategoriasAbierto.set(false)">
          <div class="modal-window" (click)="$event.stopPropagation()">
            <div class="modal-header">
              <h3>📂 Categorías de Planos • {{ colab.targetName }}</h3>
              <button type="button" class="modal-close-btn" (click)="modalCategoriasAbierto.set(false)" title="Cerrar">&times;</button>
            </div>
            <div class="modal-body">
              <div style="display:flex; flex-direction:column; gap:0.5rem;">
                @for (cat of planoCategories; track cat.key) {
                  <label style="display:flex; justify-content:space-between; align-items:center; padding:0.5rem 0.75rem; background:#f8fafc; border-radius:6px; cursor:pointer;">
                    <strong>{{ cat.label }}</strong>
                    <input type="checkbox" class="matrix-checkbox" [checked]="(colab.categories || []).includes(cat.key)" (change)="togglePlanoCategoria(colab, cat.key, $any($event.target).checked)" />
                  </label>
                }
              </div>
            </div>
          </div>
        </div>
      }

      <!-- Modal Recertificación SAP (Solo botón X) -->
      @if (modalRecertificarAbierto() && selectedSapRow(); as sapRow) {
        <div class="modal-backdrop" (click)="modalRecertificarAbierto.set(false)">
          <div class="modal-window" (click)="$event.stopPropagation()">
            <div class="modal-header">
              <h3>🔄 Recertificación SAP • {{ sapRow.sapUser }}</h3>
              <button type="button" class="modal-close-btn" (click)="modalRecertificarAbierto.set(false)" title="Cerrar">&times;</button>
            </div>
            <div class="modal-body">
              <p style="margin-top:0; font-size:0.86rem;">Confirmas la vigencia del perfil <strong>{{ sapRow.perfil }}</strong> ({{ sapRow.transaccion }}) para <strong>{{ sapRow.targetName }}</strong>.</p>
              <div style="display:flex; justify-content:flex-end; margin-top:1rem;">
                <button type="button" class="btn btn-corporate" (click)="confirmarRecertificacion(sapRow)">✓ Confirmar Recertificación</button>
              </div>
            </div>
          </div>
        </div>
      }
    </div>
  `,
  styles: [`
    .admin-page-container { display: flex; flex-direction: column; gap: 1rem; }
    .admin-banner { background: var(--accent-corporate); color: #fff; border-radius: 8px; padding: 0.9rem 1.35rem; display: flex; align-items: center; justify-content: space-between; gap: 1rem; flex-wrap: wrap; }
    .btn-retroceder { color: #fff; text-decoration: none; font-weight: 700; font-size: 0.82rem; background: rgba(255,255,255,0.16); padding: 0.38rem 0.85rem; border-radius: 6px; }
    .banner-center { text-align: center; }
    .banner-title { margin: 0; font-size: 1.25rem; font-weight: 800; }
    .banner-subtitle { font-size: 0.78rem; color: #93c5fd; }
    .badge-role-admin { background: rgba(245,158,11,0.25); color: #fef3c7; border: 1px solid #f59e0b; padding: 0.35rem 0.85rem; border-radius: 9999px; font-size: 0.74rem; font-weight: 700; white-space: nowrap; }
    .filter-card { padding: 0.9rem 1.2rem; margin-bottom: 0; }
    .filter-form { display: flex; align-items: flex-end; gap: 1rem; flex-wrap: wrap; }
    .filter-group { display: flex; flex-direction: column; gap: 0.3rem; flex: 1; min-width: 210px; }
    .filter-group label { font-size: 0.76rem; font-weight: 700; color: #334155; }
    .form-control { padding: 0.48rem 0.75rem; border: 1px solid var(--border-strong); border-radius: 6px; font-size: 0.85rem; }
    .filter-actions { display: flex; gap: 0.5rem; }
    .matrix-toolbar { display: flex; align-items: center; justify-content: space-between; gap: 0.75rem; flex-wrap: wrap; }
    .cat-tabs { display: flex; flex-wrap: wrap; gap: 0.35rem; }
    .cat-tab { background: #fff; border: 1px solid var(--border-strong); color: #475569; padding: 0.35rem 0.7rem; border-radius: 6px; font-size: 0.74rem; font-weight: 700; cursor: pointer; }
    .cat-tab.active { background: var(--accent-corporate); color: #fff; border-color: var(--accent-corporate); }
    .toolbar-actions { display: flex; gap: 0.6rem; }
    .matrix-card { padding: 0; overflow: hidden; margin-bottom: 0; }
    .table-container { overflow: auto; max-height: 580px; }
    .matrix-table { width: 100%; border-collapse: separate; border-spacing: 0; font-size: 0.78rem; white-space: nowrap; }
    .matrix-table th { background: var(--accent-corporate); color: #fff; padding: 0.55rem 0.5rem; font-weight: 700; position: sticky; top: 0; z-index: 10; border-right: 1px solid rgba(255,255,255,0.12); vertical-align: middle; }
    .matrix-table td { padding: 0.55rem 0.5rem; border-bottom: 1px solid var(--border-subtle); border-right: 1px solid var(--border-subtle); }
    .matrix-table tbody tr:hover td { background: #f8fafc; }
    .col-sticky { position: sticky; background: #fff; z-index: 5; }
    .matrix-table tbody tr:hover td.col-sticky { background: #f1f5f9; }
    .col-id { left: 0; width: 65px; min-width: 65px; max-width: 65px; text-align: center; }
    .col-colab { left: 65px; width: 165px; min-width: 165px; max-width: 165px; font-weight: 700; overflow: hidden; text-overflow: ellipsis; }
    .col-puesto { left: 230px; width: 145px; min-width: 145px; max-width: 145px; color: var(--text-muted); overflow: hidden; text-overflow: ellipsis; }
    .col-email { left: 375px; width: 170px; min-width: 170px; max-width: 170px; color: #0369a1; border-right: 2px solid var(--border-strong) !important; overflow: hidden; text-overflow: ellipsis; }
    table.matrix-table thead th.col-sticky { background-color: #002847 !important; color: #ffffff !important; z-index: 35 !important; }
    table.matrix-table thead th.col-id { left: 0; }
    table.matrix-table thead th.col-colab { left: 65px; }
    table.matrix-table thead th.col-puesto { left: 230px; }
    table.matrix-table thead th.col-email { left: 375px; border-right: 2px solid #fff !important; }
    .col-mod { min-width: 105px; text-align: center; white-space: normal; }
    .mod-th-id { font-size: 0.64rem; color: #93c5fd; font-weight: 800; }
    .mod-th-name { font-size: 0.72rem; line-height: 1.15; }
    .matrix-checkbox { width: 17px; height: 17px; cursor: pointer; accent-color: var(--accent-corporate); }
    .text-center { text-align: center; }
    .alert { padding: 0.65rem 1rem; border-radius: 6px; font-size: 0.84rem; font-weight: 600; }
    .alert-success { background: #dcfce7; color: #15803d; border: 1px solid #bbf7d0; }
    .alert-warning { background: #fef3c7; color: #b45309; border: 1px solid #fde68a; }
    .btn-mini { border: 1px solid var(--border-strong); background: #fff; border-radius: 4px; padding: 0.2rem 0.55rem; cursor: pointer; font-size: 0.74rem; font-weight: 700; }
    .modal-backdrop { position: fixed; inset: 0; background: rgba(15,23,42,0.55); display: flex; align-items: center; justify-content: center; z-index: 200; padding: 1rem; }
    .modal-window { background: #fff; border-radius: 10px; width: 100%; max-width: 540px; box-shadow: 0 20px 50px rgba(0,0,0,0.28); overflow: hidden; }
    .modal-header { background: #003A63; color: #fff; padding: 0.9rem 1.2rem; display: flex; justify-content: space-between; align-items: center; }
    .modal-header h3 { margin: 0; font-size: 0.96rem; font-weight: 700; }
    .modal-close-btn { background: transparent; border: none; color: #fff; font-size: 1.4rem; cursor: pointer; line-height: 1; }
    .modal-body { padding: 1.2rem; }
    .km-pager-bar { display: flex; justify-content: space-between; align-items: center; padding: 0.65rem 1rem; border-top: 1px solid var(--border-subtle); background: #f8fafc; font-size: 0.78rem; color: var(--text-muted); flex-wrap: wrap; gap: 0.5rem; }
  `],
  changeDetection: ChangeDetectionStrategy.OnPush
})
export class SubPermissionsMatrixComponent implements OnInit, OnChanges {
  @Input({ required: true }) config!: ScreenMetaConfig;

  private readonly http = inject(HttpClient);
  public readonly auth = inject(AuthService);

  public readonly cargando = signal<boolean>(false);
  public readonly guardando = signal<boolean>(false);
  public readonly huboCambios = signal<boolean>(false);
  public readonly toastExito = signal<string | null>(null);
  public readonly errorMsg = signal<string | null>(null);

  public readonly matrixScope = signal<string>('collaborators');
  public readonly viewMode = signal<string>('collaborators');
  public readonly permColumns = signal<PermissionColumnMeta[]>([]);
  public readonly rows = signal<any[]>([]);
  public readonly collaborators = signal<any[]>([]);

  public filterEmail = '';
  public filterNombre = '';
  public filterDoc = '';
  public filterDepto = '';
  public filterSapUser = '';

  public readonly modalMasivoAbierto = signal<boolean>(false);
  public masivoPerms: Record<string, boolean> = {};
  public readonly modalAsignarDashAbierto = signal<boolean>(false);
  public readonly selectedDashboard = signal<any>(null);
  public readonly modalCategoriasAbierto = signal<boolean>(false);
  public readonly selectedCollaborator = signal<any>(null);
  public readonly modalRecertificarAbierto = signal<boolean>(false);
  public readonly selectedSapRow = signal<any>(null);

  public readonly planoCategories = [
    { key: 'ELECTRICO', label: 'Planos Eléctricos Media/Baja Tensión' },
    { key: 'MECANICO', label: 'Planos Mecánicos y Líneas de Envasado' },
    { key: 'LAYOUT', label: 'Layout Planta Industrial y Almacenes' },
    { key: 'HIDRAULICO', label: 'Redes Hidráulicas, Vapor y Gas' },
    { key: 'PID', label: 'Diagramas de Instrumentación P&ID' }
  ];

  public readonly paginaActual = signal<number>(1);
  public readonly pageSize = computed<number>(() => Math.max(1, this.config?.tables?.[0]?.page_size || 7));
  public readonly filteredRows = computed(() => this.rows());
  public readonly totalPaginas = computed(() => Math.max(1, Math.ceil(this.filteredRows().length / this.pageSize())));
  public readonly pagedRows = computed(() => {
    const p = Math.min(this.paginaActual(), this.totalPaginas());
    const start = (p - 1) * this.pageSize();
    return this.filteredRows().slice(start, start + this.pageSize());
  });

  async ngOnInit(): Promise<void> {
    await this.cargarMatriz();
  }

  async ngOnChanges(changes: SimpleChanges): Promise<void> {
    if (changes['config'] && !changes['config'].firstChange) {
      this.huboCambios.set(false);
      this.paginaActual.set(1);
      await this.cargarMatriz();
    }
  }

  public async cargarMatriz(): Promise<void> {
    if (!this.config || !this.auth.tieneAccesoPantalla(this.config.slug, this.config.moduleId, this.config.archetype)) {
      return;
    }
    this.cargando.set(true);
    this.errorMsg.set(null);
    try {
      const colsCfg = this.config.permissionColumns || [];
      const keysParam = colsCfg.map(c => c.key).join(',');
      const params: Record<string, string> = {
        moduleId: String(this.config.moduleId ?? 0),
        scope: this.config.permissionScope || 'collaborators',
        keys: keysParam
      };
      if (this.filterEmail.trim()) params['email'] = this.filterEmail.trim();
      if (this.filterNombre.trim()) params['nombre'] = this.filterNombre.trim();
      if (this.filterDoc.trim()) params['doc'] = this.filterDoc.trim();
      if (this.filterDepto.trim()) params['depto'] = this.filterDepto.trim();
      if (this.filterSapUser.trim()) params['sapUser'] = this.filterSapUser.trim();

      const res = await firstValueFrom(
        this.http.get<any>(`/api/v1/sub-permissions/${encodeURIComponent(this.config.slug)}`, { params })
      );
      this.matrixScope.set(res?.scope || this.config.permissionScope || 'collaborators');
      this.viewMode.set(res?.viewMode || res?.scope || 'collaborators');
      this.permColumns.set(res?.permissionColumns || colsCfg);
      this.rows.set(res?.rows || []);
      this.collaborators.set(res?.collaborators || []);
      this.huboCambios.set(false);
    } catch (err: any) {
      this.errorMsg.set(err?.error?.message || 'Error al cargar la matriz de permisos.');
    } finally {
      this.cargando.set(false);
    }
  }

  public async limpiarFiltros(): Promise<void> {
    this.filterEmail = '';
    this.filterNombre = '';
    this.filterDoc = '';
    this.filterDepto = '';
    this.filterSapUser = '';
    await this.cargarMatriz();
  }

  public togglePermisoLocal(row: any, permissionKey: string, allowed: boolean): void {
    this.huboCambios.set(true);
    this.rows.update(list =>
      list.map(r => {
        if (r.targetId !== row.targetId) return r;
        return { ...r, permissions: { ...(r.permissions || {}), [permissionKey]: allowed } };
      })
    );
  }

  public async guardarCambios(): Promise<void> {
    const items: any[] = [];
    for (const r of this.rows()) {
      for (const col of this.permColumns()) {
        items.push({
          targetId: r.targetId,
          targetName: r.targetName,
          permissionKey: col.key,
          allowed: !!r.permissions?.[col.key],
          moduleId: this.config.moduleId ?? 0,
          scope: this.matrixScope()
        });
      }
    }
    this.guardando.set(true);
    this.errorMsg.set(null);
    try {
      await firstValueFrom(
        this.http.post(`/api/v1/sub-permissions/${encodeURIComponent(this.config.slug)}/bulk`, {
          items,
          moduleId: this.config.moduleId ?? 0,
          scope: this.matrixScope()
        })
      );
      this.huboCambios.set(false);
      this.flashExito('Los cambios fueron almacenados correctamente');
      void this.auth.refreshSubPermissions();
    } catch (err: any) {
      this.errorMsg.set(err?.error?.message || 'No se pudieron almacenar los permisos en base de datos.');
    } finally {
      this.guardando.set(false);
    }
  }

  public abrirModalMasivo(): void {
    const initial: Record<string, boolean> = {};
    for (const col of this.permColumns()) {
      initial[col.key] = col.key === 'Visualizar' || col.key === 'Descargar';
    }
    this.masivoPerms = initial;
    this.modalMasivoAbierto.set(true);
  }

  public async aplicarPermisosMasivos(): Promise<void> {
    this.rows.update(list =>
      list.map(r => {
        const nextPerms = { ...(r.permissions || {}) };
        for (const col of this.permColumns()) nextPerms[col.key] = !!this.masivoPerms[col.key];
        return { ...r, permissions: nextPerms };
      })
    );
    this.modalMasivoAbierto.set(false);
    await this.guardarCambios();
  }

  public abrirModalDashboardUsers(dash: any): void {
    this.selectedDashboard.set(dash);
    this.modalAsignarDashAbierto.set(true);
  }

  public async toggleDashboardUser(dash: any, u: any, allowed: boolean): Promise<void> {
    if (!dash.assignedUsers) dash.assignedUsers = {};
    dash.assignedUsers[u.idUser] = allowed;
    try {
      await firstValueFrom(
        this.http.post(`/api/v1/sub-permissions/${encodeURIComponent(this.config.slug)}/toggle`, {
          targetId: `${dash.targetId}::USER::${u.idUser}`,
          targetName: u.name,
          permissionKey: 'Asignado',
          allowed,
          moduleId: this.config.moduleId ?? 0,
          scope: 'bi_dashboards'
        })
      );
      this.flashExito(`Dashboard "${dash.targetId}" ${allowed ? 'asignado a' : 'retirado de'} ${u.name}.`);
    } catch {}
  }

  public async habilitarTodosDashboard(dash: any): Promise<void> {
    const items = this.collaborators().map(u => {
      if (!dash.assignedUsers) dash.assignedUsers = {};
      dash.assignedUsers[u.idUser] = true;
      return {
        targetId: `${dash.targetId}::USER::${u.idUser}`,
        targetName: u.name,
        permissionKey: 'Asignado',
        allowed: true,
        moduleId: this.config.moduleId ?? 0,
        scope: 'bi_dashboards'
      };
    });
    await firstValueFrom(
      this.http.post(`/api/v1/sub-permissions/${encodeURIComponent(this.config.slug)}/bulk`, {
        items,
        moduleId: this.config.moduleId ?? 0,
        scope: 'bi_dashboards'
      })
    );
    this.flashExito(`Todos los colaboradores habilitados en "${dash.targetName}".`);
  }

  public abrirModalCategorias(colab: any): void {
    this.selectedCollaborator.set(colab);
    this.modalCategoriasAbierto.set(true);
  }

  public async togglePlanoCategoria(colab: any, catKey: string, allowed: boolean): Promise<void> {
    const cur: string[] = [...(colab.categories || [])];
    colab.categories = allowed ? Array.from(new Set([...cur, catKey])) : cur.filter(c => c !== catKey);
    await firstValueFrom(
      this.http.post(`/api/v1/sub-permissions/${encodeURIComponent(this.config.slug)}/toggle`, {
        targetId: colab.targetId,
        targetName: colab.targetName,
        permissionKey: `CAT:${catKey}`,
        allowed,
        moduleId: this.config.moduleId ?? 0,
        scope: 'collaborators'
      })
    );
    this.flashExito(`Categoría ${catKey} actualizada para ${colab.targetName}.`);
  }

  public abrirModalRecertificar(sapRow: any): void {
    this.selectedSapRow.set(sapRow);
    this.modalRecertificarAbierto.set(true);
  }

  public async confirmarRecertificacion(sapRow: any): Promise<void> {
    if (!sapRow.permissions) sapRow.permissions = {};
    sapRow.permissions['Certificado'] = true;
    sapRow.permissions['Recertificar'] = false;
    await firstValueFrom(
      this.http.post(`/api/v1/sub-permissions/${encodeURIComponent(this.config.slug)}/bulk`, {
        items: [
          { targetId: sapRow.targetId, targetName: sapRow.targetName, permissionKey: 'Certificado', allowed: true, moduleId: this.config.moduleId ?? 0, scope: 'sap_profiles' },
          { targetId: sapRow.targetId, targetName: sapRow.targetName, permissionKey: 'Recertificar', allowed: false, moduleId: this.config.moduleId ?? 0, scope: 'sap_profiles' }
        ],
        moduleId: this.config.moduleId ?? 0,
        scope: 'sap_profiles'
      })
    );
    this.modalRecertificarAbierto.set(false);
    this.flashExito(`Perfil SAP ${sapRow.perfil} (${sapRow.sapUser}) recertificado correctamente.`);
  }

  public descargarExcel(): void {
    const cols = this.permColumns();
    const header = ['IdUsuario', 'Nombre', 'Puesto', 'CorreoElectronico', ...cols.map(c => c.key)].join(',');
    const lines = this.rows().map(r => {
      const cells = [r.targetId, r.targetName, r.workPlace || r.department || r.perfil || '', r.email || r.area || r.transaccion || ''];
      for (const c of cols) cells.push(r.permissions?.[c.key] ? '1' : '0');
      return cells.map(v => `"${String(v ?? '').replace(/"/g, '""')}"`).join(',');
    });
    const csv = '\\uFEFF' + [header, ...lines].join('\\n');
    const blob = new Blob([csv], { type: 'text/csv;charset=utf-8;' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `${this.config.name}_Permisos_${new Date().toISOString().slice(0, 10)}.csv`;
    a.click();
    URL.revokeObjectURL(url);
  }

  private flashExito(msg: string): void {
    this.toastExito.set(msg);
    setTimeout(() => this.toastExito.set(null), 4000);
  }
}
""".replace("__NG_MAJOR__", ng_major),
            description="Matriz de sub-permisos 1:1 con diseño y flujo AdminGeneral (*Permisos* / GCPermisos / NCPermisos / BI / Doctos / SAP)",
            language="typescript",
        )
    )

    return files


def re_slug(raw_name: str) -> str:
    import re
    clean = re.sub(r"[^a-zA-Z0-9]", "", raw_name) or "modulo"
    return re.sub(r"(?<!^)(?=[A-Z])", "-", clean).lower().strip("-")
