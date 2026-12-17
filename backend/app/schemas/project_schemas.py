from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any

class GeneratedFile(BaseModel):
    path: str
    content: str
    description: str = ""
    language: str = "text"

class LegacyModuleInfo(BaseModel):
    id: str
    name: str
    slug: str
    description: str
    file_count: int
    lines_of_code: int
    obsolescence_score: int
    risk_level: str  # "CRÍTICO", "ALTO", "MEDIO", "BAJO"
    detected_anti_patterns: List[str]
    is_recommended: bool = True

class ProjectInspectionRequest(BaseModel):
    source_type: str = "code"  # "zip" | "git" | "code" | "demo"
    project_name: Optional[str] = "Monolito Corporativo Legacy"
    git_url: Optional[str] = None
    git_branch: Optional[str] = "main"
    git_token: Optional[str] = None
    zip_filename: Optional[str] = None
    raw_code: Optional[str] = None
    demo_preset: Optional[str] = "ecommerce_lamp"
    legacy_stack: Optional[str] = None
    target_stack: Optional[str] = None

class ProjectInspectionResponse(BaseModel):
    project_name: str
    source_type: str
    total_files: int
    total_lines: int
    obsolescence_index: int
    legacy_stack: str
    detected_runtime: str
    estimated_cloud_saving_monthly_usd: float
    modules: List[LegacyModuleInfo]
    architecture_overview: str
    detected_secrets_count: int = 0
    ciso_security_alerts: List[str] = []
    detected_legacy_stack_id: Optional[str] = None
    recommended_target_stack_id: Optional[str] = None

class ModernizedProject(BaseModel):
    id: str
    name: str
    slug: str
    description: str
    legacy_stack: str
    target_stack: str
    frontend_stack: Optional[str] = "angular_22_signals"
    backend_stack: Optional[str] = "dotnet_9_clean_arch"
    database_stack: Optional[str] = "mssql_2022"
    architecture_mode: Optional[str] = "fullstack"  # "fullstack" | "frontend_only" | "backend_only"
    strategy: str = "modular"  # "modular" | "full"
    selected_modules: List[str] = []
    files: List[GeneratedFile]
    invariants: List[str]
    test_suite: str
    obsolescence_score: int
    speedup: str
    ram_reduction_percent: float
    deterministic_ast_ratio: float = 80.0
    semantic_ai_ratio: float = 20.0
    download_url: str
    created_at: str
    owner_email: Optional[str] = "director@softwaretech.io"
    source_zip_filename: Optional[str] = None
    source_dir: Optional[str] = None
    public_subdir: Optional[str] = "public"
    binary_assets_count: int = 0

class ModernizeRequest(BaseModel):
    name: str
    legacy_stack: str = "asp_net_webforms"
    target_stack: str = "angular_22_signals"
    frontend_stack: Optional[str] = "angular_22_signals"
    backend_stack: Optional[str] = "dotnet_9_clean_arch"
    database_stack: Optional[str] = "mssql_2022"
    architecture_mode: Optional[str] = "fullstack"  # "fullstack" | "frontend_only" | "backend_only"
    strategy: str = "modular"  # "modular" | "full"
    selected_modules: List[str] = []
    source_type: str = "code"  # "zip" | "git" | "code" | "demo"
    legacy_code: Optional[str] = ""
    git_url: Optional[str] = None
    git_branch: Optional[str] = "main"
    git_token: Optional[str] = None
    zip_filename: Optional[str] = None
    description: Optional[str] = "Proyecto de modernización de código legacy"
    owner_email: Optional[str] = "director@softwaretech.io"

class GitHubSyncRequest(BaseModel):
    github_token: str
    repository_name: str
    is_private: bool = True
