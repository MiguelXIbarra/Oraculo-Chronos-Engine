# Oráculo Chronos Engine (ST IA) — Modernización Legacy

**Software Technologies • Ecosistema Propietario de Software de Ingeniería**

> Plataforma de Inteligencia Artificial y Análisis AST para la Modernización y Transmutación Segura de Código Obsoleto a Tecnologías de Nueva Generación, con Preservación de Invariantes de Negocio y Cero Regresiones.

---

## ⚡ El Problema que Resuelve: Erradicar el Terror a Tocar Código Legacy

Miles de empresas operan sobre código heredado (ASP.NET WebForms, PHP 5.x, VB6, AngularJS, Python 2.7, HTML/SQL procedural) que nadie se atreve a tocar por temor a romper la facturación o la operación diaria.

**Oráculo Chronos Engine transforma y moderniza ese código en cuestión de minutos:**
* **Extracción Profunda Multi-Stack:** Inspecciona archivos `.zip`, repositorios o fragmentos para extraer pantallas, formularios, matrices de sub-permisos, reglas de negocio, CSS/identidad visual y esquemas SQL reales.
* **Transmutación Full-Stack:** Genera arquitecturas modernas limpias en **Angular 22 (Zoneless/Signals)**, **React 19**, **Vue 3.5**, **Blazor .NET 9**, **Flutter**, **HTMX**, con backends en **.NET 9 Clean Architecture**, **FastAPI (Python 3.12+)**, **Laravel 12 / PHP 8.4**, **TypeScript Fastify**, **Go 1.24**, **Rust Axum** o **Spring Boot**, y DDL para **PostgreSQL**, **SQL Server**, **MySQL** o **SQLite** con migraciones versionadas y ETL.
* **Preservación de Invariantes y Seguridad:** Sanitiza consultas vulnerables hacia consultas parametrizadas, protege secretos en `.env.example`, incluye conectores empresariales (SAP SOAP, SAT CFDI, SMTP) y genera suites de pruebas automáticas (`Pest`, `Vitest`, `Pytest`, `xUnit`).
* **Coexistencia Strangler Fig:** Genera configuraciones Docker, Nginx reverse proxy y workflows CI/CD para migración gradual sin tiempo de inactividad.
* **Identidad Visual Corporativa:** Diseñado con la cromática oficial de Oráculo (**Violeta Eléctrico `#7000E0` y Rosa Cósmico `#E11D48`**).

---

## 📁 Estructura del Proyecto

```text
C:\Software Technologies\Desarrollo de Software Corporativo\Oraculo-Chronos-Engine\
├── 📂 backend/                      # Motor FastAPI (Python) + SQLite studio_store
│   ├── app/
│   │   ├── api/routes/              # Endpoints: projects, audit, presets, auth
│   │   ├── core/                    # Configuración y CORS
│   │   ├── db/                      # Persistencia SQLite (usuarios, PIN 2FA, AI keys cifradas, proyectos)
│   │   ├── engine/                  # Extractores legacy/universales y builders multi-stack
│   │   ├── schemas/                 # Modelos Pydantic v2 (oraculo_schemas, project_schemas)
│   │   └── services/                # ai_chronos_engine.py
│   ├── tests/                       # Suite pytest (test_engine.py)
│   ├── Dockerfile
│   └── requirements.txt
├── 📂 frontend/                     # Cockpit Next.js 16 (TypeScript + Tailwind CSS)
├── 📂 docs/                         # ARCHITECTURE.md y B2B_EXECUTIVE_DECK.md
├── .env.example
├── docker-compose.yml
└── run_dev.bat
```

---

## 🚀 Puesta en Marcha Rápida (Local)

Haz doble clic en [`run_dev.bat`](file:///C:/Software%20Technologies/Desarrollo%20de%20Software%20Corporativo/Oraculo-Chronos-Engine/run_dev.bat):
* **Web Cockpit:** `http://localhost:3001`
* **Backend API Engine:** `http://localhost:8006`
* **Swagger OpenAPI Docs:** `http://localhost:8006/docs`

### Pruebas Automatizadas (`pytest`)
```bash
cd backend
python -m pytest -q
```
