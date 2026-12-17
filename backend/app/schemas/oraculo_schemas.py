from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from enum import Enum

class LegacyRiskLevel(str, Enum):
    CRITICAL_LEGACY = "CRITICAL_LEGACY" # Código con >7 años de rezago, frameworks sin soporte
    HIGH_DEBT = "HIGH_DEBT"             # Monolito con dependencias deprecadas y sin tipado
    MODERATE_DEBT = "MODERATE_DEBT"     # Código funcional pero con tecnologías anteriores
    MODERNIZED = "MODERNIZED"           # Código de última generación (PHP 8.4, TS 5.5, Python 3.12+)

class ObsoletePatternType(str, Enum):
    DEPRECATED_SYNTAX = "DEPRECATED_SYNTAX"       # mysql_query, var, callback hell, urllib2
    LACK_OF_TYPING = "LACK_OF_TYPING"             # Código dinámico propenso a errores en runtime
    SPAGHETTI_MONOLITH = "SPAGHETTI_MONOLITH"     # Lógica de negocio mezclada con presentación/SQL
    UNHANDLED_CONCURRENCY = "UNHANDLED_CONCURRENCY" # Código no preparado para async / multi-core
    SECURITY_CVE_RISK = "SECURITY_CVE_RISK"       # Bibliotecas y patrones vulnerables a inyección

class ObsoleteFinding(BaseModel):
    id: str
    title: str
    type: ObsoletePatternType
    severity: str
    line_number: int
    legacy_code_snippet: str
    obsolescence_reason: str
    business_fear_factor: str  # El temor que la empresa tiene (ej. "Miedo a que falle la facturación si se toca")
    modern_replacement: str

class TransmutationResult(BaseModel):
    id: str
    title: str
    legacy_stack: str
    target_modern_stack: str
    modern_code: str
    diff_unified: str
    business_logic_invariants_preserved: List[str]
    automated_regression_tests: str
    performance_gain_multiplier: str  # ej. "4.2x más rápido"
    ram_reduction_percent: float
    ai_provider_used: str = "deterministic_ast"
    semantic_notes: List[str] = []

class LegacyAuditScorecard(BaseModel):
    obsolescence_index: int = Field(ge=0, le=100) # 0 = moderno, 100 = código cavernícola
    modernization_readiness_score: int             # 0 a 100
    legacy_years_gap: float                        # Años de rezago tecnológico estimado
    developer_hiring_friction_level: str           # Dificultad para contratar talento
    maintenance_cost_multiplier: str               # 3.5x más caro de mantener
    migration_safety_rating: str                   # "100% SEGURO CON REGRESIÓN CERO"
    boardroom_recommendation: str

class TransmuteRequest(BaseModel):
    code: str
    legacy_language: str = "php_legacy"
    target_modern_stack: str = "laravel_11_php84"
    company_name: Optional[str] = "Empresa Cliente"
    monthly_maintenance_budget_usd: float = 12000.0

class TransmuteResponse(BaseModel):
    audit_id: str
    timestamp: str
    duration_ms: float
    scorecard: LegacyAuditScorecard
    findings: List[ObsoleteFinding]
    transmutation: TransmutationResult
    github_migration_action_yaml: str

class ModernizationPreset(BaseModel):
    id: str
    title: str
    legacy_tech: str
    target_tech: str
    business_fear: str
    legacy_code: str
    target_code: str
    category: str
