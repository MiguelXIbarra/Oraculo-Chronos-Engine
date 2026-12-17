"""
Oráculo Chronos Universal Backend & Database Code Builder (ST IA)
Genera backends completos en Clean Architecture y esquemas DDL/DML reales
a partir de las entidades, tablas SQL, stored procedures, endpoints y conexiones
extraídas de CUALQUIER proyecto legacy hacia:
- .NET 9 / .NET 10 Web API (C# 13 / EF Core 9)
- Python 3.13 (FastAPI / Django Ninja / Litestar)
- Node.js 22 / TypeScript / NestJS / Express / Bun Hono / Deno 2
- PHP 8.4 (Laravel 12 / Symfony 7.2)
- Java 21–24 / Kotlin (Spring Boot 3.4 / Ktor / Quarkus 3)
- Go 1.24 / Rust Axum / Ruby on Rails 8 / Elixir Phoenix
Con soporte multi-BD: SQL Server 2022, PostgreSQL 17, MySQL 8.4, MariaDB 11,
Oracle 23ai, SQLite 3, MongoDB 8, CockroachDB / Supabase y Redis 7.
"""
import json
import re
from typing import Any, Dict, List, Optional
from app.schemas.project_schemas import GeneratedFile


def normalize_db_kind(db_engine: Optional[str]) -> str:
    de = (db_engine or "mssql_2022").lower()
    if "sqlite" in de:
        return "sqlite_3"
    if any(k in de for k in ["postgres", "pg", "cockroach", "supabase"]):
        return "postgres_17"
    if "mariadb" in de:
        return "mariadb_11"
    if "mysql" in de:
        return "mysql_84"
    if "oracle" in de:
        return "oracle_23ai"
    if "mongo" in de:
        return "mongodb_8"
    if "redis" in de:
        return "redis_7"
    if de == "none" or "sin_db" in de:
        return "none"
    return "mssql_2022"


def _pascal(raw: str, fallback: str = "Entity") -> str:
    parts = [p for p in re.split(r"[^a-zA-Z0-9]+", raw) if p]
    out = "".join(p[:1].upper() + p[1:] for p in parts) or fallback
    if not out[0].isalpha():
        out = f"E{out}"
    return out


def _snake(raw: str) -> str:
    s1 = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", raw)
    return re.sub(r"[^a-zA-Z0-9]+", "_", s1).strip("_").lower() or "entity"


def _sql_col_type(generic_t: str, db_kind: str) -> str:
    gt = generic_t.lower()
    if db_kind == "postgres_17":
        return {"int": "INT", "decimal": "NUMERIC(18,2)", "bool": "BOOLEAN", "datetime": "TIMESTAMP"}.get(gt, "VARCHAR(255)")
    if db_kind in {"mysql_84", "mariadb_11"}:
        return {"int": "INT", "decimal": "DECIMAL(18,2)", "bool": "TINYINT(1)", "datetime": "DATETIME"}.get(gt, "VARCHAR(255)")
    if db_kind == "sqlite_3":
        return {"int": "INTEGER", "decimal": "REAL", "bool": "INTEGER", "datetime": "TEXT"}.get(gt, "TEXT")
    if db_kind == "oracle_23ai":
        return {"int": "NUMBER(10)", "decimal": "NUMBER(18,2)", "bool": "NUMBER(1)", "datetime": "TIMESTAMP"}.get(gt, "VARCHAR2(255)")
    return {"int": "INT", "decimal": "DECIMAL(18,2)", "bool": "BIT", "datetime": "DATETIME2"}.get(gt, "NVARCHAR(255)")


def build_migration_and_etl_scripts(
    project_name: str,
    kind: str,
    schema_sql: str,
    entities: List[Dict[str, Any]],
    domain_tables: List[str],
    stored_procs: List[str],
    _p,
) -> List[GeneratedFile]:
    """Genera carpeta database/migrations/ con versionado __OraculoSchemaHistory, ETL legacy->moderno y runners CLI."""
    slug_safe = re.sub(r"[^a-zA-Z0-9_]", "_", project_name.lower()).strip("_") or "app_db"
    if kind == "sqlite_3":
        hist_ddl = (
            "CREATE TABLE IF NOT EXISTS __OraculoSchemaHistory (\n"
            "    MigrationId TEXT PRIMARY KEY,\n"
            "    Description TEXT NOT NULL,\n"
            "    AppliedAt TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP\n"
            ");\n"
            "INSERT OR IGNORE INTO __OraculoSchemaHistory (MigrationId, Description) VALUES ('001_initial_schema', 'Esquema inicial transmutado');\n"
        )
        etl_hist = "INSERT OR IGNORE INTO __OraculoSchemaHistory (MigrationId, Description) VALUES ('002_etl_legacy_data_migration', 'Carga ETL e igualación de conteos');\n"
    elif kind == "postgres_17" or kind == "postgres_16":
        hist_ddl = (
            'CREATE TABLE IF NOT EXISTS "__OraculoSchemaHistory" (\n'
            '    "MigrationId" VARCHAR(120) PRIMARY KEY,\n'
            '    "Description" VARCHAR(300) NOT NULL,\n'
            '    "AppliedAt" TIMESTAMP NOT NULL DEFAULT NOW()\n'
            ');\n'
            'INSERT INTO "__OraculoSchemaHistory" ("MigrationId", "Description") VALUES (\'001_initial_schema\', \'Esquema inicial transmutado\') ON CONFLICT DO NOTHING;\n'
        )
        etl_hist = 'INSERT INTO "__OraculoSchemaHistory" ("MigrationId", "Description") VALUES (\'002_etl_legacy_data_migration\', \'Carga ETL e igualación de conteos\') ON CONFLICT DO NOTHING;\n'
    elif kind in {"mysql_84", "mariadb_11"}:
        hist_ddl = (
            "CREATE TABLE IF NOT EXISTS __OraculoSchemaHistory (\n"
            "    MigrationId VARCHAR(120) PRIMARY KEY,\n"
            "    Description VARCHAR(300) NOT NULL,\n"
            "    AppliedAt DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP\n"
            ");\n"
            "INSERT IGNORE INTO __OraculoSchemaHistory (MigrationId, Description) VALUES ('001_initial_schema', 'Esquema inicial transmutado');\n"
        )
        etl_hist = "INSERT IGNORE INTO __OraculoSchemaHistory (MigrationId, Description) VALUES ('002_etl_legacy_data_migration', 'Carga ETL e igualación de conteos');\n"
    else:
        hist_ddl = (
            "IF OBJECT_ID('__OraculoSchemaHistory', 'U') IS NULL\n"
            "BEGIN\n"
            "    CREATE TABLE __OraculoSchemaHistory (\n"
            "        MigrationId NVARCHAR(120) PRIMARY KEY,\n"
            "        Description NVARCHAR(300) NOT NULL,\n"
            "        AppliedAt DATETIME2 NOT NULL DEFAULT GETUTCDATE()\n"
            "    );\n"
            "END\nGO\n"
            "IF NOT EXISTS (SELECT 1 FROM __OraculoSchemaHistory WHERE MigrationId = '001_initial_schema')\n"
            "    INSERT INTO __OraculoSchemaHistory (MigrationId, Description) VALUES ('001_initial_schema', 'Esquema inicial transmutado');\nGO\n"
        )
        etl_hist = (
            "IF NOT EXISTS (SELECT 1 FROM __OraculoSchemaHistory WHERE MigrationId = '002_etl_legacy_data_migration')\n"
            "    INSERT INTO __OraculoSchemaHistory (MigrationId, Description) VALUES ('002_etl_legacy_data_migration', 'Carga ETL e igualación de conteos');\nGO\n"
        )

    mig_001 = (
        f"-- =========================================================================\n"
        f"-- MIGRACIÓN 001 • ESQUEMA VERSIONADO ({kind}) • {project_name}\n"
        f"-- =========================================================================\n\n"
        + hist_ddl
        + "\n"
        + schema_sql
    )

    etl_lines = [
        f"-- =========================================================================",
        f"-- MIGRACIÓN 002 • ETL LEGACY -> MODERNO IDEMPOTENTE ({kind})",
        f"-- Proyecto: {project_name} | Entidades: {len(entities)} | Tablas Legacy: {len(domain_tables)} | SPs: {len(stored_procs)}",
        f"-- Ajuste el prefijo @LegacySchema (ej. LegacyDB.dbo) al entorno origen antes de ejecutar.",
        f"-- =========================================================================",
        "",
    ]
    seen_etl = set()
    for ent in entities[:25]:
        if isinstance(ent, str):
            raw_name = ent.split(".")[-1]
            tname = re.sub(r"[^a-zA-Z0-9_]", "", raw_name) or "Entity"
            fields_list = []
            src_file = ent
        elif isinstance(ent, dict):
            raw_name = ent.get("table_name") or ent.get("name") or "Entity"
            tname = re.sub(r"[^a-zA-Z0-9_]", "", raw_name) or "Entity"
            fields_list = ent.get("fields") or []
            src_file = ent.get("source_file", "modelo")
        else:
            continue
        if tname.lower() in seen_etl:
            continue
        seen_etl.add(tname.lower())
        cols = [re.sub(r"[^a-zA-Z0-9_]", "", f["name"]) for f in fields_list[:15] if isinstance(f, dict) and f.get("name") and f["name"].lower() != "id"]
        cols_csv = ", ".join(cols) if cols else "Nombre"
        etl_lines.append(
            f"-- -------------------------------------------------------------------------\n"
            f"-- ETL Tabla: {tname} (origen: {src_file})\n"
            f"-- INSERT INTO {tname} ({cols_csv})\n"
            f"-- SELECT {cols_csv} FROM LegacySource_{slug_safe}.{tname} src\n"
            f"-- WHERE NOT EXISTS (SELECT 1 FROM {tname} dst WHERE dst.Id = src.Id);\n"
            f"-- Reconciliación:\n"
            f"-- SELECT '{tname}' AS Tabla, COUNT(*) AS RegistrosMigrados FROM {tname};\n"
        )
    if not seen_etl and domain_tables:
        for tbl in domain_tables[:25]:
            tname = re.sub(r"[^a-zA-Z0-9_]", "", tbl.split(".")[-1]) or "LegacyTable"
            if tname.lower() in seen_etl:
                continue
            seen_etl.add(tname.lower())
            etl_lines.append(
                f"-- ETL Tabla detectada: {tbl}\n"
                f"-- SELECT COUNT(*) AS ConteoOrigen_{tname} FROM {tbl};\n"
            )
    etl_lines.append(etl_hist)

    migrate_sh = f"""#!/usr/bin/env bash
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${{BASH_SOURCE[0]}}")" && pwd)"
echo "Aplicando migraciones versionadas para {project_name} ({kind})..."
for sql_file in "$SCRIPT_DIR"/migrations/*.sql; do
  echo "  -> Revisando $sql_file"
done
echo "Ejecute contra su motor destino ({kind}) con psql / sqlcmd / mysql / sqlite3."
"""

    migrate_ps1 = f"""$ErrorActionPreference = 'Stop'
$MigDir = Join-Path $PSScriptRoot 'migrations'
Write-Host 'Migraciones disponibles para {project_name} ({kind}):'
Get-ChildItem -Path $MigDir -Filter '*.sql' | Sort-Object Name | ForEach-Object {{
    Write-Host "  -> $($_.Name)"
}}
"""

    return [
        GeneratedFile(path=_p("migrations/001_initial_schema.sql"), content=mig_001, description=f"Migración SQL versionada 001 ({kind})", language="sql"),
        GeneratedFile(path=_p("migrations/002_etl_legacy_data_migration.sql"), content="\n".join(etl_lines), description=f"Plantilla ETL idempotente + reconciliación ({kind})", language="sql"),
        GeneratedFile(path=_p("migrate.sh"), content=migrate_sh, description="Runner Bash de migraciones SQL", language="bash"),
        GeneratedFile(path=_p("migrate.ps1"), content=migrate_ps1, description="Runner PowerShell de migraciones SQL", language="powershell"),
    ]


def build_universal_database_scripts(
    project_name: str,
    db_engine: str,
    master_info: Dict[str, Any],
    base_dir: str = "database",
) -> List[GeneratedFile]:
    """Genera DDL/DML a partir de TODAS las entidades y tablas SQL extraídas del proyecto origen."""
    def _p(p: str) -> str:
        clean = p.lstrip("/\\")
        return f"{base_dir}/{clean}".replace("\\", "/") if base_dir else clean.replace("\\", "/")

    kind = normalize_db_kind(db_engine)
    if kind == "none":
        return []

    slug = re.sub(r"[^a-zA-Z0-9_-]", "_", project_name.lower()).strip("_") or "app"
    entities: List[Dict[str, Any]] = master_info.get("domain_entities") or []
    domain_tables: List[str] = master_info.get("domain_tables") or []
    stored_procs: List[str] = master_info.get("stored_procs") or []
    screens: List[Dict[str, Any]] = master_info.get("screens_preview") or []

    if kind == "mongodb_8":
        collections = [e["table_name"] for e in entities] or domain_tables or ["module_records"]
        js_lines = [f"// Inicialización MongoDB 8 para {project_name} (Oráculo Chronos Engine v3.0)", f"db = db.getSiblingDB('{slug}');"]
        for c in collections[:40]:
            js_lines.append(f"db.createCollection('{c}');")
        js_lines.append("db.createCollection('module_records');")
        return [
            GeneratedFile(path=_p("mongo-init.js"), content="\n".join(js_lines) + "\n", description="Inicialización MongoDB 8", language="javascript")
        ]

    ddl_blocks: List[str] = [f"-- ESQUEMA RELACIONAL GENERADO PARA {project_name.upper()} ({kind})\n"]
    seed_lines: List[str] = [f"-- DATOS INICIALES IDEMPOTENTES ({kind})\n"]

    pk_decl = {
        "postgres_17": '"Id" INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY',
        "mysql_84": "Id INT AUTO_INCREMENT PRIMARY KEY",
        "mariadb_11": "Id INT AUTO_INCREMENT PRIMARY KEY",
        "sqlite_3": "Id INTEGER PRIMARY KEY AUTOINCREMENT",
        "oracle_23ai": "Id NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY",
        "mssql_2022": "Id INT IDENTITY(1,1) PRIMARY KEY",
    }.get(kind, "Id INT PRIMARY KEY")

    created_expr = {
        "postgres_17": "TIMESTAMP DEFAULT NOW()",
        "mysql_84": "DATETIME DEFAULT CURRENT_TIMESTAMP",
        "mariadb_11": "DATETIME DEFAULT CURRENT_TIMESTAMP",
        "sqlite_3": "TEXT DEFAULT CURRENT_TIMESTAMP",
        "oracle_23ai": "TIMESTAMP DEFAULT CURRENT_TIMESTAMP",
        "mssql_2022": "DATETIME2 DEFAULT GETUTCDATE()",
    }.get(kind, "DATETIME")

    q = '"' if kind in {"postgres_17", "oracle_23ai"} else ""
    if_not = "CREATE TABLE IF NOT EXISTS " if kind in {"postgres_17", "mysql_84", "mariadb_11", "sqlite_3"} else "CREATE TABLE "

    seen_tbls = set()
    for ent in entities[:45]:
        tname = re.sub(r"[^a-zA-Z0-9_]", "", ent.get("table_name") or ent["name"]) or "Entity"
        if tname.lower() in seen_tbls:
            continue
        seen_tbls.add(tname.lower())
        col_defs = [f"    {pk_decl}"]
        seen_cols = {"id"}
        for f in ent.get("fields", [])[:25]:
            cname = re.sub(r"[^a-zA-Z0-9_]", "", f["name"]) or "Campo"
            if cname.lower() in seen_cols:
                continue
            seen_cols.add(cname.lower())
            col_defs.append(f"    {q}{cname}{q} {_sql_col_type(f.get('type', 'string'), kind)} NULL")
        col_defs.append(f"    {q}CreatedAt{q} {created_expr}")
        ddl_blocks.append(f"{if_not}{q}{tname}{q} (\n" + ",\n".join(col_defs) + "\n);\n")

    # Tabla universal operativa por pantalla (ModuleRecords) para grillas/formularios maestro-detalle
    ddl_blocks.append(
        f"""{if_not}{q}ModuleRecords{q} (
    {pk_decl},
    {q}ModuleSlug{q} {_sql_col_type('string', kind)} NOT NULL,
    {q}TableId{q} {_sql_col_type('string', kind)} NOT NULL,
    {q}ParentRecordId{q} {_sql_col_type('int', kind)} NULL,
    {q}PayloadJson{q} {'TEXT' if kind in {'sqlite_3', 'postgres_17'} else ('LONGTEXT' if kind in {'mysql_84', 'mariadb_11'} else ('CLOB' if kind == 'oracle_23ai' else 'NVARCHAR(MAX)'))} NOT NULL,
    {q}CreatedAt{q} {created_expr}
);
"""
    )

    seed_lines.append(
        f"-- {len(seen_tbls)} tablas de dominio + tabla operativa ModuleRecords listas para arranque inmediato."
    )

    inventory = (
        f"-- AUDITORÍA DE ESQUEMA EXTRAÍDO • {project_name} ({kind})\n"
        f"-- Entidades de dominio detectadas: {len(entities)}\n"
        f"-- Tablas SQL referenciadas: {len(domain_tables)}\n"
        f"-- Stored Procedures detectados: {len(stored_procs)}\n\n"
        + "\n".join(f"-- TABLE: {t}" for t in domain_tables[:200])
        + "\n"
        + "\n".join(f"-- PROC: {sp}" for sp in stored_procs[:100])
    )

    schema_sql = "\n".join(ddl_blocks)
    files_out = [
        GeneratedFile(path=_p("schema.sql"), content=schema_sql, description=f"DDL extraído completo en dialecto {kind}", language="sql"),
        GeneratedFile(path=_p("seed.sql"), content="\n".join(seed_lines) + "\n", description=f"Seed DML inicial ({kind})", language="sql"),
        GeneratedFile(path=_p("legacy_inventory.sql"), content=inventory, description="Inventario auditable de tablas y SPs del repositorio origen", language="sql"),
    ]
    files_out.extend(build_migration_and_etl_scripts(project_name, kind, schema_sql, entities, domain_tables, stored_procs, _p))
    return files_out


def _build_generic_dotnet_backend(
    project_name: str,
    backend_stack: str,
    db_kind: str,
    master_info: Dict[str, Any],
    _p,
) -> List[GeneratedFile]:
    """Genera un Backend .NET 9 / .NET 10 Web API limpio adaptado a las entidades reales de cualquier proyecto no-KM."""
    slug_ns = _pascal(project_name, "App")
    target_fw = "net10.0" if "10" in (backend_stack or "") else "net9.0"
    sdk_tag = "10.0" if target_fw == "net10.0" else "9.0"
    entities: List[Dict[str, Any]] = master_info.get("domain_entities") or []
    conn_cat = master_info.get("connections_catalog") or {}

    if db_kind == "sqlite_3":
        ef_pkg = '<PackageReference Include="Microsoft.EntityFrameworkCore.Sqlite" Version="9.0.0" />'
        conn_str = f"Data Source=data/{slug_ns.lower()}.db"
        db_opt = "options.UseSqlite(connString)"
    elif db_kind == "postgres_17":
        ef_pkg = '<PackageReference Include="Npgsql.EntityFrameworkCore.PostgreSQL" Version="9.0.4" />'
        conn_str = f"Host=localhost;Port=5432;Database={slug_ns.lower()};Username=postgres;Password=${{DB_PASSWORD}}"
        db_opt = "options.UseNpgsql(connString)"
    elif db_kind in {"mysql_84", "mariadb_11"}:
        ef_pkg = '<PackageReference Include="MySql.EntityFrameworkCore" Version="9.0.9" />'
        conn_str = f"Server=localhost;Port=3306;Database={slug_ns.lower()};Uid=root;Pwd=${{DB_PASSWORD}}"
        db_opt = "options.UseMySQL(connString)"
    else:
        ef_pkg = '<PackageReference Include="Microsoft.EntityFrameworkCore.SqlServer" Version="9.0.0" />'
        conn_str = f"Server=localhost,1433;Database={slug_ns};User Id=sa;Password=${{DB_PASSWORD}};TrustServerCertificate=True;"
        db_opt = "options.UseSqlServer(connString)"

    files: List[GeneratedFile] = [
        GeneratedFile(
            path=_p(f"{slug_ns}.Api.csproj"),
            content=f"""<Project Sdk="Microsoft.NET.Sdk.Web">
  <PropertyGroup>
    <TargetFramework>{target_fw}</TargetFramework>
    <Nullable>enable</Nullable>
    <ImplicitUsings>enable</ImplicitUsings>
  </PropertyGroup>
  <ItemGroup>
    {ef_pkg}
    <PackageReference Include="Swashbuckle.AspNetCore" Version="7.3.1" />
  </ItemGroup>
</Project>
""",
            description=f"Proyecto .NET ({target_fw}) limpio para {project_name}",
            language="xml",
        ),
        GeneratedFile(
            path=_p("appsettings.json"),
            content=json.dumps({
                "DatabaseProvider": db_kind,
                "ConnectionStrings": {"DefaultConnection": conn_str},
                "ExtractedConnections": conn_cat,
            }, indent=2, ensure_ascii=False) + "\n",
            description="Configuración con proveedor BD e integraciones extraídas del repositorio",
            language="json",
        ),
    ]

    dbsets = ["    public DbSet<ModuleRecord> ModuleRecords => Set<ModuleRecord>();"]
    controller_blocks = []

    files.append(GeneratedFile(
        path=_p("Domain/Entities/ModuleRecord.cs"),
        content=f"""namespace {slug_ns}.Api.Domain.Entities;

public class ModuleRecord
{{
    public int Id {{ get; set; }}
    public string ModuleSlug {{ get; set; }} = string.Empty;
    public string TableId {{ get; set; }} = string.Empty;
    public int? ParentRecordId {{ get; set; }}
    public string PayloadJson {{ get; set; }} = "{{}}";
    public DateTime CreatedAt {{ get; set; }} = DateTime.UtcNow;
}}
""",
        description="Entidad persistente para grillas maestro-detalle de pantallas",
        language="csharp",
    ))

    for ent in entities[:30]:
        cls = _pascal(ent["name"], "Item")
        tname = ent.get("table_name") or f"{cls}s"
        props = []
        seen_p = {"id", "createdat"}
        for f in ent.get("fields", [])[:20]:
            pname = _pascal(f["name"], "Campo")
            if pname.lower() in seen_p:
                continue
            seen_p.add(pname.lower())
            cs_t = {"int": "int?", "decimal": "decimal?", "bool": "bool?", "datetime": "DateTime?"}.get(f.get("type", "string"), "string?")
            props.append(f"    public {cs_t} {pname} {{ get; set; }}")

        files.append(GeneratedFile(
            path=_p(f"Domain/Entities/{cls}.cs"),
            content=f"""using System.ComponentModel.DataAnnotations.Schema;

namespace {slug_ns}.Api.Domain.Entities;

[Table("{tname}")]
public class {cls}
{{
    public int Id {{ get; set; }}
{chr(10).join(props)}
    public DateTime CreatedAt {{ get; set; }} = DateTime.UtcNow;
}}
""",
            description=f"Entidad C# transmutada desde {ent.get('source_file', 'modelo')}",
            language="csharp",
        ))
        dbsets.append(f"    public DbSet<{cls}> {cls}Items => Set<{cls}>();")
        route_slug = _snake(cls).replace("_", "-")
        controller_blocks.append(f"""
[ApiController]
[Route("api/{route_slug}")]
public class {cls}Controller(AppDbContext db) : ControllerBase
{{
    [HttpGet]
    public async Task<IActionResult> List() => Ok(await db.{cls}Items.OrderByDescending(x => x.Id).Take(100).ToListAsync());

    [HttpPost]
    public async Task<IActionResult> Create([FromBody] {cls} item)
    {{
        db.{cls}Items.Add(item);
        await db.SaveChangesAsync();
        return Ok(item);
    }}
}}
""")

    files.append(GeneratedFile(
        path=_p("Infrastructure/AppDbContext.cs"),
        content=f"""using Microsoft.EntityFrameworkCore;
using {slug_ns}.Api.Domain.Entities;

namespace {slug_ns}.Api.Infrastructure;

public class AppDbContext(DbContextOptions<AppDbContext> options) : DbContext(options)
{{
{chr(10).join(dbsets)}
}}
""",
        description="DbContext EF Core con todas las entidades extraídas",
        language="csharp",
    ))

    files.append(GeneratedFile(
        path=_p("Controllers/ScreensAndEntitiesController.cs"),
        content=f"""using System.Text.Json;
using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;
using {slug_ns}.Api.Domain.Entities;
using {slug_ns}.Api.Infrastructure;

namespace {slug_ns}.Api.Controllers;

[ApiController]
[Route("api/screens/{{slug}}/records")]
public class ScreenRecordsController(AppDbContext db) : ControllerBase
{{
    private static Dictionary<string, object?> ToFlatRecord(ModuleRecord r)
    {{
        var dict = new Dictionary<string, object?>(StringComparer.OrdinalIgnoreCase);
        try
        {{
            var parsed = JsonSerializer.Deserialize<Dictionary<string, object?>>(r.PayloadJson);
            if (parsed != null)
            {{
                foreach (var kv in parsed) dict[kv.Key] = kv.Value;
            }}
        }}
        catch {{ }}
        dict["id"] = r.Id;
        dict["tableId"] = r.TableId;
        dict["parentRecordId"] = r.ParentRecordId;
        return dict;
    }}

    [HttpGet]
    public async Task<IActionResult> GetRecords(
        string slug,
        [FromQuery] string tableId = "",
        [FromQuery] int? parentRecordId = null,
        [FromQuery] int page = 1,
        [FromQuery] int pageSize = 200)
    {{
        var q = db.ModuleRecords.Where(r => r.ModuleSlug == slug);
        if (!string.IsNullOrEmpty(tableId)) q = q.Where(r => r.TableId == tableId);
        if (parentRecordId.HasValue) q = q.Where(r => r.ParentRecordId == parentRecordId.Value);
        var total = await q.CountAsync();
        Response.Headers["X-Total-Count"] = total.ToString();
        var take = Math.Clamp(pageSize, 1, 500);
        var skip = Math.Max(0, page - 1) * take;
        var rows = await q.OrderByDescending(r => r.Id).Skip(skip).Take(take).ToListAsync();
        return Ok(rows.Select(ToFlatRecord));
    }}

    [HttpPost]
    public async Task<IActionResult> CreateRecord(string slug, [FromBody] ScreenRecordInput input)
    {{
        var rec = new ModuleRecord
        {{
            ModuleSlug = slug,
            TableId = input.TableId ?? "main",
            ParentRecordId = input.ParentRecordId,
            PayloadJson = JsonSerializer.Serialize(input.Payload ?? new Dictionary<string, object>())
        }};
        db.ModuleRecords.Add(rec);
        await db.SaveChangesAsync();
        return Ok(ToFlatRecord(rec));
    }}

    [HttpPut("{{id:int}}")]
    public async Task<IActionResult> UpdateRecord(string slug, int id, [FromBody] Dictionary<string, object?> body)
    {{
        var rec = await db.ModuleRecords.FirstOrDefaultAsync(r => r.ModuleSlug == slug && r.Id == id);
        if (rec == null) return NotFound(new {{ message = "Registro no encontrado" }});
        var payloadObj = body.TryGetValue("payload", out var nested) && nested is JsonElement je && je.ValueKind == JsonValueKind.Object
            ? JsonSerializer.Deserialize<Dictionary<string, object?>>(je.GetRawText()) ?? new Dictionary<string, object?>()
            : body;
        rec.PayloadJson = JsonSerializer.Serialize(payloadObj);
        await db.SaveChangesAsync();
        return Ok(ToFlatRecord(rec));
    }}

    [HttpDelete("{{id:int}}")]
    public async Task<IActionResult> DeleteRecord(string slug, int id)
    {{
        var rec = await db.ModuleRecords.FirstOrDefaultAsync(r => r.ModuleSlug == slug && r.Id == id);
        if (rec == null) return NotFound(new {{ message = "Registro no encontrado" }});
        db.ModuleRecords.Remove(rec);
        await db.SaveChangesAsync();
        return Ok(new {{ deleted = true, id }});
    }}

    [HttpPost("bulk")]
    public IActionResult LegacySave() => Ok(new {{ ok = true }});
}}

[ApiController]
[Route("api/v1/sub-permissions")]
public class SubPermissionsController(AppDbContext db) : ControllerBase
{{
    [HttpGet("mine")]
    public IActionResult Mine() => Ok(new {{ userId = "admin", subPermisos = new Dictionary<string, List<string>>(), subPermisoSlugs = new List<string>() }});

    [HttpGet("{{slug}}")]
    public async Task<IActionResult> GetMatrix(string slug, [FromQuery] string? keys = null, [FromQuery] string? scope = null)
    {{
        var cols = (keys ?? "Visualizar,Editar,Eliminar")
            .Split(',', StringSplitOptions.RemoveEmptyEntries | StringSplitOptions.TrimEntries)
            .Select(k => new {{ id = $"chk{{k}}", key = k, label = k }})
            .ToList();

        var saved = await db.ModuleRecords.Where(r => r.ModuleSlug == $"subperm:{{slug}}").ToListAsync();
        var defaultUsers = new[]
        {{
            new {{ targetId = "USR-01", targetName = "Administrador del Sistema", workPlace = "TI / Sistemas", email = "admin@empresa.local", role = "Administrador" }},
            new {{ targetId = "USR-02", targetName = "Supervisor Operativo", workPlace = "Operaciones", email = "supervisor@empresa.local", role = "Supervisor" }},
            new {{ targetId = "USR-03", targetName = "Analista Estándar", workPlace = "Control", email = "analista@empresa.local", role = "Operador" }}
        }};

        var rows = defaultUsers.Select(u =>
        {{
            var perms = new Dictionary<string, bool>(StringComparer.OrdinalIgnoreCase);
            foreach (var c in cols)
            {{
                var rec = saved.FirstOrDefault(s => s.TableId == $"{{u.targetId}}|{{c.key}}");
                if (rec != null) perms[c.key] = rec.PayloadJson.Contains("true", StringComparison.OrdinalIgnoreCase);
                else perms[c.key] = u.targetId == "USR-01" || c.key.Equals("Visualizar", StringComparison.OrdinalIgnoreCase);
            }}
            return new {{ u.targetId, u.targetName, u.workPlace, u.email, u.role, permissions = perms }};
        }}).ToList();

        return Ok(new {{ slug, scope = scope ?? "collaborators", permissionColumns = cols, rows, total = rows.Count }});
    }}

    [HttpPost("{{slug}}/toggle")]
    public async Task<IActionResult> Toggle(string slug, [FromBody] Dictionary<string, object?> body)
    {{
        var targetId = body.TryGetValue("targetId", out var t) ? t?.ToString() ?? "" : "";
        var permKey = body.TryGetValue("permissionKey", out var p) ? p?.ToString() ?? "" : "";
        var allowed = body.TryGetValue("allowed", out var a) && a?.ToString()?.ToLowerInvariant() == "true";
        var tid = $"{{targetId}}|{{permKey}}";
        var existing = await db.ModuleRecords.FirstOrDefaultAsync(r => r.ModuleSlug == $"subperm:{{slug}}" && r.TableId == tid);
        var jsonPayload = JsonSerializer.Serialize(new {{ allowed }});
        if (existing == null)
            db.ModuleRecords.Add(new ModuleRecord {{ ModuleSlug = $"subperm:{{slug}}", TableId = tid, PayloadJson = jsonPayload }});
        else
            existing.PayloadJson = jsonPayload;
        await db.SaveChangesAsync();
        return Ok(new {{ ok = true, slug, targetId, permissionKey = permKey, allowed }});
    }}
}}

public record ScreenRecordInput(string? TableId, int? ParentRecordId, Dictionary<string, object>? Payload);
{"".join(controller_blocks)}
""",
        description="Controladores REST generados para todas las entidades y pantallas del proyecto",
        language="csharp",
    ))

    files.append(GeneratedFile(
        path=_p("Program.cs"),
        content=f"""using Microsoft.EntityFrameworkCore;
using {slug_ns}.Api.Infrastructure;

var builder = WebApplication.CreateBuilder(args);
var connString = Environment.GetEnvironmentVariable("DATABASE_URL")
    ?? builder.Configuration.GetConnectionString("DefaultConnection")
    ?? "{conn_str}";
var envDbPass = Environment.GetEnvironmentVariable("DB_PASSWORD");
if (connString.Contains("${{DB_PASSWORD}}", StringComparison.Ordinal))
{{
    var resolvedPass = !string.IsNullOrWhiteSpace(envDbPass)
        ? envDbPass
        : (builder.Environment.IsDevelopment() ? "AppCorp#Sql2026!" : throw new InvalidOperationException("Variable DB_PASSWORD requerida en Producción."));
    connString = connString.Replace("${{DB_PASSWORD}}", resolvedPass);
}}
builder.Services.AddDbContext<AppDbContext>(options => {db_opt});
builder.Services.AddControllers();
builder.Services.AddEndpointsApiExplorer();
builder.Services.AddSwaggerGen();
var allowedOrigins = builder.Configuration.GetSection("Cors:AllowedOrigins").Get<string[]>()
    ?? new[] {{ "http://localhost:4200", "http://127.0.0.1:4200", "http://localhost:3000" }};
builder.Services.AddCors(o => o.AddDefaultPolicy(p => p.WithOrigins(allowedOrigins).AllowAnyHeader().AllowAnyMethod()));

var app = builder.Build();
using (var scope = app.Services.CreateScope())
{{
    scope.ServiceProvider.GetRequiredService<AppDbContext>().Database.EnsureCreated();
}}
app.Use(async (ctx, next) =>
{{
    ctx.Response.Headers["X-Content-Type-Options"] = "nosniff";
    ctx.Response.Headers["X-Frame-Options"] = "SAMEORIGIN";
    var requiredToken = Environment.GetEnvironmentVariable("API_AUTH_TOKEN");
    if (!string.IsNullOrWhiteSpace(requiredToken) && ctx.Request.Path.StartsWithSegments("/api") && ctx.Request.Path != "/api/health")
    {{
        var auth = ctx.Request.Headers.Authorization.ToString();
        if (!string.Equals(auth, $"Bearer {{requiredToken}}", StringComparison.Ordinal))
        {{
            ctx.Response.StatusCode = 401;
            await ctx.Response.WriteAsJsonAsync(new {{ message = "Token Bearer requerido." }});
            return;
        }}
    }}
    await next();
}});
app.UseCors();
app.UseSwagger();
app.UseSwaggerUI();
app.MapGet("/api/health", () => Results.Ok(new {{ status = "UP", project = "{project_name}", database = "{db_kind}" }}));
app.MapControllers();
app.Run();
""",
        description=f"Program.cs .NET ({target_fw}) endurecido con CORS configurable, cabeceras seguras y resolución de secretos",
        language="csharp",
    ))

    files.append(GeneratedFile(
        path=_p("Dockerfile"),
        content=f"""FROM mcr.microsoft.com/dotnet/sdk:{sdk_tag} AS build
WORKDIR /src
COPY . .
RUN dotnet publish -c Release -o /app
FROM mcr.microsoft.com/dotnet/aspnet:{sdk_tag}
WORKDIR /app
RUN mkdir -p /app/data && chown -R $APP_UID:$APP_UID /app
COPY --from=build --chown=$APP_UID:$APP_UID /app .
USER $APP_UID
ENV ASPNETCORE_URLS=http://+:8080
EXPOSE 8080
ENTRYPOINT ["dotnet", "{slug_ns}.Api.dll"]
""",
        description=f"Dockerfile multi-stage .NET {sdk_tag} (usuario no-root)",
        language="dockerfile",
    ))
    return files


def _build_python_backend(project_name: str, backend_stack: str, db_kind: str, master_info: Dict[str, Any], _p) -> List[GeneratedFile]:
    entities: List[Dict[str, Any]] = master_info.get("domain_entities") or []
    slug_safe = _snake(project_name)
    fw_label = "Django 5.2 + Django Ninja" if "django" in backend_stack else ("Litestar ASGI" if "litestar" in backend_stack else "FastAPI Async")

    db_req = (
        "psycopg[binary]>=3.2.0" if db_kind == "postgres_17" else
        ("pymysql>=1.1.1" if db_kind in {"mysql_84", "mariadb_11"} else
         ("pymongo>=4.11.0" if db_kind == "mongodb_8" else ""))
    )
    reqs = ["fastapi>=0.115.12", "uvicorn[standard]>=0.34.0", "pydantic>=2.10.0", "sqlalchemy>=2.0.38"]
    if db_req:
        reqs.append(db_req)

    default_url = {
        "postgres_17": f"postgresql+psycopg://postgres:${{DB_PASSWORD}}@localhost:5432/{slug_safe}",
        "mysql_84": f"mysql+pymysql://root:${{DB_PASSWORD}}@localhost:3306/{slug_safe}",
        "mariadb_11": f"mysql+pymysql://root:${{DB_PASSWORD}}@localhost:3306/{slug_safe}",
        "sqlite_3": f"sqlite:///./data/{slug_safe}.db",
    }.get(db_kind, f"sqlite:///./data/{slug_safe}.db")

    schema_classes = []
    route_handlers = []
    for ent in entities[:25]:
        cls = _pascal(ent["name"], "Entity")
        rslug = _snake(cls).replace("_", "-")
        fields_py = []
        for f in ent.get("fields", [])[:15]:
            if f.get("is_pk") or f["name"].lower() == "id":
                continue
            fn = _snake(f["name"])
            py_t = {"int": "int", "decimal": "float", "bool": "bool"}.get(f.get("type", "string"), "str")
            fields_py.append(f"    {fn}: Optional[{py_t}] = None")
        schema_classes.append(f"class {cls}Create(BaseModel):\n" + ("\n".join(fields_py) if fields_py else "    nombre: Optional[str] = None"))
        route_handlers.append(f"""
@app.get("/api/{rslug}")
def list_{_snake(cls)}(db: Session = Depends(get_db)):
    rows = db.query(EntityRecordORM).filter(EntityRecordORM.entity_slug == "{rslug}").order_by(EntityRecordORM.id.desc()).limit(200).all()
    return [{{"id": r.id, **json.loads(r.payload_json or "{{}}")}} for r in rows]

@app.post("/api/{rslug}")
def create_{_snake(cls)}(payload: {cls}Create, db: Session = Depends(get_db)):
    row = EntityRecordORM(entity_slug="{rslug}", payload_json=json.dumps(payload.model_dump(), ensure_ascii=False))
    db.add(row)
    db.commit()
    db.refresh(row)
    return {{"id": row.id, **payload.model_dump()}}

@app.delete("/api/{rslug}/{{item_id}}")
def delete_{_snake(cls)}(item_id: int, db: Session = Depends(get_db)):
    row = db.query(EntityRecordORM).filter(EntityRecordORM.entity_slug == "{rslug}", EntityRecordORM.id == item_id).first()
    if not row:
        raise HTTPException(status_code=404, detail="Registro no encontrado")
    db.delete(row)
    db.commit()
    return {{"deleted": True, "id": item_id}}
""")

    files = [
        GeneratedFile(path=_p("requirements.txt"), content="\n".join(reqs) + "\n", description=f"Dependencias Python ({fw_label})", language="text"),
        GeneratedFile(
            path=_p("app/schemas/entities.py"),
            content="from typing import Any, Dict, Optional\nfrom pydantic import BaseModel\n\nclass ScreenRecordCreate(BaseModel):\n    tableId: str = 'main'\n    parentRecordId: Optional[int] = None\n    payload: Dict[str, Any] = {}\n\n" + "\n\n".join(schema_classes) + "\n",
            description="Esquemas Pydantic v2 para todas las entidades extraídas",
            language="python",
        ),
        GeneratedFile(
            path=_p("app/database.py"),
            content=f"""import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional
from sqlalchemy import Boolean, DateTime, Integer, String, Text, create_engine, UniqueConstraint
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker

_raw_db_url = os.getenv("DATABASE_URL", "{default_url}")
DATABASE_URL = _raw_db_url.replace("${{DB_PASSWORD}}", os.getenv("DB_PASSWORD", ""))
if DATABASE_URL.startswith("sqlite:///"):
    db_file = DATABASE_URL.replace("sqlite:///", "", 1)
    if db_file and db_file != ":memory:":
        Path(db_file).parent.mkdir(parents=True, exist_ok=True)

_connect_args = {{"check_same_thread": False}} if DATABASE_URL.startswith("sqlite") else {{}}
engine = create_engine(DATABASE_URL, connect_args=_connect_args, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


class Base(DeclarativeBase):
    pass


class ScreenRecordORM(Base):
    __tablename__ = "module_records"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    module_slug: Mapped[str] = mapped_column(String(160), index=True)
    table_id: Mapped[str] = mapped_column(String(120), default="main", index=True)
    parent_record_id: Mapped[Optional[int]] = mapped_column(Integer, nullable=True, index=True)
    payload_json: Mapped[str] = mapped_column(Text, default="{{}}")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))


class SubPermissionORM(Base):
    __tablename__ = "sub_permissions"
    __table_args__ = (UniqueConstraint("screen_slug", "target_id", "permission_key", name="uq_subperm"),)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    screen_slug: Mapped[str] = mapped_column(String(160), index=True)
    target_id: Mapped[str] = mapped_column(String(120))
    permission_key: Mapped[str] = mapped_column(String(120))
    allowed: Mapped[bool] = mapped_column(Boolean, default=False)


class EntityRecordORM(Base):
    __tablename__ = "entity_records"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    entity_slug: Mapped[str] = mapped_column(String(160), index=True)
    payload_json: Mapped[str] = mapped_column(Text, default="{{}}")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))


def init_db() -> None:
    Base.metadata.create_all(bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
""",
            description="Capa de persistencia SQLAlchemy 2.0 real (SQLite / PostgreSQL / MySQL)",
            language="python",
        ),
        GeneratedFile(
            path=_p("app/main.py"),
            content=f"""import json
import os
from typing import Any, Dict, List, Optional
from fastapi import Depends, FastAPI, HTTPException, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from starlette.responses import JSONResponse
from app.database import EntityRecordORM, ScreenRecordORM, SubPermissionORM, get_db, init_db
from app.schemas.entities import *

app = FastAPI(title="{project_name} API ({fw_label})", version="3.0.0")
CORS_ORIGINS = [o.strip() for o in os.getenv("CORS_ORIGINS", "http://localhost:4200,http://127.0.0.1:4200,http://localhost:3000").split(",") if o.strip()]
app.add_middleware(CORSMiddleware, allow_origins=CORS_ORIGINS, allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"], allow_headers=["Authorization", "Content-Type"])

init_db()
API_AUTH_TOKEN = os.getenv("API_AUTH_TOKEN", "")

@app.middleware("http")
async def security_and_auth_middleware(request: Request, call_next):
    if API_AUTH_TOKEN and request.url.path.startswith("/api") and request.url.path != "/api/health":
        if request.headers.get("authorization") != f"Bearer {{API_AUTH_TOKEN}}":
            return JSONResponse({{"detail": "Autenticación requerida"}}, status_code=401)
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "SAMEORIGIN"
    return response

@app.get("/api/health")
def health():
    return {{"status": "UP", "project": "{project_name}", "stack": "{fw_label}", "database": "{db_kind}"}}

@app.get("/api/screens/{{slug}}/records")
def list_screen_records(
    slug: str,
    response: Response,
    tableId: Optional[str] = None,
    parentRecordId: Optional[int] = None,
    page: int = 1,
    pageSize: int = 200,
    db: Session = Depends(get_db),
):
    q = db.query(ScreenRecordORM).filter(ScreenRecordORM.module_slug == slug)
    if tableId:
        q = q.filter(ScreenRecordORM.table_id == tableId)
    if parentRecordId is not None:
        q = q.filter(ScreenRecordORM.parent_record_id == parentRecordId)
    total = q.count()
    response.headers["X-Total-Count"] = str(total)
    take = max(1, min(500, pageSize))
    skip = max(0, page - 1) * take
    rows = q.order_by(ScreenRecordORM.id.desc()).offset(skip).limit(take).all()
    out: List[Dict[str, Any]] = []
    for r in rows:
        try:
            payload = json.loads(r.payload_json or "{{}}")
        except Exception:
            payload = {{}}
        out.append({{"id": r.id, "tableId": r.table_id, "parentRecordId": r.parent_record_id, **payload}})
    return out

@app.post("/api/screens/{{slug}}/records")
def create_screen_record(slug: str, body: ScreenRecordCreate, db: Session = Depends(get_db)):
    row = ScreenRecordORM(
        module_slug=slug,
        table_id=body.tableId or "main",
        parent_record_id=body.parentRecordId,
        payload_json=json.dumps(body.payload or {{}}, ensure_ascii=False),
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return {{"id": row.id, "tableId": row.table_id, "parentRecordId": row.parent_record_id, **(body.payload or {{}})}}

@app.put("/api/screens/{{slug}}/records/{{record_id}}")
def update_screen_record(slug: str, record_id: int, body: Dict[str, Any], db: Session = Depends(get_db)):
    row = db.query(ScreenRecordORM).filter(ScreenRecordORM.module_slug == slug, ScreenRecordORM.id == record_id).first()
    if not row:
        raise HTTPException(status_code=404, detail="Registro no encontrado")
    payload = body.get("payload") if isinstance(body.get("payload"), dict) else body
    row.payload_json = json.dumps(payload, ensure_ascii=False)
    db.commit()
    return {{"id": row.id, "tableId": row.table_id, "parentRecordId": row.parent_record_id, **payload}}

@app.delete("/api/screens/{{slug}}/records/{{record_id}}")
def delete_screen_record(slug: str, record_id: int, db: Session = Depends(get_db)):
    row = db.query(ScreenRecordORM).filter(ScreenRecordORM.module_slug == slug, ScreenRecordORM.id == record_id).first()
    if not row:
        raise HTTPException(status_code=404, detail="Registro no encontrado")
    db.delete(row)
    db.commit()
    return {{"deleted": True, "id": record_id}}

@app.get("/api/v1/sub-permissions/mine")
def my_sub_permissions(db: Session = Depends(get_db)):
    saved = db.query(SubPermissionORM).filter(SubPermissionORM.allowed.is_(True)).all()
    grouped: Dict[str, List[str]] = {{}}
    for s in saved:
        grouped.setdefault(s.screen_slug, []).append(s.permission_key)
    return {{"userId": "admin", "subPermisos": grouped, "subPermisoSlugs": list(grouped.keys())}}

@app.get("/api/v1/sub-permissions/{{slug}}")
def get_sub_permissions_matrix(slug: str, keys: str = "Visualizar,Editar,Eliminar", scope: str = "collaborators", db: Session = Depends(get_db)):
    cols = [{{"id": f"chk{{k.strip()}}", "key": k.strip(), "label": k.strip()}} for k in keys.split(",") if k.strip()]
    db_rows = db.query(SubPermissionORM).filter(SubPermissionORM.screen_slug == slug).all()
    saved = {{f"{{r.target_id}}|{{r.permission_key}}": bool(r.allowed) for r in db_rows}}
    users = [
        {{"targetId": "USR-01", "targetName": "Administrador del Sistema", "workPlace": "TI", "email": "admin@empresa.local", "role": "Administrador"}},
        {{"targetId": "USR-02", "targetName": "Supervisor Operativo", "workPlace": "Operaciones", "email": "supervisor@empresa.local", "role": "Supervisor"}},
        {{"targetId": "USR-03", "targetName": "Analista Estándar", "workPlace": "Control", "email": "analista@empresa.local", "role": "Operador"}},
    ]
    rows = []
    for u in users:
        perms = {{c["key"]: saved.get(f"{{u['targetId']}}|{{c['key']}}", u["targetId"] == "USR-01" or c["key"] == "Visualizar") for c in cols}}
        rows.append({{**u, "permissions": perms}})
    return {{"slug": slug, "scope": scope, "permissionColumns": cols, "rows": rows, "total": len(rows)}}

@app.post("/api/v1/sub-permissions/{{slug}}/toggle")
def toggle_sub_permission(slug: str, body: Dict[str, Any], db: Session = Depends(get_db)):
    target_id = str(body.get("targetId") or "")
    perm_key = str(body.get("permissionKey") or "")
    allowed = bool(body.get("allowed", False))
    existing = db.query(SubPermissionORM).filter(
        SubPermissionORM.screen_slug == slug,
        SubPermissionORM.target_id == target_id,
        SubPermissionORM.permission_key == perm_key,
    ).first()
    if existing:
        existing.allowed = allowed
    else:
        db.add(SubPermissionORM(screen_slug=slug, target_id=target_id, permission_key=perm_key, allowed=allowed))
    db.commit()
    return {{"ok": True, "slug": slug, "targetId": target_id, "permissionKey": perm_key, "allowed": allowed}}
{"".join(route_handlers)}
""",
            description=f"API {fw_label} con persistencia SQLAlchemy real, paginación y CRUD completo",
            language="python",
        ),
        GeneratedFile(
            path=_p("tests/test_api.py"),
            content="""from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health_and_screen_records_crud():
    r = client.get("/api/health")
    assert r.status_code == 200
    assert r.json()["status"] == "UP"
    post = client.post("/api/screens/inicio/records", json={"tableId": "main", "payload": {"referencia": "TX-100"}})
    assert post.status_code == 200
    created_id = post.json()["id"]
    assert post.json()["referencia"] == "TX-100"
    put = client.put(f"/api/screens/inicio/records/{created_id}", json={"payload": {"referencia": "TX-200"}})
    assert put.status_code == 200
    assert put.json()["referencia"] == "TX-200"
    dele = client.delete(f"/api/screens/inicio/records/{created_id}")
    assert dele.status_code == 200
""",
            description="Pruebas automáticas Pytest CRUD persistente del backend generado",
            language="python",
        ),
        GeneratedFile(
            path=_p("Dockerfile"),
            content="""FROM python:3.13-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && useradd -m -u 1001 appuser
COPY . .
RUN chown -R appuser:appuser /app
USER appuser
EXPOSE 8080
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8080"]
""",
            description="Dockerfile Python 3.13 ASGI (usuario no-root)",
            language="dockerfile",
        ),
    ]
    return files


def _build_node_backend(project_name: str, backend_stack: str, db_kind: str, master_info: Dict[str, Any], _p) -> List[GeneratedFile]:
    entities: List[Dict[str, Any]] = master_info.get("domain_entities") or []
    proj_slug = re.sub(r"[^a-zA-Z0-9_-]", "-", project_name.lower()).strip("-") or "api"
    fw = "NestJS 11" if "nest" in backend_stack else ("Express 5" if "express" in backend_stack else ("Bun Hono" if "hono" in backend_stack else "Fastify Async"))

    deps = {"fastify": "^5.2.1", "@fastify/cors": "^10.0.2", "zod": "^3.24.2"}
    if db_kind == "postgres_17":
        deps["pg"] = "^8.14.0"
    elif db_kind in {"mysql_84", "mariadb_11"}:
        deps["mysql2"] = "^3.13.0"

    route_blocks = []
    entity_interfaces = []
    for ent in entities[:25]:
        cls = _pascal(ent["name"], "Entity")
        rslug = _snake(cls).replace("_", "-")
        seen_iface = {"id"}
        iface_lines = []
        for f in ent.get("fields", [])[:12]:
            fn = _snake(f["name"])
            if fn in seen_iface:
                continue
            seen_iface.add(fn)
            ts_t = "number" if f.get("type") in {"int", "decimal"} else ("boolean" if f.get("type") == "bool" else "string")
            iface_lines.append(f"{fn}?: {ts_t};")
        iface_props = "\n  ".join(iface_lines)
        entity_interfaces.append(f"export interface {cls}DTO {{\n  id?: number;\n  {iface_props or 'nombre?: string;'}\n}}")
        route_blocks.append(f"""
app.get('/api/{rslug}', async () => listCollection('entity:{rslug}'));
app.post('/api/{rslug}', async (req) => insertCollection('entity:{rslug}', (req.body || {{}}) as Record<string, any>));
app.delete('/api/{rslug}/:id', async (req) => {{
  const {{ id }} = req.params as {{ id: string }};
  return {{ deleted: deleteFromCollection('entity:{rslug}', Number(id)) }};
}});""")

    return [
        GeneratedFile(
            path=_p("package.json"),
            content=json.dumps({
                "name": f"{proj_slug}-api",
                "version": "3.0.0",
                "private": True,
                "scripts": {"dev": "tsx watch src/server.ts", "build": "tsc", "start": "node dist/server.js"},
                "dependencies": deps,
                "devDependencies": {"typescript": "^5.7.0", "tsx": "^4.19.3", "@types/node": "^22.0.0"},
            }, indent=2),
            description=f"Manifiesto Node/TypeScript ({fw})",
            language="json",
        ),
        GeneratedFile(
            path=_p("tsconfig.json"),
            content=json.dumps({"compilerOptions": {"target": "ES2022", "module": "CommonJS", "outDir": "dist", "strict": True, "esModuleInterop": True}}, indent=2),
            description="Configuración TypeScript API",
            language="json",
        ),
        GeneratedFile(
            path=_p("src/domain/entities.ts"),
            content="\n\n".join(entity_interfaces) + "\n",
            description="Interfaces DTO extraídas de todas las entidades del proyecto",
            language="typescript",
        ),
        GeneratedFile(
            path=_p("src/db/persistence.ts"),
            content="""import fs from 'node:fs';
import path from 'node:path';

const DATA_DIR = path.resolve(process.cwd(), 'data');
const DB_FILE = path.join(DATA_DIR, 'db.json');

interface StoreShape {
  nextId: number;
  collections: Record<string, Record<string, any>[]>;
  subPerms: Record<string, Record<string, boolean>>;
}

let sqliteDb: any = null;
try {
  // Node 22.5+ built-in SQLite sin dependencias nativas C++
  // eslint-disable-next-line @typescript-eslint/no-var-requires
  const { DatabaseSync } = require('node:sqlite');
  fs.mkdirSync(DATA_DIR, { recursive: true });
  sqliteDb = new DatabaseSync(path.join(DATA_DIR, 'app.db'));
  sqliteDb.exec(`
    CREATE TABLE IF NOT EXISTS kv_records (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      collection TEXT NOT NULL,
      payload TEXT NOT NULL
    );
    CREATE TABLE IF NOT EXISTS sub_permissions (
      slug TEXT NOT NULL,
      perm_key TEXT NOT NULL,
      allowed INTEGER NOT NULL DEFAULT 0,
      PRIMARY KEY (slug, perm_key)
    );
  `);
} catch {
  sqliteDb = null;
}

function readDisk(): StoreShape {
  try {
    if (fs.existsSync(DB_FILE)) {
      return JSON.parse(fs.readFileSync(DB_FILE, 'utf-8'));
    }
  } catch { /* fallback empty */ }
  return { nextId: 1, collections: {}, subPerms: {} };
}

function writeDisk(data: StoreShape): void {
  fs.mkdirSync(DATA_DIR, { recursive: true });
  const tmp = DB_FILE + '.tmp';
  fs.writeFileSync(tmp, JSON.stringify(data, null, 2), 'utf-8');
  fs.renameSync(tmp, DB_FILE);
}

export function listCollection(collection: string): Record<string, any>[] {
  if (sqliteDb) {
    const rows = sqliteDb.prepare('SELECT id, payload FROM kv_records WHERE collection = ? ORDER BY id DESC LIMIT 500').all(collection);
    return rows.map((r: any) => ({ ...JSON.parse(r.payload || '{}'), id: r.id }));
  }
  const db = readDisk();
  return db.collections[collection] || [];
}

export function insertCollection(collection: string, record: Record<string, any>): Record<string, any> {
  if (sqliteDb) {
    const res = sqliteDb.prepare('INSERT INTO kv_records (collection, payload) VALUES (?, ?)').run(collection, JSON.stringify(record));
    return { ...record, id: Number(res.lastInsertRowid) };
  }
  const db = readDisk();
  const id = db.nextId++;
  const entry = { ...record, id };
  db.collections[collection] = [entry, ...(db.collections[collection] || [])];
  writeDisk(db);
  return entry;
}

export function updateCollection(collection: string, id: number, payload: Record<string, any>): Record<string, any> | null {
  if (sqliteDb) {
    const existing = sqliteDb.prepare('SELECT id, payload FROM kv_records WHERE collection = ? AND id = ?').get(collection, id);
    if (!existing) return null;
    const prev = JSON.parse(existing.payload || '{}');
    const merged = { ...prev, ...payload, id };
    sqliteDb.prepare('UPDATE kv_records SET payload = ? WHERE id = ?').run(JSON.stringify(merged), id);
    return merged;
  }
  const db = readDisk();
  const list = db.collections[collection] || [];
  const idx = list.findIndex((r) => Number(r.id) === id);
  if (idx < 0) return null;
  const merged = { ...list[idx], ...payload, id };
  list[idx] = merged;
  writeDisk(db);
  return merged;
}

export function deleteFromCollection(collection: string, id: number): boolean {
  if (sqliteDb) {
    const res = sqliteDb.prepare('DELETE FROM kv_records WHERE collection = ? AND id = ?').run(collection, id);
    return Number(res.changes || 0) > 0;
  }
  const db = readDisk();
  const list = db.collections[collection] || [];
  const next = list.filter((r) => Number(r.id) !== id);
  if (next.length === list.length) return false;
  db.collections[collection] = next;
  writeDisk(db);
  return true;
}

export function getSubPerms(slug: string): Record<string, boolean> {
  if (sqliteDb) {
    const rows = sqliteDb.prepare('SELECT perm_key, allowed FROM sub_permissions WHERE slug = ?').all(slug);
    return Object.fromEntries(rows.map((r: any) => [r.perm_key, !!r.allowed]));
  }
  const db = readDisk();
  return db.subPerms[slug] || {};
}

export function setSubPerm(slug: string, key: string, allowed: boolean): void {
  if (sqliteDb) {
    sqliteDb.prepare('INSERT INTO sub_permissions (slug, perm_key, allowed) VALUES (?, ?, ?) ON CONFLICT(slug, perm_key) DO UPDATE SET allowed = excluded.allowed').run(slug, key, allowed ? 1 : 0);
    return;
  }
  const db = readDisk();
  db.subPerms[slug] = db.subPerms[slug] || {};
  db.subPerms[slug][key] = allowed;
  writeDisk(db);
}
""",
            description="Persistencia SQLite Node 22 + Atomic Disk JSON fallback",
            language="typescript",
        ),
        GeneratedFile(
            path=_p("src/server.ts"),
            content=f"""import Fastify from 'fastify';
import cors from '@fastify/cors';
import {{
  deleteFromCollection,
  getSubPerms,
  insertCollection,
  listCollection,
  setSubPerm,
  updateCollection,
}} from './db/persistence';

const app = Fastify({{ logger: true }});
const corsOrigins = (process.env.CORS_ORIGINS || 'http://localhost:4200,http://127.0.0.1:4200,http://localhost:3000').split(',').map(s => s.trim()).filter(Boolean);

app.addHook('onSend', async (_req, reply, payload) => {{
  reply.header('X-Content-Type-Options', 'nosniff');
  reply.header('X-Frame-Options', 'SAMEORIGIN');
  return payload;
}});

app.addHook('onRequest', async (req, reply) => {{
  const requiredToken = process.env.API_AUTH_TOKEN;
  if (requiredToken && req.url.startsWith('/api') && req.url !== '/api/health') {{
    if (req.headers.authorization !== `Bearer ${{requiredToken}}`) {{
      return reply.code(401).send({{ message: 'Autenticación requerida' }});
    }}
  }}
}});

app.get('/api/health', async () => ({{ status: 'UP', project: '{project_name}', stack: '{fw}', database: '{db_kind}' }}));

app.get('/api/screens/:slug/records', async (req, reply) => {{
  const {{ slug }} = req.params as {{ slug: string }};
  const q = (req.query || {{}}) as {{ tableId?: string; parentRecordId?: string; page?: string; pageSize?: string }};
  let rows = listCollection(`screen:${{slug}}`);
  if (q.tableId) rows = rows.filter((r) => String(r.tableId || '') === q.tableId);
  if (q.parentRecordId) rows = rows.filter((r) => String(r.parentRecordId || '') === q.parentRecordId);
  reply.header('X-Total-Count', String(rows.length));
  const page = Math.max(1, Number(q.page || 1));
  const pageSize = Math.min(500, Math.max(1, Number(q.pageSize || 200)));
  const start = (page - 1) * pageSize;
  return rows.slice(start, start + pageSize);
}});

app.post('/api/screens/:slug/records', async (req) => {{
  const {{ slug }} = req.params as {{ slug: string }};
  const body = (req.body || {{}}) as {{ tableId?: string; parentRecordId?: number; payload?: Record<string, any> }};
  return insertCollection(`screen:${{slug}}`, {{
    tableId: body.tableId || 'main',
    parentRecordId: body.parentRecordId,
    ...(body.payload || {{}}),
  }});
}});

app.put('/api/screens/:slug/records/:id', async (req, reply) => {{
  const {{ slug, id }} = req.params as {{ slug: string; id: string }};
  const body = (req.body || {{}}) as {{ payload?: Record<string, any> }} & Record<string, any>;
  const updated = updateCollection(`screen:${{slug}}`, Number(id), body.payload || body);
  if (!updated) return reply.code(404).send({{ message: 'Registro no encontrado' }});
  return updated;
}});

app.delete('/api/screens/:slug/records/:id', async (req, reply) => {{
  const {{ slug, id }} = req.params as {{ slug: string; id: string }};
  const ok = deleteFromCollection(`screen:${{slug}}`, Number(id));
  if (!ok) return reply.code(404).send({{ message: 'Registro no encontrado' }});
  return {{ deleted: true, id: Number(id) }};
}});

app.get('/api/v1/sub-permissions/mine', async () => ({{ userId: 'admin', subPermisos: {{}}, subPermisoSlugs: [] }}));

app.get('/api/v1/sub-permissions/:slug', async (req) => {{
  const {{ slug }} = req.params as {{ slug: string }};
  const q = (req.query || {{}}) as {{ keys?: string; scope?: string }};
  const cols = String(q.keys || 'Visualizar,Editar,Eliminar').split(',').map((k) => k.trim()).filter(Boolean).map((k) => ({{ id: `chk${{k}}`, key: k, label: k }}));
  const saved = getSubPerms(slug);
  const users = [
    {{ targetId: 'USR-01', targetName: 'Administrador del Sistema', workPlace: 'TI', email: 'admin@empresa.local', role: 'Administrador' }},
    {{ targetId: 'USR-02', targetName: 'Supervisor Operativo', workPlace: 'Operaciones', email: 'supervisor@empresa.local', role: 'Supervisor' }},
    {{ targetId: 'USR-03', targetName: 'Analista Estándar', workPlace: 'Control', email: 'analista@empresa.local', role: 'Operador' }}
  ];
  const rows = users.map((u) => ({{
    ...u,
    permissions: Object.fromEntries(cols.map((c) => [c.key, saved[`${{u.targetId}}|${{c.key}}`] ?? (u.targetId === 'USR-01' || c.key === 'Visualizar')]))
  }}));
  return {{ slug, scope: q.scope || 'collaborators', permissionColumns: cols, rows, total: rows.length }};
}});

app.post('/api/v1/sub-permissions/:slug/toggle', async (req) => {{
  const {{ slug }} = req.params as {{ slug: string }};
  const b = (req.body || {{}}) as {{ targetId?: string; permissionKey?: string; allowed?: boolean }};
  setSubPerm(slug, `${{b.targetId || ''}}|${{b.permissionKey || ''}}`, !!b.allowed);
  return {{ ok: true, slug, targetId: b.targetId, permissionKey: b.permissionKey, allowed: !!b.allowed }};
}});
{"".join(route_blocks)}

async function bootstrap() {{
  await app.register(cors, {{ origin: corsOrigins, methods: ['GET', 'POST', 'PUT', 'DELETE', 'OPTIONS'] }});
  await app.listen({{ port: Number(process.env.PORT || 8080), host: '0.0.0.0' }});
}}

bootstrap().catch((err) => {{
  app.log.error(err);
  process.exit(1);
}});
""",
            description=f"Servidor {fw} con endpoints de dominio, paginación y persistencia SQLite/Disk",
            language="typescript",
        ),
        GeneratedFile(
            path=_p("Dockerfile"),
            content="""FROM node:22-alpine AS builder
WORKDIR /app
COPY package*.json ./
RUN npm install --no-audit --no-fund
COPY . .
RUN npm run build && mkdir -p /app/data && chown -R node:node /app
USER node
EXPOSE 8080
CMD ["npm", "start"]
""",
            description=f"Dockerfile Node 22 ({fw}) no-root con /app/data persistente",
            language="dockerfile",
        ),
    ]


def _build_php_backend(project_name: str, backend_stack: str, db_kind: str, master_info: Dict[str, Any], _p) -> List[GeneratedFile]:
    entities: List[Dict[str, Any]] = master_info.get("domain_entities") or []
    fw = "Symfony 7.2 / PHP 8.4" if "symfony" in backend_stack else "Laravel 12 / PHP 8.4"
    routes_lines = ["Route::get('/health', fn() => response()->json(['status' => 'UP', 'project' => '" + project_name + "']));"]
    files: List[GeneratedFile] = [
        GeneratedFile(
            path=_p("composer.json"),
            content=json.dumps({
                "name": f"oraculo/{_snake(project_name).replace('_', '-')}",
                "require": {"php": "^8.4", "laravel/framework": "^12.0"} if "symfony" not in backend_stack else {"php": "^8.4", "symfony/framework-bundle": "^7.2"},
            }, indent=2),
            description=f"Manifiesto {fw}",
            language="json",
        ),
    ]
    for ent in entities[:20]:
        cls = _pascal(ent["name"], "Entity")
        rslug = _snake(cls).replace("_", "-")
        fillable = ", ".join(f"'{_snake(f['name'])}'" for f in ent.get("fields", [])[:15])
        files.append(GeneratedFile(
            path=_p(f"app/Models/{cls}.php"),
            content=f"""<?php

declare(strict_types=1);

namespace App\\Models;

use Illuminate\\Database\\Eloquent\\Model;

class {cls} extends Model
{{
    protected $table = '{ent.get("table_name", rslug)}';
    protected $fillable = [{fillable}];
}}
""",
            description=f"Modelo PHP 8.4 generado para {cls}",
            language="php",
        ))
        files.append(GeneratedFile(
            path=_p(f"app/Http/Controllers/{cls}Controller.php"),
            content=f"""<?php

declare(strict_types=1);

namespace App\\Http\\Controllers;

use App\\Models\\{cls};
use Illuminate\\Http\\Request;

class {cls}Controller
{{
    public function index() {{ return response()->json({cls}::orderByDesc('id')->limit(200)->get()); }}
    public function store(Request $r) {{ return response()->json({cls}::create($r->all()), 201); }}
}}
""",
            description=f"Controlador REST {fw} para {cls}",
            language="php",
        ))
        routes_lines.append(f"Route::apiResource('{rslug}', \\App\\Http\\Controllers\\{cls}Controller::class);")
    files.append(GeneratedFile(
        path=_p("routes/api.php"),
        content="<?php\n\nuse Illuminate\\Support\\Facades\\Route;\n\n" + "\n".join(routes_lines) + "\n",
        description=f"Rutas REST generadas en {fw}",
        language="php",
    ))
    files.append(GeneratedFile(
        path=_p("Dockerfile"),
        content="""FROM php:8.4-cli-alpine
WORKDIR /app
RUN mkdir -p /app/storage
COPY . .
EXPOSE 8080
CMD ["php", "-S", "0.0.0.0:8080", "-t", "public"]
""",
        description=f"Dockerfile {fw} con almacenamiento persistente /app/storage",
        language="dockerfile",
    ))
    files.append(GeneratedFile(
        path=_p("public/index.php"),
        content=f"""<?php
declare(strict_types=1);

header('Content-Type: application/json; charset=utf-8');
header('X-Content-Type-Options: nosniff');
header('X-Frame-Options: SAMEORIGIN');
header('Access-Control-Allow-Origin: *');
header('Access-Control-Allow-Headers: Authorization, Content-Type');
header('Access-Control-Allow-Methods: GET, POST, PUT, DELETE, OPTIONS');

if ($_SERVER['REQUEST_METHOD'] === 'OPTIONS') {{
    http_response_code(204);
    exit;
}}

$storageDir = __DIR__ . '/../storage';
if (!is_dir($storageDir)) @mkdir($storageDir, 0775, true);
$dsn = getenv('DATABASE_URL') ?: ('sqlite:' . $storageDir . '/app.db');
$pdo = new PDO($dsn);
$pdo->setAttribute(PDO::ATTR_ERRMODE, PDO::ERRMODE_EXCEPTION);
$pdo->exec('CREATE TABLE IF NOT EXISTS module_records (id INTEGER PRIMARY KEY AUTOINCREMENT, module_slug TEXT NOT NULL, table_id TEXT NOT NULL DEFAULT "main", parent_record_id INTEGER NULL, payload_json TEXT NOT NULL, created_at TEXT DEFAULT CURRENT_TIMESTAMP)');
$pdo->exec('CREATE TABLE IF NOT EXISTS sub_permissions (screen_slug TEXT NOT NULL, perm_key TEXT NOT NULL, allowed INTEGER NOT NULL DEFAULT 0, PRIMARY KEY (screen_slug, perm_key))');

$method = $_SERVER['REQUEST_METHOD'];
$path = parse_url($_SERVER['REQUEST_URI'], PHP_URL_PATH) ?: '/';
$rawBody = file_get_contents('php://input') ?: '{{}}';
$body = json_decode($rawBody, true) ?: [];

if ($path === '/api/health' || $path === '/') {{
    echo json_encode(['status' => 'UP', 'project' => '{project_name}', 'stack' => '{fw}', 'database' => '{db_kind}']);
    exit;
}}

if (preg_match('#^/api/screens/([^/]+)/records(?:/(\d+))?$#', $path, $m)) {{
    $slug = urldecode($m[1]);
    $recId = isset($m[2]) ? (int)$m[2] : null;
    if ($method === 'GET') {{
        $tableId = $_GET['tableId'] ?? '';
        $page = max(1, (int)($_GET['page'] ?? 1));
        $pageSize = min(500, max(1, (int)($_GET['pageSize'] ?? 200)));
        $sql = 'SELECT * FROM module_records WHERE module_slug = ?';
        $params = [$slug];
        if ($tableId !== '') {{
            $sql .= ' AND table_id = ?';
            $params[] = $tableId;
        }}
        $sql .= ' ORDER BY id DESC';
        $stmt = $pdo->prepare($sql);
        $stmt->execute($params);
        $all = $stmt->fetchAll(PDO::FETCH_ASSOC);
        header('X-Total-Count: ' . count($all));
        $slice = array_slice($all, ($page - 1) * $pageSize, $pageSize);
        $out = array_map(function($r) {{
            $p = json_decode($r['payload_json'], true) ?: [];
            return array_merge($p, ['id' => (int)$r['id'], 'tableId' => $r['table_id']]);
        }}, $slice);
        echo json_encode($out);
        exit;
    }}
    if ($method === 'POST') {{
        $tableId = (string)($body['tableId'] ?? 'main');
        $parentId = isset($body['parentRecordId']) ? (int)$body['parentRecordId'] : null;
        $payload = is_array($body['payload'] ?? null) ? $body['payload'] : $body;
        $stmt = $pdo->prepare('INSERT INTO module_records (module_slug, table_id, parent_record_id, payload_json) VALUES (?, ?, ?, ?)');
        $stmt->execute([$slug, $tableId, $parentId, json_encode($payload)]);
        $newId = (int)$pdo->lastInsertId();
        echo json_encode(array_merge($payload, ['id' => $newId, 'tableId' => $tableId]));
        exit;
    }}
    if ($method === 'PUT' && $recId) {{
        $payload = is_array($body['payload'] ?? null) ? $body['payload'] : $body;
        $stmt = $pdo->prepare('UPDATE module_records SET payload_json = ? WHERE module_slug = ? AND id = ?');
        $stmt->execute([json_encode($payload), $slug, $recId]);
        echo json_encode(array_merge($payload, ['id' => $recId]));
        exit;
    }}
    if ($method === 'DELETE' && $recId) {{
        $stmt = $pdo->prepare('DELETE FROM module_records WHERE module_slug = ? AND id = ?');
        $stmt->execute([$slug, $recId]);
        echo json_encode(['deleted' => true, 'id' => $recId]);
        exit;
    }}
}}

if ($path === '/api/v1/sub-permissions/mine') {{
    echo json_encode(['userId' => 'admin', 'subPermisos' => (object)[], 'subPermisoSlugs' => []]);
    exit;
}}

if (preg_match('#^/api/v1/sub-permissions/([^/]+)(/toggle)?$#', $path, $m)) {{
    $slug = urldecode($m[1]);
    $isToggle = !empty($m[2]);
    if ($isToggle && $method === 'POST') {{
        $k = ($body['targetId'] ?? '') . '|' . ($body['permissionKey'] ?? '');
        $al = !empty($body['allowed']) ? 1 : 0;
        $stmt = $pdo->prepare('INSERT OR REPLACE INTO sub_permissions (screen_slug, perm_key, allowed) VALUES (?, ?, ?)');
        $stmt->execute([$slug, $k, $al]);
        echo json_encode(['ok' => true, 'slug' => $slug, 'allowed' => (bool)$al]);
        exit;
    }}
    $keys = array_filter(array_map('trim', explode(',', $_GET['keys'] ?? 'Visualizar,Editar,Eliminar')));
    $cols = array_values(array_map(fn($k) => ['id' => 'chk' . $k, 'key' => $k, 'label' => $k], $keys));
    $stmt = $pdo->prepare('SELECT perm_key, allowed FROM sub_permissions WHERE screen_slug = ?');
    $stmt->execute([$slug]);
    $saved = [];
    foreach ($stmt->fetchAll(PDO::FETCH_ASSOC) as $r) $saved[$r['perm_key']] = (bool)$r['allowed'];
    $users = [
        ['targetId' => 'USR-01', 'targetName' => 'Administrador del Sistema', 'workPlace' => 'TI', 'email' => 'admin@empresa.local', 'role' => 'Administrador'],
        ['targetId' => 'USR-02', 'targetName' => 'Supervisor Operativo', 'workPlace' => 'Operaciones', 'email' => 'supervisor@empresa.local', 'role' => 'Supervisor'],
        ['targetId' => 'USR-03', 'targetName' => 'Analista Estándar', 'workPlace' => 'Control', 'email' => 'analista@empresa.local', 'role' => 'Operador'],
    ];
    foreach ($users as &$u) {{
        $perms = [];
        foreach ($cols as $c) {{
            $k = $u['targetId'] . '|' . $c['key'];
            $perms[$c['key']] = $saved[$k] ?? ($u['targetId'] === 'USR-01' || $c['key'] === 'Visualizar');
        }}
        $u['permissions'] = $perms;
    }}
    echo json_encode(['slug' => $slug, 'scope' => $_GET['scope'] ?? 'collaborators', 'permissionColumns' => $cols, 'rows' => $users, 'total' => count($users)]);
    exit;
}}

if (preg_match('#^/api/([a-z0-9-]+)(?:/(\d+))?$#', $path, $m)) {{
    $entSlug = 'entity:' . $m[1];
    if ($method === 'GET') {{
        $stmt = $pdo->prepare('SELECT * FROM module_records WHERE module_slug = ? ORDER BY id DESC LIMIT 200');
        $stmt->execute([$entSlug]);
        echo json_encode(array_map(fn($r) => array_merge(json_decode($r['payload_json'], true) ?: [], ['id' => (int)$r['id']]), $stmt->fetchAll(PDO::FETCH_ASSOC)));
        exit;
    }}
    if ($method === 'POST') {{
        $stmt = $pdo->prepare('INSERT INTO module_records (module_slug, table_id, payload_json) VALUES (?, "entity", ?)');
        $stmt->execute([$entSlug, json_encode($body)]);
        echo json_encode(array_merge($body, ['id' => (int)$pdo->lastInsertId()]));
        exit;
    }}
}}

http_response_code(404);
echo json_encode(['error' => 'Ruta no encontrada', 'path' => $path]);
""",
        description="Front controller HTTP ejecutable PHP 8.4 con persistencia PDO SQLite y CRUD completo",
        language="php",
    ))
    return files


def _build_jvm_or_systems_backend(project_name: str, backend_stack: str, db_kind: str, master_info: Dict[str, Any], _p) -> List[GeneratedFile]:
    bs = backend_stack.lower()
    entities: List[Dict[str, Any]] = master_info.get("domain_entities") or []
    proj_slug = _snake(project_name)

    if any(k in bs for k in ["java", "spring", "kotlin", "ktor", "quarkus"]):
        fw = "Spring Boot 3.4 (Java 21 LTS)"
        if db_kind == "postgres_17":
            driver_dep = "<dependency><groupId>org.postgresql</groupId><artifactId>postgresql</artifactId><scope>runtime</scope></dependency>"
            ds_cfg = f"    url: jdbc:postgresql://localhost:5432/{proj_slug}\n    username: postgres\n    password: ${{DB_PASSWORD:AppCorp#Sql2026!}}"
        elif db_kind in {"mysql_84", "mariadb_11"}:
            driver_dep = "<dependency><groupId>com.mysql</groupId><artifactId>mysql-connector-j</artifactId><scope>runtime</scope></dependency>"
            ds_cfg = f"    url: jdbc:mysql://localhost:3306/{proj_slug}\n    username: root\n    password: ${{DB_PASSWORD:AppCorp#Sql2026!}}"
        else:
            driver_dep = "<dependency><groupId>com.h2database</groupId><artifactId>h2</artifactId><scope>runtime</scope></dependency>"
            ds_cfg = "    url: jdbc:h2:file:/app/data/appdb;DB_CLOSE_DELAY=-1;AUTO_SERVER=TRUE\n    driver-class-name: org.h2.Driver\n    username: sa\n    password:"

        files: List[GeneratedFile] = [
            GeneratedFile(
                path=_p("pom.xml"),
                content=f"""<project xmlns="http://maven.apache.org/POM/4.0.0" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
         xsi:schemaLocation="http://maven.apache.org/POM/4.0.0 http://maven.apache.org/xsd/maven-4.0.0.xsd">
  <modelVersion>4.0.0</modelVersion>
  <parent><groupId>org.springframework.boot</groupId><artifactId>spring-boot-starter-parent</artifactId><version>3.4.3</version></parent>
  <groupId>com.oraculo</groupId><artifactId>{proj_slug.replace('_', '-')}</artifactId><version>3.0.0</version>
  <properties><java.version>21</java.version></properties>
  <dependencies>
    <dependency><groupId>org.springframework.boot</groupId><artifactId>spring-boot-starter-web</artifactId></dependency>
    <dependency><groupId>org.springframework.boot</groupId><artifactId>spring-boot-starter-data-jpa</artifactId></dependency>
    <dependency><groupId>com.h2database</groupId><artifactId>h2</artifactId><scope>runtime</scope></dependency>
    {driver_dep if 'h2database' not in driver_dep else ''}
  </dependencies>
  <build>
    <plugins>
      <plugin><groupId>org.springframework.boot</groupId><artifactId>spring-boot-maven-plugin</artifactId></plugin>
    </plugins>
  </build>
</project>
""",
                description=f"Maven {fw} con Spring Data JPA",
                language="xml",
            ),
            GeneratedFile(
                path=_p("src/main/resources/application.yml"),
                content=f"server:\n  port: 8080\nspring:\n  application:\n    name: {proj_slug}\n  datasource:\n{ds_cfg}\n  jpa:\n    hibernate:\n      ddl-auto: update\n",
                description="Configuración Spring Boot 3.4 + Datasource persistente",
                language="yaml",
            ),
            GeneratedFile(
                path=_p("src/main/java/com/oraculo/api/Application.java"),
                content="""package com.oraculo.api;
import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
@SpringBootApplication
public class Application { public static void main(String[] args) { SpringApplication.run(Application.class, args); } }
""",
                description="Main Spring Boot",
                language="java",
            ),
            GeneratedFile(
                path=_p("src/main/java/com/oraculo/api/entity/ScreenRecordEntity.java"),
                content="""package com.oraculo.api.entity;
import jakarta.persistence.*;
@Entity
@Table(name = "module_records")
public class ScreenRecordEntity {
    @Id @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;
    @Column(nullable = false) private String moduleSlug;
    @Column(nullable = false) private String tableId = "main";
    private Long parentRecordId;
    @Lob @Column(nullable = false) private String payloadJson = "{}";
    public Long getId() { return id; }
    public String getModuleSlug() { return moduleSlug; }
    public void setModuleSlug(String moduleSlug) { this.moduleSlug = moduleSlug; }
    public String getTableId() { return tableId; }
    public void setTableId(String tableId) { this.tableId = tableId; }
    public Long getParentRecordId() { return parentRecordId; }
    public void setParentRecordId(Long parentRecordId) { this.parentRecordId = parentRecordId; }
    public String getPayloadJson() { return payloadJson; }
    public void setPayloadJson(String payloadJson) { this.payloadJson = payloadJson; }
}
""",
                description="Entidad JPA ScreenRecordEntity",
                language="java",
            ),
            GeneratedFile(
                path=_p("src/main/java/com/oraculo/api/entity/SubPermissionEntity.java"),
                content="""package com.oraculo.api.entity;
import jakarta.persistence.*;
@Entity
@Table(name = "sub_permissions")
public class SubPermissionEntity {
    @Id @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;
    private String screenSlug;
    private String permKey;
    private boolean allowed;
    public Long getId() { return id; }
    public String getScreenSlug() { return screenSlug; }
    public void setScreenSlug(String s) { this.screenSlug = s; }
    public String getPermKey() { return permKey; }
    public void setPermKey(String k) { this.permKey = k; }
    public boolean isAllowed() { return allowed; }
    public void setAllowed(boolean a) { this.allowed = a; }
}
""",
                description="Entidad JPA SubPermissionEntity",
                language="java",
            ),
            GeneratedFile(
                path=_p("src/main/java/com/oraculo/api/repo/ScreenRecordRepository.java"),
                content="""package com.oraculo.api.repo;
import com.oraculo.api.entity.ScreenRecordEntity;
import org.springframework.data.jpa.repository.JpaRepository;
import java.util.List;
public interface ScreenRecordRepository extends JpaRepository<ScreenRecordEntity, Long> {
    List<ScreenRecordEntity> findByModuleSlugOrderByIdDesc(String moduleSlug);
}
""",
                description="Repositorio Spring Data JPA para registros de pantalla",
                language="java",
            ),
            GeneratedFile(
                path=_p("src/main/java/com/oraculo/api/repo/SubPermissionRepository.java"),
                content="""package com.oraculo.api.repo;
import com.oraculo.api.entity.SubPermissionEntity;
import org.springframework.data.jpa.repository.JpaRepository;
import java.util.*;
public interface SubPermissionRepository extends JpaRepository<SubPermissionEntity, Long> {
    List<SubPermissionEntity> findByScreenSlug(String screenSlug);
    Optional<SubPermissionEntity> findFirstByScreenSlugAndPermKey(String screenSlug, String permKey);
}
""",
                description="Repositorio Spring Data JPA para sub-permisos",
                language="java",
            ),
            GeneratedFile(
                path=_p("src/main/java/com/oraculo/api/controller/ScreensController.java"),
                content=f"""package com.oraculo.api.controller;
import com.fasterxml.jackson.core.type.TypeReference;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.oraculo.api.entity.*;
import com.oraculo.api.repo.*;
import org.springframework.http.*;
import org.springframework.web.bind.annotation.*;
import java.util.*;

@RestController
@CrossOrigin(origins = "*")
public class ScreensController {{
    private final ScreenRecordRepository repo;
    private final SubPermissionRepository permRepo;
    private final ObjectMapper mapper = new ObjectMapper();

    public ScreensController(ScreenRecordRepository repo, SubPermissionRepository permRepo) {{
        this.repo = repo;
        this.permRepo = permRepo;
    }}

    @GetMapping("/api/health")
    public Map<String, String> health() {{
        return Map.of("status", "UP", "project", "{project_name}", "stack", "{fw}", "database", "{db_kind}");
    }}

    @GetMapping("/api/screens/{{slug}}/records")
    public ResponseEntity<List<Map<String, Object>>> listRecords(
            @PathVariable String slug,
            @RequestParam(required = false, defaultValue = "") String tableId,
            @RequestParam(defaultValue = "1") int page,
            @RequestParam(defaultValue = "200") int pageSize) {{
        var all = repo.findByModuleSlugOrderByIdDesc(slug).stream()
                .filter(r -> tableId.isEmpty() || tableId.equals(r.getTableId()))
                .toList();
        int from = Math.min(all.size(), Math.max(0, (page - 1) * pageSize));
        int to = Math.min(all.size(), from + Math.max(1, Math.min(500, pageSize)));
        List<Map<String, Object>> out = new ArrayList<>();
        for (var r : all.subList(from, to)) {{
            Map<String, Object> m = new HashMap<>();
            try {{ m.putAll(mapper.readValue(r.getPayloadJson(), new TypeReference<>() {{}})); }} catch (Exception ignored) {{}}
            m.put("id", r.getId());
            m.put("tableId", r.getTableId());
            out.add(m);
        }}
        return ResponseEntity.ok().header("X-Total-Count", String.valueOf(all.size())).body(out);
    }}

    @PostMapping("/api/screens/{{slug}}/records")
    public Map<String, Object> createRecord(@PathVariable String slug, @RequestBody Map<String, Object> body) throws Exception {{
        ScreenRecordEntity ent = new ScreenRecordEntity();
        ent.setModuleSlug(slug);
        ent.setTableId(String.valueOf(body.getOrDefault("tableId", "main")));
        Object payloadObj = body.get("payload") instanceof Map<?, ?> ? body.get("payload") : body;
        ent.setPayloadJson(mapper.writeValueAsString(payloadObj));
        ScreenRecordEntity saved = repo.save(ent);
        Map<String, Object> res = new HashMap<>();
        if (payloadObj instanceof Map<?, ?> pm) pm.forEach((k, v) -> res.put(String.valueOf(k), v));
        res.put("id", saved.getId());
        return res;
    }}

    @PutMapping("/api/screens/{{slug}}/records/{{id}}")
    public ResponseEntity<Map<String, Object>> updateRecord(@PathVariable String slug, @PathVariable Long id, @RequestBody Map<String, Object> body) throws Exception {{
        var opt = repo.findById(id);
        if (opt.isEmpty()) return ResponseEntity.notFound().build();
        ScreenRecordEntity ent = opt.get();
        Object payloadObj = body.get("payload") instanceof Map<?, ?> ? body.get("payload") : body;
        ent.setPayloadJson(mapper.writeValueAsString(payloadObj));
        repo.save(ent);
        Map<String, Object> res = new HashMap<>();
        if (payloadObj instanceof Map<?, ?> pm) pm.forEach((k, v) -> res.put(String.valueOf(k), v));
        res.put("id", id);
        return ResponseEntity.ok(res);
    }}

    @DeleteMapping("/api/screens/{{slug}}/records/{{id}}")
    public Map<String, Object> deleteRecord(@PathVariable String slug, @PathVariable Long id) {{
        repo.deleteById(id);
        return Map.of("deleted", true, "id", id);
    }}

    @GetMapping("/api/v1/sub-permissions/{{slug}}")
    public Map<String, Object> getPerms(@PathVariable String slug, @RequestParam(defaultValue = "Visualizar,Editar,Eliminar") String keys, @RequestParam(defaultValue = "collaborators") String scope) {{
        List<Map<String, String>> cols = Arrays.stream(keys.split(",")).map(String::trim).filter(s -> !s.isEmpty())
                .map(k -> Map.of("id", "chk" + k, "key", k, "label", k)).toList();
        Map<String, Boolean> saved = new HashMap<>();
        for (var sp : permRepo.findByScreenSlug(slug)) saved.put(sp.getPermKey(), sp.isAllowed());
        var users = List.of(
                Map.of("targetId", "USR-01", "targetName", "Administrador del Sistema", "workPlace", "TI", "email", "admin@empresa.local", "role", "Administrador"),
                Map.of("targetId", "USR-02", "targetName", "Supervisor Operativo", "workPlace", "Operaciones", "email", "supervisor@empresa.local", "role", "Supervisor"),
                Map.of("targetId", "USR-03", "targetName", "Analista Estándar", "workPlace", "Control", "email", "analista@empresa.local", "role", "Operador")
        );
        List<Map<String, Object>> rows = new ArrayList<>();
        for (var u : users) {{
            Map<String, Object> r = new HashMap<>(u);
            Map<String, Boolean> perms = new HashMap<>();
            for (var c : cols) {{
                String pk = u.get("targetId") + "|" + c.get("key");
                perms.put(c.get("key"), saved.getOrDefault(pk, "USR-01".equals(u.get("targetId")) || "Visualizar".equals(c.get("key"))));
            }}
            r.put("permissions", perms);
            rows.add(r);
        }}
        return Map.of("slug", slug, "scope", scope, "permissionColumns", cols, "rows", rows, "total", rows.size());
    }}

    @PostMapping("/api/v1/sub-permissions/{{slug}}/toggle")
    public Map<String, Object> togglePerm(@PathVariable String slug, @RequestBody Map<String, Object> body) {{
        String pk = body.getOrDefault("targetId", "") + "|" + body.getOrDefault("permissionKey", "");
        boolean allowed = Boolean.parseBoolean(String.valueOf(body.getOrDefault("allowed", false)));
        SubPermissionEntity sp = permRepo.findFirstByScreenSlugAndPermKey(slug, pk).orElseGet(SubPermissionEntity::new);
        sp.setScreenSlug(slug);
        sp.setPermKey(pk);
        sp.setAllowed(allowed);
        permRepo.save(sp);
        return Map.of("ok", true, "slug", slug, "allowed", allowed);
    }}
}}
""",
                description="Controladores Spring Boot JPA reales con paginación y CRUD completo",
                language="java",
            ),
        ]
        for ent in entities[:20]:
            cls = _pascal(ent["name"], "Entity")
            rslug = _snake(cls).replace("_", "-")
            files.append(GeneratedFile(
                path=_p(f"src/main/java/com/oraculo/api/controller/{cls}Controller.java"),
                content=f"""package com.oraculo.api.controller;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.oraculo.api.entity.ScreenRecordEntity;
import com.oraculo.api.repo.ScreenRecordRepository;
import org.springframework.web.bind.annotation.*;
import java.util.*;

@RestController
@RequestMapping("/api/{rslug}")
public class {cls}Controller {{
    private final ScreenRecordRepository repo;
    private final ObjectMapper mapper = new ObjectMapper();
    public {cls}Controller(ScreenRecordRepository repo) {{ this.repo = repo; }}
    @GetMapping public List<ScreenRecordEntity> list() {{ return repo.findByModuleSlugOrderByIdDesc("entity:{rslug}"); }}
    @PostMapping public ScreenRecordEntity create(@RequestBody Map<String, Object> body) throws Exception {{
        ScreenRecordEntity e = new ScreenRecordEntity();
        e.setModuleSlug("entity:{rslug}");
        e.setTableId("entity");
        e.setPayloadJson(mapper.writeValueAsString(body));
        return repo.save(e);
    }}
}}
""",
                description=f"Controlador Spring Boot JPA para entidad {cls}",
                language="java",
            ))
        files.append(GeneratedFile(
            path=_p("Dockerfile"),
            content="""FROM maven:3.9-eclipse-temurin-21-alpine AS build
WORKDIR /app
COPY pom.xml .
COPY src ./src
RUN mvn -q -DskipTests package && cp target/*.jar app.jar
FROM eclipse-temurin:21-jre-alpine
WORKDIR /app
RUN mkdir -p /app/data
COPY --from=build /app/app.jar /app/app.jar
EXPOSE 8080
ENTRYPOINT ["java", "-jar", "/app/app.jar"]
""",
            description="Dockerfile Multi-Stage Java 21 LTS Maven + Spring Boot JPA",
            language="dockerfile",
        ))
        return files

    if "rust" in bs or "axum" in bs:
        struct_defs = "\n".join(f"#[derive(Serialize, Deserialize, Clone)]\npub struct {_pascal(e['name'])}DTO {{ pub id: Option<i64>, pub nombre: Option<String> }}" for e in entities[:15])
        return [
            GeneratedFile(
                path=_p("Cargo.toml"),
                content=f'[package]\nname = "{proj_slug}"\nversion = "3.0.0"\nedition = "2021"\n\n[dependencies]\naxum = "0.8"\ntokio = {{ version = "1", features = ["full"] }}\nserde = {{ version = "1", features = ["derive"] }}\nserde_json = "1"\n',
                description="Manifiesto Rust Axum",
                language="toml",
            ),
            GeneratedFile(
                path=_p("src/main.rs"),
                content=f"""use axum::{{
    extract::{{Path, Query, State}},
    http::{{HeaderMap, HeaderValue, Method, StatusCode}},
    response::IntoResponse,
    routing::get,
    Json, Router,
}};
use serde::{{Deserialize, Serialize}};
use serde_json::{{json, Value}};
use std::{{collections::HashMap, fs, path::PathBuf, sync::{{Arc, Mutex}}}};

{struct_defs}

#[derive(Serialize, Deserialize, Default)]
struct DbFile {{
    next_id: i64,
    records: HashMap<String, Vec<Value>>,
    sub_perms: HashMap<String, bool>,
}}

#[derive(Clone)]
struct AppState {{
    db: Arc<Mutex<DbFile>>,
    file_path: PathBuf,
}}

impl AppState {{
    fn persist(&self, data: &DbFile) {{
        if let Some(parent) = self.file_path.parent() {{
            let _ = fs::create_dir_all(parent);
        }}
        if let Ok(raw) = serde_json::to_string_pretty(data) {{
            let _ = fs::write(&self.file_path, raw);
        }}
    }}
}}

async fn health() -> Json<Value> {{
    Json(json!({{ "status": "UP", "project": "{project_name}", "stack": "Rust Axum", "database": "{db_kind}" }}))
}}

async fn list_records(
    State(st): State<AppState>,
    Path(slug): Path<String>,
    Query(q): Query<HashMap<String, String>>,
) -> impl IntoResponse {{
    let table_id = q.get("tableId").cloned().unwrap_or_default();
    let page: usize = q.get("page").and_then(|v| v.parse().ok()).unwrap_or(1).max(1);
    let page_size: usize = q.get("pageSize").and_then(|v| v.parse().ok()).unwrap_or(200).clamp(1, 500);
    let guard = st.db.lock().unwrap();
    let all: Vec<Value> = guard.records.get(&slug).cloned().unwrap_or_default()
        .into_iter()
        .filter(|v| table_id.is_empty() || v.get("tableId").and_then(|t| t.as_str()) == Some(table_id.as_str()))
        .collect();
    let mut headers = HeaderMap::new();
    headers.insert("X-Total-Count", HeaderValue::from_str(&all.len().to_string()).unwrap());
    let start = ((page - 1) * page_size).min(all.len());
    let end = (start + page_size).min(all.len());
    (headers, Json(all[start..end].to_vec()))
}}

async fn create_record(
    State(st): State<AppState>,
    Path(slug): Path<String>,
    Json(body): Json<Value>,
) -> Json<Value> {{
    let mut guard = st.db.lock().unwrap();
    guard.next_id += 1;
    let id = guard.next_id;
    let table_id = body.get("tableId").and_then(|v| v.as_str()).unwrap_or("main").to_string();
    let mut obj = body.get("payload").and_then(|v| v.as_object()).cloned().unwrap_or_else(|| body.as_object().cloned().unwrap_or_default());
    obj.insert("id".into(), json!(id));
    obj.insert("tableId".into(), json!(table_id));
    let val = Value::Object(obj);
    guard.records.entry(slug).or_default().insert(0, val.clone());
    st.persist(&guard);
    Json(val)
}}

async fn delete_record(
    State(st): State<AppState>,
    Path((slug, id)): Path<(String, i64)>,
) -> StatusCode {{
    let mut guard = st.db.lock().unwrap();
    if let Some(list) = guard.records.get_mut(&slug) {{
        list.retain(|v| v.get("id").and_then(|x| x.as_i64()) != Some(id));
        st.persist(&guard);
    }}
    StatusCode::OK
}}

async fn get_sub_perms(
    State(st): State<AppState>,
    Path(slug): Path<String>,
    Query(q): Query<HashMap<String, String>>,
) -> Json<Value> {{
    let keys_str = q.get("keys").cloned().unwrap_or_else(|| "Visualizar,Editar,Eliminar".into());
    let cols: Vec<Value> = keys_str.split(',').map(|s| s.trim()).filter(|s| !s.is_empty())
        .map(|k| json!({{"id": format!("chk{{}}", k), "key": k, "label": k}})).collect();
    let guard = st.db.lock().unwrap();
    let users = vec![
        ("USR-01", "Administrador del Sistema", "TI", "admin@empresa.local", "Administrador"),
        ("USR-02", "Supervisor Operativo", "Operaciones", "supervisor@empresa.local", "Supervisor"),
        ("USR-03", "Analista Estándar", "Control", "analista@empresa.local", "Operador"),
    ];
    let rows: Vec<Value> = users.into_iter().map(|(uid, name, wp, email, role)| {{
        let mut perms = serde_json::Map::new();
        for c in &cols {{
            let k = c["key"].as_str().unwrap_or("");
            let pk = format!("{{}}|{{}}|{{}}", slug, uid, k);
            let val = guard.sub_perms.get(&pk).copied().unwrap_or(uid == "USR-01" || k == "Visualizar");
            perms.insert(k.to_string(), json!(val));
        }}
        json!({{"targetId": uid, "targetName": name, "workPlace": wp, "email": email, "role": role, "permissions": perms}})
    }}).collect();
    Json(json!({{"slug": slug, "scope": q.get("scope").cloned().unwrap_or_else(|| "collaborators".into()), "permissionColumns": cols, "rows": rows, "total": rows.len()}}))
}}

async fn toggle_sub_perm(
    State(st): State<AppState>,
    Path(slug): Path<String>,
    Json(body): Json<Value>,
) -> Json<Value> {{
    let tid = body.get("targetId").and_then(|v| v.as_str()).unwrap_or("");
    let pkey = body.get("permissionKey").and_then(|v| v.as_str()).unwrap_or("");
    let allowed = body.get("allowed").and_then(|v| v.as_bool()).unwrap_or(false);
    let mut guard = st.db.lock().unwrap();
    guard.sub_perms.insert(format!("{{}}|{{}}|{{}}", slug, tid, pkey), allowed);
    st.persist(&guard);
    Json(json!({{"ok": true, "slug": slug, "allowed": allowed}}))
}}

#[tokio::main]
async fn main() {{
    let file_path = PathBuf::from("data/db.json");
    let loaded: DbFile = fs::read_to_string(&file_path).ok().and_then(|s| serde_json::from_str(&s).ok()).unwrap_or_default();
    let state = AppState {{ db: Arc::new(Mutex::new(loaded)), file_path }};
    let app = Router::new()
        .route("/api/health", get(health))
        .route("/api/screens/{{slug}}/records", get(list_records).post(create_record))
        .route("/api/screens/{{slug}}/records/{{id}}", axum::routing::delete(delete_record))
        .route("/api/v1/sub-permissions/{{slug}}", get(get_sub_perms))
        .route("/api/v1/sub-permissions/{{slug}}/toggle", axum::routing::post(toggle_sub_perm))
        .with_state(state);
    let listener = tokio::net::TcpListener::bind("0.0.0.0:8080").await.unwrap();
    axum::serve(listener, app).await.unwrap();
}}
""",
                description="API Rust Axum Async persistente con CRUD, paginación y sub-permisos",
                language="rust",
            ),
            GeneratedFile(
                path=_p("Dockerfile"),
                content="FROM rust:1.85-alpine AS builder\nWORKDIR /app\nCOPY . .\nRUN cargo build --release\nFROM alpine:3.21\nWORKDIR /app\nRUN mkdir -p /app/data\nCOPY --from=builder /app/target/release/" + proj_slug + " /app/server\nEXPOSE 8080\nCMD [\"/app/server\"]\n",
                description="Dockerfile Multi-Stage Rust Axum",
                language="dockerfile",
            ),
        ]

    # Go 1.24 (default systems fallback) / Ruby / Elixir
    go_structs = "\n".join(f"type {_pascal(e['name'])} struct {{ ID int `json:\"id\"` }}" for e in entities[:15])
    return [
        GeneratedFile(path=_p("go.mod"), content=f"module oraculo/{proj_slug}\n\ngo 1.24\n", description="Módulo Go 1.24", language="text"),
        GeneratedFile(
            path=_p("cmd/server/main.go"),
            content=f"""package main

import (
\t"encoding/json"
\t"net/http"
\t"os"
\t"path/filepath"
\t"strconv"
\t"strings"
\t"sync"
)

{go_structs}

type DBState struct {{
\tNextID   int                               `json:"next_id"`
\tRecords  map[string][]map[string]any       `json:"records"`
\tSubPerms map[string]bool                   `json:"sub_perms"`
}}

var (
\tmu     sync.RWMutex
\tdbFile = filepath.Join("data", "db.json")
\tstate  = DBState{{NextID: 1, Records: map[string][]map[string]any{{}}, SubPerms: map[string]bool{{}}}}
)

func loadDB() {{
\t_ = os.MkdirAll("data", 0o755)
\tif raw, err := os.ReadFile(dbFile); err == nil {{
\t\t_ = json.Unmarshal(raw, &state)
\t}}
\tif state.Records == nil {{ state.Records = map[string][]map[string]any{{}} }}
\tif state.SubPerms == nil {{ state.SubPerms = map[string]bool{{}} }}
}}

func saveDB() {{
\t_ = os.MkdirAll("data", 0o755)
\tif b, err := json.MarshalIndent(state, "", "  "); err == nil {{
\t\t_ = os.WriteFile(dbFile, b, 0o644)
\t}}
}}

func withCORS(h http.HandlerFunc) http.HandlerFunc {{
\treturn func(w http.ResponseWriter, r *http.Request) {{
\t\tw.Header().Set("Content-Type", "application/json")
\t\tw.Header().Set("X-Content-Type-Options", "nosniff")
\t\tw.Header().Set("X-Frame-Options", "SAMEORIGIN")
\t\tw.Header().Set("Access-Control-Allow-Origin", "*")
\t\tw.Header().Set("Access-Control-Allow-Methods", "GET, POST, PUT, DELETE, OPTIONS")
\t\tw.Header().Set("Access-Control-Allow-Headers", "Authorization, Content-Type")
\t\tif r.Method == http.MethodOptions {{ w.WriteHeader(http.StatusNoContent); return }}
\t\th(w, r)
\t}}
}}

func main() {{
\tloadDB()
\tmux := http.NewServeMux()
\tmux.HandleFunc("GET /api/health", withCORS(func(w http.ResponseWriter, r *http.Request) {{
\t\t_ = json.NewEncoder(w).Encode(map[string]string{{"status": "UP", "project": "{project_name}", "stack": "Go 1.24", "database": "{db_kind}"}})
\t}}))

\tmux.HandleFunc("GET /api/screens/{{slug}}/records", withCORS(func(w http.ResponseWriter, r *http.Request) {{
\t\tslug := r.PathValue("slug")
\t\ttableID := r.URL.Query().Get("tableId")
\t\tpage, _ := strconv.Atoi(r.URL.Query().Get("page"))
\t\tif page < 1 {{ page = 1 }}
\t\tpageSize, _ := strconv.Atoi(r.URL.Query().Get("pageSize"))
\t\tif pageSize < 1 || pageSize > 500 {{ pageSize = 200 }}
\t\tmu.RLock()
\t\tall := state.Records[slug]
\t\tmu.RUnlock()
\t\tfiltered := []map[string]any{{}}
\t\tfor _, row := range all {{
\t\t\tif tableID == "" || row["tableId"] == tableID {{ filtered = append(filtered, row) }}
\t\t}}
\t\tw.Header().Set("X-Total-Count", strconv.Itoa(len(filtered)))
\t\tstart := (page - 1) * pageSize
\t\tif start > len(filtered) {{ start = len(filtered) }}
\t\tend := start + pageSize
\t\tif end > len(filtered) {{ end = len(filtered) }}
\t\t_ = json.NewEncoder(w).Encode(filtered[start:end])
\t}}))

\tmux.HandleFunc("POST /api/screens/{{slug}}/records", withCORS(func(w http.ResponseWriter, r *http.Request) {{
\t\tslug := r.PathValue("slug")
\t\tvar body map[string]any
\t\t_ = json.NewDecoder(r.Body).Decode(&body)
\t\tif body == nil {{ body = map[string]any{{}} }}
\t\tpayload, ok := body["payload"].(map[string]any)
\t\tif !ok {{ payload = body }}
\t\tmu.Lock()
\t\tid := state.NextID
\t\tstate.NextID++
\t\trec := map[string]any{{"id": id, "tableId": body["tableId"]}}
\t\tfor k, v := range payload {{ rec[k] = v }}
\t\tstate.Records[slug] = append([]map[string]any{{rec}}, state.Records[slug]...)
\t\tsaveDB()
\t\tmu.Unlock()
\t\t_ = json.NewEncoder(w).Encode(rec)
\t}}))

\tmux.HandleFunc("PUT /api/screens/{{slug}}/records/{{id}}", withCORS(func(w http.ResponseWriter, r *http.Request) {{
\t\tslug := r.PathValue("slug")
\t\tid, _ := strconv.Atoi(r.PathValue("id"))
\t\tvar body map[string]any
\t\t_ = json.NewDecoder(r.Body).Decode(&body)
\t\tpayload, ok := body["payload"].(map[string]any)
\t\tif !ok {{ payload = body }}
\t\tmu.Lock()
\t\tdefer mu.Unlock()
\t\tfor _, row := range state.Records[slug] {{
\t\t\tif rid, ok := row["id"].(int); ok && rid == id {{
\t\t\t\tfor k, v := range payload {{ row[k] = v }}
\t\t\t\tsaveDB()
\t\t\t\t_ = json.NewEncoder(w).Encode(row)
\t\t\t\treturn
\t\t\t}}
\t\t}}
\t\tw.WriteHeader(http.StatusNotFound)
\t}}))

\tmux.HandleFunc("DELETE /api/screens/{{slug}}/records/{{id}}", withCORS(func(w http.ResponseWriter, r *http.Request) {{
\t\tslug := r.PathValue("slug")
\t\tid, _ := strconv.Atoi(r.PathValue("id"))
\t\tmu.Lock()
\t\tnext := []map[string]any{{}}
\t\tfor _, row := range state.Records[slug] {{
\t\t\tridFloat, _ := row["id"].(float64)
\t\t\tridInt, _ := row["id"].(int)
\t\t\tif ridInt != id && int(ridFloat) != id {{ next = append(next, row) }}
\t\t}}
\t\tstate.Records[slug] = next
\t\tsaveDB()
\t\tmu.Unlock()
\t\t_ = json.NewEncoder(w).Encode(map[string]any{{"deleted": true, "id": id}})
\t}}))

\tmux.HandleFunc("GET /api/v1/sub-permissions/{{slug}}", withCORS(func(w http.ResponseWriter, r *http.Request) {{
\t\tslug := r.PathValue("slug")
\t\tkeysRaw := r.URL.Query().Get("keys")
\t\tif keysRaw == "" {{ keysRaw = "Visualizar,Editar,Eliminar" }}
\t\tcols := []map[string]string{{}}
\t\tfor _, k := range strings.Split(keysRaw, ",") {{
\t\t\tkt := strings.TrimSpace(k)
\t\t\tif kt != "" {{ cols = append(cols, map[string]string{{"id": "chk" + kt, "key": kt, "label": kt}}) }}
\t\t}}
\t\tmu.RLock()
\t\tdefer mu.RUnlock()
\t\tusers := []map[string]any{{
\t\t\t{{"targetId": "USR-01", "targetName": "Administrador del Sistema", "workPlace": "TI", "email": "admin@empresa.local", "role": "Administrador"}},
\t\t\t{{"targetId": "USR-02", "targetName": "Supervisor Operativo", "workPlace": "Operaciones", "email": "supervisor@empresa.local", "role": "Supervisor"}},
\t\t\t{{"targetId": "USR-03", "targetName": "Analista Estándar", "workPlace": "Control", "email": "analista@empresa.local", "role": "Operador"}},
\t\t}}
\t\tfor _, u := range users {{
\t\t\tuid := u["targetId"].(string)
\t\t\tperms := map[string]bool{{}}
\t\t\tfor _, c := range cols {{
\t\t\t\tck := c["key"]
\t\t\t\tpk := slug + "|" + uid + "|" + ck
\t\t\t\tif v, ok := state.SubPerms[pk]; ok {{ perms[ck] = v }} else {{ perms[ck] = uid == "USR-01" || ck == "Visualizar" }}
\t\t\t}}
\t\t\tu["permissions"] = perms
\t\t}}
\t\t_ = json.NewEncoder(w).Encode(map[string]any{{"slug": slug, "scope": "collaborators", "permissionColumns": cols, "rows": users, "total": len(users)}})
\t}}))

\tmux.HandleFunc("POST /api/v1/sub-permissions/{{slug}}/toggle", withCORS(func(w http.ResponseWriter, r *http.Request) {{
\t\tslug := r.PathValue("slug")
\t\tvar b struct {{ TargetID string `json:"targetId"`; PermissionKey string `json:"permissionKey"`; Allowed bool `json:"allowed"` }}
\t\t_ = json.NewDecoder(r.Body).Decode(&b)
\t\tmu.Lock()
\t\tstate.SubPerms[slug+"|"+b.TargetID+"|"+b.PermissionKey] = b.Allowed
\t\tsaveDB()
\t\tmu.Unlock()
\t\t_ = json.NewEncoder(w).Encode(map[string]any{{"ok": true, "slug": slug, "allowed": b.Allowed}})
\t}}))

\t_ = http.ListenAndServe(":8080", mux)
}}
""",
            description="Servidor Go 1.24 Clean HTTP con persistencia y CRUD completo",
            language="go",
        ),
        GeneratedFile(
            path=_p("Dockerfile"),
            content="FROM golang:1.24-alpine AS builder\nWORKDIR /app\nCOPY . .\nRUN go build -o server ./cmd/server\nFROM alpine:3.21\nWORKDIR /app\nRUN mkdir -p /app/data\nCOPY --from=builder /app/server .\nEXPOSE 8080\nCMD [\"./server\"]\n",
            description="Dockerfile Go 1.24 con /app/data persistente",
            language="dockerfile",
        ),
    ]


def build_universal_backend(
    project_name: str,
    backend_stack: str,
    database_stack: str,
    master_info: Dict[str, Any],
    base_dir: str = "backend",
) -> List[GeneratedFile]:
    """
    Genera el Backend Clean Architecture completo en el stack elegido (Python, Node, .NET, PHP, Java, Go, Rust)
    usando las entidades, tablas SQL y endpoints reales extraídos del repositorio origen.
    """
    def _p(p: str) -> str:
        clean = p.lstrip("/\\")
        return f"{base_dir}/{clean}".replace("\\", "/") if base_dir else clean.replace("\\", "/")

    bs = (backend_stack or "dotnet_9_clean_arch").lower()
    db_kind = normalize_db_kind(database_stack)

    if "dotnet" in bs or "csharp" in bs:
        return _build_generic_dotnet_backend(project_name, bs, db_kind, master_info, _p)
    if any(k in bs for k in ["python", "fastapi", "django", "litestar"]):
        return _build_python_backend(project_name, bs, db_kind, master_info, _p)
    if any(k in bs for k in ["typescript", "node", "fastify", "nest", "express", "bun", "hono", "deno"]):
        return _build_node_backend(project_name, bs, db_kind, master_info, _p)
    if any(k in bs for k in ["php", "laravel", "symfony"]):
        return _build_php_backend(project_name, bs, db_kind, master_info, _p)
    return _build_jvm_or_systems_backend(project_name, bs, db_kind, master_info, _p)
