import time
import uuid
from datetime import datetime, timezone
from app.schemas.oraculo_schemas import TransmuteRequest, TransmuteResponse
from app.engine.legacy_transmuter import legacy_transmuter
from app.db.studio_store import studio_store

class ChronosEngineService:
    """
    Servicio de Inteligencia Artificial & Transmutación de Oráculo Chronos Engine (ST IA).
    Orquesta la detección de código obsoleto, genera el código moderno equivalente,
    garantiza la no regresión de reglas de negocio y produce suites de pruebas automáticas.
    """

    def transmute(self, request: TransmuteRequest, owner_email: str = "") -> TransmuteResponse:
        start_time = time.perf_counter()
        audit_id = f"ORACULO-LEGACY-{uuid.uuid4().hex[:8].upper()}"

        # 1. Analizar obsolescencia y transmutar
        scorecard, findings, transmutation = legacy_transmuter.analyze_and_transmute(
            code=request.code,
            legacy_lang=request.legacy_language,
            target_stack=request.target_modern_stack
        )

        # 2. Generar YAML de GitHub Actions para migración asistida
        action_yaml = f"""# .github/workflows/oraculo-modernization-gate.yml
name: Oráculo Chronos Legacy Modernization Gate

on:
  pull_request:
    branches: [ main, develop ]

jobs:
  legacy-regression-check:
    name: Zero-Regression Invariant Verification
    runs-on: ubuntu-latest
    steps:
      - name: Checkout Transmuted Code
        uses: actions/checkout@v4

      - name: Run Automated Regression Tests
        run: |
          echo "Ejecutando suite generada por Oráculo..."
          vendor/bin/pest || pytest tests/
"""

        elapsed_ms = round((time.perf_counter() - start_time) * 1000, 2)
        try:
            studio_store.record_audit(
                audit_id=audit_id,
                legacy_language=request.legacy_language,
                target_stack=request.target_modern_stack,
                ai_provider_used=transmutation.ai_provider_used,
                obsolescence_index=scorecard.obsolescence_index,
                owner_email=owner_email,
            )
        except Exception:
            pass

        return TransmuteResponse(
            audit_id=audit_id,
            timestamp=datetime.now(timezone.utc).isoformat(),
            duration_ms=elapsed_ms,
            scorecard=scorecard,
            findings=findings,
            transmutation=transmutation,
            github_migration_action_yaml=action_yaml
        )

chronos_service = ChronosEngineService()
