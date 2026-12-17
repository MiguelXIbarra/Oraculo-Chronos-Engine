"use client";

import React, { useEffect, useState } from "react";
import { CheckCircle2, Cpu, RefreshCw, ShieldCheck, Sparkles, Trash2, X, AlertTriangle } from "lucide-react";

interface AiSettingsPublic {
  provider: string;
  model: string;
  has_gemini_key: boolean;
  has_anthropic_key: boolean;
  gemini_key_masked?: string;
  anthropic_key_masked?: string;
  gemini_source?: string;
  anthropic_source?: string;
  active_mode: string;
  can_manage?: boolean;
  updated_at: string;
}

export default function EngineSettingsModal({
  open,
  onClose,
  apiBase,
  authToken,
  isAdmin,
  onAuthRequired,
  onUpdated,
}: {
  open: boolean;
  onClose: () => void;
  apiBase: string;
  authToken: string | null;
  isAdmin?: boolean;
  onAuthRequired?: () => void;
  onUpdated?: (settings: AiSettingsPublic) => void;
}) {
  const [loading, setLoading] = useState(false);
  const [saving, setSaving] = useState(false);
  const [testing, setTesting] = useState(false);
  const [provider, setProvider] = useState("auto");
  const [model, setModel] = useState("gemini-2.5-flash");
  const [geminiKey, setGeminiKey] = useState("");
  const [anthropicKey, setAnthropicKey] = useState("");
  const [current, setCurrent] = useState<AiSettingsPublic | null>(null);
  const [feedback, setFeedback] = useState<{ ok: boolean; text: string } | null>(null);
  const [audits, setAudits] = useState<any[]>([]);

  const authHeaders = (): Record<string, string> =>
    authToken ? { Authorization: `Bearer ${authToken}` } : {};

  const loadSettings = async () => {
    if (!authToken) {
      setFeedback({ ok: false, text: "Inicia sesión para consultar la configuración del motor." });
      return;
    }
    setLoading(true);
    try {
      const settingsEndpoint = isAdmin ? "/api/auth/ai-settings" : "/api/auth/ai-status";
      const [sRes, aRes] = await Promise.all([
        fetch(`${apiBase}${settingsEndpoint}`, { headers: authHeaders() }),
        fetch(`${apiBase}/api/auth/audits`, { headers: authHeaders() }),
      ]);
      if (sRes.status === 401 || aRes.status === 401) {
        onAuthRequired?.();
        setFeedback({ ok: false, text: "Sesión expirada. Inicia sesión nuevamente." });
        return;
      }
      if (sRes.ok) {
        const d: AiSettingsPublic = await sRes.json();
        setCurrent(d);
        setProvider(d.provider || "auto");
        setModel(d.model || "gemini-2.5-flash");
      }
      if (aRes.ok) {
        setAudits(await aRes.json());
      }
    } catch {
      setFeedback({ ok: false, text: "No se pudo consultar la configuración del motor." });
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (open) {
      setFeedback(null);
      setGeminiKey("");
      setAnthropicKey("");
      loadSettings();
    }
  }, [open, authToken, isAdmin]);

  if (!open) return null;

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!authToken || !isAdmin) return;
    setSaving(true);
    setFeedback(null);
    try {
      const payload: Record<string, any> = { provider, model };
      if (geminiKey.trim()) payload.gemini_api_key = geminiKey.trim();
      if (anthropicKey.trim()) payload.anthropic_api_key = anthropicKey.trim();
      const res = await fetch(`${apiBase}/api/auth/ai-settings`, {
        method: "PUT",
        headers: { "Content-Type": "application/json", ...authHeaders() },
        body: JSON.stringify(payload),
      });
      if (res.status === 401) {
        onAuthRequired?.();
        setFeedback({ ok: false, text: "Sesión expirada. Inicia sesión nuevamente." });
        return;
      }
      if (res.ok) {
        const d: AiSettingsPublic = await res.json();
        setCurrent(d);
        setGeminiKey("");
        setAnthropicKey("");
        onUpdated?.(d);
        setFeedback({ ok: true, text: `Configuración cifrada y guardada en SQLite. Modo activo: ${d.active_mode}` });
      } else {
        const err = await res.json().catch(() => ({}));
        setFeedback({ ok: false, text: err?.detail || "Error al guardar la configuración IA." });
      }
    } catch {
      setFeedback({ ok: false, text: "Error de red al guardar configuración." });
    } finally {
      setSaving(false);
    }
  };

  const handleClearKey = async (which: "gemini" | "anthropic") => {
    if (!authToken || !isAdmin) return;
    setSaving(true);
    setFeedback(null);
    try {
      const res = await fetch(`${apiBase}/api/auth/ai-settings`, {
        method: "PUT",
        headers: { "Content-Type": "application/json", ...authHeaders() },
        body: JSON.stringify(
          which === "gemini" ? { clear_gemini_key: true } : { clear_anthropic_key: true }
        ),
      });
      if (res.ok) {
        const d: AiSettingsPublic = await res.json();
        setCurrent(d);
        onUpdated?.(d);
        setFeedback({
          ok: true,
          text: `Llave de ${which === "gemini" ? "Gemini" : "Anthropic"} eliminada de SQLite.`,
        });
      }
    } catch {
      setFeedback({ ok: false, text: "No se pudo revocar la llave." });
    } finally {
      setSaving(false);
    }
  };

  const handleTest = async () => {
    if (!authToken || !isAdmin) return;
    setTesting(true);
    setFeedback(null);
    try {
      const res = await fetch(`${apiBase}/api/auth/ai-settings/test`, {
        method: "POST",
        headers: authHeaders(),
      });
      const d = await res.json();
      setFeedback({ ok: !!d.ok, text: d.message || "Prueba completada." });
    } catch {
      setFeedback({ ok: false, text: "No se pudo probar la conectividad con el proveedor." });
    } finally {
      setTesting(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 bg-black/85 backdrop-blur-md flex items-center justify-center p-4 overflow-y-auto">
      <div className="bg-[#0e131d] border border-[#7000e0]/40 rounded-2xl max-w-2xl w-full p-6 flex flex-col gap-5 shadow-2xl relative my-auto">
        <button
          onClick={onClose}
          className="absolute top-5 right-5 text-slate-400 hover:text-white p-1 cursor-pointer transition-colors"
        >
          <X className="h-5 w-5" />
        </button>

        <div className="flex items-center gap-3">
          <div className="h-10 w-10 rounded-xl bg-[#7000e0]/20 border border-[#7000e0]/40 flex items-center justify-center text-[#c084fc]">
            <Sparkles className="h-5 w-5" />
          </div>
          <div>
            <h3 className="text-base font-bold text-white">Motor Híbrido AST + IA Semántica (Bóveda Cifrada)</h3>
            <p className="text-xs text-slate-400">
              Por defecto Oráculo opera a $0 tokens mediante compilación AST determinista. Las llaves se almacenan cifradas en SQLite (Fernet AES-128).
            </p>
          </div>
        </div>

        {loading ? (
          <div className="p-6 text-center text-xs text-slate-400 flex items-center justify-center gap-2">
            <RefreshCw className="h-4 w-4 animate-spin" />
            <span>Cargando configuración...</span>
          </div>
        ) : !isAdmin ? (
          <div className="space-y-3 text-xs">
            <div className="p-4 rounded-xl bg-[#131b2a] border border-white/10 space-y-2">
              <div className="flex items-center justify-between">
                <span className="text-slate-400">Modo Activo del Motor:</span>
                <span className="font-mono font-bold text-emerald-400">{current?.active_mode || "deterministic_ast"}</span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-slate-400">Modelo Preferido:</span>
                <span className="font-mono text-white">{current?.model || "gemini-2.5-flash"}</span>
              </div>
              <p className="text-[11px] text-amber-300/90 pt-2 border-t border-white/5">
                La configuración de proveedores y API Keys globales solo puede ser editada por el Administrador del estudio.
              </p>
            </div>
            {feedback && (
              <div className={`p-3 rounded-xl border flex items-center gap-2 ${feedback.ok ? "bg-emerald-500/10 border-emerald-500/30 text-emerald-400" : "bg-amber-500/10 border-amber-500/30 text-amber-300"}`}>
                {feedback.ok ? <CheckCircle2 className="h-4 w-4 shrink-0" /> : <AlertTriangle className="h-4 w-4 shrink-0" />}
                <span>{feedback.text}</span>
              </div>
            )}
          </div>
        ) : (
          <form onSubmit={handleSave} className="space-y-4 text-xs">
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
              <div className="space-y-1">
                <label className="font-bold text-slate-300">Modo de Ejecución</label>
                <select
                  value={provider}
                  onChange={(e) => setProvider(e.target.value)}
                  className="w-full bg-[#131b2a] border border-white/10 rounded-xl px-3 py-2 text-white focus:outline-none focus:border-[#7000e0]"
                >
                  <option value="auto">Híbrido Inteligente (AST $0 + IA si hay llave)</option>
                  <option value="gemini">Google Gemini Semántico (Fallback AST)</option>
                  <option value="anthropic">Anthropic Claude Semántico (Fallback AST)</option>
                  <option value="deterministic">Solo AST Determinista ($0 Tokens estricto)</option>
                </select>
              </div>
              <div className="space-y-1">
                <label className="font-bold text-slate-300">Modelo Preferido</label>
                <input
                  type="text"
                  value={model}
                  onChange={(e) => setModel(e.target.value)}
                  placeholder="gemini-2.5-flash"
                  className="w-full bg-[#131b2a] border border-white/10 rounded-xl px-3 py-2 text-white font-mono focus:outline-none focus:border-[#7000e0]"
                />
              </div>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
              <div className="space-y-1">
                <label className="font-bold text-slate-300 flex items-center justify-between gap-2">
                  <span>Gemini API Key</span>
                  {current?.has_gemini_key && (
                    <span className="flex items-center gap-1.5 text-[10px] font-mono text-emerald-400">
                      <span>{current.gemini_key_masked} ({current.gemini_source})</span>
                      {current.gemini_source === "studio" && (
                        <button
                          type="button"
                          onClick={() => handleClearKey("gemini")}
                          className="text-rose-400 hover:text-rose-300 cursor-pointer"
                          title="Revocar llave Gemini guardada"
                        >
                          <Trash2 className="h-3 w-3" />
                        </button>
                      )}
                    </span>
                  )}
                </label>
                <input
                  type="password"
                  value={geminiKey}
                  onChange={(e) => setGeminiKey(e.target.value)}
                  placeholder={current?.has_gemini_key ? "Dejar vacío para conservar actual" : "AIza..."}
                  className="w-full bg-[#131b2a] border border-white/10 rounded-xl px-3 py-2 text-white font-mono focus:outline-none focus:border-[#7000e0]"
                />
              </div>
              <div className="space-y-1">
                <label className="font-bold text-slate-300 flex items-center justify-between gap-2">
                  <span>Anthropic API Key</span>
                  {current?.has_anthropic_key && (
                    <span className="flex items-center gap-1.5 text-[10px] font-mono text-emerald-400">
                      <span>{current.anthropic_key_masked} ({current.anthropic_source})</span>
                      {current.anthropic_source === "studio" && (
                        <button
                          type="button"
                          onClick={() => handleClearKey("anthropic")}
                          className="text-rose-400 hover:text-rose-300 cursor-pointer"
                          title="Revocar llave Anthropic guardada"
                        >
                          <Trash2 className="h-3 w-3" />
                        </button>
                      )}
                    </span>
                  )}
                </label>
                <input
                  type="password"
                  value={anthropicKey}
                  onChange={(e) => setAnthropicKey(e.target.value)}
                  placeholder={current?.has_anthropic_key ? "Dejar vacío para conservar actual" : "sk-ant-..."}
                  className="w-full bg-[#131b2a] border border-white/10 rounded-xl px-3 py-2 text-white font-mono focus:outline-none focus:border-[#7000e0]"
                />
              </div>
            </div>

            {feedback && (
              <div className={`p-3 rounded-xl border flex items-center gap-2 ${feedback.ok ? "bg-emerald-500/10 border-emerald-500/30 text-emerald-400" : "bg-amber-500/10 border-amber-500/30 text-amber-300"}`}>
                {feedback.ok ? <CheckCircle2 className="h-4 w-4 shrink-0" /> : <AlertTriangle className="h-4 w-4 shrink-0" />}
                <span>{feedback.text}</span>
              </div>
            )}

            <div className="flex items-center justify-between gap-2 pt-2">
              <button
                type="button"
                onClick={handleTest}
                disabled={testing}
                className="px-4 py-2 rounded-xl bg-white/5 hover:bg-white/10 text-slate-200 border border-white/10 font-bold cursor-pointer flex items-center gap-2"
              >
                {testing ? <RefreshCw className="h-3.5 w-3.5 animate-spin" /> : <Cpu className="h-3.5 w-3.5 text-[#c084fc]" />}
                <span>Probar Conectividad</span>
              </button>

              <button
                type="submit"
                disabled={saving}
                className="px-5 py-2 rounded-xl bg-gradient-to-r from-[#7000e0] to-[#d85860] text-white font-bold cursor-pointer flex items-center gap-2"
              >
                {saving ? <RefreshCw className="h-3.5 w-3.5 animate-spin" /> : <ShieldCheck className="h-3.5 w-3.5" />}
                <span>Guardar Configuración</span>
              </button>
            </div>
          </form>
        )}

        {audits.length > 0 && (
          <div className="border-t border-white/10 pt-3">
            <span className="text-[11px] font-bold uppercase tracking-wider text-slate-400">
              Últimas Auditorías Registradas en SQLite ({audits.length})
            </span>
            <div className="mt-2 max-h-32 overflow-y-auto space-y-1">
              {audits.slice(0, 6).map((a) => (
                <div key={a.id} className="flex items-center justify-between px-3 py-1.5 rounded-lg bg-[#131b2a] border border-white/5 text-[11px] font-mono">
                  <span className="text-white">{a.audit_id}</span>
                  <span className="text-slate-400">{a.legacy_language} → {a.target_stack}</span>
                  <span className="text-[#c084fc]">{a.ai_provider_used}</span>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
