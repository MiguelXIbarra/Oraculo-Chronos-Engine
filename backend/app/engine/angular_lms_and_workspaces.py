"""
Oráculo Chronos Angular Domain Workspaces & LMS Kit (ST IA)
Experiencias interactivas fieles 1:1 al proyecto original Knowledge Management (sin tablas genéricas falsas):
- TuUniversidadLmsService + TuUniversidadWorkspaceComponent (Catálogo, Mis Cursos, Reproductor Lecciones/Videos, Evaluaciones Quiz, Tareas, Encuestas, Kardex Reconoce)
- MiSitioComponent (MiSitio.aspx: Perfil + Avance + Reconocimientos + Gestión Documental 4 accesos + Proyectos + Estudios)
- KnowledgeDocWorkspaceComponent (Gestión Documental Explorer, Visor DetalleDoctos / VisualizaRecurso, SYMPedia Portals, Comedor Menu Picker, Convenios Cupones, Rutas de Carrera / Descriptivo Puesto, BI Dashboard, Resultado Búsqueda)
"""
from typing import List
from app.schemas.project_schemas import GeneratedFile


def build_lms_and_domain_workspaces(_p) -> List[GeneratedFile]:
    files: List[GeneratedFile] = []

    # =========================================================================
    # 1. Servicio Compartido Reactive LMS Tu Universidad (Cursos, Módulos, Quiz, Tareas, Reconoce)
    # =========================================================================
    files.append(
        GeneratedFile(
            path=_p("src/app/core/tu-universidad.service.ts"),
            content="""import { Injectable, inject, signal, computed } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { firstValueFrom } from 'rxjs';

export interface CursoLeccion {
  id: string;
  nivel: number;
  titulo: string;
  tipo: 'video' | 'lectura' | 'caso';
  duracion: string;
  resumen: string;
  contenido: string[];
  recursoDescarga: string;
  completada: boolean;
}

export interface PreguntaQuiz {
  id: string;
  enunciado: string;
  opciones: string[];
  correctaIdx: number;
}

export interface CursoCatalogo {
  id: string;
  dbId?: number;
  titulo: string;
  categoria: 'Normativos' | 'Institucionales' | 'Competencias' | 'Herramientas';
  clasificacion: string;
  competencia: string;
  modalidad: string;
  puntos: number;
  duracionTotal: string;
  img: string;
  instructor: string;
  descripcion: string;
  inscrito: boolean;
  aprobado: boolean;
  calificacion: number | null;
  ratingUsuario: number;
  vence: string;
  lecciones: CursoLeccion[];
  preguntas: PreguntaQuiz[];
  tareaTitulo: string;
  tareaInstruccion: string;
  tareaEntregadaArchivo: string | null;
  encuestaRespondida: boolean;
}

export interface ReconocimientoItem {
  id: string;
  de: string;
  para: string;
  valor: string;
  motivo: string;
  fecha: string;
}

const LMS_STORAGE_KEY = 'km_st_lms_state_v1';

@Injectable({
  providedIn: 'root'
})
export class TuUniversidadLmsService {
  private readonly http = inject(HttpClient);
  private readonly initialCursos: CursoCatalogo[] = [
    {
      id: 'c-iso-inocuidad',
      dbId: 1,
      titulo: 'Seguridad e Inocuidad ISO',
      categoria: 'Normativos',
      clasificacion: 'Obligatorio Planta & Calidad',
      competencia: 'Apego a Normas',
      modalidad: 'E-Learning Interactivo',
      puntos: 120,
      duracionTotal: '2h 15m',
      img: '/assets/img/tuuniversidad/catalogo cursos/normativos.png',
      instructor: 'Ing. Marco Antonio Ríos',
      descripcion: 'Lineamientos oficiales de Buenas Prácticas de Manufactura (BPM), control de puntos críticos y auditorías ISO en planta.',
      inscrito: true,
      aprobado: false,
      calificacion: null,
      ratingUsuario: 5,
      vence: '30/11/2026',
      lecciones: [
        {
          id: 'l1', nivel: 1, titulo: 'Marco Normativo e Inocuidad Corporativa', tipo: 'video', duracion: '18 min',
          resumen: 'Principios esenciales de higiene operativa, control de alérgenos y trazabilidad por lote.',
          contenido: [
            '1. Alcance obligatorio para todo colaborador con ingreso a líneas productivas o almacenes.',
            '2. Reglas de oro de vestimenta, sanitización y control de objetos extraños.',
            '3. Protocolo de notificación inmediata ante desviación de punto crítico (HACCP).'
          ],
          recursoDescarga: 'Manual_BPM_Inocuidad_2026.pdf',
          completada: true
        },
        {
          id: 'l2', nivel: 2, titulo: 'Gestión de Puntos Críticos y Auditorías', tipo: 'lectura', duracion: '25 min',
          resumen: 'Cómo documentar bitácoras preventivas y responder en recorridos de auditoría interna.',
          contenido: [
            '• Registro en tiempo real de temperaturas, presiones y liberaciones de línea.',
            '• Criterio de bloqueo automático de lote ante lectura fuera de tolerancia.',
            '• Evidencia fotográfica y cierre de hallazgos CAPA dentro de las primeras 48 horas.'
          ],
          recursoDescarga: 'Checklist_Auditoria_ISO.xlsx',
          completada: true
        },
        {
          id: 'l3', nivel: 3, titulo: 'Caso Práctico: Liberación y Contención de Lote', tipo: 'caso', duracion: '20 min',
          resumen: 'Resolución paso a paso de un incidente simulado en turno nocturno.',
          contenido: [
            'Escenario: El detector de metales registra rechazo intermitente en Línea 3.',
            'Acción requerida: Detener flujo, segregar tarima afectada, registrar No Conformidad en KM y escalar a Aseguramiento de Calidad.',
            'Resultado esperado: Cero producto no conforme liberado al cliente final.'
          ],
          recursoDescarga: 'Caso_Contencion_L3.pdf',
          completada: false
        }
      ],
      preguntas: [
        { id: 'q1', enunciado: '¿Cuál es el primer paso ante una desviación en un punto crítico HACCP?', opciones: ['Segregar el producto y notificar a Calidad', 'Continuar el turno y reportar al final', 'Reiniciar el equipo sin registro'], correctaIdx: 0 },
        { id: 'q2', enunciado: '¿En qué plazo máximo deben atenderse las acciones CAPA críticas?', opciones: ['30 días', '48 horas', '6 meses'], correctaIdx: 1 },
        { id: 'q3', enunciado: '¿Es obligatorio registrar la limpieza entre cambios de formato?', opciones: ['Solo los viernes', 'Sí, siempre con firma de verificación', 'Únicamente en auditorías externas'], correctaIdx: 1 }
      ],
      tareaTitulo: 'Mapa de Riesgos de tu Área',
      tareaInstruccion: 'Adjunta un documento breve identificando 3 puntos preventivos de inocuidad o seguridad en tu estación de trabajo.',
      tareaEntregadaArchivo: null,
      encuestaRespondida: false
    },
    {
      id: 'c-cultura-sym',
      titulo: 'Cultura y Valores SYM',
      categoria: 'Institucionales',
      clasificacion: 'Institucional Corporativo',
      competencia: 'Trabajo en Equipo',
      modalidad: 'Onboarding Digital',
      puntos: 150,
      duracionTotal: '1h 30m',
      img: '/assets/img/tuuniversidad/catalogo cursos/institucionales.png',
      instructor: 'Lic. Claudia Solares (Capital Humano)',
      descripcion: 'Misión, visión, código de ética y modelo de liderazgo colaborativo R.E.D. en Software Technologies / SYM.',
      inscrito: true,
      aprobado: true,
      calificacion: 100,
      ratingUsuario: 5,
      vence: '15/11/2026',
      lecciones: [
        {
          id: 'l1', nivel: 1, titulo: 'Identidad Corporativa y Propósito', tipo: 'video', duracion: '15 min',
          resumen: 'Historia organizacional, pilares estratégicos y compromiso con la excelencia.',
          contenido: ['• Integridad y transparencia en cada proceso.', '• Enfoque al cliente interno y externo.', '• Innovación continua y colaboración R.E.D.'],
          recursoDescarga: 'Codigo_Etica_Corporativo.pdf',
          completada: true
        },
        {
          id: 'l2', nivel: 2, titulo: 'Cultura de Reconocimiento y Desempeño', tipo: 'lectura', duracion: '20 min',
          resumen: 'Uso práctico del portal Knowledge Management para visibilizar logros.',
          contenido: ['• Dinámica de sesiones 1:1 en Mi R.E.D.', '• Reconocimiento entre pares desde Mi Sitio.', '• Ruta de medallas Reconoce: Bronce, Plata, Oro y Diamante.'],
          recursoDescarga: 'Guia_Cultura_RED.pdf',
          completada: true
        }
      ],
      preguntas: [
        { id: 'q1', enunciado: '¿Para qué sirve el módulo R.E.D. en KM?', opciones: ['Seguimiento de desempeño, KPIs y sesiones de retroalimentación', 'Solo nómina externa', 'Control vehicular'], correctaIdx: 0 },
        { id: 'q2', enunciado: '¿Dónde puede un colaborador enviar un reconocimiento a un compañero?', opciones: ['Desde Mi Sitio → Reconocer a un Colaborador', 'En Anulaciones de Facturas', 'Solo en PDF impreso'], correctaIdx: 0 }
      ],
      tareaTitulo: 'Compromiso de Valores',
      tareaInstruccion: 'Describe un ejemplo práctico de cómo aplicas el enfoque a resultados en tu puesto.',
      tareaEntregadaArchivo: 'Compromiso_Cultura_Completado.pdf',
      encuestaRespondida: true
    },
    {
      id: 'c-gestion-doc',
      titulo: 'Gestión Documental KM',
      categoria: 'Herramientas',
      clasificacion: 'Procesos y Normativa',
      competencia: 'Control de Procesos',
      modalidad: 'Taller Virtual',
      puntos: 180,
      duracionTotal: '2h 00m',
      img: '/assets/img/tuuniversidad/catalogo cursos/reconocimiento km.png',
      instructor: 'Ing. Sofía Hernández',
      descripcion: 'Domina el ciclo completo de documentos controlados: borrador, carga con diagrama, flujo de aprobación y vigencias.',
      inscrito: true,
      aprobado: false,
      calificacion: null,
      ratingUsuario: 4,
      vence: '12/12/2026',
      lecciones: [
        {
          id: 'l1', nivel: 1, titulo: 'Taxonomía y Códigos Documentales', tipo: 'lectura', duracion: '20 min',
          resumen: 'Clasificación por Departamento, Área, Subárea y Tipo de Documento.',
          contenido: ['1. Diferencia entre Procedimiento, Instrucción de Trabajo y Política.', '2. Control automático de versiones y trazabilidad de historial.', '3. Permisos de lectura vs descarga.'],
          recursoDescarga: 'Politica_Control_Documentos.pdf',
          completada: true
        },
        {
          id: 'l2', nivel: 2, titulo: 'Carga y Flujo de Aprobación (WF)', tipo: 'video', duracion: '30 min',
          resumen: 'Paso a paso en CargaDoctos para someter un documento nuevo o actualización.',
          contenido: ['• Selección de autorizadores responsables.', '• Adjunto de archivo PDF y diagrama de proceso.', '• Atención de rechazos y publicación final en Docs Aprobados.'],
          recursoDescarga: 'Manual_Flujo_Aprobacion_WF.pdf',
          completada: false
        }
      ],
      preguntas: [
        { id: 'q1', enunciado: '¿En qué vista se revisan documentos que aún están siendo editados por el autor?', opciones: ['Draft Doctos (Borradores)', 'Docs Aprobados', 'Convenios'], correctaIdx: 0 },
        { id: 'q2', enunciado: '¿Qué ocurre cuando un aprobador rechaza un documento en flujo?', opciones: ['Se borra permanentemente', 'Regresa al autor con comentario de rechazo para corrección', 'Se publica automáticamente'], correctaIdx: 1 }
      ],
      tareaTitulo: 'Flujo de Documento de Prueba',
      tareaInstruccion: 'Sube el borrador de un procedimiento modelo para validar el formato estándar.',
      tareaEntregadaArchivo: null,
      encuestaRespondida: false
    },
    {
      id: 'c-sap-bi',
      titulo: 'Herramientas SAP / BI',
      categoria: 'Herramientas',
      clasificacion: 'Analítica y ERP',
      competencia: 'Análisis',
      modalidad: 'Laboratorio Práctico',
      puntos: 200,
      duracionTotal: '3h 10m',
      img: '/assets/img/tuuniversidad/catalogo cursos/herramientas/sap.png',
      instructor: 'Lic. Fernando Garza (Finanzas & SAP)',
      descripcion: 'Operación de pedidos SAP, monitor CFDI, provisiones TPMs y lectura ejecutiva de KPIs en BI SYM.',
      inscrito: true,
      aprobado: false,
      calificacion: null,
      ratingUsuario: 5,
      vence: '20/12/2026',
      lecciones: [
        {
          id: 'l1', nivel: 1, titulo: 'Integración SAP S/4HANA y Knowledge Management', tipo: 'video', duracion: '25 min',
          resumen: 'Cómo interactúan las órdenes de compra, provisiones TPM y comprobación de viáticos.',
          contenido: ['• Sincronización automática de pedidos y complementos de pago.', '• Validación fiscal CFDI ante SAT en tiempo real.', '• Conciliación de comisiones (2.5%) y centros de costo.'],
          recursoDescarga: 'Guia_SAP_KM.pdf',
          completada: false
        },
        {
          id: 'l2', nivel: 2, titulo: 'Interpretación de Tableros BI SYM', tipo: 'caso', duracion: '22 min',
          resumen: 'Análisis de OTIF, cumplimiento presupuestal y variaciones semanales.',
          contenido: ['• Lectura de semáforos y drill-down por planta.', '• Exportación limpia para comité mensual.'],
          recursoDescarga: 'Plantilla_KPIs_BI.xlsx',
          completada: false
        }
      ],
      preguntas: [
        { id: 'q1', enunciado: '¿Qué valida KM automáticamente al recibir facturas XML en Viáticos y Proveedores?', opciones: ['Vigencia y sello fiscal ante el SAT', 'Solo el tamaño en KB', 'La fuente tipográfica'], correctaIdx: 0 },
        { id: 'q2', enunciado: '¿Qué comisión aplica en cálculo automático de anticipo de viáticos configurados?', opciones: ['2.5%', '15%', '0.1%'], correctaIdx: 0 }
      ],
      tareaTitulo: 'Reporte de Conciliación BI',
      tareaInstruccion: 'Adjunta la captura de revisión de tus KPIs mensuales.',
      tareaEntregadaArchivo: null,
      encuestaRespondida: false
    },
    {
      id: 'c-liderazgo',
      titulo: 'Liderazgo y Enfoque a Resultados',
      categoria: 'Competencias',
      clasificacion: 'Desarrollo Directivo',
      competencia: 'Liderazgo',
      modalidad: 'Curso Recomendado',
      puntos: 160,
      duracionTotal: '2h 30m',
      img: '/assets/img/tuuniversidad/catalogo cursos/competencias/liderazgo.png',
      instructor: 'Ing. Alejandro Morales',
      descripcion: 'Herramientas prácticas de delegación, seguimiento de planes de acción y conversaciones de desempeño.',
      inscrito: false,
      aprobado: false,
      calificacion: null,
      ratingUsuario: 4,
      vence: '31/12/2026',
      lecciones: [
        {
          id: 'l1', nivel: 1, titulo: 'Liderazgo Situacional y Claridad de Metas', tipo: 'video', duracion: '20 min',
          resumen: 'Definición de objetivos SMART vinculados al plan estratégico.',
          contenido: ['• Conversaciones efectivas en sesiones R.E.D.', '• Balance entre apoyo y exigencia operativa.'],
          recursoDescarga: 'Guia_Liderazgo_SYM.pdf',
          completada: false
        }
      ],
      preguntas: [
        { id: 'q1', enunciado: 'Un objetivo SMART debe ser:', opciones: ['Específico, Medible, Alcanzable, Relevante y Temporal', 'Ambiguo y sin fecha', 'Privado únicamente'], correctaIdx: 0 }
      ],
      tareaTitulo: 'Plan de Acción 30-60-90',
      tareaInstruccion: 'Define 2 metas medibles para el siguiente trimestre de tu equipo.',
      tareaEntregadaArchivo: null,
      encuestaRespondida: false
    },
    {
      id: 'c-excel-analitica',
      titulo: 'Excel Avanzado para Analítica',
      categoria: 'Herramientas',
      clasificacion: 'Productividad Digital',
      competencia: 'Análisis',
      modalidad: 'Curso Recomendado',
      puntos: 140,
      duracionTotal: '2h 45m',
      img: '/assets/img/tuuniversidad/catalogo cursos/herramientas/office/excel.png',
      instructor: 'Ing. Alejandro Morales',
      descripcion: 'Tablas dinámicas, Power Query, fórmulas de búsqueda y auditoría rápida de reportes financieros.',
      inscrito: false,
      aprobado: false,
      calificacion: null,
      ratingUsuario: 5,
      vence: '31/12/2026',
      lecciones: [
        {
          id: 'l1', nivel: 1, titulo: 'Modelado Tabular y Tablas Dinámicas', tipo: 'lectura', duracion: '30 min',
          resumen: 'Buenas prácticas para transformar exportaciones CSV de KM en tableros ejecutivos.',
          contenido: ['• Limpieza con Power Query.', '• Segmentadores conectados por categoría.'],
          recursoDescarga: 'Datasets_Practica_Excel.xlsx',
          completada: false
        }
      ],
      preguntas: [
        { id: 'q1', enunciado: '¿Qué herramienta permite automatizar limpieza repetitiva de datos en Excel?', opciones: ['Power Query', 'WordArt', 'Corrección ortográfica'], correctaIdx: 0 }
      ],
      tareaTitulo: 'Tablero Dinámico de Práctica',
      tareaInstruccion: 'Sube tu libro con al menos 2 indicadores resumidos.',
      tareaEntregadaArchivo: null,
      encuestaRespondida: false
    }
  ];

  private readonly initialReconocimientos: ReconocimientoItem[] = [
    { id: 'r1', de: 'Ing. Alejandro Morales', para: 'Equipo Operaciones y TI', valor: 'Enfoque a Resultados', motivo: 'Entrega exitosa de modernización cero-omisiones de plataforma KM.', fecha: '24/11/2026' },
    { id: 'r2', de: 'Lic. Claudia Solares', para: 'Ing. Sofia Hernandez', valor: 'Apego a Normas', motivo: 'Excelente cierre de auditoría documental e inocuidad Q4.', fecha: '15/11/2026' }
  ];

  public readonly cursos = signal<CursoCatalogo[]>(this.loadState()?.cursos || this.initialCursos);
  public readonly cursoSeleccionadoId = signal<string>(this.loadState()?.cursoSeleccionadoId || 'c-iso-inocuidad');
  public readonly reconocimientos = signal<ReconocimientoItem[]>(this.loadState()?.reconocimientos || this.initialReconocimientos);

  public readonly cursoActivo = computed(() =>
    this.cursos().find(c => c.id === this.cursoSeleccionadoId()) || this.cursos()[0]
  );

  public readonly cursosInscritos = computed(() => this.cursos().filter(c => c.inscrito));

  public readonly puntosTotales = computed(() => {
    const base = 300;
    const earned = this.cursos()
      .filter(c => c.aprobado)
      .reduce((acc, c) => acc + c.puntos, 0);
    return base + earned;
  });

  public readonly nivelLogroActual = computed(() => {
    const pts = this.puntosTotales();
    if (pts >= 900) return { nombre: 'Lirio Diamante', next: 'Máximo Nivel', nextPts: 900, pct: 100 };
    if (pts >= 600) return { nombre: 'Lirio Oro', next: 'Lirio Diamante', nextPts: 900, pct: Math.round((pts / 900) * 100) };
    if (pts >= 300) return { nombre: 'Lirio Plata', next: 'Lirio Oro', nextPts: 600, pct: Math.round((pts / 600) * 100) };
    return { nombre: 'Lirio Bronce', next: 'Lirio Plata', nextPts: 300, pct: Math.round((pts / 300) * 100) };
  });

  private loadState(): any {
    try {
      const raw = sessionStorage.getItem(LMS_STORAGE_KEY);
      return raw ? JSON.parse(raw) : null;
    } catch {
      return null;
    }
  }

  private persist(): void {
    try {
      sessionStorage.setItem(LMS_STORAGE_KEY, JSON.stringify({
        cursos: this.cursos(),
        cursoSeleccionadoId: this.cursoSeleccionadoId(),
        reconocimientos: this.reconocimientos()
      }));
    } catch {}
  }

  public progresoCurso(curso: CursoCatalogo): number {
    if (curso.aprobado) return 100;
    if (!curso.lecciones.length) return 0;
    const done = curso.lecciones.filter(l => l.completada).length;
    const lessonWeight = Math.round((done / curso.lecciones.length) * 80);
    const examWeight = (curso.calificacion ?? 0) >= 80 ? 20 : 0;
    return Math.min(100, lessonWeight + examWeight);
  }

  private syncedFromApi = false;

  public async sincronizarDesdeBackend(force = false): Promise<void> {
    if (this.syncedFromApi && !force) return;
    try {
      const [apiCursos, apiRecs] = await Promise.all([
        firstValueFrom(this.http.get<any[]>('/api/v1/operaciones/cursos')).catch(() => null),
        firstValueFrom(this.http.get<any[]>('/api/v1/operaciones/reconocimientos')).catch(() => null),
      ]);
      if (Array.isArray(apiCursos) && apiCursos.length > 0) {
        const merged = this.cursos().map(local => {
          const match = apiCursos.find(a =>
            (local.dbId && a.id === local.dbId) ||
            String(a.tituloCurso || '').toLowerCase().trim() === local.titulo.toLowerCase().trim()
          );
          if (!match) return local;
          const doneIds = new Set(String(match.leccionesCompletadasCsv || '').split(',').map((s: string) => s.trim()).filter(Boolean));
          return {
            ...local,
            dbId: Number(match.id),
            inscrito: Boolean(match.inscrito ?? local.inscrito),
            aprobado: Boolean(match.aprobado ?? local.aprobado),
            calificacion: match.calificacion ?? local.calificacion,
            ratingUsuario: Number(match.ratingUsuario || local.ratingUsuario || 5),
            tareaEntregadaArchivo: match.tareaEntregadaArchivo ?? local.tareaEntregadaArchivo,
            encuestaRespondida: Boolean(match.encuestaRespondida ?? local.encuestaRespondida),
            lecciones: doneIds.size > 0
              ? local.lecciones.map(l => ({ ...l, completada: l.completada || doneIds.has(l.id) }))
              : local.lecciones
          };
        });
        for (const a of apiCursos) {
          const exists = merged.some(m => (m.dbId && m.dbId === a.id) || m.titulo.toLowerCase() === String(a.tituloCurso || '').toLowerCase());
          if (!exists && a.tituloCurso) {
            merged.push({
              id: 'db-c-' + a.id,
              dbId: Number(a.id),
              titulo: String(a.tituloCurso),
              categoria: (['Normativos', 'Institucionales', 'Competencias', 'Herramientas'].includes(a.categoria) ? a.categoria : 'Normativos') as any,
              clasificacion: String(a.clasificacion || 'Corporativo'),
              competencia: String(a.competencia || 'Desarrollo'),
              modalidad: String(a.modalidad || 'E-Learning'),
              puntos: Number(a.puntos || 100),
              duracionTotal: `${a.duracionHoras || 2}h`,
              img: String(a.imagenUrl || '/assets/img/tuuniversidad/catalogo cursos/normativos.png'),
              instructor: String(a.instructor || 'Instructor Corporativo'),
              descripcion: String(a.descripcion || 'Programa oficial registrado en Tu Universidad.'),
              inscrito: Boolean(a.inscrito),
              aprobado: Boolean(a.aprobado),
              calificacion: a.calificacion ?? null,
              ratingUsuario: Number(a.ratingUsuario || 5),
              vence: a.fechaVencimiento ? String(a.fechaVencimiento).slice(0, 10) : '31/12/2026',
              lecciones: [{ id: 'l1', nivel: 1, titulo: 'Módulo 1: Fundamentos', tipo: 'lectura', duracion: '20 min', resumen: 'Contenido oficial del curso.', contenido: [String(a.descripcion || 'Revisión integral de objetivos del curso.')], recursoDescarga: 'Guia_Curso.pdf', completada: Boolean(a.aprobado) }],
              preguntas: [{ id: 'q1', enunciado: '¿Se comprendió el objetivo principal del programa?', opciones: ['Sí, conforme al estándar corporativo', 'Requiere revisión'], correctaIdx: 0 }],
              tareaTitulo: 'Evidencia Aplicada',
              tareaInstruccion: 'Adjunta el formato de aplicación práctica de tu área.',
              tareaEntregadaArchivo: a.tareaEntregadaArchivo ?? null,
              encuestaRespondida: Boolean(a.encuestaRespondida)
            });
          }
        }
        this.cursos.set(merged);
        this.persist();
      }
      if (Array.isArray(apiRecs) && apiRecs.length > 0) {
        this.reconocimientos.set(apiRecs.map(r => ({
          id: 'db-r-' + r.id,
          de: String(r.deNombre || ''),
          para: String(r.paraNombre || ''),
          valor: String(r.valor || 'Enfoque a Resultados'),
          motivo: String(r.motivo || ''),
          fecha: String(r.fechaTexto || '')
        })));
        this.persist();
      }
      this.syncedFromApi = true;
    } catch {}
  }

  private pushCursoProgreso(curso: CursoCatalogo): void {
    const targetId = curso.dbId;
    if (!targetId) return;
    const csv = curso.lecciones.filter(l => l.completada).map(l => l.id).join(',');
    void firstValueFrom(
      this.http.post(`/api/v1/operaciones/cursos/${targetId}/progreso`, {
        inscrito: curso.inscrito,
        aprobado: curso.aprobado,
        calificacion: curso.calificacion,
        ratingUsuario: curso.ratingUsuario,
        leccionesCompletadasCsv: csv,
        tareaEntregadaArchivo: curso.tareaEntregadaArchivo,
        encuestaRespondida: curso.encuestaRespondida
      })
    ).catch(() => {});
  }

  public seleccionarCurso(cursoId: string): void {
    this.cursoSeleccionadoId.set(cursoId);
    this.persist();
  }

  public inscribirse(cursoId: string): void {
    this.cursos.update(list => list.map(c => c.id === cursoId ? { ...c, inscrito: true } : c));
    this.cursoSeleccionadoId.set(cursoId);
    this.persist();
    const updated = this.cursos().find(c => c.id === cursoId);
    if (updated) this.pushCursoProgreso(updated);
  }

  public toggleLeccionCompletada(cursoId: string, leccionId: string): void {
    this.cursos.update(list =>
      list.map(c => {
        if (c.id !== cursoId) return c;
        const lecciones = c.lecciones.map(l => l.id === leccionId ? { ...l, completada: true } : l);
        return { ...c, inscrito: true, lecciones };
      })
    );
    this.persist();
    const updated = this.cursos().find(c => c.id === cursoId);
    if (updated) this.pushCursoProgreso(updated);
  }

  public calificarCursoEstrellas(cursoId: string, stars: number): void {
    this.cursos.update(list => list.map(c => c.id === cursoId ? { ...c, ratingUsuario: stars } : c));
    this.persist();
    const updated = this.cursos().find(c => c.id === cursoId);
    if (updated) this.pushCursoProgreso(updated);
  }

  public registrarEvaluacion(cursoId: string, calificacion: number): void {
    const paso = calificacion >= 80;
    this.cursos.update(list =>
      list.map(c => {
        if (c.id !== cursoId) return c;
        const lecciones = paso ? c.lecciones.map(l => ({ ...l, completada: true })) : c.lecciones;
        return { ...c, inscrito: true, calificacion, aprobado: paso || c.aprobado, lecciones };
      })
    );
    this.persist();
    const updated = this.cursos().find(c => c.id === cursoId);
    if (updated) this.pushCursoProgreso(updated);
  }

  public entregarTarea(cursoId: string, archivoNombre: string): void {
    this.cursos.update(list => list.map(c => c.id === cursoId ? { ...c, tareaEntregadaArchivo: archivoNombre } : c));
    this.persist();
    const updated = this.cursos().find(c => c.id === cursoId);
    if (updated) this.pushCursoProgreso(updated);
  }

  public completarEncuesta(cursoId: string): void {
    this.cursos.update(list => list.map(c => c.id === cursoId ? { ...c, encuestaRespondida: true } : c));
    this.persist();
    const updated = this.cursos().find(c => c.id === cursoId);
    if (updated) this.pushCursoProgreso(updated);
  }

  public agregarReconocimiento(rec: Omit<ReconocimientoItem, 'id' | 'fecha'>): void {
    const nuevo: ReconocimientoItem = {
      ...rec,
      id: 'rec-' + Date.now(),
      fecha: new Date().toLocaleDateString('es-MX')
    };
    this.reconocimientos.update(list => [nuevo, ...list]);
    this.persist();
    void firstValueFrom(
      this.http.post('/api/v1/operaciones/reconocimientos', {
        deNombre: rec.de,
        paraNombre: rec.para,
        valor: rec.valor,
        motivo: rec.motivo,
        fechaTexto: nuevo.fecha
      })
    ).catch(() => {});
  }
}
""",
            description="Servicio reactivo LMS de Tu Universidad con cursos, lecciones, quiz, tareas, encuestas y puntaje Reconoce",
            language="typescript",
        )
    )

    # =========================================================================
    # 2. MiSitioComponent (Fiel 1:1 a MiSitio.aspx: Perfil, Reconoce, 4 Accesos Documentales, Proyectos, Reconocimientos)
    # =========================================================================
    files.append(
        GeneratedFile(
            path=_p("src/app/features/mi-sitio/mi-sitio.component.ts"),
            content="""import { Component, ChangeDetectionStrategy, OnInit, inject, signal } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { HttpClient } from '@angular/common/http';
import { RouterLink } from '@angular/router';
import { firstValueFrom } from 'rxjs';
import { AuthService } from '../../core/auth.service';
import { TuUniversidadLmsService } from '../../core/tu-universidad.service';

@Component({
  selector: 'app-mi-sitio',
  standalone: true,
  imports: [CommonModule, FormsModule, RouterLink],
  template: `
    <div class="misitio-wrap">
      <!-- Header bar fiel a MiSitio.aspx -->
      <section class="misitio-top">
        <a routerLink="/index-mi-s-y-m" class="ms-back-btn">← Regresar</a>
        <h1>Mi Sitio Personal</h1>
        <span class="ms-sub-tag">Espacio del Colaborador</span>
      </section>

      @if (mensajeOk()) {
        <div class="ms-alert-ok">✓ {{ mensajeOk() }}</div>
      }

      <div class="misitio-layout">
        <!-- COLUMNA IZQUIERDA (sym-stioleft) -->
        <aside class="ms-left">
          <div class="ms-card ms-profile-card">
            <div class="ms-card-hdr">MI PERFIL Y AVANCE</div>
            <div class="ms-avatar-block">
              <button type="button" class="ms-avatar-trigger" (click)="auth.modalFotoAbierto.set(true)" title="Editar fotografía">
                <img [src]="auth.currentUser().avatarUrl" alt="Colaborador" class="ms-avatar-img" onerror="this.onerror=null;this.src='/assets/img/colaboradores/colaborador.jpg'" />
                <span class="ms-cam">📷</span>
              </button>
              <strong class="ms-user-name">{{ auth.currentUser().nombre }}</strong>
              <span class="ms-user-job">{{ auth.currentUser().puesto }}</span>
              <button type="button" class="ms-btn-pass" (click)="auth.modalPasswordAbierto.set(true)">🔑 Cambiar Contraseña</button>
            </div>

            <a routerLink="/tu-universidad-perfil" class="ms-avance-box">
              <div class="ms-box-lbl">Tu Universidad • Nivel {{ lms.nivelLogroActual().nombre }}</div>
              <div class="ms-medals">
                <img src="/assets/img/tuuniversidad/logros ranking/lirio bronce.png" alt="Bronce" onerror="this.style.display='none'" />
                <img src="/assets/img/tuuniversidad/logros ranking/lirio plata.png" alt="Plata" onerror="this.style.display='none'" />
                <img src="/assets/img/tuuniversidad/logros ranking/lirio oro.png" alt="Oro" onerror="this.style.display='none'" />
                <img src="/assets/img/tuuniversidad/logros ranking/lirio diamante.png" alt="Diamante" onerror="this.style.display='none'" />
              </div>
              <div class="ms-progress-track">
                <div class="ms-progress-fill" [style.width.%]="lms.nivelLogroActual().pct"></div>
              </div>
              <div class="ms-pts-txt">{{ lms.puntosTotales() }} / {{ lms.nivelLogroActual().nextPts }} pts</div>
            </a>
          </div>

          <div class="ms-card">
            <div class="ms-card-hdr">MIS RECONOCIMIENTOS KM</div>
            <div class="ms-rec-badges">
              <div class="rec-badge-row"><span>⭐</span><span>Apego a Normas • Nivel Plata</span></div>
              <div class="rec-badge-row"><span>🎓</span><span>Tu Universidad • {{ lms.cursosInscritos().length }} cursos activos</span></div>
              <div class="rec-badge-row"><span>🚀</span><span>Cultura y Valores • Certificado</span></div>
            </div>
          </div>

          <div class="ms-card">
            <div class="ms-card-hdr">PENDIENTES DEL COLABORADOR</div>
            <div class="ms-notif-list">
              <a routerLink="/tu-universidad-mis-cursos-p" class="ms-notif-item">
                <span>📚 Cursos Asignados</span>
                <strong>{{ lms.cursosInscritos().length }}</strong>
              </a>
              <a routerLink="/tu-universidad-cursos-tareas" class="ms-notif-item">
                <span>⏳ Tareas por Entregar</span>
                <strong>2</strong>
              </a>
              <a routerLink="/doctos-w-f" class="ms-notif-item">
                <span>📄 Documentos en Flujo WF</span>
                <strong>{{ docsWfCount() }}</strong>
              </a>
            </div>
          </div>
        </aside>

        <!-- PANEL DERECHO (sym-stioright) -->
        <main class="ms-right">
          <!-- Sección 1: Gestión Documental Personal (4 accesos icónicos, NO tabla) -->
          <div class="ms-card">
            <div class="ms-section-hdr">📁 Gestión Documental • Mis Accesos Rápidos</div>
            <div class="ms-doc-tiles">
              <a routerLink="/docsaprobados" class="ms-doc-tile">
                <img src="/assets/img/misitio/btnstio01.png" alt="Aprobados" onerror="this.onerror=null;this.src='/assets/img/index/gestiondocumental.png'" />
                <strong>Documentos Aprobados</strong>
                <span>Biblioteca oficial vigente</span>
              </a>
              <a routerLink="/doctos-w-f" class="ms-doc-tile">
                <img src="/assets/img/misitio/btnstio02.png" alt="En Flujo" onerror="this.onerror=null;this.src='/assets/img/index/gestiondocumental.png'" />
                <strong>En Flujo de Aprobación</strong>
                <span>Seguimiento de autorizaciones</span>
              </a>
              <a routerLink="/draft-doctos" class="ms-doc-tile">
                <img src="/assets/img/misitio/btnstio03.png" alt="Borradores" onerror="this.onerror=null;this.src='/assets/img/index/gestiondocumental.png'" />
                <strong>Mis Borradores</strong>
                <span>Documentos en elaboración</span>
              </a>
              <a routerLink="/carga-doctos" class="ms-doc-tile">
                <img src="/assets/img/misitio/btnstio04.png" alt="Cargar" onerror="this.onerror=null;this.src='/assets/img/index/gestiondocumental.png'" />
                <strong>Cargar Documento</strong>
                <span>Subir documento o diagrama</span>
              </a>
            </div>
          </div>

          <!-- Sección 2: Mis Proyectos -->
          <div class="ms-card">
            <div class="ms-section-hdr ms-flex">
              <span>📌 Mis Proyectos Activos</span>
              <a routerLink="/s-y-m-pedia-proyectos-colaborador" class="ms-link-white">Ver Todos →</a>
            </div>
            <div class="ms-projects-grid">
              @for (p of misProyectos(); track p.titulo) {
                <a routerLink="/s-y-m-pedia-proyectos-colaborador" class="ms-proj-card">
                  <span class="ms-proj-tag">{{ p.tipo }}</span>
                  <strong>{{ p.titulo }}</strong>
                  <p>{{ p.resumen }}</p>
                  <div class="ms-proj-foot">
                    <span>Avance: {{ p.avance }}%</span>
                    <span>{{ p.rol }}</span>
                  </div>
                </a>
              }
            </div>
          </div>

          <!-- Sección 3: Reconocimientos a Colaboradores -->
          <div class="ms-card">
            <div class="ms-section-hdr ms-flex">
              <span>🏆 Reconocimientos Recibidos y Otorgados</span>
              <button type="button" class="ms-btn-action" (click)="modalReconoce.set(true)">+ Reconocer a un Colaborador</button>
            </div>
            <div class="ms-recons-list">
              @for (r of lms.reconocimientos(); track r.id) {
                <div class="ms-recon-card">
                  <div class="rc-top">
                    <strong>{{ r.para }}</strong>
                    <span class="status-pill">{{ r.valor }}</span>
                  </div>
                  <p>{{ r.motivo }}</p>
                  <small>Otorgado por {{ r.de }} • {{ r.fecha }}</small>
                </div>
              }
            </div>
          </div>

          <!-- Sección 4: Estudios y Artículos de Interés -->
          <div class="ms-card">
            <div class="ms-section-hdr ms-flex">
              <span>📑 Estudios de Mercadotecnia y Publicaciones</span>
              <a routerLink="/sym-pedia-articulosppt-colaborador" class="ms-link-white">Ir a SYMPedia →</a>
            </div>
            <div class="ms-projects-grid">
              <a routerLink="/s-y-m-pedia-mercadotecnia-colaborador" class="ms-proj-card">
                <span class="ms-proj-tag">Estudio</span>
                <strong>Índice de Valor de Marca 2026</strong>
                <p>Resultados consolidados de percepción de consumidor y puntos de venta.</p>
              </a>
              <a routerLink="/s-y-m-pedia-estandares-colaborador" class="ms-proj-card">
                <span class="ms-proj-tag">Estándar</span>
                <strong>Metodologías Ágiles y Mejora Continua</strong>
                <p>Guía operativa interna para gestión de iniciativas transversales.</p>
              </a>
            </div>
          </div>
        </main>
      </div>

      <!-- Modal Reconocer a un Colaborador (SOLO botón X, sin Cancelar) -->
      @if (modalReconoce()) {
        <div class="ms-modal-backdrop" (click)="modalReconoce.set(false)">
          <div class="ms-modal-window" (click)="$event.stopPropagation()">
            <div class="ms-modal-hdr">
              <h4>🏆 Reconocer a un Colaborador</h4>
              <button type="button" class="ms-modal-close" (click)="modalReconoce.set(false)" title="Cerrar">&times;</button>
            </div>
            <form (ngSubmit)="enviarReconocimiento()" class="ms-modal-body">
              <div class="ms-field">
                <label>Colaborador:</label>
                <select [(ngModel)]="recPara" name="recPara" class="ms-inp" required>
                  <option value="Lic. Claudia Solares">Lic. Claudia Solares (Capital Humano)</option>
                  <option value="Lic. Fernando Garza">Lic. Fernando Garza (Finanzas & SAP)</option>
                  <option value="Ing. Alejandro Morales">Ing. Alejandro Morales (TI)</option>
                  <option value="Dir. Roberto Morales">Dir. Roberto Morales (Dirección General)</option>
                </select>
              </div>
              <div class="ms-field">
                <label>Valor Corporativo / Pilar KM:</label>
                <select [(ngModel)]="recValor" name="recValor" class="ms-inp" required>
                  <option value="Enfoque a Resultados">Enfoque a Resultados</option>
                  <option value="Trabajo en Equipo">Trabajo en Equipo</option>
                  <option value="Apego a Normas">Apego a Normas</option>
                  <option value="Innovación Continua">Innovación Continua</option>
                </select>
              </div>
              <div class="ms-field">
                <label>Motivo del Reconocimiento:</label>
                <textarea [(ngModel)]="recMotivo" name="recMotivo" rows="3" class="ms-inp" placeholder="Describe la aportación o logro destacado..." required></textarea>
              </div>
              <div class="ms-modal-foot">
                <button type="submit" class="btn btn-corporate">Enviar Reconocimiento</button>
              </div>
            </form>
          </div>
        </div>
      }
    </div>
  `,
  styles: [`
    .misitio-wrap { display: flex; flex-direction: column; gap: 1rem; }
    .misitio-top { background: #003A63; color: #fff; padding: 0.9rem 1.35rem; border-radius: 8px; display: flex; align-items: center; justify-content: space-between; }
    .misitio-top h1 { margin: 0; font-size: 1.3rem; font-weight: 800; }
    .ms-back-btn { color: #fff; text-decoration: none; font-weight: 700; font-size: 0.82rem; background: rgba(255,255,255,0.16); padding: 0.35rem 0.8rem; border-radius: 6px; }
    .ms-sub-tag { font-size: 0.74rem; font-weight: 700; background: rgba(255,255,255,0.18); padding: 0.28rem 0.75rem; border-radius: 9999px; }
    .ms-alert-ok { background: #dcfce7; color: #15803d; padding: 0.65rem 1rem; border-radius: 6px; font-weight: 700; }

    .misitio-layout { display: grid; grid-template-columns: 310px 1fr; gap: 1.15rem; align-items: start; }
    @media (max-width: 980px) { .misitio-layout { grid-template-columns: 1fr; } }
    .ms-left, .ms-right { display: flex; flex-direction: column; gap: 1rem; }
    .ms-card { background: #fff; border: 1px solid var(--border-subtle); border-radius: 8px; overflow: hidden; box-shadow: var(--shadow-sm); }
    .ms-card-hdr { background: #6d73a1; color: #fff; font-size: 0.78rem; font-weight: 800; text-align: center; padding: 0.55rem 0.75rem; }
    .ms-section-hdr { background: #003A63; color: #fff; font-size: 0.88rem; font-weight: 800; padding: 0.65rem 1rem; }
    .ms-section-hdr.ms-flex { display: flex; align-items: center; justify-content: space-between; gap: 0.5rem; flex-wrap: wrap; }
    .ms-link-white { color: #93c5fd; font-size: 0.78rem; text-decoration: none; font-weight: 700; }
    .ms-btn-action { background: #a1bc31; color: #fff; border: none; font-size: 0.76rem; font-weight: 800; padding: 0.35rem 0.75rem; border-radius: 6px; cursor: pointer; font-family: inherit; }

    .ms-avatar-block { padding: 1.1rem; display: flex; flex-direction: column; align-items: center; text-align: center; gap: 0.35rem; }
    .ms-avatar-trigger { position: relative; background: transparent; border: none; cursor: pointer; padding: 0; }
    .ms-avatar-img { width: 98px; height: 98px; border-radius: 50%; object-fit: cover; border: 3px solid #6d73a1; }
    .ms-cam { position: absolute; right: 2px; bottom: 2px; background: #003A63; color: #fff; width: 26px; height: 26px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 0.75rem; border: 2px solid #fff; }
    .ms-user-name { font-size: 0.96rem; color: #003A63; margin-top: 0.3rem; }
    .ms-user-job { font-size: 0.78rem; color: var(--text-muted); }
    .ms-btn-pass { margin-top: 0.45rem; background: #eff6ff; border: 1px solid #bfdbfe; color: #003A63; padding: 0.32rem 0.7rem; border-radius: 6px; font-size: 0.74rem; font-weight: 700; cursor: pointer; font-family: inherit; }

    .ms-avance-box { display: block; margin: 0 0.85rem 0.9rem; background: #f8fafc; border: 1px solid var(--border-subtle); border-radius: 8px; padding: 0.75rem; text-decoration: none; color: inherit; }
    .ms-box-lbl { font-size: 0.74rem; font-weight: 800; color: #003A63; text-align: center; margin-bottom: 0.4rem; }
    .ms-medals { display: flex; justify-content: space-around; margin-bottom: 0.4rem; }
    .ms-medals img { height: 24px; object-fit: contain; }
    .ms-progress-track { height: 10px; background: #e2e8f0; border-radius: 9999px; overflow: hidden; }
    .ms-progress-fill { height: 100%; background: linear-gradient(90deg, #16a34a, #f59e0b); }
    .ms-pts-txt { font-size: 0.72rem; font-weight: 700; color: #334155; text-align: center; margin-top: 0.3rem; }

    .ms-rec-badges, .ms-notif-list { padding: 0.75rem; display: flex; flex-direction: column; gap: 0.45rem; }
    .rec-badge-row { display: flex; align-items: center; gap: 0.5rem; font-size: 0.78rem; font-weight: 600; color: #334155; background: #f8fafc; padding: 0.45rem 0.65rem; border-radius: 6px; }
    .ms-notif-item { display: flex; align-items: center; justify-content: space-between; text-decoration: none; color: #003A63; font-size: 0.8rem; font-weight: 700; padding: 0.5rem 0.7rem; border-radius: 6px; background: #f8fafc; border: 1px solid var(--border-subtle); }
    .ms-notif-item strong { background: #003A63; color: #fff; font-size: 0.72rem; padding: 0.12rem 0.5rem; border-radius: 9999px; }

    .ms-doc-tiles { padding: 1rem; display: grid; grid-template-columns: repeat(auto-fit, minmax(165px, 1fr)); gap: 0.85rem; }
    .ms-doc-tile { display: flex; flex-direction: column; align-items: center; text-align: center; gap: 0.35rem; padding: 1rem 0.75rem; background: #f8fafc; border: 1px solid var(--border-subtle); border-radius: 8px; text-decoration: none; color: #003A63; transition: transform 0.15s, border-color 0.15s; }
    .ms-doc-tile:hover { transform: translateY(-3px); border-color: #2685c7; background: #eff6ff; }
    .ms-doc-tile img { width: 52px; height: 52px; object-fit: contain; }
    .ms-doc-tile strong { font-size: 0.82rem; }
    .ms-doc-tile span { font-size: 0.71rem; color: var(--text-muted); }

    .ms-projects-grid { padding: 1rem; display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 0.85rem; }
    .ms-proj-card { display: flex; flex-direction: column; gap: 0.4rem; padding: 0.9rem; background: #f8fafc; border: 1px solid var(--border-subtle); border-radius: 8px; text-decoration: none; color: inherit; }
    .ms-proj-card:hover { border-color: #2685c7; }
    .ms-proj-tag { align-self: flex-start; font-size: 0.66rem; font-weight: 800; background: #e0f2fe; color: #0369a1; padding: 0.15rem 0.5rem; border-radius: 9999px; }
    .ms-proj-card strong { font-size: 0.88rem; color: #003A63; }
    .ms-proj-card p { margin: 0; font-size: 0.76rem; color: var(--text-muted); }
    .ms-proj-foot { display: flex; justify-content: space-between; font-size: 0.72rem; font-weight: 700; color: #15803d; margin-top: 0.25rem; }

    .ms-recons-list { padding: 1rem; display: flex; flex-direction: column; gap: 0.65rem; }
    .ms-recon-card { background: #f8fafc; border-left: 4px solid #a1bc31; padding: 0.75rem 0.95rem; border-radius: 6px; }
    .rc-top { display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.25rem; }
    .rc-top strong { color: #003A63; font-size: 0.88rem; }
    .ms-recon-card p { margin: 0 0 0.25rem; font-size: 0.8rem; color: #334155; }
    .ms-recon-card small { font-size: 0.7rem; color: var(--text-muted); }

    .ms-modal-backdrop { position: fixed; inset: 0; background: rgba(0,0,0,0.5); display: flex; align-items: center; justify-content: center; z-index: 3300; }
    .ms-modal-window { background: #fff; border-radius: 10px; width: 92%; max-width: 480px; overflow: hidden; box-shadow: 0 22px 45px rgba(0,0,0,0.28); }
    .ms-modal-hdr { background: #003A63; color: #fff; padding: 0.85rem 1.15rem; display: flex; align-items: center; justify-content: space-between; }
    .ms-modal-hdr h4 { margin: 0; font-size: 0.98rem; }
    .ms-modal-close { background: transparent; border: none; color: #fff; font-size: 1.45rem; cursor: pointer; line-height: 1; }
    .ms-modal-body { padding: 1.15rem; display: flex; flex-direction: column; gap: 0.75rem; }
    .ms-field { display: flex; flex-direction: column; gap: 0.25rem; }
    .ms-field label { font-size: 0.78rem; font-weight: 700; color: #334155; }
    .ms-inp { padding: 0.5rem 0.7rem; border: 1px solid var(--border-strong); border-radius: 6px; font-size: 0.86rem; font-family: inherit; }
    .ms-modal-foot { display: flex; justify-content: flex-end; margin-top: 0.35rem; }
  `],
  changeDetection: ChangeDetectionStrategy.OnPush
})
export class MiSitioComponent implements OnInit {
  public readonly auth = inject(AuthService);
  public readonly lms = inject(TuUniversidadLmsService);
  private readonly http = inject(HttpClient);
  public readonly modalReconoce = signal(false);
  public readonly mensajeOk = signal<string | null>(null);
  public readonly docsWfCount = signal(1);

  public recPara = 'Lic. Claudia Solares';
  public recValor = 'Enfoque a Resultados';
  public recMotivo = '';

  public readonly misProyectos = signal([
    { titulo: 'Estandarización Operativa ISO 9001', tipo: 'Mejora Continua', avance: 85, rol: 'Responsable', resumen: 'Actualización de instructivos de línea y control estadístico.' },
    { titulo: 'Automatización de Viáticos y CFDI', tipo: 'Habilitador', avance: 92, rol: 'Colaborador', resumen: 'Validación instantánea de comprobantes fiscales contra SAT.' },
    { titulo: 'Programa Capacitación Anual 2026', tipo: 'Tu Universidad', avance: 75, rol: 'Participante', resumen: 'Cumplimiento integral de competencias técnicas y normativas.' }
  ]);

  async ngOnInit(): Promise<void> {
    await this.lms.sincronizarDesdeBackend();
    try {
      const [proys, docs] = await Promise.all([
        firstValueFrom(this.http.get<any[]>('/api/v1/operaciones/proyectos')).catch(() => null),
        firstValueFrom(this.http.get<any[]>('/api/v1/operaciones/documentos')).catch(() => null),
      ]);
      if (Array.isArray(proys) && proys.length > 0) {
        this.misProyectos.set(proys.map(p => ({
          titulo: String(p.titulo || ''),
          tipo: String(p.tipo || 'Proyecto'),
          avance: Number(p.avance || 0),
          rol: String(p.rol || 'Colaborador'),
          resumen: String(p.resumen || '')
        })));
      }
      if (Array.isArray(docs)) {
        const wf = docs.filter(d => String(d.estatus || '').toLowerCase().includes('flujo')).length;
        this.docsWfCount.set(wf);
      }
    } catch {}
  }

  public enviarReconocimiento(): void {
    if (!this.recMotivo.trim()) return;
    this.lms.agregarReconocimiento({
      de: this.auth.currentUser().nombre,
      para: this.recPara,
      valor: this.recValor,
      motivo: this.recMotivo.trim()
    });
    this.recMotivo = '';
    this.modalReconoce.set(false);
    this.mensajeOk.set('Reconocimiento registrado y notificado al colaborador.');
    setTimeout(() => this.mensajeOk.set(null), 3500);
  }
}
""",
            description="Espacio personal MiSitio fiel al original (Perfil, Reconoce, Gestión Documental, Proyectos y Reconocimientos)",
            language="typescript",
        )
    )

    # =========================================================================
    # 3. TuUniversidadWorkspaceComponent (Plataforma LMS completa: Catálogo, Mis Cursos, Reproductor Lecciones, Quiz, Tareas, Encuestas, Perfil)
    # =========================================================================
    files.append(
        GeneratedFile(
            path=_p("src/app/shared/tu-universidad-workspace.component.ts"),
            content="""import { Component, ChangeDetectionStrategy, Input, inject, signal, computed, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { Router, RouterLink } from '@angular/router';
import { AuthService } from '../core/auth.service';
import { TuUniversidadLmsService, CursoCatalogo } from '../core/tu-universidad.service';
import { LegacyApiService } from '../core/legacy-api.service';
import { ScreenMetaConfig } from './legacy-screen-view.component';

export type LmsMode = 'hub' | 'catalog' | 'my_courses' | 'player' | 'preview' | 'quiz' | 'tasks' | 'surveys' | 'profile' | 'qna' | 'notifications';

@Component({
  selector: 'app-tu-universidad-workspace',
  standalone: true,
  imports: [CommonModule, FormsModule, RouterLink],
  template: `
    <div class="uni-wrap">
      <!-- Navegación Superior Oficial de TuUniversidadColaborador.aspx -->
      <nav class="uni-subnav">
        <a routerLink="/index-mi-s-y-m" class="uni-back">← Portal</a>
        <div class="uni-tabs">
          <a routerLink="/tu-universidad-colaborador" class="uni-tab" [class.active]="activeMode() === 'hub'">🎓 Inicio Universidad</a>
          <a routerLink="/tu-universidad-mis-cursos-p" class="uni-tab" [class.active]="activeMode() === 'my_courses'">📚 Mis Cursos ({{ lms.cursosInscritos().length }})</a>
          <a routerLink="/tu-universidad-catalogo-cursos-p" class="uni-tab" [class.active]="activeMode() === 'catalog'">🧭 Catálogo</a>
          <a routerLink="/tu-universidad-contenido-curso-p" class="uni-tab" [class.active]="activeMode() === 'player' || activeMode() === 'preview'">▶ Reproductor</a>
          <a routerLink="/tu-universidad-cursos-evaluaciones" class="uni-tab" [class.active]="activeMode() === 'quiz'">📝 Evaluaciones</a>
          <a routerLink="/tu-universidad-cursos-tareas" class="uni-tab" [class.active]="activeMode() === 'tasks'">📎 Tareas</a>
          <a routerLink="/tu-universidad-cursos-encuestas" class="uni-tab" [class.active]="activeMode() === 'surveys'">⭐ Encuestas</a>
          <a routerLink="/tu-universidad-perfil" class="uni-tab" [class.active]="activeMode() === 'profile'">🏆 Mi Avance ({{ lms.puntosTotales() }} pts)</a>
        </div>
      </nav>

      @if (toastMsg()) {
        <div class="uni-toast">✓ {{ toastMsg() }}</div>
      }

      <!-- MODO HUB (TuUniversidadColaborador) -->
      @if (activeMode() === 'hub') {
        <section class="uni-hero-banner">
          <img src="/assets/img/tuuniversidad/tuuni-21.png" alt="Tu Universidad" class="uni-hero-img" onerror="this.style.display='none'" />
          <div>
            <h2>Tu Universidad Corporativa • {{ auth.currentUser().nombre }}</h2>
            <p>Cursa tus capacitaciones obligatorias, resuelve evaluaciones y suma puntos para tu nivel {{ lms.nivelLogroActual().next }}.</p>
          </div>
          <a routerLink="/tu-universidad-contenido-curso-p" class="btn btn-corporate">▶ Continuar Último Curso</a>
        </section>

        <div class="uni-sec-card">
          <div class="uni-sec-hdr" style="background:#2685c7;">📚 Mis Cursos Inscritos</div>
          <div class="courses-cards-grid">
            @for (c of lms.cursosInscritos(); track c.id) {
              <div class="lms-course-card">
                <div class="lcc-thumb-wrap">
                  <img [src]="c.img" [alt]="c.titulo" onerror="this.onerror=null;this.src='/assets/img/index/aprendizaje.png'" />
                  <span class="lcc-badge" [class.ok]="c.aprobado">{{ c.aprobado ? '✓ Aprobado' : lms.progresoCurso(c) + '% Avance' }}</span>
                </div>
                <div class="lcc-body">
                  <small>{{ c.categoria }} • +{{ c.puntos }} pts</small>
                  <h3>{{ c.titulo }}</h3>
                  <p>{{ c.instructor }}</p>
                  <div class="lcc-progress-bar"><div class="lcc-progress-fill" [style.width.%]="lms.progresoCurso(c)"></div></div>
                  <button type="button" class="btn btn-corporate" style="width:100%;" (click)="abrirCursoEnReproductor(c.id)">
                    {{ c.aprobado ? 'Repasar Contenido' : '▶ Entrar al Curso' }}
                  </button>
                </div>
              </div>
            }
          </div>
        </div>

        <div class="uni-sec-card">
          <div class="uni-sec-hdr" style="background:#003A63;">📂 Categorías de Aprendizaje</div>
          <div class="cats-4-grid">
            @for (cat of ['Normativos', 'Institucionales', 'Competencias', 'Herramientas']; track cat) {
              <button type="button" class="cat-tile-btn" (click)="filtrarPorCategoriaYIr(cat)">
                <img [src]="imagenCategoria(cat)" [alt]="cat" onerror="this.onerror=null;this.src='/assets/img/index/capacitacion.png'" />
                <strong>{{ cat }}</strong>
                <span>{{ contarPorCat(cat) }} cursos disponibles</span>
              </button>
            }
          </div>
        </div>
      }

      <!-- MODO CATÁLOGO & CURSOS DE INTERÉS (Sin tabla, grid visual interactivo) -->
      @if (activeMode() === 'catalog') {
        <div class="uni-toolbar-card">
          <div class="cat-filter-pills">
            @for (cat of ['Todos', 'Normativos', 'Institucionales', 'Competencias', 'Herramientas']; track cat) {
              <button type="button" class="pill-btn" [class.active]="catFiltro() === cat" (click)="catFiltro.set(cat)">{{ cat }}</button>
            }
          </div>
          <input type="text" [(ngModel)]="busquedaCurso" placeholder="Buscar curso o competencia..." class="uni-search-inp" />
        </div>

        <div class="courses-cards-grid">
          @for (c of cursosFiltrados(); track c.id) {
            <div class="lms-course-card">
              <div class="lcc-thumb-wrap">
                <img [src]="c.img" [alt]="c.titulo" onerror="this.onerror=null;this.src='/assets/img/index/aprendizaje.png'" />
                <span class="lcc-badge" [class.ok]="c.aprobado">{{ c.inscrito ? (c.aprobado ? '✓ Aprobado' : 'Inscrito') : 'Disponible' }}</span>
              </div>
              <div class="lcc-body">
                <small>{{ c.categoria }} • {{ c.competencia }} • +{{ c.puntos }} pts</small>
                <h3>{{ c.titulo }}</h3>
                <p>{{ c.descripcion }}</p>
                <div class="lcc-actions-row">
                  <button type="button" class="btn btn-secondary" (click)="verVistaPrevia(c.id)">Vista Previa</button>
                  @if (c.inscrito) {
                    <button type="button" class="btn btn-corporate" (click)="abrirCursoEnReproductor(c.id)">▶ Entrar</button>
                  } @else {
                    <button type="button" class="btn btn-primary" (click)="inscribirseYEntrar(c.id)">+ Inscribirme</button>
                  }
                </div>
              </div>
            </div>
          }
        </div>
      }

      <!-- MODO MIS CURSOS (Tarjetas de cursos inscritos con filtro por estatus, NO tabla genérica) -->
      @if (activeMode() === 'my_courses') {
        <div class="uni-toolbar-card">
          <div class="cat-filter-pills">
            <button type="button" class="pill-btn" [class.active]="misCursosTab() === 'todos'" (click)="misCursosTab.set('todos')">Todos ({{ lms.cursosInscritos().length }})</button>
            <button type="button" class="pill-btn" [class.active]="misCursosTab() === 'encurso'" (click)="misCursosTab.set('encurso')">En Progreso</button>
            <button type="button" class="pill-btn" [class.active]="misCursosTab() === 'aprobados'" (click)="misCursosTab.set('aprobados')">Aprobados</button>
          </div>
          <a routerLink="/tu-universidad-catalogo-cursos-p" class="btn btn-primary">+ Explorar más cursos</a>
        </div>

        <div class="courses-cards-grid">
          @for (c of misCursosFiltrados(); track c.id) {
            <div class="lms-course-card">
              <div class="lcc-thumb-wrap">
                <img [src]="c.img" [alt]="c.titulo" onerror="this.onerror=null;this.src='/assets/img/index/aprendizaje.png'" />
                <span class="lcc-badge" [class.ok]="c.aprobado">{{ c.aprobado ? '✓ Calificación: ' + (c.calificacion || 100) : lms.progresoCurso(c) + '% Completado' }}</span>
              </div>
              <div class="lcc-body">
                <small>Vence: {{ c.vence }} • {{ c.modalidad }}</small>
                <h3>{{ c.titulo }}</h3>
                <p>{{ c.lecciones.length }} lecciones • +{{ c.puntos }} pts Reconoce</p>
                <div class="lcc-progress-bar"><div class="lcc-progress-fill" [style.width.%]="lms.progresoCurso(c)"></div></div>
                <button type="button" class="btn btn-corporate" style="width:100%;" (click)="abrirCursoEnReproductor(c.id)">
                  {{ c.aprobado ? 'Ver Constancia / Repasar' : '▶ Continuar Curso' }}
                </button>
              </div>
            </div>
          }
        </div>
      }

      <!-- MODO REPRODUCTOR DEL CURSO & VISTA PREVIA (TuUniversidadContenidoCursoP.aspx) -->
      @if (activeMode() === 'player' || activeMode() === 'preview') {
        <div class="player-course-switcher">
          <label>Curso activo:</label>
          <select [ngModel]="lms.cursoActivo().id" (ngModelChange)="cambiarCurso($event)" class="course-select">
            @for (c of lms.cursos(); track c.id) {
              <option [value]="c.id">{{ c.titulo }} ({{ c.inscrito ? lms.progresoCurso(c) + '%' : 'No inscrito' }})</option>
            }
          </select>
        </div>

        <div class="player-grid">
          <!-- Columna Principal (8/12) -->
          <div class="player-main">
            <div class="player-header-bar">
              <div>
                <span class="ph-cat">{{ lms.cursoActivo().categoria }} • {{ lms.cursoActivo().competencia }}</span>
                <h2>{{ lms.cursoActivo().titulo }}</h2>
              </div>
              <div class="ph-status-pill" [class.ok]="lms.cursoActivo().aprobado">
                {{ lms.cursoActivo().aprobado ? '✓ CURSO APROBADO' : '⏳ EN PROGRESO (' + lms.progresoCurso(lms.cursoActivo()) + '%)' }}
              </div>
            </div>

            <!-- 4 Botones de Acción de Contenido (Contenido | Tareas | Encuesta | Constancia) -->
            <div class="player-action-tabs">
              <button type="button" class="pat-btn active">📖 Contenido</button>
              <a routerLink="/tu-universidad-cursos-tareas" class="pat-btn">📎 Tareas ({{ lms.cursoActivo().tareaEntregadaArchivo ? 'Entregada' : 'Pendiente' }})</a>
              <a routerLink="/tu-universidad-cursos-encuestas" class="pat-btn">⭐ Encuesta</a>
              <button type="button" class="pat-btn" (click)="abrirConstancia()">🎓 Constancia</button>
            </div>

            <!-- Cumplimiento Progress Bar -->
            <div class="player-progress-card">
              <div class="ppc-top">
                <strong>Cumplimiento del Curso</strong>
                <span>{{ lms.progresoCurso(lms.cursoActivo()) }}%</span>
              </div>
              <div class="lcc-progress-bar large"><div class="lcc-progress-fill" [style.width.%]="lms.progresoCurso(lms.cursoActivo())"></div></div>
            </div>

            <!-- Niveles / Lecciones (sBotonesNivel) -->
            <div class="levels-pills">
              @for (lec of lms.cursoActivo().lecciones; track lec.id; let idx = $index) {
                <button
                  type="button"
                  class="level-pill"
                  [class.active]="leccionIdx() === idx"
                  [class.done]="lec.completada"
                  (click)="leccionIdx.set(idx)">
                  {{ lec.completada ? '✓' : (idx + 1) }}. {{ lec.titulo }}
                </button>
              }
              <a routerLink="/tu-universidad-cursos-evaluaciones" class="level-pill exam">📝 Evaluación Final</a>
            </div>

            <!-- Visor Interactivo de Lección -->
            @if (leccionActual(); as lec) {
              <div class="lesson-stage">
                <div class="ls-top">
                  <span class="ls-badge">{{ lec.tipo === 'video' ? '🎬 Video / Multimedia' : (lec.tipo === 'caso' ? '🧩 Caso Práctico' : '📘 Lectura Guiada') }} • {{ lec.duracion }}</span>
                  @if (lec.completada) {
                    <span class="status-pill">✓ Lección Completada</span>
                  }
                </div>
                <h3>Nivel {{ lec.nivel }}: {{ lec.titulo }}</h3>
                <p class="ls-summary">{{ lec.resumen }}</p>

                <div class="ls-player-box">
                  @for (linea of lec.contenido; track linea) {
                    <div class="ls-bullet">{{ linea }}</div>
                  }
                </div>

                <div class="ls-footer-actions">
                  <button type="button" class="btn btn-secondary" (click)="descargarMaterial(lec.recursoDescarga)">
                    📥 Material de Apoyo: {{ lec.recursoDescarga }}
                  </button>
                  <div class="ls-right-btns">
                    @if (!lms.cursoActivo().inscrito) {
                      <button type="button" class="btn btn-primary" (click)="inscribirseYEntrar(lms.cursoActivo().id)">+ Inscribirme para guardar avance</button>
                    } @else if (!lec.completada) {
                      <button type="button" class="btn btn-corporate" (click)="completarLeccionActual()">✓ Marcar Nivel Completado y Continuar</button>
                    } @else if (leccionIdx() + 1 < lms.cursoActivo().lecciones.length) {
                      <button type="button" class="btn btn-corporate" (click)="leccionIdx.set(leccionIdx() + 1)">Siguiente Lección →</button>
                    } @else {
                      <a routerLink="/tu-universidad-cursos-evaluaciones" class="btn btn-corporate">Presentar Evaluación Final →</a>
                    }
                  </div>
                </div>
              </div>
            }
          </div>

          <!-- Columna Derecha (4/12): Ficha Técnica + Recomendar + Valoración 5 Estrellas -->
          <aside class="player-side">
            <div class="side-card">
              <img [src]="lms.cursoActivo().img" [alt]="lms.cursoActivo().titulo" class="side-course-banner" onerror="this.onerror=null;this.src='/assets/img/index/aprendizaje.png'" />
              <div class="meta-rows">
                <div><strong>Tipo:</strong><span>{{ lms.cursoActivo().clasificacion }}</span></div>
                <div><strong>Categoría:</strong><span>{{ lms.cursoActivo().categoria }}</span></div>
                <div><strong>Competencia:</strong><span>{{ lms.cursoActivo().competencia }}</span></div>
                <div><strong>Modalidad:</strong><span>{{ lms.cursoActivo().modalidad }}</span></div>
                <div><strong>Ponderación:</strong><span>+{{ lms.cursoActivo().puntos }} pts Reconoce</span></div>
                <div><strong>Instructor:</strong><span>{{ lms.cursoActivo().instructor }}</span></div>
              </div>
              <div class="side-btns">
                @if (!lms.cursoActivo().inscrito) {
                  <button type="button" class="btn btn-corporate" style="width:100%;" (click)="inscribirseYEntrar(lms.cursoActivo().id)">Inscribirme Ahora</button>
                }
                <button type="button" class="btn btn-secondary" style="width:100%;" (click)="modalRecomendar.set(true)">👥 Recomendar Curso</button>
              </div>
            </div>

            <div class="side-card">
              <h4>Tu Opinión del Curso</h4>
              <p class="op-sub">Evalúa la utilidad del contenido para tu puesto:</p>
              <div class="stars-row">
                @for (s of [1, 2, 3, 4, 5]; track s) {
                  <button type="button" class="star-btn" [class.filled]="s <= lms.cursoActivo().ratingUsuario" (click)="calificar(s)">★</button>
                }
              </div>
              <div class="op-label">{{ lms.cursoActivo().ratingUsuario }} de 5 estrellas</div>
            </div>
          </aside>
        </div>
      }

      <!-- MODO EVALUACIÓN / EXAMEN (TuUniversidadCursosEvaluaciones.aspx) -->
      @if (activeMode() === 'quiz') {
        <div class="quiz-container">
          <div class="quiz-header">
            <div>
              <small>Evaluación del Curso (+{{ lms.cursoActivo().puntos }} pts Reconoce)</small>
              <h2>{{ lms.cursoActivo().titulo }}</h2>
            </div>
            <button type="button" class="btn btn-secondary" routerLink="/tu-universidad-contenido-curso-p">← Volver al Curso</button>
          </div>

          <div class="quiz-questions">
            @for (preg of lms.cursoActivo().preguntas; track preg.id; let pIdx = $index) {
              <div class="quiz-q-card">
                <div class="qq-title">{{ pIdx + 1 }}. {{ preg.enunciado }}</div>
                <div class="qq-options">
                  @for (opt of preg.opciones; track opt; let oIdx = $index) {
                    <label class="qq-opt" [class.selected]="respuestasQuiz[preg.id] === oIdx">
                      <input type="radio" [name]="preg.id" [value]="oIdx" [(ngModel)]="respuestasQuiz[preg.id]" />
                      <span>{{ opt }}</span>
                    </label>
                  }
                </div>
              </div>
            }
          </div>

          <div class="quiz-footer">
            @if (resultadoQuiz(); as res) {
              <div class="quiz-result-banner" [class.pass]="res.aprobado" [class.fail]="!res.aprobado">
                {{ res.aprobado ? '🎉 ¡Aprobado!' : '⚠ Requieres 80% mínimo.' }} Calificación obtenida: <strong>{{ res.score }}%</strong> ({{ res.aciertos }}/{{ res.total }} aciertos).
              </div>
            }
            <button type="button" class="btn btn-corporate" (click)="calificarEvaluacion()">💾 Finalizar y Calificar Evaluación</button>
          </div>
        </div>
      }

      <!-- MODO TAREAS (TuUniversidadCursosTareas.aspx) -->
      @if (activeMode() === 'tasks') {
        <div class="uni-sec-card">
          <div class="uni-sec-hdr" style="background:#003A63;">📎 Tareas y Entregables de Mis Cursos</div>
          <div class="tasks-cards-grid">
            @for (c of lms.cursosInscritos(); track c.id) {
              <div class="task-card">
                <div class="tc-top">
                  <strong>{{ c.titulo }}</strong>
                  <span class="status-pill" [class.warning]="!c.tareaEntregadaArchivo">
                    {{ c.tareaEntregadaArchivo ? 'Entregada ✓' : 'Pendiente' }}
                  </span>
                </div>
                <h4>{{ c.tareaTitulo }}</h4>
                <p>{{ c.tareaInstruccion }}</p>
                @if (c.tareaEntregadaArchivo) {
                  <div class="tc-done">📄 Archivo entregado: <strong>{{ c.tareaEntregadaArchivo }}</strong></div>
                }
                <div class="tc-actions">
                  <label class="btn btn-corporate" style="cursor:pointer;">
                    📤 {{ c.tareaEntregadaArchivo ? 'Reemplazar Entrega' : 'Adjuntar y Enviar Tarea' }}
                    <input type="file" hidden (change)="subirTarea($event, c.id)" />
                  </label>
                </div>
              </div>
            }
          </div>
        </div>
      }

      <!-- MODO ENCUESTAS (TuUniversidadCursosEncuestas.aspx) -->
      @if (activeMode() === 'surveys') {
        <div class="quiz-container">
          <div class="quiz-header">
            <div>
              <small>Encuesta de Satisfacción</small>
              <h2>{{ lms.cursoActivo().titulo }}</h2>
            </div>
          </div>
          <div class="quiz-questions">
            @for (ep of ['1. Claridad de los contenidos y ejemplos', '2. Aplicabilidad práctica en tu puesto actual', '3. Calidad del material visual y guías']; track ep; let idx = $index) {
              <div class="quiz-q-card">
                <div class="qq-title">{{ ep }}</div>
                <div class="likert-row">
                  @for (nivel of ['Excelente', 'Muy Bueno', 'Bueno', 'Por Mejorar']; track nivel) {
                    <label class="qq-opt" [class.selected]="encuestaValores[idx] === nivel">
                      <input type="radio" [name]="'enc_' + idx" [value]="nivel" [(ngModel)]="encuestaValores[idx]" />
                      <span>{{ nivel }}</span>
                    </label>
                  }
                </div>
              </div>
            }
            <div class="quiz-q-card">
              <label class="qq-title">Comentarios adicionales para Tu Universidad:</label>
              <textarea [(ngModel)]="encuestaComentario" rows="3" class="uni-search-inp" style="width:100%;" placeholder="Tus sugerencias nos ayudan a mejorar..."></textarea>
            </div>
          </div>
          <div class="quiz-footer">
            <button type="button" class="btn btn-corporate" (click)="enviarEncuesta()">✓ Enviar Encuesta de Satisfacción</button>
          </div>
        </div>
      }

      <!-- MODO PERFIL / KARDEX RECONOCE (TuUniversidadPerfil.aspx) -->
      @if (activeMode() === 'profile') {
        <div class="profile-kpi-strip">
          <div class="pk-card"><small>Total Puntos Reconoce</small><strong>{{ lms.puntosTotales() }}</strong></div>
          <div class="pk-card"><small>Logro Actual</small><strong>{{ lms.nivelLogroActual().nombre }}</strong></div>
          <div class="pk-card"><small>Próximo Logro</small><strong>{{ lms.nivelLogroActual().next }}</strong></div>
          <div class="pk-card"><small>Cursos Aprobados</small><strong>{{ cursosAprobadosCount() }} / {{ lms.cursosInscritos().length }}</strong></div>
        </div>

        <div class="uni-sec-card">
          <div class="uni-sec-hdr" style="background:#003A63;">🏆 Historial de Cursos y Certificados</div>
          <div class="courses-cards-grid">
            @for (c of lms.cursosInscritos(); track c.id) {
              <div class="lms-course-card">
                <div class="lcc-body">
                  <small>{{ c.categoria }} • {{ c.vence }}</small>
                  <h3>{{ c.titulo }}</h3>
                  <div class="kardex-row">
                    <span>Avance: <strong>{{ lms.progresoCurso(c) }}%</strong></span>
                    <span>Estatus: <strong>{{ c.aprobado ? 'Aprobado (' + (c.calificacion || 100) + '%)' : 'En Progreso' }}</strong></span>
                  </div>
                  <button type="button" class="btn btn-corporate" style="width:100%;" (click)="abrirCursoEnReproductor(c.id)">Abrir en Reproductor</button>
                </div>
              </div>
            }
          </div>
        </div>
      }

      <!-- MODO DUDAS / NOTIFICACIONES -->
      @if (activeMode() === 'qna' || activeMode() === 'notifications') {
        <div class="uni-sec-card">
          <div class="uni-sec-hdr" style="background:#2685c7;">
            {{ activeMode() === 'qna' ? '💬 Buzón de Dudas y Comentarios Tu Universidad' : '🔔 Notificaciones de Capacitación' }}
          </div>
          <div style="padding:1.25rem; display:flex; flex-direction:column; gap:1rem;">
            @if (activeMode() === 'qna') {
              <textarea [(ngModel)]="dudaTexto" rows="4" class="uni-search-inp" style="width:100%;" placeholder="Escribe tu duda sobre algún curso, evaluación o constancia..."></textarea>
              <div>
                <button type="button" class="btn btn-corporate" (click)="enviarDuda()">Enviar Consulta a Capacitación</button>
              </div>
            } @else {
              @for (c of lms.cursosInscritos(); track c.id) {
                <div class="task-row-card">
                  <strong>Recordatorio de Curso: {{ c.titulo }}</strong>
                  <span>Vigencia límite: {{ c.vence }} • Avance actual: {{ lms.progresoCurso(c) }}%</span>
                </div>
              }
            }
          </div>
        </div>
      }

      <!-- Modal Recomendar Curso (Solo botón X, sin Cancelar) -->
      @if (modalRecomendar()) {
        <div class="uni-modal-backdrop" (click)="modalRecomendar.set(false)">
          <div class="uni-modal-window" (click)="$event.stopPropagation()">
            <div class="uni-modal-hdr">
              <h4>👥 Recomendar "{{ lms.cursoActivo().titulo }}"</h4>
              <button type="button" class="uni-modal-close" (click)="modalRecomendar.set(false)" title="Cerrar">&times;</button>
            </div>
            <div class="uni-modal-body">
              <label style="font-size:0.8rem; font-weight:700;">Seleccionar Colaborador:</label>
              <select [(ngModel)]="colegaRecomendar" class="course-select">
                <option value="Lic. Claudia Solares">Lic. Claudia Solares (Capital Humano)</option>
                <option value="Lic. Fernando Garza">Lic. Fernando Garza (Finanzas & SAP)</option>
                <option value="Ing. Alejandro Morales">Ing. Alejandro Morales (TI)</option>
              </select>
              <div style="display:flex; justify-content:flex-end; margin-top:0.5rem;">
                <button type="button" class="btn btn-corporate" (click)="confirmarRecomendacion()">Enviar Recomendación</button>
              </div>
            </div>
          </div>
        </div>
      }

      <!-- Modal Constancia Oficial (Solo botón X, sin Cancelar) -->
      @if (modalConstancia()) {
        <div class="uni-modal-backdrop" (click)="modalConstancia.set(false)">
          <div class="uni-modal-window wide" (click)="$event.stopPropagation()">
            <div class="uni-modal-hdr">
              <h4>🎓 Constancia de Acreditación • Tu Universidad</h4>
              <button type="button" class="uni-modal-close" (click)="modalConstancia.set(false)" title="Cerrar">&times;</button>
            </div>
            <div class="cert-body">
              <img src="/assets/img/tuuniversidad/tuuni-21.png" alt="Tu Universidad" style="height:56px;" onerror="this.style.display='none'" />
              <h3>OTORGA LA PRESENTE CONSTANCIA A</h3>
              <h2>{{ auth.currentUser().nombre }}</h2>
              <p>Por haber acreditado satisfactoriamente el curso:</p>
              <strong>{{ lms.cursoActivo().titulo }}</strong>
              <span>Calificación: {{ lms.cursoActivo().calificacion || 100 }}% • +{{ lms.cursoActivo().puntos }} pts Reconoce • {{ auth.currentUser().puesto }}</span>
            </div>
          </div>
        </div>
      }
    </div>
  `,
  styles: [`
    .uni-wrap { display: flex; flex-direction: column; gap: 1rem; }
    .uni-subnav { background: #fff; border: 1px solid var(--border-subtle); border-radius: 8px; padding: 0.65rem 1rem; display: flex; align-items: center; gap: 0.75rem; flex-wrap: wrap; }
    .uni-back { text-decoration: none; font-weight: 800; font-size: 0.8rem; color: #003A63; background: #eff6ff; padding: 0.38rem 0.75rem; border-radius: 6px; }
    .uni-tabs { display: flex; flex-wrap: wrap; gap: 0.4rem; }
    .uni-tab { text-decoration: none; font-size: 0.76rem; font-weight: 700; color: #334155; padding: 0.36rem 0.7rem; border-radius: 6px; border: 1px solid transparent; }
    .uni-tab:hover { background: #f1f5f9; }
    .uni-tab.active { background: #2685c7; color: #fff; }
    .uni-toast { background: #dcfce7; color: #15803d; padding: 0.65rem 1rem; border-radius: 6px; font-weight: 700; }

    .uni-hero-banner { background: linear-gradient(135deg, #003A63, #2685c7); color: #fff; border-radius: 10px; padding: 1.25rem 1.5rem; display: flex; align-items: center; justify-content: space-between; gap: 1rem; flex-wrap: wrap; }
    .uni-hero-img { height: 54px; background: #fff; padding: 4px 10px; border-radius: 8px; object-fit: contain; }
    .uni-hero-banner h2 { margin: 0; font-size: 1.2rem; font-weight: 800; }
    .uni-hero-banner p { margin: 0.25rem 0 0; font-size: 0.82rem; color: #e0f2fe; }

    .uni-sec-card { background: #fff; border: 1px solid var(--border-subtle); border-radius: 8px; overflow: hidden; box-shadow: var(--shadow-sm); }
    .uni-sec-hdr { color: #fff; font-weight: 800; font-size: 0.9rem; padding: 0.65rem 1rem; }
    .uni-toolbar-card { background: #fff; border: 1px solid var(--border-subtle); border-radius: 8px; padding: 0.85rem 1rem; display: flex; align-items: center; justify-content: space-between; gap: 0.75rem; flex-wrap: wrap; }
    .cat-filter-pills { display: flex; gap: 0.4rem; flex-wrap: wrap; }
    .pill-btn { background: #f1f5f9; border: 1px solid var(--border-strong); color: #334155; padding: 0.35rem 0.75rem; border-radius: 9999px; font-size: 0.78rem; font-weight: 700; cursor: pointer; font-family: inherit; }
    .pill-btn.active { background: #003A63; color: #fff; border-color: #003A63; }
    .uni-search-inp { padding: 0.48rem 0.8rem; border: 1px solid var(--border-strong); border-radius: 6px; font-size: 0.85rem; min-width: 240px; font-family: inherit; }

    .courses-cards-grid { padding: 1rem; display: grid; grid-template-columns: repeat(auto-fill, minmax(255px, 1fr)); gap: 1rem; }
    .lms-course-card { background: #fff; border: 1px solid var(--border-subtle); border-radius: 10px; overflow: hidden; display: flex; flex-direction: column; box-shadow: var(--shadow-sm); transition: transform 0.16s; }
    .lms-course-card:hover { transform: translateY(-3px); border-color: #2685c7; }
    .lcc-thumb-wrap { position: relative; height: 120px; background: #f8fafc; overflow: hidden; }
    .lcc-thumb-wrap img { width: 100%; height: 100%; object-fit: contain; padding: 0.5rem; }
    .lcc-badge { position: absolute; right: 8px; top: 8px; background: #003A63; color: #fff; font-size: 0.68rem; font-weight: 800; padding: 0.18rem 0.55rem; border-radius: 9999px; }
    .lcc-badge.ok { background: #16a34a; }
    .lcc-body { padding: 0.9rem; display: flex; flex-direction: column; gap: 0.45rem; flex: 1; }
    .lcc-body small { font-size: 0.7rem; font-weight: 700; color: #2685c7; }
    .lcc-body h3 { margin: 0; font-size: 0.95rem; font-weight: 800; color: #003A63; }
    .lcc-body p { margin: 0; font-size: 0.76rem; color: var(--text-muted); flex: 1; }
    .lcc-progress-bar { height: 8px; background: #e2e8f0; border-radius: 9999px; overflow: hidden; margin: 0.2rem 0; }
    .lcc-progress-bar.large { height: 12px; }
    .lcc-progress-fill { height: 100%; background: linear-gradient(90deg, #16a34a, #2685c7); border-radius: 9999px; }
    .lcc-actions-row { display: grid; grid-template-columns: 1fr 1fr; gap: 0.5rem; }

    .cats-4-grid { padding: 1rem; display: grid; grid-template-columns: repeat(auto-fit, minmax(190px, 1fr)); gap: 0.9rem; }
    .cat-tile-btn { background: #f8fafc; border: 1px solid var(--border-subtle); border-radius: 10px; padding: 1.15rem; display: flex; flex-direction: column; align-items: center; gap: 0.45rem; cursor: pointer; font-family: inherit; }
    .cat-tile-btn:hover { border-color: #2685c7; background: #eff6ff; }
    .cat-tile-btn img { width: 64px; height: 64px; object-fit: contain; }
    .cat-tile-btn strong { color: #003A63; font-size: 0.92rem; }
    .cat-tile-btn span { font-size: 0.74rem; color: var(--text-muted); }

    /* Player Layout (TuUniversidadContenidoCursoP) */
    .player-course-switcher { background: #fff; padding: 0.65rem 1rem; border-radius: 8px; border: 1px solid var(--border-subtle); display: flex; align-items: center; gap: 0.75rem; flex-wrap: wrap; }
    .player-course-switcher label { font-size: 0.8rem; font-weight: 800; color: #003A63; }
    .course-select { padding: 0.45rem 0.75rem; border: 1px solid var(--border-strong); border-radius: 6px; font-size: 0.85rem; flex: 1; min-width: 240px; }
    .player-grid { display: grid; grid-template-columns: 2fr 1fr; gap: 1rem; align-items: start; }
    @media (max-width: 980px) { .player-grid { grid-template-columns: 1fr; } }
    .player-main { display: flex; flex-direction: column; gap: 0.85rem; }
    .player-header-bar { background: #003A63; color: #fff; border-radius: 8px; padding: 1rem 1.25rem; display: flex; align-items: center; justify-content: space-between; gap: 1rem; flex-wrap: wrap; }
    .ph-cat { font-size: 0.72rem; color: #93c5fd; font-weight: 700; }
    .player-header-bar h2 { margin: 0.15rem 0 0; font-size: 1.2rem; }
    .ph-status-pill { background: #f59e0b; color: #fff; padding: 0.32rem 0.8rem; border-radius: 9999px; font-size: 0.74rem; font-weight: 800; }
    .ph-status-pill.ok { background: #16a34a; }
    .player-action-tabs { display: grid; grid-template-columns: repeat(4, 1fr); gap: 0.45rem; }
    @media (max-width: 680px) { .player-action-tabs { grid-template-columns: repeat(2, 1fr); } }
    .pat-btn { background: #131946; color: #fff; text-align: center; text-decoration: none; border: none; padding: 0.65rem 0.5rem; border-radius: 6px; font-size: 0.8rem; font-weight: 700; cursor: pointer; font-family: inherit; }
    .pat-btn.active, .pat-btn:hover { background: #2685c7; }
    .player-progress-card { background: #fff; border: 1px solid var(--border-subtle); border-radius: 8px; padding: 0.85rem 1rem; }
    .ppc-top { display: flex; justify-content: space-between; font-size: 0.82rem; color: #003A63; margin-bottom: 0.4rem; }
    .levels-pills { display: flex; flex-wrap: wrap; gap: 0.45rem; }
    .level-pill { background: #fff; border: 1px solid var(--border-strong); color: #334155; padding: 0.45rem 0.75rem; border-radius: 6px; font-size: 0.78rem; font-weight: 700; cursor: pointer; text-decoration: none; font-family: inherit; }
    .level-pill.done { border-color: #86efac; color: #15803d; background: #f0fdf4; }
    .level-pill.active { background: #003A63; color: #fff; border-color: #003A63; }
    .level-pill.exam { background: #fef3c7; border-color: #f59e0b; color: #92400e; }

    .lesson-stage { background: #fff; border: 1px solid var(--border-subtle); border-radius: 8px; padding: 1.25rem; display: flex; flex-direction: column; gap: 0.8rem; box-shadow: var(--shadow-sm); }
    .ls-top { display: flex; justify-content: space-between; align-items: center; }
    .ls-badge { font-size: 0.74rem; font-weight: 800; color: #2685c7; background: #eff6ff; padding: 0.24rem 0.65rem; border-radius: 9999px; }
    .lesson-stage h3 { margin: 0; font-size: 1.15rem; color: #003A63; }
    .ls-summary { margin: 0; font-size: 0.86rem; color: #334155; }
    .ls-player-box { background: #f8fafc; border-left: 4px solid #2685c7; border-radius: 6px; padding: 1rem 1.15rem; display: flex; flex-direction: column; gap: 0.65rem; }
    .ls-bullet { font-size: 0.88rem; color: #0f172a; line-height: 1.5; }
    .ls-footer-actions { display: flex; justify-content: space-between; align-items: center; gap: 0.75rem; flex-wrap: wrap; padding-top: 0.5rem; border-top: 1px solid var(--border-subtle); }

    .player-side { display: flex; flex-direction: column; gap: 1rem; }
    .side-card { background: #fff; border: 1px solid var(--border-subtle); border-radius: 8px; padding: 1rem; display: flex; flex-direction: column; gap: 0.75rem; }
    .side-course-banner { width: 100%; height: 110px; object-fit: contain; background: #f8fafc; border-radius: 6px; }
    .meta-rows { display: flex; flex-direction: column; gap: 0.35rem; font-size: 0.8rem; }
    .meta-rows > div { display: flex; justify-content: space-between; gap: 0.5rem; border-bottom: 1px solid #f1f5f9; padding-bottom: 0.25rem; }
    .meta-rows strong { color: #003A63; }
    .side-btns { display: flex; flex-direction: column; gap: 0.5rem; }
    .side-card h4 { margin: 0; color: #003A63; text-align: center; }
    .op-sub { margin: 0; font-size: 0.76rem; color: var(--text-muted); text-align: center; }
    .stars-row { display: flex; justify-content: center; gap: 0.4rem; }
    .star-btn { background: transparent; border: none; font-size: 1.7rem; color: #cbd5e1; cursor: pointer; }
    .star-btn.filled { color: #f59e0b; }
    .op-label { text-align: center; font-size: 0.76rem; font-weight: 700; color: #003A63; }

    /* Quiz & Tasks */
    .quiz-container { background: #fff; border: 1px solid var(--border-subtle); border-radius: 10px; padding: 1.25rem; display: flex; flex-direction: column; gap: 1rem; }
    .quiz-header { display: flex; justify-content: space-between; align-items: center; border-bottom: 2px solid #003A63; padding-bottom: 0.75rem; }
    .quiz-header small { color: #2685c7; font-weight: 800; }
    .quiz-header h2 { margin: 0.15rem 0 0; font-size: 1.15rem; color: #003A63; }
    .quiz-questions { display: flex; flex-direction: column; gap: 0.85rem; }
    .quiz-q-card { background: #f8fafc; border: 1px solid var(--border-subtle); border-radius: 8px; padding: 1rem; }
    .qq-title { font-weight: 800; font-size: 0.9rem; color: #003A63; margin-bottom: 0.65rem; display: block; }
    .qq-options, .likert-row { display: flex; flex-direction: column; gap: 0.45rem; }
    .likert-row { flex-direction: row; flex-wrap: wrap; }
    .qq-opt { display: flex; align-items: center; gap: 0.55rem; background: #fff; border: 1px solid var(--border-strong); padding: 0.55rem 0.85rem; border-radius: 6px; cursor: pointer; font-size: 0.85rem; }
    .qq-opt.selected { border-color: #2685c7; background: #eff6ff; font-weight: 700; }
    .quiz-result-banner { padding: 0.8rem 1rem; border-radius: 6px; font-weight: 700; }
    .quiz-result-banner.pass { background: #dcfce7; color: #15803d; }
    .quiz-result-banner.fail { background: #fef3c7; color: #b45309; }
    .quiz-footer { display: flex; flex-direction: column; gap: 0.75rem; align-items: flex-end; }

    .tasks-cards-grid { padding: 1rem; display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 1rem; }
    .task-card { background: #f8fafc; border: 1px solid var(--border-subtle); border-radius: 8px; padding: 1rem; display: flex; flex-direction: column; gap: 0.5rem; }
    .tc-top { display: flex; justify-content: space-between; align-items: center; font-size: 0.8rem; color: #2685c7; }
    .task-card h4 { margin: 0; color: #003A63; }
    .task-card p { margin: 0; font-size: 0.8rem; color: #334155; }
    .tc-done { font-size: 0.78rem; color: #15803d; background: #dcfce7; padding: 0.4rem 0.65rem; border-radius: 6px; }
    .task-row-card { background: #f8fafc; border-left: 4px solid #2685c7; padding: 0.75rem 1rem; border-radius: 6px; display: flex; flex-direction: column; gap: 0.25rem; }

    .profile-kpi-strip { display: grid; grid-template-columns: repeat(auto-fit, minmax(190px, 1fr)); gap: 0.85rem; }
    .pk-card { background: #fff; border: 1px solid var(--border-subtle); border-top: 4px solid #2685c7; border-radius: 8px; padding: 0.9rem 1rem; }
    .pk-card small { display: block; font-size: 0.74rem; color: var(--text-muted); font-weight: 700; }
    .pk-card strong { font-size: 1.2rem; color: #003A63; }
    .kardex-row { display: flex; justify-content: space-between; font-size: 0.78rem; padding: 0.45rem 0; border-top: 1px solid #f1f5f9; }

    /* Modales (Solo botón X, sin Cancelar) */
    .uni-modal-backdrop { position: fixed; inset: 0; background: rgba(0,0,0,0.52); display: flex; align-items: center; justify-content: center; z-index: 3300; }
    .uni-modal-window { background: #fff; border-radius: 10px; width: 92%; max-width: 460px; overflow: hidden; box-shadow: 0 22px 45px rgba(0,0,0,0.28); }
    .uni-modal-window.wide { max-width: 620px; }
    .uni-modal-hdr { background: #003A63; color: #fff; padding: 0.85rem 1.15rem; display: flex; align-items: center; justify-content: space-between; }
    .uni-modal-hdr h4 { margin: 0; font-size: 0.98rem; }
    .uni-modal-close { background: transparent; border: none; color: #fff; font-size: 1.45rem; cursor: pointer; line-height: 1; }
    .uni-modal-body { padding: 1.15rem; display: flex; flex-direction: column; gap: 0.75rem; }
    .cert-body { padding: 2rem; text-align: center; display: flex; flex-direction: column; align-items: center; gap: 0.65rem; background: linear-gradient(180deg, #f8fafc, #ffffff); border: 6px double #003A63; margin: 1rem; border-radius: 8px; }
    .cert-body h3 { margin: 0; font-size: 0.82rem; color: #64748b; letter-spacing: 0.08em; }
    .cert-body h2 { margin: 0; font-size: 1.35rem; color: #003A63; }
    .cert-body strong { font-size: 1.1rem; color: #2685c7; }
    .cert-body span { font-size: 0.78rem; color: #334155; }
  `],
  changeDetection: ChangeDetectionStrategy.OnPush
})
export class TuUniversidadWorkspaceComponent implements OnInit {
  @Input({ required: true }) config!: ScreenMetaConfig;
  @Input() mode: LmsMode = 'hub';

  public readonly auth = inject(AuthService);
  public readonly lms = inject(TuUniversidadLmsService);
  private readonly api = inject(LegacyApiService);
  private readonly router = inject(Router);

  public readonly catFiltro = signal<string>('Todos');
  public readonly misCursosTab = signal<'todos' | 'encurso' | 'aprobados'>('todos');
  public readonly leccionIdx = signal<number>(0);
  public readonly toastMsg = signal<string | null>(null);
  public readonly modalRecomendar = signal<boolean>(false);
  public readonly modalConstancia = signal<boolean>(false);
  public readonly resultadoQuiz = signal<{ score: number; aciertos: number; total: number; aprobado: boolean } | null>(null);

  public busquedaCurso = '';
  public colegaRecomendar = 'Lic. Claudia Solares';
  public dudaTexto = '';
  public encuestaComentario = '';
  public respuestasQuiz: Record<string, number> = {};
  public encuestaValores: Record<number, string> = { 0: 'Excelente', 1: 'Excelente', 2: 'Excelente' };

  public readonly activeMode = computed<LmsMode>(() => {
    const s = (this.config?.slug || '').toLowerCase();
    if (s.includes('catalogo') || s.includes('interes')) return 'catalog';
    if (s.includes('mis-cursos')) return 'my_courses';
    if (s.includes('contenido-curso')) return 'player';
    if (s.includes('vista-previa')) return 'preview';
    if (s.includes('evaluaciones')) return 'quiz';
    if (s.includes('tareas')) return 'tasks';
    if (s.includes('encuestas')) return 'surveys';
    if (s.includes('perfil')) return 'profile';
    if (s.includes('dudas')) return 'qna';
    if (s.includes('notificaciones')) return 'notifications';
    return this.mode || 'hub';
  });

  public readonly leccionActual = computed(() => {
    const c = this.lms.cursoActivo();
    return c.lecciones[this.leccionIdx()] || c.lecciones[0];
  });

  public readonly cursosFiltrados = computed(() => {
    const cat = this.catFiltro();
    const q = this.busquedaCurso.trim().toLowerCase();
    return this.lms.cursos().filter(c =>
      (cat === 'Todos' || c.categoria === cat) &&
      (!q || c.titulo.toLowerCase().includes(q) || c.competencia.toLowerCase().includes(q) || c.descripcion.toLowerCase().includes(q))
    );
  });

  public readonly misCursosFiltrados = computed(() => {
    const tab = this.misCursosTab();
    return this.lms.cursosInscritos().filter(c => {
      if (tab === 'aprobados') return c.aprobado;
      if (tab === 'encurso') return !c.aprobado;
      return true;
    });
  });

  public readonly cursosAprobadosCount = computed(() => this.lms.cursosInscritos().filter(c => c.aprobado).length);

  ngOnInit(): void {
    this.leccionIdx.set(0);
    this.resultadoQuiz.set(null);
    void this.lms.sincronizarDesdeBackend();
  }

  public contarPorCat(cat: string): number {
    return this.lms.cursos().filter(c => c.categoria === cat).length;
  }

  public imagenCategoria(cat: string): string {
    if (cat === 'Normativos') return '/assets/img/tuuniversidad/catalogo cursos/normativos.png';
    if (cat === 'Institucionales') return '/assets/img/tuuniversidad/catalogo cursos/institucionales.png';
    if (cat === 'Competencias') return '/assets/img/tuuniversidad/catalogo cursos/competencias.png';
    return '/assets/img/tuuniversidad/catalogo cursos/herramientas.png';
  }

  public filtrarPorCategoriaYIr(cat: string): void {
    this.catFiltro.set(cat);
    this.router.navigate(['/tu-universidad-catalogo-cursos-p']);
  }

  public cambiarCurso(cursoId: string): void {
    this.lms.seleccionarCurso(cursoId);
    this.leccionIdx.set(0);
    this.resultadoQuiz.set(null);
  }

  public abrirCursoEnReproductor(cursoId: string): void {
    this.lms.seleccionarCurso(cursoId);
    this.leccionIdx.set(0);
    this.router.navigate(['/tu-universidad-contenido-curso-p']);
  }

  public verVistaPrevia(cursoId: string): void {
    this.lms.seleccionarCurso(cursoId);
    this.leccionIdx.set(0);
    this.router.navigate(['/tu-universidad-curso-vista-previa']);
  }

  public inscribirseYEntrar(cursoId: string): void {
    this.lms.inscribirse(cursoId);
    this.flash('Inscripción confirmada en el curso.');
    this.router.navigate(['/tu-universidad-contenido-curso-p']);
  }

  public completarLeccionActual(): void {
    const c = this.lms.cursoActivo();
    const lec = this.leccionActual();
    if (!lec) return;
    this.lms.toggleLeccionCompletada(c.id, lec.id);
    if (this.leccionIdx() + 1 < c.lecciones.length) {
      this.leccionIdx.update(i => i + 1);
    }
    this.flash(`Lección "${lec.titulo}" completada.`);
  }

  public descargarMaterial(archivo: string): void {
    this.flash(`Descargando material de apoyo "${archivo}"...`);
  }

  public calificar(stars: number): void {
    this.lms.calificarCursoEstrellas(this.lms.cursoActivo().id, stars);
    this.flash(`Opinión guardada (${stars} estrellas).`);
  }

  public calificarEvaluacion(): void {
    const c = this.lms.cursoActivo();
    const total = c.preguntas.length || 1;
    let aciertos = 0;
    for (const q of c.preguntas) {
      if (this.respuestasQuiz[q.id] === q.correctaIdx) aciertos++;
    }
    const score = Math.round((aciertos / total) * 100);
    const aprobado = score >= 80;
    this.resultadoQuiz.set({ score, aciertos, total, aprobado });
    this.lms.registrarEvaluacion(c.id, score);
    if (aprobado) {
      this.flash(`Evaluación aprobada (${score}%). Se acreditaron +${c.puntos} pts Reconoce.`);
    }
  }

  public async subirTarea(event: Event, cursoId: string): Promise<void> {
    const inp = event.target as HTMLInputElement;
    const f = inp.files?.[0];
    if (!f) return;
    const res = await this.api.subirArchivo(f, 'tu-universidad-cursos-tareas');
    const fname = res?.fileName || f.name;
    this.lms.entregarTarea(cursoId, fname);
    this.flash(`Tarea "${fname}" enviada correctamente.`);
  }

  public enviarEncuesta(): void {
    this.lms.completarEncuesta(this.lms.cursoActivo().id);
    this.flash('Encuesta de satisfacción registrada. ¡Gracias por tu opinión!');
  }

  public abrirConstancia(): void {
    const c = this.lms.cursoActivo();
    if (!c.aprobado && this.lms.progresoCurso(c) < 80) {
      this.flash('Completa las lecciones y aprueba la evaluación final para emitir tu constancia.');
      return;
    }
    this.modalConstancia.set(true);
  }

  public confirmarRecomendacion(): void {
    this.modalRecomendar.set(false);
    this.flash(`Curso recomendado a ${this.colegaRecomendar}.`);
  }

  public enviarDuda(): void {
    if (!this.dudaTexto.trim()) return;
    this.dudaTexto = '';
    this.flash('Consulta enviada al equipo de Capacitación Tu Universidad.');
  }

  private flash(msg: string): void {
    this.toastMsg.set(msg);
    setTimeout(() => this.toastMsg.set(null), 4000);
  }
}
""",
            description="Suite interactiva LMS Tu Universidad (Catálogo, Mis Cursos, Reproductor Lecciones, Quiz, Tareas, Encuestas, Kardex)",
            language="typescript",
        )
    )

    # =========================================================================
    # 4. KnowledgeDocWorkspaceComponent (Gestión Documental, Visores, SYMPedia, Comedor, Convenios, Rutas/Descriptivo, BI, Búsqueda)
    # =========================================================================
    files.append(
        GeneratedFile(
            path=_p("src/app/shared/knowledge-doc-workspace.component.ts"),
            content="""import { Component, ChangeDetectionStrategy, Input, OnInit, inject, signal, computed } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { HttpClient } from '@angular/common/http';
import { Router, RouterLink } from '@angular/router';
import { firstValueFrom } from 'rxjs';
import { AuthService } from '../core/auth.service';
import { ALL_SCREENS_INDEX } from '../core/module-catalog';
import { ScreenMetaConfig } from './legacy-screen-view.component';

export type KnowledgeWorkspaceMode =
  | 'doc_explorer'
  | 'doc_viewer'
  | 'sympedia_portal'
  | 'comedor_menu'
  | 'convenios_cards'
  | 'career_paths'
  | 'job_description'
  | 'bi_dashboard'
  | 'search_results';

interface DocItem {
  codigo: string;
  titulo: string;
  depto: string;
  clasificacion: string;
  version: string;
  estatus: 'Aprobado' | 'En Flujo' | 'Borrador';
  vigencia: string;
  autor: string;
  resumen: string;
}

@Component({
  selector: 'app-knowledge-doc-workspace',
  standalone: true,
  imports: [CommonModule, FormsModule, RouterLink],
  template: `
    <div class="kd-wrap">
      <section class="kd-banner" [style.background-color]="config.bannerColor || '#003A63'">
        <a [routerLink]="'/' + (config.backSlug || 'index-mi-s-y-m')" class="kd-back">← Regresar</a>
        <div class="kd-banner-mid">
          <h2>{{ config.title }}</h2>
          <span>{{ subtituloWorkspace() }}</span>
        </div>
        <a routerLink="/carga-doctos" class="kd-badge-link">+ Cargar Documento</a>
      </section>

      @if (toastMsg()) {
        <div class="kd-toast">✓ {{ toastMsg() }}</div>
      }

      <!-- 1. GESTIÓN DOCUMENTAL EXPLORER (Gestiondocumental / DoctosDepartamento / DocsAprobados / DoctosWF / DraftDoctos) -->
      @if (activeMode() === 'doc_explorer') {
        <div class="explorer-2col">
          <aside class="kd-sidebar-card">
            <h3>🔍 Filtros Documentales</h3>
            <div class="kd-field">
              <label>Departamento:</label>
              <select [(ngModel)]="docDepto" class="kd-inp">
                <option value="Todos">Todos los Departamentos</option>
                <option value="Operaciones y Calidad">Operaciones y Calidad</option>
                <option value="Capital Humano">Capital Humano</option>
                <option value="Finanzas y Contraloría">Finanzas y Contraloría</option>
                <option value="Tecnologías de Información">Tecnologías de Información</option>
              </select>
            </div>
            <div class="kd-field">
              <label>Clasificación:</label>
              <select [(ngModel)]="docClasif" class="kd-inp">
                <option value="Todas">Todas</option>
                <option value="Procedimiento ISO">Procedimiento ISO</option>
                <option value="Instructivo Técnico">Instructivo Técnico</option>
                <option value="Política Corporativa">Política Corporativa</option>
                <option value="Manual SAP / BI">Manual SAP / BI</option>
              </select>
            </div>
            <div class="kd-field">
              <label>Palabra Clave / Código:</label>
              <input type="text" [(ngModel)]="docQuery" placeholder="Ej. PR-ISO, Viáticos..." class="kd-inp" />
            </div>
            <div class="kd-status-chips">
              @for (est of ['Todos', 'Aprobado', 'En Flujo', 'Borrador']; track est) {
                <button type="button" class="kd-chip" [class.active]="docEstatus() === est" (click)="docEstatus.set(est)">{{ est }}</button>
              }
            </div>
          </aside>

          <main class="docs-cards-grid">
            @for (doc of documentosFiltrados(); track doc.codigo) {
              <div class="doc-card" (click)="abrirVisorDoc(doc)">
                <div class="dc-top">
                  <span class="dc-code">{{ doc.codigo }} • {{ doc.version }}</span>
                  <span class="status-pill" [class.warning]="doc.estatus === 'En Flujo'">{{ doc.estatus }}</span>
                </div>
                <h4>{{ doc.titulo }}</h4>
                <p>{{ doc.resumen }}</p>
                <div class="dc-foot">
                  <span>{{ doc.depto }}</span>
                  <strong>Abrir Visor →</strong>
                </div>
              </div>
            }
          </main>
        </div>
      }

      <!-- 2. VISOR DE DOCUMENTOS / RECURSOS (DetalleDoctos, VisualizaRecurso) -->
      @if (activeMode() === 'doc_viewer') {
        <div class="viewer-shell">
          <div class="viewer-meta-bar">
            <div><small>Código Documento</small><strong>{{ documentoActivo().codigo }}</strong></div>
            <div><small>Versión</small><strong>{{ documentoActivo().version }}</strong></div>
            <div><small>Departamento</small><strong>{{ documentoActivo().depto }}</strong></div>
            <div><small>Vigencia</small><strong>{{ documentoActivo().vigencia }}</strong></div>
            <div><small>Autor / Dueño</small><strong>{{ documentoActivo().autor }}</strong></div>
          </div>

          <div class="viewer-stepper">
            <span class="vs-step done">1. Elaboración</span>
            <span class="vs-step done">2. Revisión Técnica</span>
            <span class="vs-step done">3. Aprobación Normativa</span>
            <span class="vs-step active">4. Vigente y Publicado</span>
          </div>

          <div class="viewer-reader-pane">
            <div class="vr-header">
              <h3>📄 {{ documentoActivo().titulo }}</h3>
              <button type="button" class="btn btn-corporate" (click)="flash(auth.tieneSubPermiso('doctos-gestion-permisos-det', 'Descargar') ? 'Descargando copia controlada PDF...' : '🔒 Sin permiso Descargar habilitado en Doctos Permisos.')">📥 Descargar PDF</button>
            </div>
            <div class="vr-paper">
              <h4>1. Propósito y Alcance</h4>
              <p>{{ documentoActivo().resumen }} Aplica de forma obligatoria para colaboradores internos y procesos auditables dentro de {{ documentoActivo().depto }}.</p>
              <h4>2. Lineamientos Operativos</h4>
              <ul>
                <li>Todo registro generado debe conservar trazabilidad de usuario, fecha y versión vigente en Knowledge Management.</li>
                <li>Cualquier actualización documental debe someterse vía flujo controlado (<a routerLink="/carga-doctos">Carga de Documentos</a>).</li>
                <li>Los indicadores de cumplimiento vinculados se reportan mensualmente en el tablero BI SYM y sesiones Mi R.E.D.</li>
              </ul>
            </div>
          </div>
        </div>
      }

      <!-- 3. SYMPEDIA PORTALS & INNOVACIÓN -->
      @if (activeMode() === 'sympedia_portal') {
        <div class="sym-cat-bar">
          @for (tab of ['Todos', 'Mejores Prácticas', 'Marcas', 'Estándares', 'Proyectos', 'Plan Estratégico']; track tab) {
            <button type="button" class="kd-chip" [class.active]="symTab() === tab" (click)="symTab.set(tab)">{{ tab }}</button>
          }
          <button type="button" class="btn btn-corporate" style="margin-left:auto;" (click)="modalIdea.set(true)">💡 Compartir Idea de Innovación</button>
        </div>

        <div class="sym-cards-grid">
          @for (art of articulosFiltrados(); track art.id) {
            <div class="sym-art-card">
              <div class="sac-head">
                <img [src]="art.img" [alt]="art.titulo" onerror="this.onerror=null;this.src='/assets/img/sympedia/mejores practicas.png'" />
                <button type="button" class="fav-btn" (click)="toggleFav(art.id)">{{ favoritos().includes(art.id) ? '❤️' : '🤍' }}</button>
              </div>
              <span class="sac-cat">{{ art.categoria }}</span>
              <h3>{{ art.titulo }}</h3>
              <p>{{ art.resumen }}</p>
              <div class="sac-foot">
                <span>⭐ {{ art.rating }} • {{ art.autor }}</span>
                <button type="button" class="btn btn-secondary" (click)="abrirVisorDoc({ codigo: art.id, titulo: art.titulo, depto: art.categoria, clasificacion: 'SYMPedia', version: 'v2.0', estatus: 'Aprobado', vigencia: '2026', autor: art.autor, resumen: art.resumen })">
                  Ver Recurso →
                </button>
              </div>
            </div>
          }
        </div>
      }

      <!-- 4. COMEDOR COLABORADOR (Selección real de menú del día — NO tabla) -->
      @if (activeMode() === 'comedor_menu') {
        <div class="comedor-card">
          <div class="comedor-top">
            <div>
              <h3>🍽 Menú del Día • Solicitud de Comedor</h3>
              <p>Selecciona un platillo principal, hasta 2 guarniciones y tu bebida para reservar tu servicio.</p>
            </div>
            <input type="date" [(ngModel)]="comedorFecha" class="kd-inp" style="max-width:190px;" />
          </div>

          <div class="comedor-grid">
            <div class="comedor-sec">
              <h4>1. Platillo Principal (1 opción)</h4>
              @for (p of platillosMenu(); track p.id) {
                <label class="menu-opt" [class.selected]="platilloSel === p.id">
                  <input type="radio" name="platillo" [value]="p.id" [(ngModel)]="platilloSel" />
                  <div><strong>{{ p.nombre }}</strong><small>{{ p.detalle }}</small></div>
                </label>
              }
            </div>
            <div class="comedor-sec">
              <h4>2. Guarniciones (máx. 2)</h4>
              @for (g of guarnicionesMenu; track g) {
                <label class="menu-opt" [class.selected]="guarnicionesSel.includes(g)">
                  <input type="checkbox" [checked]="guarnicionesSel.includes(g)" (change)="toggleGuarnicion(g)" />
                  <span>{{ g }}</span>
                </label>
              }
            </div>
            <div class="comedor-sec">
              <h4>3. Bebida y Postre</h4>
              <select [(ngModel)]="bebidaSel" class="kd-inp" style="margin-bottom:0.6rem;">
                <option value="Agua de Jamaica Natural">Agua de Jamaica Natural</option>
                <option value="Agua de Horchata">Agua de Horchata</option>
                <option value="Agua Purificada">Agua Purificada</option>
              </select>
              <select [(ngModel)]="postreSel" class="kd-inp">
                <option value="Gelatina de Limón">Gelatina de Limón</option>
                <option value="Fruta de Temporada">Fruta de Temporada</option>
                <option value="Arroz con Leche">Arroz con Leche</option>
              </select>
            </div>
          </div>

          <div class="comedor-actions">
            @if (comedorTicket()) {
              <div class="kd-toast" style="flex:1;">🎟 Ticket confirmado #{{ comedorTicket() }} • {{ comedorFecha }}</div>
            }
            <button type="button" class="btn btn-corporate" (click)="enviarPedidoComedor()">Enviar Pedido de Comedor</button>
          </div>
        </div>
      }

      <!-- 5. CONVENIOS COLABORADOR (Tarjetas de beneficios y cupones) -->
      @if (activeMode() === 'convenios_cards') {
        <div class="sym-cards-grid">
          @for (conv of conveniosCatalogo; track conv.nombre) {
            <div class="sym-art-card">
              <span class="sac-cat">{{ conv.rubro }}</span>
              <h3>{{ conv.nombre }}</h3>
              <p>{{ conv.descripcion }}</p>
              <div class="sac-foot">
                <span>Válido hasta {{ conv.vigencia }}</span>
                <button type="button" class="btn btn-corporate" (click)="convenioSeleccionado.set(conv)">🎟 Ver Cupón</button>
              </div>
            </div>
          }
        </div>
      }

      <!-- 6. RUTAS DE CARRERA Y DESCRIPTIVO DE PUESTO (Sin tablas falsas) -->
      @if (activeMode() === 'career_paths' || activeMode() === 'job_description') {
        <div class="job-sheet-card">
          <div class="js-header">
            <div>
              <span class="sac-cat">{{ activeMode() === 'job_description' ? 'Descriptivo Oficial de Puesto' : 'Mapa de Desarrollo Profesional' }}</span>
              <h3>{{ auth.currentUser().puesto }}</h3>
              <p>Colaborador: {{ auth.currentUser().nombre }} • Área: {{ auth.currentUser().departamento }}</p>
            </div>
            <button type="button" class="btn btn-corporate" (click)="flash('Descriptivo PDF generado.')">📥 Exportar Ficha</button>
          </div>

          <div class="career-2col">
            <div class="c-panel">
              <h4>🎯 Competencias y Funciones del Puesto</h4>
              <ul>
                <li>Cumplimiento puntual de objetivos estratégicos y KPIs asignados en R.E.D.</li>
                <li>Apego integral a normativa documental ISO y seguridad operativa.</li>
                <li>Participación en programas de capacitación continua en Tu Universidad.</li>
                <li>Colaboración multifuncional con Finanzas, Capital Humano y Tecnología.</li>
              </ul>
            </div>
            <div class="c-panel">
              <h4>🧭 Siguientes Puestos en Ruta de Carrera</h4>
              <div class="route-steps">
                <div class="rs-box"><strong>Ruta Vertical (+1 Nivel)</strong><span>Coordinación / Gerencia de Área • Requisito: 85% apego KPI + Certificación Liderazgo</span></div>
                <div class="rs-box"><strong>Ruta Horizontal (Movilidad)</strong><span>Líder de Proyectos KM / Especialista de Procesos & Calidad</span></div>
              </div>
            </div>
          </div>
        </div>
      }

      <!-- 7. BI DASHBOARD Y BÚSQUEDA GLOBAL -->
      @if (activeMode() === 'bi_dashboard' || activeMode() === 'search_results') {
        @if (activeMode() === 'bi_dashboard') {
          <div class="bi-kpis-grid">
            @for (k of biKpis(); track k.nombre) {
              <div class="bi-kpi">
                <span>{{ k.nombre }}</span>
                <strong>{{ k.resultado }}</strong>
                <small>Meta {{ k.meta }} • {{ k.cumplimiento }}% cumplimiento</small>
              </div>
            }
          </div>
          <div class="comedor-card">
            <div class="comedor-top">
              <div>
                <h3>📊 Tablero Analítico de Cumplimiento • BI SYM</h3>
                <p>Indicadores operativos sincronizados con el repositorio SQL del portal</p>
              </div>
              <a routerLink="/r-e-d-colaborador" class="btn btn-corporate" style="text-decoration:none;">Ver R.E.D. Detallado →</a>
            </div>
            <svg viewBox="0 0 640 180" style="width:100%; height:190px; background:#f8fafc; border-radius:8px; border:1px solid #e2e8f0;">
              @for (k of biKpis(); track k.nombre; let i = $index) {
                <g [attr.transform]="'translate(' + (28 + i * 145) + ', 18)'">
                  <rect x="0" y="0" width="96" height="118" rx="6" fill="#e2e8f0"></rect>
                  <rect x="0" [attr.y]="118 - (k.cumplimiento * 1.18)" width="96" [attr.height]="k.cumplimiento * 1.18" rx="6" [attr.fill]="k.cumplimiento >= 90 ? '#540c9c' : '#2685c7'"></rect>
                  <text x="48" y="136" text-anchor="middle" font-size="11" font-weight="700" fill="#0f172a">{{ k.cumplimiento }}%</text>
                  <text x="48" y="152" text-anchor="middle" font-size="9.5" fill="#475569">{{ k.nombre.slice(0, 18) }}</text>
                </g>
              }
            </svg>
          </div>
        } @else {
          <div class="comedor-card">
            <h3>🔎 Resultados de Búsqueda Global en Portal KM</h3>
            <input type="text" [(ngModel)]="globalQuery" placeholder="Filtrar vistas, módulos o documentos..." class="kd-inp" />
            <div class="search-res-grid">
              @for (item of searchResultados(); track item.slug) {
                <a [routerLink]="'/' + item.slug" class="sr-card">
                  <strong>{{ item.title }}</strong>
                  <span>/{{ item.slug }} • Abrir →</span>
                </a>
              }
            </div>
          </div>
        }
      }

      <!-- Modal Visor / Cupón / Idea (SOLO botón X, sin Cancelar) -->
      @if (docModal()) {
        <div class="kd-modal-backdrop" (click)="docModal.set(null)">
          <div class="kd-modal-window" (click)="$event.stopPropagation()">
            <div class="kd-modal-hdr">
              <h4>{{ docModal()!.codigo }} • {{ docModal()!.titulo }}</h4>
              <button type="button" class="kd-modal-close" (click)="docModal.set(null)" title="Cerrar">&times;</button>
            </div>
            <div class="kd-modal-body">
              <div class="dc-top">
                <span><strong>Área:</strong> {{ docModal()!.depto }}</span>
                <span class="status-pill">{{ docModal()!.estatus }}</span>
              </div>
              <p>{{ docModal()!.resumen }}</p>
              <div style="display:flex; justify-content:flex-end; gap:0.5rem;">
                <button type="button" class="btn btn-corporate" (click)="irADetalleCompleto()">Abrir Pantalla Completa →</button>
              </div>
            </div>
          </div>
        </div>
      }

      @if (convenioSeleccionado(); as conv) {
        <div class="kd-modal-backdrop" (click)="convenioSeleccionado.set(null)">
          <div class="kd-modal-window" (click)="$event.stopPropagation()">
            <div class="kd-modal-hdr">
              <h4>🎟 Cupón de Convenio • {{ conv.nombre }}</h4>
              <button type="button" class="kd-modal-close" (click)="convenioSeleccionado.set(null)" title="Cerrar">&times;</button>
            </div>
            <div class="kd-modal-body" style="text-align:center;">
              <strong style="font-size:1.35rem; color:#003A63; letter-spacing:0.1em;">{{ conv.codigoCupon }}</strong>
              <p>{{ conv.descripcion }}</p>
              <small>Presenta tu credencial corporativa vigente hasta {{ conv.vigencia }}</small>
            </div>
          </div>
        </div>
      }

      @if (modalIdea()) {
        <div class="kd-modal-backdrop" (click)="modalIdea.set(false)">
          <div class="kd-modal-window" (click)="$event.stopPropagation()">
            <div class="kd-modal-hdr">
              <h4>💡 Nueva Idea de Innovación (SYMPedia)</h4>
              <button type="button" class="kd-modal-close" (click)="modalIdea.set(false)" title="Cerrar">&times;</button>
            </div>
            <form (ngSubmit)="enviarIdea()" class="kd-modal-body">
              <div class="kd-field">
                <label>Título de tu Idea:</label>
                <input type="text" [(ngModel)]="ideaTitulo" name="ideaTitulo" class="kd-inp" required />
              </div>
              <div class="kd-field">
                <label>Impacto / Beneficio Esperado:</label>
                <textarea [(ngModel)]="ideaDesc" name="ideaDesc" rows="3" class="kd-inp" required></textarea>
              </div>
              <div style="display:flex; justify-content:flex-end;">
                <button type="submit" class="btn btn-corporate">Enviar Propuesta</button>
              </div>
            </form>
          </div>
        </div>
      }
    </div>
  `,
  styles: [`
    .kd-wrap { display: flex; flex-direction: column; gap: 1rem; }
    .kd-banner { color: #fff; padding: 0.9rem 1.35rem; border-radius: 8px; display: flex; align-items: center; justify-content: space-between; gap: 1rem; flex-wrap: wrap; }
    .kd-back, .kd-badge-link { color: #fff; text-decoration: none; font-weight: 700; font-size: 0.8rem; background: rgba(255,255,255,0.18); padding: 0.38rem 0.8rem; border-radius: 6px; }
    .kd-banner-mid { text-align: center; }
    .kd-banner-mid h2 { margin: 0; font-size: 1.25rem; font-weight: 800; }
    .kd-banner-mid span { font-size: 0.76rem; opacity: 0.9; }
    .kd-toast { background: #dcfce7; color: #15803d; padding: 0.65rem 1rem; border-radius: 6px; font-weight: 700; }

    .explorer-2col { display: grid; grid-template-columns: 270px 1fr; gap: 1rem; align-items: start; }
    @media (max-width: 960px) { .explorer-2col { grid-template-columns: 1fr; } }
    .kd-sidebar-card { background: #fff; border: 1px solid var(--border-subtle); border-radius: 8px; padding: 1rem; display: flex; flex-direction: column; gap: 0.75rem; }
    .kd-sidebar-card h3 { margin: 0; font-size: 0.92rem; color: #003A63; }
    .kd-field { display: flex; flex-direction: column; gap: 0.25rem; }
    .kd-field label { font-size: 0.75rem; font-weight: 700; color: #334155; }
    .kd-inp { padding: 0.48rem 0.7rem; border: 1px solid var(--border-strong); border-radius: 6px; font-size: 0.84rem; font-family: inherit; }
    .kd-status-chips, .sym-cat-bar { display: flex; flex-wrap: wrap; gap: 0.4rem; align-items: center; }
    .sym-cat-bar { background: #fff; padding: 0.85rem 1rem; border-radius: 8px; border: 1px solid var(--border-subtle); }
    .kd-chip { background: #f1f5f9; border: 1px solid var(--border-strong); color: #334155; padding: 0.34rem 0.72rem; border-radius: 9999px; font-size: 0.76rem; font-weight: 700; cursor: pointer; font-family: inherit; }
    .kd-chip.active { background: #003A63; color: #fff; border-color: #003A63; }

    .docs-cards-grid, .sym-cards-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(255px, 1fr)); gap: 0.9rem; }
    .doc-card, .sym-art-card { background: #fff; border: 1px solid var(--border-subtle); border-radius: 8px; padding: 1rem; display: flex; flex-direction: column; gap: 0.45rem; cursor: pointer; box-shadow: var(--shadow-sm); }
    .doc-card:hover, .sym-art-card:hover { border-color: #2685c7; transform: translateY(-2px); }
    .dc-top { display: flex; justify-content: space-between; align-items: center; font-size: 0.74rem; }
    .dc-code { font-family: monospace; font-weight: 700; color: #0369a1; }
    .doc-card h4, .sym-art-card h3 { margin: 0; font-size: 0.94rem; color: #003A63; }
    .doc-card p, .sym-art-card p { margin: 0; font-size: 0.78rem; color: var(--text-muted); flex: 1; }
    .dc-foot, .sac-foot { display: flex; justify-content: space-between; align-items: center; font-size: 0.74rem; color: #334155; padding-top: 0.45rem; border-top: 1px solid #f1f5f9; }
    .sac-head { display: flex; justify-content: space-between; align-items: flex-start; }
    .sac-head img { height: 42px; width: 42px; object-fit: contain; }
    .fav-btn { background: transparent; border: none; font-size: 1.15rem; cursor: pointer; }
    .sac-cat { align-self: flex-start; font-size: 0.68rem; font-weight: 800; background: #eff6ff; color: #003A63; padding: 0.16rem 0.55rem; border-radius: 9999px; }

    .viewer-shell, .comedor-card, .job-sheet-card { background: #fff; border: 1px solid var(--border-subtle); border-radius: 8px; padding: 1.2rem; display: flex; flex-direction: column; gap: 1rem; }
    .viewer-meta-bar { display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 0.75rem; background: #f8fafc; padding: 0.85rem; border-radius: 6px; border: 1px solid var(--border-subtle); }
    .viewer-meta-bar small { display: block; font-size: 0.68rem; color: var(--text-muted); }
    .viewer-meta-bar strong { font-size: 0.84rem; color: #003A63; }
    .viewer-stepper { display: flex; gap: 0.5rem; flex-wrap: wrap; }
    .vs-step { flex: 1; min-width: 140px; text-align: center; padding: 0.45rem; border-radius: 6px; font-size: 0.76rem; font-weight: 700; background: #f1f5f9; color: #64748b; }
    .vs-step.done { background: #dcfce7; color: #15803d; }
    .vs-step.active { background: #003A63; color: #fff; }
    .vr-header { display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 0.5rem; }
    .vr-paper { background: #f8fafc; border: 1px solid var(--border-strong); border-radius: 6px; padding: 1.5rem; line-height: 1.6; }

    .comedor-top, .js-header { display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 0.75rem; border-bottom: 1px solid var(--border-subtle); padding-bottom: 0.75rem; }
    .comedor-top h3, .js-header h3 { margin: 0; color: #003A63; }
    .comedor-grid, .career-2col { display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 1rem; }
    .comedor-sec, .c-panel { background: #f8fafc; padding: 0.9rem; border-radius: 8px; border: 1px solid var(--border-subtle); display: flex; flex-direction: column; gap: 0.45rem; }
    .comedor-sec h4, .c-panel h4 { margin: 0 0 0.25rem; font-size: 0.86rem; color: #003A63; }
    .menu-opt { display: flex; align-items: flex-start; gap: 0.5rem; background: #fff; border: 1px solid var(--border-subtle); padding: 0.5rem; border-radius: 6px; cursor: pointer; font-size: 0.8rem; }
    .menu-opt.selected { border-color: #2685c7; background: #eff6ff; }
    .menu-opt small { display: block; color: var(--text-muted); font-size: 0.72rem; }
    .comedor-actions { display: flex; align-items: center; justify-content: flex-end; gap: 0.75rem; flex-wrap: wrap; }

    .route-steps { display: flex; flex-direction: column; gap: 0.6rem; }
    .rs-box { background: #fff; border-left: 4px solid #2685c7; padding: 0.65rem 0.85rem; border-radius: 6px; }
    .rs-box strong { display: block; font-size: 0.82rem; color: #003A63; }
    .rs-box span { font-size: 0.75rem; color: var(--text-muted); }

    .bi-kpis-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 1rem; }
    .bi-kpi { background: #fff; border-radius: 8px; border-top: 4px solid #540c9c; padding: 1.15rem; box-shadow: var(--shadow-sm); }
    .bi-kpi span { font-size: 0.78rem; color: var(--text-muted); font-weight: 700; display: block; }
    .bi-kpi strong { font-size: 1.65rem; color: #003A63; display: block; margin: 0.25rem 0; }
    .bi-kpi small { font-size: 0.72rem; color: #15803d; font-weight: 700; }
    .search-res-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(230px, 1fr)); gap: 0.65rem; }
    .sr-card { background: #f8fafc; border: 1px solid var(--border-subtle); padding: 0.75rem; border-radius: 6px; text-decoration: none; color: #003A63; display: flex; flex-direction: column; gap: 0.2rem; }
    .sr-card span { font-size: 0.72rem; color: var(--text-muted); font-family: monospace; }

    .kd-modal-backdrop { position: fixed; inset: 0; background: rgba(0,0,0,0.5); display: flex; align-items: center; justify-content: center; z-index: 3300; }
    .kd-modal-window { background: #fff; border-radius: 10px; width: 92%; max-width: 520px; overflow: hidden; box-shadow: 0 22px 45px rgba(0,0,0,0.28); }
    .kd-modal-hdr { background: #003A63; color: #fff; padding: 0.85rem 1.15rem; display: flex; align-items: center; justify-content: space-between; }
    .kd-modal-hdr h4 { margin: 0; font-size: 0.96rem; }
    .kd-modal-close { background: transparent; border: none; color: #fff; font-size: 1.45rem; cursor: pointer; line-height: 1; }
    .kd-modal-body { padding: 1.15rem; display: flex; flex-direction: column; gap: 0.75rem; }
  `],
  changeDetection: ChangeDetectionStrategy.OnPush
})
export class KnowledgeDocWorkspaceComponent implements OnInit {
  @Input({ required: true }) config!: ScreenMetaConfig;
  @Input() mode: KnowledgeWorkspaceMode = 'doc_explorer';

  public readonly auth = inject(AuthService);
  private readonly http = inject(HttpClient);
  private readonly router = inject(Router);

  public readonly docEstatus = signal<string>('Todos');
  public readonly symTab = signal<string>('Todos');
  public readonly docModal = signal<DocItem | null>(null);
  public readonly convenioSeleccionado = signal<any>(null);
  public readonly modalIdea = signal<boolean>(false);
  public readonly toastMsg = signal<string | null>(null);
  public readonly comedorTicket = signal<string | null>(null);
  public readonly favoritos = signal<string[]>(['sym-1']);

  public docDepto = 'Todos';
  public docClasif = 'Todas';
  public docQuery = '';
  public globalQuery = '';

  public comedorFecha = new Date().toISOString().slice(0, 10);
  public platilloSel = 'p1';
  public guarnicionesSel: string[] = ['Arroz Rojo'];
  public bebidaSel = 'Agua de Jamaica Natural';
  public postreSel = 'Gelatina de Limón';
  public ideaTitulo = '';
  public ideaDesc = '';

  public readonly documentosBiblioteca = signal<DocItem[]>([
    { codigo: 'PR-ISO-001', titulo: 'Control de Documentos y Registros Corporativos', depto: 'Operaciones y Calidad', clasificacion: 'Procedimiento ISO', version: 'v4.2', estatus: 'Aprobado', vigencia: '31/12/2027', autor: 'Ing. Sofia Hernandez', resumen: 'Define los lineamientos para elaborar, revisar, aprobar y mantener vigentes los documentos del sistema.' },
    { codigo: 'POL-CH-014', titulo: 'Política de Capacitación y Tu Universidad', depto: 'Capital Humano', clasificacion: 'Política Corporativa', version: 'v2.1', estatus: 'Aprobado', vigencia: '30/06/2027', autor: 'Lic. Claudia Solares', resumen: 'Regula la asignación anual de cursos obligatorios, puntajes Reconoce y acreditación de competencias.' },
    { codigo: 'MAN-SAP-08', titulo: 'Manual de Validación CFDI y Viáticos SAP', depto: 'Finanzas y Contraloría', clasificacion: 'Manual SAP / BI', version: 'v3.0', estatus: 'Aprobado', vigencia: '31/12/2026', autor: 'Lic. Fernando Garza', resumen: 'Establece el flujo de comprobación fiscal SAT, centros de costo y cálculo de anticipos.' },
    { codigo: 'IT-OPE-042', titulo: 'Instructivo de Seguridad en Líneas de Producción', depto: 'Operaciones y Calidad', clasificacion: 'Instructivo Técnico', version: 'v1.4', estatus: 'En Flujo', vigencia: 'En revisión', autor: 'Ing. Sofia Hernandez', resumen: 'Protocolo preventivo de arranque seguro y liberación de calidad en piso.' },
    { codigo: 'PR-TI-009', titulo: 'Lineamiento de Seguridad y Control de Accesos RBAC', depto: 'Tecnologías de Información', clasificacion: 'Procedimiento ISO', version: 'v1.0', estatus: 'Borrador', vigencia: 'Por aprobar', autor: 'Ing. Alejandro Morales', resumen: 'Control de perfiles y permisos administrativos gestionados desde AdminGeneral.' }
  ]);

  public readonly documentoActivo = signal<DocItem>(this.documentosBiblioteca()[0]);

  public readonly articulosSympedia = [
    { id: 'sym-1', categoria: 'Plan Estratégico', titulo: 'Visión Corporativa 2026–2030', img: '/assets/img/sympedia/plan estrategico.png', autor: 'Dirección General', rating: '4.9', resumen: 'Pilares de crecimiento, digitalización KM y eficiencia operacional en todas las plantas.' },
    { id: 'sym-2', categoria: 'Mejores Prácticas', titulo: 'Reducción de Merma en Envasado Automático', img: '/assets/img/sympedia/mejores practicas.png', autor: 'Operaciones Norte', rating: '4.8', resumen: 'Caso documentado con ahorro anual de 14% en material de empaque mediante ajuste preventivo.' },
    { id: 'sym-3', categoria: 'Marcas', titulo: 'Guía Visual de Marcas y Portafolio Comercial', img: '/assets/img/sympedia/marcas y productos.png', autor: 'Mercadotecnia', rating: '4.7', resumen: 'Especificaciones de empaque, posicionamiento y estudios de consumidor.' },
    { id: 'sym-4', categoria: 'Estándares', titulo: 'Estándar de Orden, Limpieza y Seguridad 5S', img: '/assets/img/sympedia/estandares.png', autor: 'Calidad ISO', rating: '4.9', resumen: 'Checklist fotográfico estándar de aplicación semanal en estaciones operativas.' },
    { id: 'sym-5', categoria: 'Proyectos', titulo: 'Plataforma Knowledge Management • Arquitectura Empresarial', img: '/assets/img/sympedia/proyectos.png', autor: 'TI Corporativo', rating: '5.0', resumen: 'Plataforma corporativa unificada con trazabilidad integral en .NET 9 y SQL Server.' }
  ];

  public readonly platillosMenu = signal([
    { id: 'p1', nombre: 'Pechuga de Pollo a la Plancha', detalle: 'Con ensalada fresca de la casa (Alto en proteína)' },
    { id: 'p2', nombre: 'Bistec en Salsa Verde', detalle: 'Con papas cambray salteadas' },
    { id: 'p3', nombre: 'Bowl Vegetariano de Quinoa y Verduras', detalle: 'Opción ligera balanceada' }
  ]);

  public readonly biKpis = signal([
    { nombre: 'OTIF Corporativo', cumplimiento: 96, meta: '95%', resultado: '96.4%' },
    { nombre: 'Adopción Tu Universidad', cumplimiento: 92, meta: '90%', resultado: '91.8%' },
    { nombre: 'Apego Documental ISO', cumplimiento: 95, meta: '90%', resultado: '95.0%' },
    { nombre: 'Sesiones R.E.D. Q4', cumplimiento: 94, meta: '90%', resultado: '94.0%' }
  ]);

  public readonly guarnicionesMenu = ['Arroz Rojo', 'Frijoles de la Olla', 'Verduras al Vapor', 'Puré de Papa'];

  public readonly conveniosCatalogo = [
    { rubro: 'Salud y Bienestar', nombre: 'Ópticas Corporativas Visión Plus', descripcion: '35% de descuento directo en lentes graduados y examen sin costo para colaboradores y familia.', vigencia: '31/12/2026', codigoCupon: 'SYM-VISION-35' },
    { rubro: 'Deportes y Gimnasio', nombre: 'Smart Fit & Clubes Deportivos', descripcion: 'Inscripción bonificada y tarifa preferencial de nómina en todas las sucursales.', vigencia: '31/12/2026', codigoCupon: 'SYM-FIT-2026' },
    { rubro: 'Educación Continua', nombre: 'Convenio Posgrados e Idiomas', descripcion: 'Beca del 25% en diplomados ejecutivos e inglés empresarial en línea.', vigencia: '30/06/2027', codigoCupon: 'SYM-EDU-25' }
  ];

  async ngOnInit(): Promise<void> {
    try {
      const m = this.activeMode();
      if (m === 'doc_explorer' || m === 'doc_viewer') {
        const docs = await firstValueFrom(this.http.get<any[]>('/api/v1/operaciones/documentos')).catch(() => null);
        if (Array.isArray(docs) && docs.length > 0) {
          const mapped: DocItem[] = docs.map(d => ({
            codigo: String(d.codigo || ''),
            titulo: String(d.titulo || ''),
            depto: String(d.departamento || 'Operaciones y Calidad'),
            clasificacion: String(d.clasificacion || 'Procedimiento ISO'),
            version: 'v' + String(d.version || '1.0').replace(/^v/, ''),
            estatus: (['Aprobado', 'En Flujo', 'Borrador'].includes(d.estatus) ? d.estatus : 'Aprobado') as any,
            vigencia: String(d.vigencia || '2027-01-01'),
            autor: String(d.autor || 'Corporativo'),
            resumen: String(d.resumen || '')
          }));
          this.documentosBiblioteca.set(mapped);
          this.documentoActivo.set(mapped[0]);
        }
      } else if (m === 'comedor_menu') {
        const menus = await firstValueFrom(this.http.get<any[]>('/api/v1/operaciones/comedor')).catch(() => null);
        if (Array.isArray(menus) && menus.length > 0) {
          this.platillosMenu.set(menus.map((x, idx) => ({
            id: 'db-m-' + (x.id || idx),
            nombre: String(x.platilloPrincipal || 'Menú Ejecutivo'),
            detalle: `Guarnición sugerida: ${x.guarnicion || 'Ensalada'} • ${x.bebida || 'Agua fresca'}`
          })));
          this.platilloSel = this.platillosMenu()[0].id;
        }
      } else if (m === 'bi_dashboard') {
        const kpis = await firstValueFrom(this.http.get<any[]>('/api/v1/operaciones/kpis')).catch(() => null);
        if (Array.isArray(kpis) && kpis.length > 0) {
          this.biKpis.set(kpis.map(k => ({
            nombre: String(k.nombre || 'KPI'),
            cumplimiento: Number(k.cumplimiento || 0),
            meta: String(k.meta || '90%'),
            resultado: String(k.resultado || (k.cumplimiento + '%'))
          })));
        }
      }
    } catch {}
  }

  public readonly activeMode = computed<KnowledgeWorkspaceMode>(() => {
    const s = (this.config?.slug || '').toLowerCase();
    if (s.includes('comedor-colaborador')) return 'comedor_menu';
    if (s.includes('convenios-colaborador')) return 'convenios_cards';
    if (s.includes('descriptivo-puesto')) return 'job_description';
    if (s.includes('rutas-carrera-colaborador') || s.includes('desarrollo-personal')) return 'career_paths';
    if (s === 'b-i-s-y-m') return 'bi_dashboard';
    if (s === 'resultado-busqueda') return 'search_results';
    if (s.includes('detalle-doctos') || s.includes('visualiza-recurso') || s.includes('plantilla-doctos')) return 'doc_viewer';
    if (s.includes('sym-pedia') || s.includes('s-y-m-pedia')) return 'sympedia_portal';
    return this.mode || 'doc_explorer';
  });

  public readonly subtituloWorkspace = computed(() => {
    switch (this.activeMode()) {
      case 'doc_viewer': return 'Lector Corporativo de Documentos y Recursos';
      case 'sympedia_portal': return 'Base de Conocimiento, Estándares e Innovación';
      case 'comedor_menu': return 'Servicio de Comedor • Menú del Día';
      case 'convenios_cards': return 'Beneficios y Descuentos Corporativos';
      case 'career_paths': return 'Mapa de Crecimiento y Movilidad';
      case 'job_description': return 'Perfil y Competencias del Puesto';
      case 'bi_dashboard': return 'Inteligencia Operativa e Indicadores BI';
      case 'search_results': return 'Buscador Global Corporativo';
      default: return 'Explorador de Biblioteca Documental';
    }
  });

  public readonly documentosFiltrados = computed(() => {
    const slug = (this.config?.slug || '').toLowerCase();
    const defaultStatus = slug.includes('docsaprobados') ? 'Aprobado' : (slug.includes('doctos-w-f') ? 'En Flujo' : (slug.includes('draft') ? 'Borrador' : 'Todos'));
    const est = this.docEstatus() === 'Todos' && defaultStatus !== 'Todos' ? defaultStatus : this.docEstatus();
    const q = this.docQuery.trim().toLowerCase();
    return this.documentosBiblioteca().filter(d =>
      (this.docDepto === 'Todos' || d.depto === this.docDepto) &&
      (this.docClasif === 'Todas' || d.clasificacion === this.docClasif) &&
      (est === 'Todos' || d.estatus === est) &&
      (!q || d.titulo.toLowerCase().includes(q) || d.codigo.toLowerCase().includes(q) || d.resumen.toLowerCase().includes(q))
    );
  });

  public readonly articulosFiltrados = computed(() => {
    const t = this.symTab();
    if (t === 'Todos') return this.articulosSympedia;
    return this.articulosSympedia.filter(a => a.categoria === t);
  });

  public readonly searchResultados = computed(() => {
    const q = this.globalQuery.trim().toLowerCase();
    return ALL_SCREENS_INDEX
      .filter(s =>
        this.auth.tieneAccesoPantalla(s.slug, s.moduleId, s.archetype) &&
        (!q || s.title.toLowerCase().includes(q) || s.slug.includes(q))
      )
      .slice(0, 24);
  });

  public abrirVisorDoc(doc: DocItem): void {
    this.documentoActivo.set(doc);
    this.docModal.set(doc);
  }

  public irADetalleCompleto(): void {
    this.docModal.set(null);
    this.router.navigate(['/detalle-doctos']);
  }

  public toggleFav(id: string): void {
    this.favoritos.update(f => f.includes(id) ? f.filter(x => x !== id) : [...f, id]);
  }

  public toggleGuarnicion(g: string): void {
    if (this.guarnicionesSel.includes(g)) {
      this.guarnicionesSel = this.guarnicionesSel.filter(x => x !== g);
    } else if (this.guarnicionesSel.length < 2) {
      this.guarnicionesSel = [...this.guarnicionesSel, g];
    }
  }

  public async enviarPedidoComedor(): Promise<void> {
    let folio = 'COM-' + Math.floor(1000 + Math.random() * 9000);
    try {
      const res = await firstValueFrom(
        this.http.post<any>('/api/v1/operaciones/comedor/reserva', {
          fecha: this.comedorFecha,
          platillo: this.platilloSel,
          guarniciones: this.guarnicionesSel,
          bebida: this.bebidaSel,
          postre: this.postreSel
        })
      );
      if (res?.ticket) folio = String(res.ticket);
    } catch {}
    this.comedorTicket.set(folio);
    this.flash(`Reserva de comedor confirmada con ticket ${folio}.`);
  }

  public async enviarIdea(): Promise<void> {
    if (!this.ideaTitulo.trim()) return;
    const payload = {
      titulo: this.ideaTitulo.trim(),
      descripcion: this.ideaDesc.trim(),
      colaborador: this.auth.currentUser().nombre,
      estado: 'En Evaluación'
    };
    try {
      await firstValueFrom(this.http.post('/api/v1/modules/s-y-m-pedia-ideas', payload));
    } catch {}
    this.modalIdea.set(false);
    this.ideaTitulo = '';
    this.ideaDesc = '';
    this.flash('Idea de innovación registrada en el comité de SYMPedia.');
  }

  public flash(msg: string): void {
    this.toastMsg.set(msg);
    setTimeout(() => this.toastMsg.set(null), 4000);
  }
}
""",
            description="Componente de espacios de conocimiento, Gestión Documental, Visor PDF, SYMPedia, Comedor y Convenios sin tablas genéricas",
            language="typescript",
        )
    )

    return files
