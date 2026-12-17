"use client";

import React, { useEffect, useRef, useState, useCallback } from "react";
import { Activity, Radio, Cpu, Sparkles, Terminal } from "lucide-react";

interface LiveTelemetryOscilloscopeProps {
  userEmail?: string;
  userOrg?: string;
  onQuickSelectDemo?: (demoId: "ecommerce_lamp" | "fintech_node" | "erp_django" | "softwaretech_web" | "mendoza_payments" | "grupoindustrial_erp" | "custom_benchmark") => void;
}

export type ChannelType = "vital" | "logic" | "fft";

export default function LiveTelemetryOscilloscope({ userEmail, userOrg, onQuickSelectDemo }: LiveTelemetryOscilloscopeProps) {
  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const containerRef = useRef<HTMLDivElement | null>(null);

  const [channel, setChannel] = useState<ChannelType>("vital");
  const [isHovering, setIsHovering] = useState(false);
  const [cursorPos, setCursorPos] = useState<{ x: number; y: number; val: number; ms: number }>({ x: 0, y: 0, val: 0, ms: 0 });
  const [pulseRipples, setPulseRipples] = useState<{ x: number; y: number; radius: number; alpha: number }[]>([]);

  // Referencias para la animación continua a 60 FPS
  const animFrameRef = useRef<number | null>(null);
  const timeRef = useRef<number>(0);
  const channelRef = useRef<ChannelType>(channel);
  const ripplesRef = useRef<{ x: number; y: number; radius: number; alpha: number }[]>([]);

  useEffect(() => {
    channelRef.current = channel;
  }, [channel]);

  // Generador de la forma de onda de "señal de vida" / vital signs ECG continuo
  const getWaveY = useCallback((x: number, t: number, width: number, height: number, ch: ChannelType): number => {
    const centerY = height / 2;

    if (ch === "vital") {
      // Onda continua de señal de vida / ritmo cardíaco telemetría (ECG auténtico en movimiento)
      // Período de ciclo en píxeles (longitud de onda)
      const cycleLength = 320;
      // Posición espacial desplazada por el tiempo continuo (flujo de derecha a izquierda)
      const u = (x + t * 140) % cycleLength;
      const normalizedU = u / cycleLength; // 0.0 a 1.0

      // Micro-vibración basal (ruido biológico / portadora cuántica)
      let baselineNoise = Math.sin(x * 0.08 + t * 3) * 2.2 + Math.cos(x * 0.03 - t * 2) * 1.5;

      let ecgDeflection = 0;

      // 1. Onda P (pequeña elevación previa ~0.38 - 0.44)
      if (normalizedU >= 0.38 && normalizedU < 0.44) {
        const pPhase = (normalizedU - 0.38) / 0.06;
        ecgDeflection = -Math.sin(pPhase * Math.PI) * 11;
      }
      // 2. Complejo QRS (el pulso vital característico ~0.48 - 0.56)
      else if (normalizedU >= 0.48 && normalizedU < 0.50) {
        // Onda Q (pequeña deflexión negativa)
        const qPhase = (normalizedU - 0.48) / 0.02;
        ecgDeflection = Math.sin(qPhase * Math.PI) * 12;
      } else if (normalizedU >= 0.50 && normalizedU < 0.53) {
        // Onda R (pico agudo y alto hacia arriba - la señal de vida)
        const rPhase = (normalizedU - 0.50) / 0.03;
        ecgDeflection = -Math.sin(rPhase * Math.PI) * 58;
      } else if (normalizedU >= 0.53 && normalizedU < 0.56) {
        // Onda S (caída profunda bajo la línea base)
        const sPhase = (normalizedU - 0.53) / 0.03;
        ecgDeflection = Math.sin(sPhase * Math.PI) * 26;
      }
      // 3. Onda T (repolarización ventricular ~0.62 - 0.72)
      else if (normalizedU >= 0.62 && normalizedU < 0.72) {
        const tPhase = (normalizedU - 0.62) / 0.10;
        ecgDeflection = -Math.sin(tPhase * Math.PI) * 18;
      }

      return centerY + ecgDeflection + baselineNoise;
    }

    if (ch === "logic") {
      // Tren de pulsos lógicos digitales (bus TTL de datos AST en movimiento continuo)
      const bitWidth = 45;
      const streamX = x + t * 160;
      const bitIndex = Math.floor(streamX / bitWidth);
      const subBit = (streamX % bitWidth) / bitWidth;

      // Generador pseudoaleatorio determinista por bitIndex
      const hash1 = Math.sin(bitIndex * 12.9898 + 78.233) * 43758.5453;
      const isHigh1 = (hash1 - Math.floor(hash1)) > 0.45;

      const hash2 = Math.sin((bitIndex + 1) * 12.9898 + 78.233) * 43758.5453;
      const isHigh2 = (hash2 - Math.floor(hash2)) > 0.45;

      const amp = 34;
      const y1 = isHigh1 ? centerY - amp : centerY + amp;
      const y2 = isHigh2 ? centerY - amp : centerY + amp;

      // Slew-rate de transición rápida (bordes limpios pero realistas)
      if (subBit > 0.88) {
        const transition = (subBit - 0.88) / 0.12;
        return y1 + (y2 - y1) * transition;
      }
      return y1;
    }

    // FFT: Espectro Armónico Multimodal (onda acústica / RF con armónicos móviles)
    const baseW = 0.015;
    const wave1 = Math.sin(x * baseW - t * 4.5) * 28;
    const wave2 = Math.sin(x * (baseW * 2.3) + t * 3.2) * 14;
    const wave3 = Math.cos(x * (baseW * 4.7) - t * 6.1) * 8;
    const envelope = 0.85 + 0.15 * Math.sin(x * 0.005 + t);

    return centerY + (wave1 + wave2 + wave3) * envelope;
  }, []);

  // Bucle de Renderizado de Alta Tasa (60 FPS)
  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;

    let isRunning = true;
    let lastTimestamp = performance.now();

    const render = (now: number) => {
      if (!isRunning) return;
      const delta = (now - lastTimestamp) / 1000;
      lastTimestamp = now;

      // Incremento temporal continuo (suave y sin saltos)
      timeRef.current += Math.min(delta, 0.05);
      const t = timeRef.current;

      const ctx = canvas.getContext("2d");
      if (ctx) {
        const dpr = window.devicePixelRatio || 1;
        const width = canvas.width / dpr;
        const height = canvas.height / dpr;

        // Limpieza de pantalla con fondo obsidian profundo
        ctx.save();
        ctx.scale(dpr, dpr);
        ctx.fillStyle = "#050811";
        ctx.fillRect(0, 0, width, height);

        // 1. Retícula de Osciloscopio Digital (Estilo Revolut Dark Mode)
        const gridSize = 28;
        ctx.lineWidth = 1;
        ctx.strokeStyle = "rgba(255, 255, 255, 0.04)";

        // Líneas verticales
        for (let x = 0; x <= width; x += gridSize) {
          ctx.beginPath();
          ctx.moveTo(x, 0);
          ctx.lineTo(x, height);
          ctx.stroke();
        }

        // Líneas horizontales
        for (let y = 0; y <= height; y += gridSize) {
          ctx.beginPath();
          ctx.moveTo(0, y);
          ctx.lineTo(width, y);
          ctx.stroke();
        }

        // Eje central punteado (Cero Voltios de referencia)
        const centerY = height / 2;
        ctx.setLineDash([3, 5]);
        ctx.strokeStyle = "rgba(255, 255, 255, 0.12)";
        ctx.beginPath();
        ctx.moveTo(0, centerY);
        ctx.lineTo(width, centerY);
        ctx.stroke();
        ctx.setLineDash([]); // Reset line dash

        // 2. Haz de Barrido Láser Holográfico (Sweep beam suave que recorre la pantalla)
        const sweepSpeed = 0.28; // ciclo completo cada ~3.5s
        const sweepX = ((t * sweepSpeed) % 1) * width;
        const sweepGrad = ctx.createLinearGradient(sweepX - 80, 0, sweepX + 20, 0);
        sweepGrad.addColorStop(0, "rgba(168, 85, 247, 0)");
        sweepGrad.addColorStop(0.8, "rgba(168, 85, 247, 0.06)");
        sweepGrad.addColorStop(1, "rgba(255, 255, 255, 0.15)");

        ctx.fillStyle = sweepGrad;
        ctx.fillRect(Math.max(0, sweepX - 80), 0, Math.min(width, 100), height);

        // 3. Cálculo de la Trayectoria de la Onda Móvil
        const ch = channelRef.current;
        const points: { x: number; y: number }[] = [];
        const stepX = 2; // Granularidad densa para trazado ultra-nítido

        for (let x = 0; x <= width; x += stepX) {
          const y = getWaveY(x, t, width, height, ch);
          points.push({ x, y });
        }

        // 4. Relleno de Área Degradada Bajo la Curva (Estilo Gráfica Financiera Revolut)
        if (points.length > 0) {
          const areaGrad = ctx.createLinearGradient(0, centerY - 60, 0, height);
          if (ch === "vital") {
            areaGrad.addColorStop(0, "rgba(168, 85, 247, 0.22)"); // Lavanda/Púrpura brillante
            areaGrad.addColorStop(0.5, "rgba(112, 0, 224, 0.08)");
            areaGrad.addColorStop(1, "rgba(5, 8, 17, 0)");
          } else if (ch === "logic") {
            areaGrad.addColorStop(0, "rgba(52, 211, 153, 0.20)"); // Esmeralda bio-lógica
            areaGrad.addColorStop(0.5, "rgba(16, 185, 129, 0.06)");
            areaGrad.addColorStop(1, "rgba(5, 8, 17, 0)");
          } else {
            areaGrad.addColorStop(0, "rgba(56, 189, 248, 0.22)"); // Cyan cuántico
            areaGrad.addColorStop(0.5, "rgba(14, 165, 233, 0.07)");
            areaGrad.addColorStop(1, "rgba(5, 8, 17, 0)");
          }

          ctx.beginPath();
          ctx.moveTo(points[0].x, points[0].y);
          for (let i = 1; i < points.length; i++) {
            ctx.lineTo(points[i].x, points[i].y);
          }
          ctx.lineTo(width, height);
          ctx.lineTo(0, height);
          ctx.closePath();
          ctx.fillStyle = areaGrad;
          ctx.fill();
        }

        // 5. Trazado del Trazo de la Onda Luminiscente Principal
        if (points.length > 0) {
          // Halo de resplandor (Glow)
          ctx.save();
          ctx.shadowBlur = 10;
          if (ch === "vital") {
            ctx.shadowColor = "rgba(216, 180, 254, 0.9)";
            ctx.strokeStyle = "#f3e8ff";
          } else if (ch === "logic") {
            ctx.shadowColor = "rgba(110, 231, 183, 0.9)";
            ctx.strokeStyle = "#ecfdf5";
          } else {
            ctx.shadowColor = "rgba(125, 211, 252, 0.9)";
            ctx.strokeStyle = "#f0f9ff";
          }

          ctx.lineWidth = 2.4;
          ctx.lineCap = "round";
          ctx.lineJoin = "round";

          ctx.beginPath();
          ctx.moveTo(points[0].x, points[0].y);
          for (let i = 1; i < points.length; i++) {
            ctx.lineTo(points[i].x, points[i].y);
          }
          ctx.stroke();
          ctx.restore();
        }

        // 6. Ondas Expansivas Interactivas de Clic (Ripples)
        const currentRipples = ripplesRef.current;
        for (let i = currentRipples.length - 1; i >= 0; i--) {
          const r = currentRipples[i];
          r.radius += 2.2;
          r.alpha -= 0.025;
          if (r.alpha <= 0) {
            currentRipples.splice(i, 1);
            continue;
          }

          ctx.save();
          ctx.beginPath();
          ctx.arc(r.x, r.y, r.radius, 0, Math.PI * 2);
          ctx.strokeStyle = `rgba(192, 132, 252, ${r.alpha.toFixed(2)})`;
          ctx.lineWidth = 1.5;
          ctx.stroke();
          ctx.restore();
        }

        ctx.restore();
      }

      animFrameRef.current = requestAnimationFrame(render);
    };

    animFrameRef.current = requestAnimationFrame(render);

    return () => {
      isRunning = false;
      if (animFrameRef.current) {
        cancelAnimationFrame(animFrameRef.current);
      }
    };
  }, [getWaveY]);

  // Manejo de redimensionamiento responsivo con escala DPR Retina
  useEffect(() => {
    const handleResize = () => {
      const canvas = canvasRef.current;
      const container = containerRef.current;
      if (!canvas || !container) return;

      const rect = container.getBoundingClientRect();
      const dpr = window.devicePixelRatio || 1;

      canvas.width = rect.width * dpr;
      canvas.height = rect.height * dpr;
      canvas.style.width = `${rect.width}px`;
      canvas.style.height = `${rect.height}px`;
    };

    handleResize();
    window.addEventListener("resize", handleResize);

    const resizeObserver = new ResizeObserver(() => {
      handleResize();
    });
    if (containerRef.current) {
      resizeObserver.observe(containerRef.current);
    }

    return () => {
      window.removeEventListener("resize", handleResize);
      resizeObserver.disconnect();
    };
  }, []);

  // Interacción táctil y de ratón (Laser Scrubbing estilo Revolut)
  const handleMouseMove = (e: React.MouseEvent<HTMLDivElement>) => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const rect = canvas.getBoundingClientRect();
    const x = Math.max(0, Math.min(rect.width, e.clientX - rect.left));

    // Obtener el valor Y actual de la onda en esa posición X
    const currentY = getWaveY(x, timeRef.current, rect.width, rect.height, channel);
    const centerY = rect.height / 2;
    const valMv = ((centerY - currentY) * 1.8).toFixed(1);
    const msTime = ((x / rect.width) * 150).toFixed(1);

    setCursorPos({
      x,
      y: currentY,
      val: parseFloat(valMv),
      ms: parseFloat(msTime),
    });
    setIsHovering(true);
  };

  const handleMouseLeave = () => {
    setIsHovering(false);
  };

  const handleClick = (e: React.MouseEvent<HTMLDivElement>) => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const rect = canvas.getBoundingClientRect();
    const x = Math.max(0, Math.min(rect.width, e.clientX - rect.left));
    const y = Math.max(0, Math.min(rect.height, e.clientY - rect.top));

    ripplesRef.current.push({
      x,
      y,
      radius: 5,
      alpha: 0.9,
    });
  };

  return (
    <div className="rounded-2xl border border-white/[0.08] bg-gradient-to-b from-[#0c101a] via-[#080c14] to-[#04060a] p-5 sm:p-7 relative overflow-hidden shadow-2xl backdrop-blur-xl group space-y-5">
      {/* Iluminación Ambiental de Fondo (Glow sutil Revolut) */}
      <div className="absolute -top-24 -right-24 w-72 h-72 bg-[#7000e0]/10 rounded-full blur-3xl pointer-events-none" />
      <div className="absolute -bottom-24 -left-24 w-72 h-72 bg-emerald-500/5 rounded-full blur-3xl pointer-events-none" />

      {/* Barra Superior de Controles y Canales (Segmented Controls) */}
      <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-3 relative z-10 border-b border-white/[0.06] pb-3.5">
        <div className="flex items-center gap-2.5">
          <div className="flex items-center gap-1.5 px-2.5 py-1 rounded-full bg-white/[0.04] border border-white/[0.08] text-[10px] font-mono text-slate-300">
            <span className="h-1.5 w-1.5 rounded-full bg-emerald-400 animate-ping"></span>
            <span className="font-semibold text-white">CH-1: AST_PROBE</span>
          </div>
          <span className="text-[10px] font-mono text-slate-400 hidden sm:inline-block">
            60 BPM • 1000 HZ • DINÁMICO ACTIVO • 50Ω
          </span>
        </div>

        {/* Selector de Canal / Señal */}
        <div className="flex items-center gap-1 p-1 rounded-xl bg-white/[0.03] border border-white/[0.06]">
          <button
            type="button"
            onClick={() => setChannel("vital")}
            className={`flex items-center gap-1.5 px-3 py-1 rounded-lg text-[10px] font-mono font-medium transition-all cursor-pointer ${
              channel === "vital"
                ? "bg-white/10 text-white shadow-sm border border-white/15"
                : "text-slate-400 hover:text-white"
            }`}
          >
            <Activity className="h-3 w-3 text-purple-400" />
            <span>Señal Vital AST</span>
          </button>
          <button
            type="button"
            onClick={() => setChannel("logic")}
            className={`flex items-center gap-1.5 px-3 py-1 rounded-lg text-[10px] font-mono font-medium transition-all cursor-pointer ${
              channel === "logic"
                ? "bg-white/10 text-white shadow-sm border border-white/15"
                : "text-slate-400 hover:text-white"
            }`}
          >
            <Cpu className="h-3 w-3 text-emerald-400" />
            <span>Bus Lógico TTL</span>
          </button>
          <button
            type="button"
            onClick={() => setChannel("fft")}
            className={`flex items-center gap-1.5 px-3 py-1 rounded-lg text-[10px] font-mono font-medium transition-all cursor-pointer ${
              channel === "fft"
                ? "bg-white/10 text-white shadow-sm border border-white/15"
                : "text-slate-400 hover:text-white"
            }`}
          >
            <Radio className="h-3 w-3 text-sky-400" />
            <span>Espectro FFT</span>
          </button>
        </div>
      </div>

      {/* Pantalla Interactiva de Osciloscopio con Canvas en Movimiento Continuo */}
      <div
        ref={containerRef}
        onMouseMove={handleMouseMove}
        onMouseLeave={handleMouseLeave}
        onClick={handleClick}
        className="relative w-full h-40 sm:h-44 rounded-xl border border-white/[0.08] bg-[#050811] overflow-hidden cursor-crosshair select-none"
      >
        {/* Canvas de Alta Frecuencia con Gráfico Continuamente en Movimiento */}
        <canvas ref={canvasRef} className="absolute inset-0 block w-full h-full" />

        {/* Escala de Graduación Lateral (Eje Y) */}
        <div className="absolute left-2.5 top-0 bottom-0 flex flex-col justify-between py-2 text-[8px] font-mono text-slate-500 pointer-events-none select-none">
          <span>+60mV</span>
          <span className="text-slate-400">0mV</span>
          <span>-60mV</span>
        </div>

        {/* Retícula Interactiva del Cursor (Scrubbing HUD estilo Revolut) */}
        {isHovering && (
          <>
            {/* Línea vertical láser */}
            <div
              className="absolute top-0 bottom-0 w-[1px] bg-gradient-to-b from-transparent via-[#c084fc]/70 to-transparent pointer-events-none z-20"
              style={{ left: `${cursorPos.x}px` }}
            />
            {/* Línea horizontal láser que cruza exactamente la altura de la onda */}
            <div
              className="absolute left-0 right-0 h-[1px] bg-gradient-to-r from-transparent via-[#c084fc]/30 to-transparent pointer-events-none z-20"
              style={{ top: `${cursorPos.y}px` }}
            />
            {/* Punto de intersección láser con halo resplandeciente */}
            <div
              className="absolute w-3.5 h-3.5 -translate-x-1/2 -translate-y-1/2 rounded-full border border-[#c084fc] bg-white pointer-events-none z-30 shadow-[0_0_12px_#c084fc]"
              style={{ left: `${cursorPos.x}px`, top: `${cursorPos.y}px` }}
            />
            {/* HUD Tooltip Flotante de Telemetría Dinámica */}
            <div
              className="absolute top-2 pointer-events-none transform -translate-x-1/2 px-2.5 py-1 rounded-lg bg-[#101726]/95 border border-white/20 shadow-xl text-[10px] font-mono text-white flex items-center gap-2 whitespace-nowrap z-40 backdrop-blur-md"
              style={{
                left: `${Math.max(70, Math.min(cursorPos.x, (containerRef.current?.clientWidth || 500) - 70))}px`,
              }}
            >
              <span className="text-[#c084fc] font-bold">T: {cursorPos.ms}ms</span>
              <span className="text-slate-400">•</span>
              <span className={cursorPos.val >= 0 ? "text-emerald-400 font-bold" : "text-rose-400 font-bold"}>
                V: {cursorPos.val > 0 ? `+${cursorPos.val}` : cursorPos.val} mV
              </span>
              <span className="text-slate-400">•</span>
              <span className="text-emerald-400 text-[9px] font-bold uppercase tracking-wider">SYNC OK</span>
            </div>
          </>
        )}

        {/* Marca de agua sutil en la esquina inferior derecha */}
        <div className="absolute right-3 bottom-2 pointer-events-none text-[9px] font-mono text-slate-500/80 flex items-center gap-1.5">
          <span className="h-1.5 w-1.5 rounded-full bg-emerald-400 animate-pulse"></span>
          <span>FLUJO EN TIEMPO REAL • 60 FPS</span>
        </div>
      </div>

      {/* Panel de Ingesta Instantánea con 1 Clic (Chips de Demostración) */}
      {onQuickSelectDemo && (
        <div className="space-y-2.5 pt-1">
          <div className="flex items-center justify-between text-xs text-slate-400 font-mono">
            <span className="flex items-center gap-1.5 text-slate-300 font-bold">
              <Sparkles className="h-3.5 w-3.5 text-[#c084fc]" />
              <span>Simulación e Ingesta Rápida con 1 Clic:</span>
            </span>
            <span className="text-[11px] text-slate-400">Prueba la radiografía en tiempo real</span>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-2.5">
            <button
              type="button"
              onClick={() => onQuickSelectDemo("ecommerce_lamp")}
              className="p-3 rounded-xl bg-white/[0.03] hover:bg-white/[0.07] border border-white/[0.08] hover:border-white/20 transition-all text-left flex flex-col justify-between gap-1 group cursor-pointer active:scale-[0.98]"
            >
              <div className="flex items-center justify-between">
                <span className="text-xs font-bold text-white group-hover:text-[#c084fc] transition-colors">
                  Monolito LAMP
                </span>
                <span className="text-[9px] font-mono px-1.5 py-0.5 rounded bg-rose-500/10 text-rose-300 border border-rose-500/20 font-bold">
                  89 / 100
                </span>
              </div>
              <span className="text-[11px] text-slate-400 line-clamp-1">PHP 5.4, 142 archivos, MySQL 5.1</span>
            </button>

            <button
              type="button"
              onClick={() => onQuickSelectDemo("fintech_node")}
              className="p-3 rounded-xl bg-white/[0.03] hover:bg-white/[0.07] border border-white/[0.08] hover:border-white/20 transition-all text-left flex flex-col justify-between gap-1 group cursor-pointer active:scale-[0.98]"
            >
              <div className="flex items-center justify-between">
                <span className="text-xs font-bold text-white group-hover:text-[#c084fc] transition-colors">
                  Fintech Node.js
                </span>
                <span className="text-[9px] font-mono px-1.5 py-0.5 rounded bg-rose-500/10 text-rose-300 border border-rose-500/20 font-bold">
                  84 / 100
                </span>
              </div>
              <span className="text-[11px] text-slate-400 line-clamp-1">Node 10, ES5 callbacks, MongoDB</span>
            </button>

            <button
              type="button"
              onClick={() => onQuickSelectDemo("erp_django")}
              className="p-3 rounded-xl bg-white/[0.03] hover:bg-white/[0.07] border border-white/[0.08] hover:border-white/20 transition-all text-left flex flex-col justify-between gap-1 group cursor-pointer active:scale-[0.98]"
            >
              <div className="flex items-center justify-between">
                <span className="text-xs font-bold text-white group-hover:text-[#c084fc] transition-colors">
                  ERP Legacy Django
                </span>
                <span className="text-[9px] font-mono px-1.5 py-0.5 rounded bg-amber-500/10 text-amber-300 border border-amber-500/20 font-bold">
                  78 / 100
                </span>
              </div>
              <span className="text-[11px] text-slate-400 line-clamp-1">Python 2.7, Django 1.11, ORM v1</span>
            </button>

            {(() => {
              const emailLower = (userEmail || "").toLowerCase();
              const corporateBenchmark =
                emailLower === "director@softwaretech.io"
                  ? {
                      id: "softwaretech_web" as const,
                      name: "SoftwareTech-Web",
                      score: "11 / 100",
                      desc: "PHP 8.2, Laravel 12, Stack Moderno",
                    }
                  : emailLower === "carlos.mendoza@mendozadev.io"
                  ? {
                      id: "mendoza_payments" as const,
                      name: "Mendoza Payments Core",
                      score: "12 / 100",
                      desc: "Node 22, Fastify, TypeScript 5.5",
                    }
                  : emailLower === "roberto.garza@grupoindustrial.mx"
                  ? {
                      id: "grupoindustrial_erp" as const,
                      name: "GrupoIndustrial-ERP",
                      score: "14 / 100",
                      desc: "Python 3.12, FastAPI, Clean Arch",
                    }
                  : {
                      id: "custom_benchmark" as const,
                      name: `${userOrg || "Tu Empresa"} Cloud Engine`,
                      score: "15 / 100",
                      desc: "Cloud Native, Stack Saludable",
                    };

              return (
                <button
                  type="button"
                  onClick={() => onQuickSelectDemo(corporateBenchmark.id)}
                  className="p-3 rounded-xl bg-white/[0.03] hover:bg-white/[0.07] border border-white/[0.08] hover:border-white/20 transition-all text-left flex flex-col justify-between gap-1 group cursor-pointer active:scale-[0.98]"
                >
                  <div className="flex items-center justify-between">
                    <span className="text-xs font-bold text-white group-hover:text-[#c084fc] transition-colors truncate max-w-[140px]">
                      {corporateBenchmark.name}
                    </span>
                    <span className="text-[9px] font-mono px-1.5 py-0.5 rounded bg-emerald-500/10 text-emerald-300 border border-emerald-500/20 font-bold shrink-0">
                      {corporateBenchmark.score}
                    </span>
                  </div>
                  <span className="text-[11px] text-slate-400 line-clamp-1">{corporateBenchmark.desc}</span>
                </button>
              );
            })()}
          </div>
        </div>
      )}

      {/* Barra de Estado Inferior con Estilo Fintech */}
      <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-2.5 pt-2 border-t border-white/[0.06] text-[11px] font-mono text-slate-400">
        <div className="flex items-center gap-2">
          <Terminal className="h-3.5 w-3.5 text-slate-400" />
          <span>MODO: STANDBY TELEMÉTRICO // SEÑAL DE VIDA ACTIVA</span>
        </div>
        <div className="flex items-center gap-3">
          <span>LATENCIA: 0.4ms</span>
          <span>•</span>
          <span>IMPEDANCIA: 50Ω</span>
          <span>•</span>
          <span className="text-emerald-400 font-bold">ENLACE ACTIVO</span>
        </div>
      </div>
    </div>
  );
}
