# Oráculo Chronos Engine (ST IA) — Arquitectura de Modernización Legacy

**Software Technologies • División de Inteligencia Artificial & Ingeniería de Modernización**  
**Folio Oficial:** `ST-PRD-04-ORACULO`  
**Versión:** 3.0.0  
**Líder Técnico / PMP:** Miguel Ángel Ibarra Flores  
**Clasificación:** Confidencial Corporativo // Modernización Segura & AST

---

## 💎 El Gran Dolor del Mercado: El Terror a Migrar Código Obsoleto

En el mercado corporativo actual, miles de empresas e instituciones operan con **sistemas legacy de misión crítica** desarrollados hace 8, 12 o 15 años (monolitos en ASP.NET WebForms, PHP 5.x con `mysql_*`, Visual Basic 6, Node.js con callback hell, AngularJS 1.x, Python 2.7 y SQL procedural).

Las organizaciones están paralizadas por **tres grandes temores**:
1. **El Terror a la Caída Operativa:** *"Si tocamos el código de facturación o permisos que dejó el programador hace 10 años, el sistema colapsará."*
2. **La Pesadilla de la Reescritura Manual:** Reescribir desde cero toma de 12 a 18 meses, cuesta millones y conlleva alto riesgo de regresión funcional.
3. **Deuda Técnica y Vulnerabilidades:** Las plataformas obsoletas no reciben parches, dificultan contratar talento y exponen vulnerabilidades (SQLi, credenciales quemadas, falta de control de acceso).

---

## 🏛️ Pipeline Técnico de Oráculo Chronos Engine

1. **Ingesta y Descubrimiento (`legacy_deep_extractor.py`, `universal_extractor.py`):**
   * Analiza repositorios ZIP, URLs Git o código directo para detectar stack real sin sesgos, extraer pantallas, formularios, modales, grids con paginación/ordenamiento, matrices de sub-permisos (`permission_submatrix`) y tablas SQL.
2. **Transmutación Determinista + IA (`legacy_transmuter.py`, `ai_chronos_engine.py`, `screen_transpiler.py`):**
   * Preserva reglas de negocio e invariantes matemáticas, sanitiza consultas hacia consultas parametrizadas, conserva tema visual CSS/colores y permite refinamiento asistido por IA (Gemini / Claude) o ejecución determinista `$0`.
3. **Generación Multi-Stack (`project_generator.py`, `universal_frontend_builder.py`, `universal_backend_builder.py`, `dotnet_enterprise_builder.py`, `angular_*`):**
   * Ensambla frontend moderno (Angular 22 Zoneless, React 19, Vue 3.5, Blazor, Flutter, HTMX), backend tipado (.NET 9 Clean Arch, FastAPI, Laravel 12, TypeScript Fastify, Go, Rust, Spring Boot), migraciones SQL + ETL y conectores empresariales (SAP SOAP, SAT CFDI, SMTP).
4. **Empaquetado, Seguridad y Strangler Fig (`project_packager.py`, `studio_store.py`):**
   * Persistencia SQLite con JWT, cifrado Fernet de API keys, PIN 2FA para operaciones sensibles, `docker-compose.yml`, proxy Nginx Strangler Fig, workflows CI/CD y exportación ZIP / push atómico a GitHub.

---

## 🎨 Paleta Cromática Institucional (Basada en el Logotipo Oficial)

El imagotipo oficial de Oráculo en [`Logotipos e Imagenes/Oraculo - SOFTWARE TECHNOLOGIES IA/`](file:///C:/Software%20Technologies/Logotipos%20e%20Imagenes/Oraculo%20-%20SOFTWARE%20TECHNOLOGIES%20IA) se basa en un degradado cósmico de alto impacto:

* **Violeta Eléctrico / Púrpura Real (`#7000E0` - `#8B5CF6`):** Inteligencia analítica profunda, transmutación AST y precisión matemática.
* **Rosa Cósmico / Coral Carmesí (`#E11D48` - `#FB7185` - `#D85860`):** Erradicación de deuda técnica y dinamismo de última generación.
* **Cyber Obsidian / Chronos Void (`#06070D` - `#0A0D18` - `#13172E`):** Fondos de alta densidad para legibilidad ejecutiva.
* **Sello Co-Branding:** *"Engineered by Software Technologies"*.
