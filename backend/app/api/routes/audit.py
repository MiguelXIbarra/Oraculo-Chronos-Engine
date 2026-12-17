from typing import Any, Dict
from fastapi import APIRouter, Depends, HTTPException
from app.api.deps import get_current_user
from app.schemas.oraculo_schemas import TransmuteRequest, TransmuteResponse
from app.services.ai_chronos_engine import chronos_service

router = APIRouter(prefix="/audit", tags=["Modernization & Transmutation"])


@router.post("/analyze", response_model=TransmuteResponse)
def run_transmutation(
    request: TransmuteRequest,
    current_user: Dict[str, Any] = Depends(get_current_user),
):
    """
    Ejecuta el escaneo de obsolescencia y transmutación de Oráculo Chronos Engine:
    - Detección de patrones deprecados y riesgos de seguridad legacy
    - Evaluación del factor de temor empresarial (Business Fear Factor)
    - Transmutación a código moderno de última generación con tipado estricto
    - Generación de pruebas automatizadas de no regresión
    - Garantía matemática de preservación de reglas de negocio
    """
    try:
        return chronos_service.transmute(request, owner_email=current_user["email"])
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error durante la transmutación de código: {str(e)}")

@router.get("/health")
def health_check():
    return {
        "status": "online",
        "engine": "Oráculo Chronos Engine (ST IA) - Modernization & Transmutation Platform",
        "version": "3.0.0",
        "specialization": "Legacy-to-Modern Safe Transmutation & Zero-Downtime Migration"
    }
