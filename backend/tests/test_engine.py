import io
import json
import zipfile
from pathlib import Path
import pytest

from app.services.ai_chronos_engine import chronos_service
from app.schemas.oraculo_schemas import TransmuteRequest
from app.schemas.project_schemas import ModernizeRequest
from app.engine.project_generator import project_generator
from app.engine.universal_extractor import SourceTreeReader


def test_php_legacy_transmutation():
    code = """
    $conn = mysql_connect('localhost', 'root', '');
    $res = mysql_query('SELECT * FROM users WHERE id = ' . $_GET['id']);
    """
    req = TransmuteRequest(code=code, legacy_language="php_legacy", target_modern_stack="laravel_11_php84")
    res = chronos_service.transmute(req)

    assert res.scorecard.obsolescence_index >= 50
    assert len(res.findings) >= 1
    assert "declare(strict_types=1);" in res.transmutation.modern_code
    assert len(res.transmutation.business_logic_invariants_preserved) >= 1


def test_callback_hell_transmutation():
    code = """
    function getUser(id, callback) {
        db.query(id, function(err, res) {
            callback(err, res);
        });
    }
    """
    req = TransmuteRequest(code=code, legacy_language="node_es5", target_modern_stack="typescript_fastify")
    res = chronos_service.transmute(req)

    assert any("Callback Hell" in f.title for f in res.findings)
    assert "typescript" in res.transmutation.target_modern_stack.lower()


def test_universal_php_retail_zip_to_react_fastapi_postgres(tmp_path: Path):
    """Verifica que cualquier proyecto no-KM preserve diseño, CSS, pantallas, entidades y BD sin contaminarse con KM."""
    uploads_dir = Path(__file__).resolve().parent.parent / "data" / "uploads"
    uploads_dir.mkdir(parents=True, exist_ok=True)
    zip_name = "_pytest_tienda_retail_tmp.zip"
    zip_path = uploads_dir / zip_name

    try:
        with zipfile.ZipFile(zip_path, "w") as zf:
            zf.writestr(
                "tienda/styles/brand.css",
                ".header-bar { background-color: #7c3aed; color: #f59e0b; }\n.card-box { border-radius: 12px; }",
            )
            zf.writestr(
                "tienda/layout/header.php",
                "<title>Tienda Norte ERP</title><div class='sidebar'><a href='productos.php'>Catálogo Productos</a><a href='ventas.php'>Facturación</a></div>",
            )
            zf.writestr(
                "tienda/productos.php",
                """<?php
// Consulta legacy mysql_*
$res = mysql_query("SELECT Sku, Nombre, Precio FROM Productos");
?>
<h1>Catálogo de Productos</h1>
<div class="card"><h3>Resumen Inventario</h3><p>Stock activo en bodega</p></div>
<form>
  <label for="sku">Código SKU</label>
  <input id="sku" name="sku" type="text" />
  <label for="categoria">Categoría</label>
  <select id="categoria" name="categoria">
    <option value="A">Abarrotes</option>
    <option value="L">Lácteos</option>
  </select>
</form>
<table>
  <thead><tr><th>SKU</th><th>Nombre</th><th>Precio</th></tr></thead>
</table>
<div class="modal"><input id="stockMinimo" name="stockMinimo" type="number" /></div>
""",
            )
            zf.writestr(
                "tienda/ventas.php",
                """<h1>Punto de Venta</h1>
<button>Cobrar Ticket</button>
<a href="productos.php">Ir a Productos</a>""",
            )
            zf.writestr(
                "tienda/database/schema.sql",
                """CREATE TABLE Productos (
    Id INT PRIMARY KEY,
    Sku VARCHAR(40) NOT NULL,
    Nombre VARCHAR(150) NOT NULL,
    Precio DECIMAL(18,2) NOT NULL
);
CREATE TABLE Facturas (
    Id INT PRIMARY KEY,
    Folio VARCHAR(50) NOT NULL,
    Total DECIMAL(18,2) NOT NULL
);""",
            )

        insp = project_generator.inspect_zip_file(str(zip_path), zip_name)
        assert "PHP" in insp.legacy_stack

        proj = project_generator.generate_project(
            ModernizeRequest(
                name="Tienda Norte ERP",
                legacy_stack="php_legacy",
                target_stack="react_19_vite",
                frontend_stack="react_19_vite",
                backend_stack="fastapi_pydantic2",
                database_stack="postgres_17",
                architecture_mode="fullstack",
                zip_filename=zip_name,
            )
        )
        paths = {f.path: f.content for f in proj.files}

        # Verificar cero contaminación de Knowledge Management
        joined_paths = "\n".join(paths.keys())
        assert "index-mi-s-y-m" not in joined_paths
        assert "red-colaborador" not in joined_paths
        assert "ViaticosController" not in joined_paths

        # Verificar Frontend React 19 con pantallas y CSS reales preservados
        assert "frontend/src/pages/ProductosPage.tsx" in paths
        assert "frontend/src/pages/VentasPage.tsx" in paths
        assert "#7c3aed" in paths["frontend/src/styles/legacy-theme.css"]
        assert "Catálogo Productos" in paths["frontend/src/catalog/screensCatalog.ts"]

        # Verificar Backend FastAPI con entidades reales extraídas
        assert "backend/app/main.py" in paths
        assert "backend/app/schemas/entities.py" in paths
        assert "class ProductoCreate(BaseModel):" in paths["backend/app/schemas/entities.py"]
        assert "precio: Optional[float]" in paths["backend/app/schemas/entities.py"]
        assert "/api/factura" in paths["backend/app/main.py"]

        # Verificar SQL DDL PostgreSQL con tablas reales extraídas
        assert "database/schema.sql" in paths
        assert 'CREATE TABLE IF NOT EXISTS "Productos"' in paths["database/schema.sql"]
        assert "postgres:17-alpine" in paths["docker-compose.yml"]
    finally:
        if zip_path.exists():
            zip_path.unlink()


def test_universal_vb6_zip_to_angular22_zoneless_dotnet_sqlite():
    """Verifica transmutación Angular 22 Zoneless + .NET 9 limpio + SQLite para proyecto VB6 no-KM."""
    uploads_dir = Path(__file__).resolve().parent.parent / "data" / "uploads"
    uploads_dir.mkdir(parents=True, exist_ok=True)
    zip_name = "_pytest_nomina_vb6_tmp.zip"
    zip_path = uploads_dir / zip_name

    try:
        with zipfile.ZipFile(zip_path, "w") as zf:
            zf.writestr(
                "vb6/frmEmpleados.frm",
                """Begin VB.Form frmEmpleados
   Caption = "Registro de Empleados"
   Begin VB.TextBox txtNombre
   End
   Begin VB.ComboBox cmbPuesto
   End
   Begin VB.CommandButton cmdGuardar
   End
   Begin MSFlexGridLib.MSFlexGrid grdLista
   End
End""",
            )
            zf.writestr(
                "vb6/sql/nomina.sql",
                """CREATE TABLE Empleados (
    Id INT PRIMARY KEY,
    NombreCompleto VARCHAR(120),
    SalarioBase DECIMAL(18,2)
);""",
            )

        proj = project_generator.generate_project(
            ModernizeRequest(
                name="Sistema Nomina Desktop",
                legacy_stack="vb6_legacy",
                target_stack="angular_22_signals",
                frontend_stack="angular_22_signals",
                backend_stack="dotnet_9_clean_arch",
                database_stack="sqlite_3",
                architecture_mode="fullstack",
                zip_filename=zip_name,
            )
        )
        paths = {f.path: f.content for f in proj.files}

        pkg = json.loads(paths["frontend/package.json"])
        assert pkg["dependencies"]["@angular/core"] == "^22.3.0"
        assert "zone.js" not in pkg["dependencies"]
        assert "provideZonelessChangeDetection" in paths["frontend/src/app/app.config.ts"]
        assert "index-mi-s-y-m" not in paths["frontend/src/app/app.routes.ts"]
        assert "public readonly isAuthenticated = signal<boolean>(true || !!this.loadStoredToken());" in paths["frontend/src/app/core/auth.service.ts"]
        assert "__OPEN_AUTH__" not in paths["frontend/src/app/core/auth.service.ts"]
        assert "frontend/src/app/features/frm-empleados/frm-empleados.component.ts" in paths

        # Backend .NET 9 limpio sin entidades de KM
        assert "backend/Domain/Entities/Empleado.cs" in paths
        assert "SalarioBase" in paths["backend/Domain/Entities/Empleado.cs"]
        assert "backend/Domain/Entities/CoreEntities.cs" not in paths
        assert "Microsoft.EntityFrameworkCore.Sqlite" in paths["backend/SistemaNominaDesktop.Api.csproj"]
        assert "CREATE TABLE IF NOT EXISTS Empleados" in paths["database/schema.sql"]
    finally:
        if zip_path.exists():
            zip_path.unlink()


def test_universal_vue35_go124_mysql84_snippet():
    """Verifica generación Vue 3.5 + Go 1.24 + MySQL 8.4 desde código directo con tablas SQL."""
    raw_sql_and_html = """
    <form>
      <label for="cliente">Cliente Corporativo</label>
      <input id="cliente" name="cliente" type="text" />
      <label for="monto">Monto Total</label>
      <input id="monto" name="monto" type="number" />
    </form>
    <table><thead><tr><th>Folio</th><th>Cliente</th><th>Monto</th></tr></thead></table>
    <script>
      // CREATE TABLE OrdenesCompra (Id INT PRIMARY KEY, Folio VARCHAR(40), Cliente VARCHAR(120), Monto DECIMAL(18,2));
    </script>
    """
    proj = project_generator.generate_project(
        ModernizeRequest(
            name="Portal Ordenes Industrial",
            legacy_stack="angularjs_1x",
            target_stack="vue_35_nuxt3",
            frontend_stack="vue_35_nuxt3",
            backend_stack="go_124_fiber",
            database_stack="mysql_84",
            architecture_mode="fullstack",
            source_type="code",
            legacy_code=raw_sql_and_html,
        )
    )
    paths = {f.path: f.content for f in proj.files}
    assert "frontend/src/App.vue" in paths
    assert "frontend/src/components/DynamicScreenView.vue" in paths
    assert "backend/go.mod" in paths
    assert "backend/cmd/server/main.go" in paths
    assert "CREATE TABLE IF NOT EXISTS" in paths["database/schema.sql"]
    assert "mysql:8.4" in paths["docker-compose.yml"]


def test_knowledge_management_flagship_parity_preserved():
    """Garantiza que Knowledge Management conserve el comportamiento insignia intacto cuando se detecta el repo KM."""
    uploads_dir = Path(__file__).resolve().parent.parent / "data" / "uploads"
    uploads_dir.mkdir(parents=True, exist_ok=True)
    zip_name = "_pytest_km_parity_mock.zip"
    zip_path = uploads_dir / zip_name

    try:
        with zipfile.ZipFile(zip_path, "w") as zf:
            zf.writestr("Give/IndexMiSYM.aspx", "<asp:Label ID='lblHola' runat='server' Text='Portal' />")
            zf.writestr("Give/SYMPediaC.aspx", "<asp:Label ID='lblSym' runat='server' Text='SYMPedia' />")
            zf.writestr("Give/REDColaborador.aspx", "<asp:Label ID='lblRed' runat='server' Text='RED' />")
            zf.writestr(
                "Give/AdminGeneral.aspx.cs",
                'switch(x) { case "chkAdministracion": return "0"; case "chkViaticos": return "19"; }',
            )

        proj = project_generator.generate_project(
            ModernizeRequest(
                name="Knowledge Management",
                legacy_stack="aspnet_webforms",
                target_stack="angular_22_signals",
                frontend_stack="angular_22_signals",
                backend_stack="dotnet_9_clean_arch",
                database_stack="mssql_2022",
                architecture_mode="fullstack",
                zip_filename=zip_name,
            )
        )
        paths = {f.path: f.content for f in proj.files}
        assert "frontend/src/app/features/index-mi-s-y-m/index-mi-s-y-m.component.ts" in paths
        assert "frontend/src/app/features/admin-general/admin-general.component.ts" in paths
        assert "backend/Give.Api.csproj" in paths
        assert "public class Viatico" in paths["backend/Domain/Entities/CoreEntities.cs"]
        assert "database/KM_Database_Schema.sql" in paths
    finally:
        if zip_path.exists():
            zip_path.unlink()


def test_upload_cache_dir_resolution_and_unbiased_php_detection():
    """Verifica que los ZIP guardados en app/data/uploads por /upload-zip se encuentren al modernizar y no sufran sesgo WebForms."""
    app_uploads = Path(__file__).resolve().parent.parent / "app" / "data" / "uploads"
    app_uploads.mkdir(parents=True, exist_ok=True)
    zip_name = "_pytest_app_cache_php.zip"
    zip_path = app_uploads / zip_name

    try:
        with zipfile.ZipFile(zip_path, "w") as zf:
            zf.writestr("src/clientes.php", "<h1>Clientes</h1><form><input name='rfc' /></form>")
            zf.writestr("src/db.sql", "CREATE TABLE Clientes (Id INT PRIMARY KEY, Rfc VARCHAR(20), Credito DECIMAL(18,2));")

        # Incluso si viene legacy_stack='aspnet_webforms' del estado por defecto UI, los archivos PHP reales deben ganar
        insp = project_generator.inspect_zip_file(str(zip_path), zip_name, legacy_stack="aspnet_webforms")
        assert "PHP" in insp.legacy_stack
        assert insp.detected_legacy_stack_id == "php_legacy"

        proj = project_generator.generate_project(
            ModernizeRequest(
                name="Clientes Portal",
                legacy_stack="php_legacy",
                target_stack="react_19_vite",
                frontend_stack="react_19_vite",
                backend_stack="fastapi_pydantic2",
                database_stack="postgres_17",
                zip_filename=zip_name,
            )
        )
        paths = {f.path: f.content for f in proj.files}
        assert "frontend/src/pages/ClientesPage.tsx" in paths
        assert "rfc: Optional[str]" in paths["backend/app/schemas/entities.py"]
        assert "credito: Optional[float]" in paths["backend/app/schemas/entities.py"]
        assert '"Rfc" VARCHAR(255)' in paths["database/schema.sql"]
        assert '"Credito" NUMERIC(18,2)' in paths["database/schema.sql"]
    finally:
        if zip_path.exists():
            zip_path.unlink()


def test_permission_submatrix_extraction_and_codegen():
    """Garantiza que pantallas *Permiso* / matrices con CheckBox se extraigan como permission_submatrix (no CRUD) y generen matriz real + backend."""
    uploads_dir = Path(__file__).resolve().parent.parent / "data" / "uploads"
    uploads_dir.mkdir(parents=True, exist_ok=True)
    zip_name = "_pytest_perm_submatrix.zip"
    zip_path = uploads_dir / zip_name

    viat_perm_aspx = """
    <asp:TextBox ID="tboxEmail" runat="server" />
    <asp:TextBox ID="tboxNombre" runat="server" />
    <asp:GridView ID="gvColaboradores" runat="server">
      <Columns>
        <asp:BoundField DataField="Nombre" HeaderText="Colaborador" />
        <asp:TemplateField HeaderText="Solicitar Viáticos">
          <ItemTemplate><asp:CheckBox ID="chkSolicitarViaticos" runat="server" Checked='<%# Eval("SolicitarViaticos") %>' /></ItemTemplate>
        </asp:TemplateField>
      </Columns>
    </asp:GridView>
    """
    anul_perm_aspx = """
    <asp:GridView ID="gvColaboradores" runat="server">
      <Columns>
        <asp:BoundField DataField="Nombre" HeaderText="Colaborador" />
        <asp:TemplateField HeaderText="Solicitar Anulación">
          <ItemTemplate><asp:CheckBox ID="chkSolicitarAnulacion" runat="server" Checked='<%# Eval("SolicitarAnulacion") %>' /></ItemTemplate>
        </asp:TemplateField>
        <asp:TemplateField HeaderText="Procesar Anulación">
          <ItemTemplate><asp:CheckBox ID="chkProcesarAnulacion" runat="server" Checked='<%# Eval("ProcesarAnulacion") %>' /></ItemTemplate>
        </asp:TemplateField>
      </Columns>
    </asp:GridView>
    """
    doctos_det_aspx = """
    <asp:GridView ID="gvPermisos" runat="server">
      <Columns>
        <asp:BoundField DataField="Nombre" HeaderText="Colaborador" />
        <asp:TemplateField HeaderText="Visualizar"><ItemTemplate><asp:CheckBox ID="chkVisualizar" runat="server" /></ItemTemplate></asp:TemplateField>
        <asp:TemplateField HeaderText="Descargar"><ItemTemplate><asp:CheckBox ID="chkDescargar" runat="server" /></ItemTemplate></asp:TemplateField>
        <asp:TemplateField HeaderText="Editar"><ItemTemplate><asp:CheckBox ID="chkEditar" runat="server" /></ItemTemplate></asp:TemplateField>
        <asp:TemplateField HeaderText="Eliminar"><ItemTemplate><asp:CheckBox ID="chkEliminar" runat="server" /></ItemTemplate></asp:TemplateField>
      </Columns>
    </asp:GridView>
    """

    try:
        with zipfile.ZipFile(zip_path, "w") as zf:
            zf.writestr("Give/ViaticosPermisos.aspx", viat_perm_aspx)
            zf.writestr("Give/AnulacionesFacturasPermisos.aspx", anul_perm_aspx)
            zf.writestr("Give/DoctosGestionPermisosDet.aspx", doctos_det_aspx)
            zf.writestr("Give/BIDashboardsPermisos.aspx", "<asp:GridView ID='gvDashboards' runat='server'><Columns><asp:BoundField DataField='Nombre' HeaderText='Dashboard' /></Columns></asp:GridView>")
            zf.writestr("Give/AdminGeneral.aspx.cs", 'switch(x) { case "chkAdministracion": return "0"; case "chkViaticos": return "19"; }')

        proj = project_generator.generate_project(
            ModernizeRequest(
                name="Knowledge Management",
                legacy_stack="aspnet_webforms",
                target_stack="angular_22_signals",
                frontend_stack="angular_22_signals",
                backend_stack="dotnet_9_clean_arch",
                database_stack="mssql_2022",
                zip_filename=zip_name,
            )
        )
        paths = {f.path: f.content for f in proj.files}

        assert "frontend/src/app/shared/sub-permissions-matrix.component.ts" in paths
        assert "backend/Controllers/SubPermissionsController.cs" in paths
        assert "public class ScreenSubPermission" in paths["backend/Domain/Entities/UserModule.cs"]
        assert "ScreenSubPermissions" in paths["database/KM_Database_Schema.sql"]
        assert "LoadUserSubPermisosAsync" in paths["backend/Controllers/AuthController.cs"]
        assert "tieneSubPermiso" in paths["frontend/src/app/core/auth.service.ts"]

        viat_comp = paths["frontend/src/app/features/viaticos-permisos/viaticos-permisos.component.ts"]
        assert "app-sub-permissions-matrix" in viat_comp
        assert '"archetype": "permission_submatrix"' in viat_comp
        assert "SolicitarViaticos" in viat_comp

        anul_comp = paths["frontend/src/app/features/anulaciones-facturas-permisos/anulaciones-facturas-permisos.component.ts"]
        assert "app-sub-permissions-matrix" in anul_comp
        assert "SolicitarAnulacion" in anul_comp
        assert "ProcesarAnulacion" in anul_comp

        det_comp = paths["frontend/src/app/features/doctos-gestion-permisos-det/doctos-gestion-permisos-det.component.ts"]
        assert "app-sub-permissions-matrix" in det_comp
        assert '"permissionScope": "documents"' in det_comp

        bi_comp = paths["frontend/src/app/features/b-i-dashboards-permisos/b-i-dashboards-permisos.component.ts"]
        assert "app-sub-permissions-matrix" in bi_comp
        assert '"permissionScope": "bi_dashboards"' in bi_comp

        # Verificar también proyecto universal no-KM con tabla de permisos HTML -> React/FastAPI
        uni_zip = uploads_dir / "_pytest_uni_perm.zip"
        with zipfile.ZipFile(uni_zip, "w") as uzf:
            uzf.writestr(
                "views/usuarios_permisos.html",
                "<h1>Permisos de Módulo</h1><table><thead><tr><th>Usuario</th><th>Visualizar</th><th>Aprobar</th></tr></thead><tbody><tr><td>Ana</td><td><input type='checkbox' name='visualizar' /></td><td><input type='checkbox' name='aprobar' /></td></tr></tbody></table>",
            )
        uni_proj = project_generator.generate_project(
            ModernizeRequest(
                name="ERP Universal Permisos",
                legacy_stack="html5_css3_js",
                frontend_stack="react_19_vite",
                backend_stack="fastapi_pydantic2",
                database_stack="postgres_17",
                zip_filename="_pytest_uni_perm.zip",
            )
        )
        uni_paths = {f.path: f.content for f in uni_proj.files}
        assert "permission_submatrix" in uni_paths["frontend/src/catalog/screensCatalog.ts"]
        assert "/api/v1/sub-permissions/" in uni_paths["backend/app/main.py"]
        assert "Matriz Interactiva de Sub-Permisos" in uni_paths["frontend/src/components/DynamicScreenView.tsx"]
        if uni_zip.exists():
            uni_zip.unlink()
    finally:
        if zip_path.exists():
            zip_path.unlink()


def test_real_km_zip_all_23_permission_screens_if_present():
    """Si Knowledge Management.zip existe localmente, verifica que LAS 23 pantallas *Permiso* se clasifiquen como permission_submatrix."""
    km_zip = Path(__file__).resolve().parent.parent / "data" / "uploads" / "Knowledge Management.zip"
    if not km_zip.exists():
        return

    from app.engine.legacy_deep_extractor import extract_full_zip_blueprint

    bp = extract_full_zip_blueprint("Knowledge Management", "Knowledge Management.zip")
    perm_screens = [s for s in bp["screens"] if "permiso" in s["name"].lower() and s["name"].lower() != "admingeneral"]
    assert len(perm_screens) == 23
    by_name = {s["name"]: s for s in perm_screens}
    for ps in perm_screens:
        assert ps["archetype"] == "permission_submatrix", f"{ps['name']} quedó como {ps['archetype']}"
        assert len(ps.get("permission_columns", [])) >= 1, f"{ps['name']} sin permission_columns"
    assert any(c["key"] == "SolicitarViaticos" for c in by_name["ViaticosPermisos"]["permission_columns"])
    assert any(c["key"] == "SolicitarAnulacion" for c in by_name["AnulacionesFacturasPermisos"]["permission_columns"])
    assert any(c["key"] == "ProcesarAnulacion" for c in by_name["AnulacionesFacturasPermisos"]["permission_columns"])
    assert any(c["key"] == "VerPedidos" for c in by_name["PedidosSAPPermisos"]["permission_columns"])
    assert by_name["PLCsPermisos"]["permission_scope"] == "collaborators"
    assert [c["key"] for c in by_name["BIDashboardsPermisos"]["permission_columns"]] == ["AllUsers"]


def test_webforms_filter_cleaning_modal_isolation_and_prefix_normalization():
    from app.engine.legacy_deep_extractor import parse_rich_legacy_screen

    aspx = """
    <%@ Page Language="C#" %>
    <asp:DropDownList ID="DDList_TipoCurso" runat="server" />
    <asp:TextBox ID="TxtB_Inicial" runat="server" />
    <asp:TextBox ID="TextBox_NombreCurso" runat="server" />
    <asp:CheckBox ID="checkBoxColaboradores" runat="server" />
    <asp:CheckBox ID="chk_notificacion" runat="server" />
    <asp:TextBox ID="tboxArchivoDO" runat="server" />
    <asp:TextBox ID="hfVerArchivo" runat="server" />
    <asp:TextBox ID="Txtstate" runat="server" />
    <asp:TextBox ID="Txtadmin" runat="server" />
    <asp:TextBox ID="hdnRowId" runat="server" />
    <asp:FileUpload ID="FileUpload1" runat="server" />
    <asp:TextBox ID="TextBox1" runat="server" />
    <asp:TextBox ID="tboxDo" runat="server" />
    <asp:TextBox ID="Textvalptos" runat="server" ReadOnly="true" />
    <%-- <asp:TextBox ID="tboxFiltroComentado" runat="server" /> --%>
    <label>Codigo Postal:</label><asp:TextBox ID="TextBox2" runat="server" />
    <asp:FileUpload ID="fuImportarMasivo" runat="server" />
    <asp:Button ID="btnNuevoRegistro" Text="Nuevo Registro" runat="server" />
    <asp:Button ID="ButtonBuscar" Text="ButtonBuscar" runat="server" />
    <asp:ImageButton ID="ImageButtonRetroceder" runat="server" />
    <asp:LinkButton ID="LinkButtonPresupuestos" runat="server" />
    <ajaxToolkit:ModalPopupExtender ID="mpeAgregar" TargetControlID="btnNuevoRegistro" PopupControlID="pnAgregar" CancelControlID="btnCancelarModal" runat="server" />
    <asp:Panel ID="pnAgregar" Style="display:none" runat="server">
        <asp:Panel ID="pnInner" runat="server">
            <asp:DropDownList ID="cboxJefeDirecto" runat="server" />
            <asp:TextBox ID="tboxDescripcionAdicionalPuesto" runat="server" />
            <asp:FileUpload ID="fuArchivoDO" style="display:none" runat="server" />
        </asp:Panel>
        <asp:Button ID="btnAgregarComTrans" Text="Agregar Com Trans" runat="server" />
        <asp:Button ID="btnCancelarModal" Text="Cancelar" runat="server" />
    </asp:Panel>
    <asp:GridView ID="gvDatos" runat="server">
        <Columns><asp:BoundField DataField="Nombre" HeaderText="Nombre" /></Columns>
    </asp:GridView>
    """
    parsed = parse_rich_legacy_screen("GestionCursosTest", aspx)
    main_names = [f["name"] for f in parsed["fields"]]
    main_labels = [f["label"] for f in parsed["fields"]]
    modal_names = [f["name"] for f in parsed["modal_fields"]]
    btn_ids = [b["id"] for b in parsed["buttons"]]

    assert main_labels == [
        "Tipo Curso",
        "Inicial",
        "Nombre Curso",
        "Colaboradores",
        "Notificacion",
        "Archivo DO",
        "Codigo Postal",
    ]
    assert "codigoPostal" in main_names
    assert all(f["type"] != "file" for f in parsed["fields"])
    for junk in ("hfVerArchivo", "txtstate", "txtadmin", "hdnRowId", "fileUpload1", "textBox1", "do", "jefeDirecto", "descripcionAdicionalPuesto", "textvalptos", "filtroComentado"):
        assert junk not in main_names
    assert "jefeDirecto" in modal_names
    assert "descripcionAdicionalPuesto" in modal_names
    assert "archivoDO" in modal_names
    assert "importarMasivo" in modal_names
    assert "btnNuevoRegistro" in btn_ids
    assert "btnAgregarComTrans" not in btn_ids
    assert "btnCancelarModal" not in btn_ids
    assert "ImageButtonRetroceder" not in btn_ids
    btn_labels = {b["id"]: b["label"] for b in parsed["buttons"]}
    assert btn_labels["ButtonBuscar"] == "Buscar"
    assert btn_labels["LinkButtonPresupuestos"] == "Presupuestos"


def test_universal_extractor_balanced_modals_and_clean_filters():
    from app.engine.universal_extractor import _parse_markup_or_component_screen

    html = """
    <html><body>
      <div class="modal fade" id="editModal">
        <div class="modal-dialog">
          <div class="modal-content">
            <input id="txtModalUsuario" />
            <button type="submit">Guardar</button>
          </div>
        </div>
      </div>
      <select id="ddlDepartamento"></select>
      <input type="file" id="fuComprobante" />
      <input id="txtstate" class="form-control" style="display:none" />
      <input id="txtTailwind" class="form-control overflow-hidden" />
      <table><tr><th>Nombre</th></tr><tr><td>Ana</td></tr></table>
    </body></html>
    """
    parsed = _parse_markup_or_component_screen("views/usuarios.html", html, "", set(), "#003667")
    main_names = [f["name"] for f in parsed["fields"]]
    main_labels = [f["label"] for f in parsed["fields"]]
    modal_names = [f["name"] for f in parsed["modal_fields"]]
    btn_labels = [b["label"] for b in parsed["buttons"]]

    assert main_names == ["departamento", "tailwind"]
    assert main_labels == ["Departamento", "Tailwind"]
    assert "modalUsuario" in modal_names
    assert "comprobante" in modal_names
    assert "txtstate" not in main_names and "txtstate" not in modal_names
    assert "Guardar" not in btn_labels


def test_km_zip_zero_disposable_or_garbled_filters():
    from app.engine.legacy_deep_extractor import extract_full_zip_blueprint

    km_zip = Path(__file__).resolve().parents[1] / "data" / "uploads" / "Knowledge Management.zip"
    if not km_zip.exists():
        pytest.skip("Knowledge Management.zip no presente en el entorno")

    bp = extract_full_zip_blueprint(str(km_zip), "Knowledge Management")
    by_name = {s["name"]: s for s in bp["screens"]}

    bad_prefixes = ("Drop Down List", "Text Box", "check Box", "ist_", "B_ ", "File Upload")
    for scr in bp["screens"]:
        has_tbl = bool(scr.get("tables"))
        for f in scr.get("fields", []):
            if has_tbl:
                assert f.get("type") != "file", f"Filtro file fugado en {scr['name']}: {f}"
            assert not any(p in f["label"] for p in bad_prefixes), f"Label sucio en {scr['name']}: {f}"
            assert not f["label"].startswith("_"), f"Guion bajo inicial en {scr['name']}: {f}"
            assert f["label"].lower() not in {"do", "txtstate", "txtadmin", "hfverarchivo", "textvalptos"}, f"Campo tecnico en {scr['name']}: {f}"
        for b in scr.get("buttons", []):
            assert not b["label"].lower().startswith(("button ", "link button ", "image button ")), f"Boton con prefijo crudo en {scr['name']}: {b}"

    if "TuUniversidadPerfil" in by_name:
        tu_labels = [f["label"] for f in by_name["TuUniversidadPerfil"]["fields"]]
        assert len(tu_labels) == len(set(l.lower() for l in tu_labels))
        assert "Textvalptos" not in tu_labels
    if "GestionCursosDamian" in by_name:
        gd_btns = {b["label"] for b in by_name["GestionCursosDamian"]["buttons"]}
        assert "Buscar" in gd_btns
        assert "Button Buscar" not in gd_btns
    if "ViaticosSolicitudes" in by_name:
        v_names = {f["name"] for f in by_name["ViaticosSolicitudes"]["fields"]}
        assert "jefeDirecto" not in v_names
        assert "descripcionAdicionalPuesto" not in v_names
    if "BriefComunicacion" in by_name:
        b_names = {f["name"] for f in by_name["BriefComunicacion"]["fields"]}
        b_btns = {b["action"] for b in by_name["BriefComunicacion"]["buttons"]}
        assert "tipoDiseñoBriefComuni" not in b_names
        assert "agregarcomtrans" not in b_btns
    if "GestionCursosDamian" in by_name:
        g_labels = {f["label"] for f in by_name["GestionCursosDamian"]["fields"]}
        assert "Tipo Curso" in g_labels
        assert "Nombre Curso" in g_labels


def test_enterprise_security_connectors_workspaces_and_viewers():
    """Verifica endurecimiento Enterprise: PBKDF2, Auth JWT en controladores, Swashbuckle 7.x, conectores SAP/SMTP/SAT, persistencia Workspaces y visores reales."""
    uploads_dir = Path(__file__).resolve().parent.parent / "data" / "uploads"
    uploads_dir.mkdir(parents=True, exist_ok=True)
    zip_name = "_pytest_enterprise_hardening.zip"
    zip_path = uploads_dir / zip_name

    try:
        with zipfile.ZipFile(zip_path, "w") as zf:
            zf.writestr("Give/IndexMiSYM.aspx", "<asp:Label ID='lblPortal' runat='server' Text='Portal' />")
            zf.writestr("Give/AdminGeneral.aspx.cs", 'switch(x) { case "chkAdministracion": return "0"; case "chkViaticos": return "19"; }')
            zf.writestr("Give/BIDashboard.aspx", "<asp:GridView ID='gvDash' runat='server'><Columns><asp:BoundField DataField='Nombre' HeaderText='Dashboard' /></Columns></asp:GridView>")
            zf.writestr("Give/CitasTransportistasCalendario.aspx", "<script src='FullCalendar/lib/main.js'></script><asp:GridView ID='gvCitas' runat='server'><Columns><asp:BoundField DataField='Folio' HeaderText='Folio' /></Columns></asp:GridView>")
            zf.writestr(
                "Give/ViaticosSolicitudes.aspx",
                """<%@ Page Language="C#" %>
                <asp:TextBox ID="txtConcepto" runat="server" />
                <asp:RequiredFieldValidator ID="rfvConcepto" ControlToValidate="txtConcepto" runat="server" ErrorMessage="Requerido" />
                <asp:GridView ID="gvViaticos" runat="server" AllowPaging="True" PageSize="7" AllowSorting="True">
                  <Columns><asp:BoundField DataField="Folio" HeaderText="Folio" /></Columns>
                </asp:GridView>""",
            )

        proj = project_generator.generate_project(
            ModernizeRequest(
                name="Knowledge Management",
                legacy_stack="aspnet_webforms",
                frontend_stack="angular_22_signals",
                backend_stack="dotnet_9_clean_arch",
                database_stack="mssql_2022",
                zip_filename=zip_name,
            )
        )
        paths = {f.path: f.content for f in proj.files}

        # 1. Seguridad, dependencias y secretos
        csproj = paths["backend/Give.Api.csproj"]
        assert 'Include="Swashbuckle.AspNetCore" Version="7.3.1"' in csproj
        assert "YourStrong@Passw0rd" not in paths["backend/appsettings.json"]
        assert "YourStrong@Passw0rd" not in paths["docker-compose.yml"]
        assert "Rfc2898DeriveBytes.Pbkdf2" in paths["backend/Controllers/AuthController.cs"]
        assert "AllowedExtensions" in paths["backend/Controllers/FilesController.cs"]
        for ctrl in [
            "backend/Controllers/ModulesController.cs",
            "backend/Controllers/FilesController.cs",
            "backend/Controllers/DomainControllers.cs",
        ]:
            assert "TryReadUserIdFromAuthHeader" in paths[ctrl], f"Falta guard JWT en {ctrl}"

        # 2. Conectores SAP SOAP/SAT/SMTP
        gw = paths["backend/Infrastructure/Integrations/EnterpriseConnectionsGateway.cs"]
        assert "InvokeSapSoapAsync" in gw
        assert "VerifyCfdiSatSoapAsync" in gw
        assert "SendSmtpNotificationAsync" in gw
        assert 'HttpPost("ejecutar-rfc/{serviceKey}")' in paths["backend/Controllers/DomainControllers.cs"]

        # 3. Persistencia Workspaces reales + Visores interactivos sin texto genérico ni passwords expuestos
        assert "/api/v1/operaciones/cursos" in paths["frontend/src/app/core/tu-universidad.service.ts"]
        assert "/api/v1/operaciones/kpis" in paths["frontend/src/app/features/index-mi-s-y-m/index-mi-s-y-m.component.ts"]
        assert "/api/v1/operaciones/proyectos" in paths["frontend/src/app/features/mi-sitio/mi-sitio.component.ts"]
        assert "/api/v1/operaciones/documentos" in paths["frontend/src/app/shared/knowledge-doc-workspace.component.ts"]
        lsv = paths["frontend/src/app/shared/legacy-screen-view.component.ts"]
        assert "mf.type === 'password' ? 'password'" in lsv
        assert "FOL-2026-001" not in lsv
        assert "Modernizado 1:1 en Angular" not in lsv
        assert "calendarioCeldas()" in lsv and "analyticsResumen()" in lsv and "exportarDiagramaSvg()" in lsv
        api_svc = paths["frontend/src/app/core/legacy-api.service.ts"]
        assert "application/vnd.ms-excel" in api_svc
        assert "lastApiError = signal<string>('')" in api_svc
        assert "return false;" in api_svc
        assert "Oráculo Chronos Engine" not in paths["frontend/src/app/app.component.html"]

        # 4. Auditoría, Rate Limit, Paginación, Nginx 25MB, xUnit y Compose JWT
        assert "public class AuditLog" in paths["backend/Domain/Entities/CoreEntities.cs"]
        assert "Demasiados intentos fallidos" in paths["backend/Controllers/AuthController.cs"]
        assert "HasModulePermissionAsync" in paths["backend/Controllers/ModulesController.cs"]
        assert "X-Total-Count" in paths["backend/Controllers/ModulesController.cs"]
        assert 'HttpGet("audit-logs")' in paths["backend/Controllers/DomainControllers.cs"]
        assert 'HttpPost("notificaciones/ejecutar")' in paths["backend/Controllers/DomainControllers.cs"]
        assert "JWT_SIGNING_KEY=${JWT_SIGNING_KEY" in paths["docker-compose.yml"]
        assert "USER $APP_UID" in paths["backend/Dockerfile"]
        assert "client_max_body_size 25m;" in paths["frontend/nginx.conf"]
        assert "expires -1;" in paths["frontend/nginx.conf"]
        assert "try_files $uri =404;" in paths["frontend/nginx.conf"]
        assert "withNavigationErrorHandler" in paths["frontend/src/app/app.config.ts"]
        assert "limpiarFiltros()" in paths["frontend/src/app/features/admin-general/admin-general.component.ts"]
        assert "_isSample" in lsv
        assert "dotnet test tests/Give.Api.Tests/Give.Api.Tests.csproj" in paths[".github/workflows/ci-cd-strangler-fig.yml"]
        assert "tests/Give.Api.Tests/EnterpriseSecurityTests.cs" in paths

        # 5. Reglas de negocio originales: CompetenciasUsuarios, Consola Admin discreta, PageSize exacto, AllowSorting y RequiredFieldValidator
        assert "public class CompetenciaUsuario" in paths["backend/Domain/Entities/CoreEntities.cs"]
        assert 'HttpGet("competencias")' in paths["backend/Controllers/DomainControllers.cs"]
        assert "/api/v1/operaciones/competencias" in paths["frontend/src/app/app.component.ts"]
        assert "seleccionarTabConsola" in paths["frontend/src/app/features/modulo-administrador/modulo-administrador.component.ts"]
        assert "pageSize = 7" in paths["frontend/src/app/features/admin-general/admin-general.component.ts"]
        assert "pageSizeActivo()" in lsv and "ordenarPor(" in lsv
        viat_sol = paths["frontend/src/app/features/viaticos-solicitudes/viaticos-solicitudes.component.ts"]
        assert '"page_size": 7' in viat_sol
        assert '"allow_sorting": true' in viat_sol
        assert '"required": true' in viat_sol
    finally:
        if zip_path.exists():
            zip_path.unlink()


def test_universal_page_size_sorting_and_required_parity():
    """Verifica que proyectos universales (React 19 y Vue 3.5) preserven PageSize, ordenamiento y campos obligatorios."""
    uploads_dir = Path(__file__).resolve().parent.parent / "data" / "uploads"
    uploads_dir.mkdir(parents=True, exist_ok=True)
    zip_name = "_pytest_universal_rules.zip"
    zip_path = uploads_dir / zip_name

    try:
        with zipfile.ZipFile(zip_path, "w") as zf:
            zf.writestr(
                "views/ordenes.html",
                """<h1>Órdenes de Compra</h1>
                <form><input name="folio" placeholder="Folio" required /></form>
                <table id="tblOrdenes" data-page-length="7" data-sortable="true">
                  <thead><tr><th>Folio</th><th>Proveedor</th></tr></thead>
                  <tbody><tr><td>OC-101</td><td>Aceros SA</td></tr></tbody>
                </table>""",
            )

        react_proj = project_generator.generate_project(
            ModernizeRequest(
                name="ERP Universal Reglas",
                legacy_stack="html5_css3_js",
                frontend_stack="react_19_vite",
                backend_stack="fastapi_pydantic2",
                database_stack="postgres_17",
                zip_filename=zip_name,
            )
        )
        r_paths = {f.path: f.content for f in react_proj.files}
        r_catalog = r_paths["frontend/src/catalog/screensCatalog.ts"]
        assert '"page_size": 7' in r_catalog
        assert '"allow_sorting": true' in r_catalog
        assert '"required": true' in r_catalog
        assert "pagedMasterRows" in r_paths["frontend/src/components/DynamicScreenView.tsx"]

        vue_proj = project_generator.generate_project(
            ModernizeRequest(
                name="ERP Universal Reglas Vue",
                legacy_stack="html5_css3_js",
                frontend_stack="vue_35_composition",
                backend_stack="fastapi_pydantic2",
                database_stack="postgres_17",
                zip_filename=zip_name,
            )
        )
        v_paths = {f.path: f.content for f in vue_proj.files}
        assert '"page_size": 7' in v_paths["frontend/src/catalog/screensCatalog.ts"]
        assert "pagedRowsOf(tbl)" in v_paths["frontend/src/components/DynamicScreenView.vue"]
    finally:
        if zip_path.exists():
            zip_path.unlink()


def test_studio_sqlite_persistence_auth_ai_settings_and_github_dry_run(tmp_path, monkeypatch):
    """Verifica seguridad end-to-end: JWT obligatorio, aislamiento de proyectos, cifrado Fernet, PIN 2FA, diffs reales, Git error y dry-run."""
    from fastapi.testclient import TestClient
    from app.main import app
    from app.api.deps import auth_rate_limiter
    from app.db.studio_store import studio_store, verify_jwt_token

    monkeypatch.setenv("ORACULO_DB_PATH", str(tmp_path / "test_oraculo_studio.db"))
    monkeypatch.setenv("ORACULO_JWT_SECRET", "pytest-super-secret-jwt-key-32bytes!!")
    auth_rate_limiter.reset()
    studio_store._initialized_path = None
    studio_store.ensure_initialized()

    client = TestClient(app)

    # 0. Peticiones sin JWT deben rechazarse con 401
    assert client.get("/api/projects/").status_code == 401
    assert client.get("/api/auth/accounts").status_code == 401
    assert client.get("/api/auth/ai-settings").status_code == 401

    # 1. Bootstrap inicial de administrador cuando aún no hay contraseñas
    bs = client.get("/api/auth/bootstrap-status").json()
    assert bs["needs_initial_setup"] is True

    boot = client.post(
        "/api/auth/bootstrap-admin",
        json={"email": "director@softwaretech.io", "password": "DirectorStrong2026!"},
    )
    assert boot.status_code == 200
    admin_tok = boot.json()["access_token"]
    admin_headers = {"Authorization": f"Bearer {admin_tok}"}
    assert client.get("/api/auth/bootstrap-status").json()["needs_initial_setup"] is False

    # 2. Registro PBKDF2 de usuario estándar + no sobreescribir existente (409) + no auto-registro en /login (401)
    reg = client.post(
        "/api/auth/register",
        json={
            "name": "QA Architect",
            "email": "qa@oraculo.local",
            "organization": "Software Technologies QA",
            "password": "StrongPassword2026!",
        },
    )
    assert reg.status_code == 200
    tok = reg.json()["access_token"]
    qa_headers = {"Authorization": f"Bearer {tok}"}
    decoded = verify_jwt_token(tok)
    assert decoded and decoded["email"] == "qa@oraculo.local"

    dup_reg = client.post(
        "/api/auth/register",
        json={"name": "Attacker", "email": "qa@oraculo.local", "password": "AnotherPassword2026!"},
    )
    assert dup_reg.status_code == 409

    unknown_login = client.post("/api/auth/login", json={"email": "nobody@oraculo.local", "password": "AnyPassword123"})
    assert unknown_login.status_code == 401

    bad_login = client.post("/api/auth/login", json={"email": "qa@oraculo.local", "password": "WrongPassword"})
    assert bad_login.status_code == 401

    ok_login = client.post("/api/auth/login", json={"email": "qa@oraculo.local", "password": "StrongPassword2026!"})
    assert ok_login.status_code == 200

    # Usuario estándar NO puede modificar /ai-settings de admin (403)
    assert client.get("/api/auth/ai-settings", headers=qa_headers).status_code == 403
    assert client.put("/api/auth/ai-settings", headers=qa_headers, json={"provider": "deterministic"}).status_code == 403

    # Admin guarda API key cifrada en SQLite con Fernet (no texto plano) y puede limpiarla
    ai_put = client.put(
        "/api/auth/ai-settings",
        headers=admin_headers,
        json={"provider": "deterministic", "model": "gemini-2.5-flash", "gemini_api_key": "AIzaTestFakeKey1234567890"},
    )
    assert ai_put.status_code == 200
    ai_pub = ai_put.json()
    assert ai_pub["has_gemini_key"] is True
    assert "1234567890" not in ai_pub["gemini_key_masked"]

    import sqlite3
    with sqlite3.connect(str(tmp_path / "test_oraculo_studio.db")) as conn:
        raw_stored = conn.execute("SELECT gemini_api_key FROM ai_settings WHERE id = 1").fetchone()[0]
    assert raw_stored.startswith("enc:v1:")
    assert "AIzaTestFakeKey1234567890" not in raw_stored

    ai_test = client.post("/api/auth/ai-settings/test", headers=admin_headers)
    assert ai_test.status_code == 200
    assert ai_test.json()["ok"] is True

    # 3. PIN 2FA: cuando está configurado, protege acciones sensibles (download / modernize / delete)
    pin_res = client.post("/api/auth/pin", headers=qa_headers, json={"pin": "4920"})
    assert pin_res.status_code == 200

    mod_no_pin = client.post(
        "/api/projects/modernize",
        headers=qa_headers,
        json={"name": "QA Billing", "legacy_stack": "php_legacy", "target_stack": "laravel_12_php84"},
    )
    assert mod_no_pin.status_code == 403

    pin_ver = client.post("/api/auth/pin/verify", headers=qa_headers, json={"pin": "4920"})
    assert pin_ver.status_code == 200
    pin_tok = pin_ver.json()["pin_token"]
    qa_pin_headers = {**qa_headers, "X-Pin-Token": pin_tok}

    mod_ok = client.post(
        "/api/projects/modernize",
        headers=qa_pin_headers,
        json={"name": "QA Billing", "legacy_stack": "php_legacy", "target_stack": "laravel_12_php84"},
    )
    assert mod_ok.status_code == 201
    qa_pid = mod_ok.json()["id"]

    # Usuario QA ve su proyecto y otro usuario no-admin no puede verlo (403)
    other_reg = client.post(
        "/api/auth/register",
        json={"name": "Other User", "email": "other@oraculo.local", "password": "OtherPassword2026!"},
    )
    other_headers = {"Authorization": f"Bearer {other_reg.json()['access_token']}"}
    assert client.get(f"/api/projects/{qa_pid}", headers=other_headers).status_code == 403

    # Real diffs + download + AI transmute + GitHub dry-run
    diffs_res = client.get(f"/api/projects/{qa_pid}/diffs", headers=qa_headers)
    assert diffs_res.status_code == 200
    assert len(diffs_res.json()["diffs"]) >= 1

    dl_blocked = client.get(f"/api/projects/{qa_pid}/download.zip", headers=qa_headers)
    assert dl_blocked.status_code == 403
    dl_ok = client.get(f"/api/projects/{qa_pid}/download.zip", headers=qa_pin_headers)
    assert dl_ok.status_code == 200

    first_path = mod_ok.json()["files"][0]["path"]
    ai_file = client.post(f"/api/projects/{qa_pid}/ai-transmute-file", headers=qa_headers, json={"file_path": first_path})
    assert ai_file.status_code == 200
    assert ai_file.json()["ai_provider_used"] == "deterministic_ast"

    gh = client.post(
        f"/api/projects/{qa_pid}/github-sync",
        headers=qa_pin_headers,
        json={"github_token": "mock_pat_token", "repository_name": "qa-repo", "is_private": True},
    )
    assert gh.status_code == 200
    assert gh.json()["mode"] == "dry_run"
    assert gh.json()["pushed_files_count"] == 0

    # Git inspect con URL inválida / inexistente debe reportar 422 honesto en vez de métricas inventadas
    bad_git = client.post(
        "/api/projects/inspect",
        headers=qa_headers,
        json={"source_type": "git", "project_name": "Private Repo", "git_url": "ftp://invalid-scheme/repo"},
    )
    assert bad_git.status_code == 422

    # Limpieza del proyecto
    del_ok = client.delete(f"/api/projects/{qa_pid}", headers=qa_pin_headers)
    assert del_ok.status_code == 200
    assert client.get(f"/api/projects/{qa_pid}", headers=qa_headers).status_code == 404

    # 4. Revocación de API key IA, validación SAT CFDI + persistencia en SQLite y Rate Limiting PIN
    ai_clr = client.put("/api/auth/ai-settings", headers=admin_headers, json={"clear_gemini_key": True})
    assert ai_clr.status_code == 200
    assert ai_clr.json()["gemini_source"] != "studio"

    bad_cfdi = client.post(
        "/api/auth/billing-request",
        headers=qa_headers,
        json={"rfc": "INVALIDO", "codigo_postal": "abc", "razon_social": "Test SA"},
    )
    assert bad_cfdi.status_code == 400

    ok_cfdi = client.post(
        "/api/auth/billing-request",
        headers=qa_headers,
        json={"rfc": "STE210415XYZ", "codigo_postal": "64000", "razon_social": "Software Technologies", "plan_id": "scaleup"},
    )
    assert ok_cfdi.status_code == 200
    assert ok_cfdi.json()["request"]["rfc"] == "STE210415XYZ"

    # 6+ intentos fallidos de PIN activan HTTP 429
    auth_rate_limiter.reset()
    statuses = [
        client.post("/api/auth/pin/verify", headers=qa_headers, json={"pin": "0000"}).status_code
        for _ in range(7)
    ]
    assert 429 in statuses


def test_github_atomic_tree_push_no_45_file_cap(monkeypatch):
    """Verifica que sync_to_github empuje todos los archivos (>45) mediante GitHub Git Data API."""
    from types import SimpleNamespace
    from app.api.routes import projects as proj_routes
    from app.schemas.project_schemas import ModernizedProject, GeneratedFile

    many_files = [GeneratedFile(path=f"src/file_{i}.ts", content=f"export const x{i} = {i};") for i in range(60)]
    mock_proj = ModernizedProject(
        id="ORACULO-TEST60",
        name="Large Repo",
        slug="large-repo",
        description="60-file repo test",
        legacy_stack="node_es5",
        target_stack="typescript_fastify",
        files=many_files,
        invariants=["100% intact"],
        test_suite="pytest",
        obsolescence_score=80,
        speedup="4x",
        ram_reduction_percent=50.0,
        download_url="/api/projects/ORACULO-TEST60/download.zip",
        created_at="2026-12-11 00:00:00",
    )

    recorded_tree = []

    class FakeResp:
        def __init__(self, status_code, payload):
            self.status_code = status_code
            self._payload = payload
            self.text = json.dumps(payload)

        def json(self):
            return self._payload

    class FakeClient:
        def __init__(self, **_kwargs):
            self._blob_idx = 0

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def get(self, url):
            if url.endswith("/user"):
                return FakeResp(200, {"login": "octo"})
            if url.endswith("/repos/octo/large-repo"):
                return FakeResp(200, {"default_branch": "main"})
            if url.endswith("/git/ref/heads/main"):
                return FakeResp(200, {"object": {"sha": "base_commit_sha"}})
            if url.endswith("/git/commits/base_commit_sha"):
                return FakeResp(200, {"tree": {"sha": "base_tree_sha"}})
            return FakeResp(404, {})

        def post(self, url, json=None):
            if url.endswith("/git/blobs"):
                self._blob_idx += 1
                return FakeResp(201, {"sha": f"blob_{self._blob_idx}"})
            if url.endswith("/git/trees"):
                recorded_tree.extend(json["tree"])
                return FakeResp(201, {"sha": "new_tree_sha"})
            if url.endswith("/git/commits"):
                return FakeResp(201, {"sha": "new_commit_sha"})
            return FakeResp(400, {})

        def patch(self, url, json=None):
            return FakeResp(200, {"ref": "refs/heads/main", "object": {"sha": json["sha"]}})

    monkeypatch.setattr(proj_routes.httpx, "Client", FakeClient)
    res = proj_routes._push_project_tree_to_github(mock_proj, "ghp_real_test_token_123456", "large-repo", True)
    assert res["mode"] == "live"
    assert res["pushed_files_count"] == 60
    assert res["total_files"] == 60
    assert len(recorded_tree) == 60


def test_migrations_etl_and_secondary_backends_and_frontends_parity():
    """Verifica migraciones versionadas + ETL y paridad real en Python/Node/PHP/Java/Go/Rust + React/Blazor/Flutter/HTMX."""
    uploads_dir = Path(__file__).resolve().parent.parent / "data" / "uploads"
    uploads_dir.mkdir(parents=True, exist_ok=True)
    zip_name = "_pytest_full_parity.zip"
    zip_path = uploads_dir / zip_name

    try:
        with zipfile.ZipFile(zip_path, "w") as zf:
            zf.writestr(
                "views/facturas.html",
                """<h1>Facturas Emitidas</h1>
                <form><input name="rfc" placeholder="RFC" required /></form>
                <table id="tblFacturas" data-page-length="12" data-sortable="true">
                  <thead><tr><th>Folio</th><th>Total</th></tr></thead>
                  <tbody><tr><td>F-100</td><td>$1,200.00</td></tr></tbody>
                </table>""",
            )
            zf.writestr("models/factura.sql", "CREATE TABLE Facturas (Id INT PRIMARY KEY, Folio VARCHAR(50), Total DECIMAL(18,2));")

        # 1. React + Node + SQLite + Migrations/ETL
        r_node = project_generator.generate_project(
            ModernizeRequest(
                name="Facturacion Full Parity",
                legacy_stack="html5_css3_js",
                frontend_stack="react_19_vite",
                backend_stack="typescript_fastify",
                database_stack="sqlite_3",
                zip_filename=zip_name,
            )
        )
        rn_paths = {f.path: f.content for f in r_node.files}
        assert "export const API_BASE" in rn_paths["frontend/src/services/apiClient.ts"]
        assert "updateScreenRecord" in rn_paths["frontend/src/components/DynamicScreenView.tsx"]
        assert "deleteScreenRecord" in rn_paths["frontend/src/components/DynamicScreenView.tsx"]
        assert "DatabaseSync" in rn_paths["backend/src/db/persistence.ts"]
        assert "PUT" in rn_paths["backend/src/server.ts"] or ".put(" in rn_paths["backend/src/server.ts"]
        assert "__OraculoSchemaHistory" in rn_paths["database/migrations/001_initial_schema.sql"]
        assert "ETL" in rn_paths["database/migrations/002_etl_legacy_data_migration.sql"]
        assert "database/migrate.sh" in rn_paths and "database/migrate.ps1" in rn_paths

        # 2. Blazor + Python SQLAlchemy + Postgres
        bl_py = project_generator.generate_project(
            ModernizeRequest(
                name="Facturacion Blazor Py",
                legacy_stack="html5_css3_js",
                frontend_stack="blazor_net9",
                backend_stack="python_fastapi",
                database_stack="postgres_17",
                zip_filename=zip_name,
            )
        )
        bp_paths = {f.path: f.content for f in bl_py.files}
        assert "GetOrderedRows" in bp_paths["frontend/Components/Shared/DynamicScreenView.razor"]
        assert "PageSize" in bp_paths["frontend/Components/Shared/DynamicScreenView.razor"]
        assert "ScreenRecordORM" in bp_paths["backend/app/database.py"]
        assert "Depends(get_db)" in bp_paths["backend/app/main.py"]

        # 3. Flutter + PHP PDO + MySQL
        fl_php = project_generator.generate_project(
            ModernizeRequest(
                name="Facturacion Flutter Php",
                legacy_stack="html5_css3_js",
                frontend_stack="flutter_327",
                backend_stack="laravel_12_php84",
                database_stack="mysql_84",
                zip_filename=zip_name,
            )
        )
        fp_paths = {f.path: f.content for f in fl_php.files}
        assert "StatefulWidget" in fp_paths["frontend/lib/main.dart"]
        assert "page_size" in fp_paths["frontend/lib/main.dart"]
        assert "new PDO" in fp_paths["backend/public/index.php"]
        assert "X-Total-Count" in fp_paths["backend/public/index.php"]

        # 4. HTMX + Java Spring Boot JPA + Rust + Go
        ht_java = project_generator.generate_project(
            ModernizeRequest(
                name="Facturacion Java",
                legacy_stack="html5_css3_js",
                frontend_stack="htmx_alpine",
                backend_stack="java_spring_boot_34",
                database_stack="postgres_17",
                zip_filename=zip_name,
            )
        )
        hj_paths = {f.path: f.content for f in ht_java.files}
        assert "hydrateScreen" in hj_paths["frontend/assets/app-runtime.js"]
        assert "ScreenRecordRepository" in hj_paths["backend/src/main/java/com/oraculo/api/controller/ScreensController.java"]

        go_only = project_generator.generate_project(
            ModernizeRequest(
                name="Facturacion Go",
                legacy_stack="html5_css3_js",
                frontend_stack="none",
                backend_stack="go_124_clean",
                database_stack="sqlite_3",
                architecture_mode="backend_only",
                zip_filename=zip_name,
            )
        )
        go_paths = {f.path: f.content for f in go_only.files}
        assert 'r.PathValue("slug")' in go_paths["cmd/server/main.go"]

        rust_only = project_generator.generate_project(
            ModernizeRequest(
                name="Facturacion Rust",
                legacy_stack="html5_css3_js",
                frontend_stack="none",
                backend_stack="rust_axum",
                database_stack="sqlite_3",
                architecture_mode="backend_only",
                zip_filename=zip_name,
            )
        )
        ru_paths = {f.path: f.content for f in rust_only.files}
        assert "axum::routing::delete" in ru_paths["src/main.rs"]
    finally:
        if zip_path.exists():
            zip_path.unlink()
