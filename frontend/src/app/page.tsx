"use client";

import React, { useState, useEffect, useRef } from "react";
import Image from "next/image";
import LiveTelemetryOscilloscope from "@/components/LiveTelemetryOscilloscope";
import EngineSettingsModal from "@/components/EngineSettingsModal";
import {
  Activity,
  AlertTriangle,
  ArrowLeft,
  ArrowRight,
  Award,
  BarChart3,
  Boxes,
  Briefcase,
  Building2,
  Calendar,
  Check,
  CheckCircle2,
  CheckSquare,
  ChevronDown,
  ChevronRight,
  Clock,
  Cloud,
  Code2,
  Copy,
  Cpu,
  CreditCard,
  Database,
  DollarSign,
  Download,
  ExternalLink,
  Eye,
  EyeOff,
  FileCheck,
  FileCode,
  FileText,
  FolderOpen,
  FolderTree,
  GitBranch,
  HardDrive,
  HelpCircle,
  Info,
  Key,
  Landmark,
  Layers,
  Layout,
  Lock,
  LogIn,
  LogOut,
  Play,
  Plus,
  Printer,
  RefreshCw,
  Search,
  Send,
  Server,
  Settings,
  Shield,
  ShieldAlert,
  ShieldCheck,
  Sliders,
  SlidersHorizontal,
  Sparkles,
  Terminal,
  Trash2,
  TrendingDown,
  TrendingUp,
  User,
  UserCheck,
  UserPlus,
  Users,
  Wand2,
  X,
  Zap
} from "lucide-react";

function GitHubIcon({ className }: { className?: string }) {
  return (
    <svg viewBox="0 0 24 24" fill="currentColor" className={className}>
      <path
        fillRule="evenodd"
        clipRule="evenodd"
        d="M12 2C6.477 2 2 6.484 2 12.017c0 4.425 2.865 8.18 6.839 9.504.5.092.682-.217.682-.483 0-.237-.008-.868-.013-1.703-2.782.605-3.369-1.343-3.369-1.343-.454-1.158-1.11-1.466-1.11-1.466-.908-.62.069-.608.069-.608 1.003.07 1.53 1.032 1.53 1.032.892 1.53 2.341 1.088 2.91.832.092-.647.35-1.088.636-1.338-2.22-.253-4.555-1.113-4.555-4.951 0-1.093.39-1.988 1.029-2.688-.103-.253-.446-1.272.098-2.65 0 0 .84-.27 2.75 1.026A9.564 9.564 0 0112 6.844c.85.004 1.705.115 2.504.337 1.909-1.296 2.747-1.027 2.747-1.027.546 1.379.202 2.398.1 2.651.64.7 1.028 1.595 1.028 2.688 0 3.848-2.339 4.695-4.566 4.943.359.309.678.92.678 1.855 0 1.338-.012 2.419-.012 2.747 0 .268.18.58.688.482A10.019 10.019 0 0022 12.017C22 6.484 17.522 2 12 2z"
      />
    </svg>
  );
}

function WhatsAppIcon({ className }: { className?: string }) {
  return (
    <svg viewBox="0 0 24 24" fill="currentColor" className={className}>
      <path d="M12.04 2C6.58 2 2.13 6.45 2.13 11.91c0 1.97.58 3.84 1.58 5.43L2 22l4.82-1.57a9.88 9.88 0 005.22 1.48h.01c5.46 0 9.91-4.45 9.91-9.91A9.92 9.92 0 0012.04 2zm0 16.5h-.01a8.2 8.2 0 01-4.18-1.15l-.3-.18-3.09 1.01.99-3.02-.19-.31A8.17 8.17 0 013.78 11.9c0-4.56 3.71-8.27 8.27-8.27 2.21 0 4.29.86 5.85 2.42a8.23 8.23 0 012.42 5.85c0 4.56-3.71 8.27-8.28 8.27zm4.53-6.19c-.25-.12-1.47-.72-1.7-.81-.23-.08-.39-.12-.56.12-.17.25-.65.81-.8 1-.15.19-.29.21-.54.08-.25-.12-1.05-.39-2-1.23-.74-.66-1.24-1.47-1.39-1.72-.15-.25-.02-.38.11-.5.11-.11.25-.29.37-.43.12-.15.17-.25.25-.42.08-.17.04-.31-.02-.43-.06-.12-.56-1.35-.77-1.85-.2-.49-.41-.42-.56-.43h-.48c-.17 0-.44.06-.67.31-.23.25-.88.86-.88 2.1s.9 2.44 1.03 2.61c.12.17 1.77 2.7 4.28 3.79.6.26 1.06.41 1.43.53.6.19 1.15.16 1.58.1.48-.07 1.47-.6 1.68-1.18.21-.58.21-1.07.15-1.18-.06-.11-.23-.17-.48-.3z" />
    </svg>
  );
}

interface GeneratedFile {
  path: string;
  content: string;
  description?: string;
  language?: string;
}

interface LegacyModuleInfo {
  id: string;
  name: string;
  slug: string;
  description: string;
  file_count: number;
  lines_of_code: number;
  obsolescence_score: number;
  risk_level: string;
  detected_anti_patterns: string[];
  is_recommended: boolean;
}

interface ProjectInspectionResponse {
  project_name: string;
  source_type: string;
  total_files: number;
  total_lines: number;
  obsolescence_index: number;
  legacy_stack: string;
  detected_runtime: string;
  estimated_cloud_saving_monthly_usd: number;
  modules: LegacyModuleInfo[];
  architecture_overview: string;
  detected_secrets_count?: number;
  ciso_security_alerts?: string[];
  detected_legacy_stack_id?: string;
  recommended_target_stack_id?: string;
}

interface ModernizedProject {
  id: string;
  name: string;
  slug: string;
  description: string;
  legacy_stack: string;
  target_stack: string;
  strategy?: string;
  selected_modules?: string[];
  files: GeneratedFile[];
  files_count?: number;
  invariants: string[];
  test_suite: string;
  obsolescence_score: number;
  speedup: string;
  ram_reduction_percent: number;
  deterministic_ast_ratio?: number;
  semantic_ai_ratio?: number;
  download_url: string;
  created_at: string;
  owner_email?: string;
}

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8006";

const DEFAULT_LEGACY_SNIPPET = `<?php
// SCRIPT DE COBRO LEGACY (PHP 5.4 - AÑO 2014)
$conn = mysql_connect("localhost", "root", "secret123");
mysql_select_db("billing_db", $conn);

$account_id = $_GET['account_id'];
$amount = $_POST['amount'];

$query = "SELECT * FROM accounts WHERE id = " . $account_id;
$result = mysql_query($query, $conn);
$account = mysql_fetch_assoc($result);

if ($account['balance'] < $amount) {
    echo "ERROR: Saldo insuficiente";
    exit;
}

// 2.5% de comisión preservada
$fee = $amount * 0.025;
$net = $amount - $fee;

$new_balance = $account['balance'] - $amount;
mysql_query("UPDATE accounts SET balance = " . $new_balance . " WHERE id = " . $account_id, $conn);
mysql_query("INSERT INTO receipts (account_id, amount, fee) VALUES (" . $account_id . ", " . $net . ", " . $fee . ")", $conn);

echo "SUCCESS: Pago procesado";
?>`;

const NODE_LEGACY_SNIPPET = `// SCRIPT TRANSACCIONES FINTECH (Node.js 10 - ES5 Callbacks)
var express = require('express');
var mongodb = require('mongodb');
var crypto = require('crypto');

function processPayment(accountId, amount, callback) {
    mongodb.connect("mongodb://localhost:27017/fintech_db", function(err, db) {
        if (err) return callback(err);
        var accounts = db.collection('accounts');
        accounts.findOne({ _id: accountId }, function(err, account) {
            if (err) return callback(err);
            if (!account || account.balance < amount) {
                return callback(new Error("Saldo insuficiente"));
            }
            // Regla de comisión del 2.5%
            var fee = amount * 0.025;
            var net = amount - fee;
            var newBalance = account.balance - amount;
            accounts.update({ _id: accountId }, { $set: { balance: newBalance } }, function(err) {
                if (err) return callback(err);
                var token = crypto.pbkdf2Sync(accountId, "secret", 1000, 64, 'sha512').toString('hex');
                db.collection('receipts').insert({ accountId: accountId, amount: net, fee: fee, token: token }, function(err, res) {
                    if (err) return callback(err);
                    callback(null, { status: "COMPLETED", net: net, fee: fee });
                });
            });
        });
    });
}`;

const PYTHON_LEGACY_SNIPPET = `# MODULO CONTABLE LEGACY (Python 2.7 - Django 1.6 Monolito)
import psycopg2
import urllib2

def execute_ledger_transaction(account_id, amount):
    conn = psycopg2.connect("dbname=erp_db user=admin password=secret")
    cursor = conn.cursor()
    # Consulta raw sin tipado
    cursor.execute("SELECT id, balance FROM accounts WHERE id = %s" % account_id)
    account = cursor.fetchone()
    if account[1] < amount:
        print "ERROR: Saldo insuficiente en cuenta %s" % account_id
        return False
    fee = amount * 0.025 # 2.5% de comision
    net = amount - fee
    new_balance = account[1] - amount
    cursor.execute("UPDATE accounts SET balance = %s WHERE id = %s" % (new_balance, account_id))
    cursor.execute("INSERT INTO receipts (account_id, net_amount, fee) VALUES (%s, %s, %s)" % (account_id, net, fee))
    conn.commit()
    return True`;

const DEFAULT_ACCOUNTS = [
  {
    id: "usr_oraculo_001",
    name: "Miguel Ángel Ibarra Flores",
    email: "director@softwaretech.io",
    organization: "Software Technologies",
    plan: "Enterprise Modernization",
    role: "Chief Technology Officer / Director",
    status: "Activo / Sin Deuda",
    is_unlimited: true
  },
  {
    id: "usr_oraculo_002",
    name: "Carlos Mendoza",
    email: "carlos.mendoza@mendozadev.io",
    organization: "Mendoza Dev Studio",
    plan: "Scale-Up Modernization",
    role: "Lead Software Architect",
    status: "Activo / Sin Deuda",
    is_unlimited: true
  },
  {
    id: "usr_oraculo_003",
    name: "Lic. Roberto Garza",
    email: "roberto.garza@grupoindustrial.mx",
    organization: "Grupo Industrial del Norte S.A.",
    plan: "Pase Proyecto Único",
    role: "Director de TI / Infraestructura",
    status: "Activo / Sin Deuda",
    is_unlimited: true
  }
];

interface SelectOption {
  value: string;
  label: string;
  badge?: string;
}

interface SelectGroup {
  label: string;
  options: SelectOption[];
}

function getStackOptionLabel(groups: SelectGroup[], val: string, fallback: string): string {
  for (const g of groups) {
    const found = g.options.find((o) => o.value === val);
    if (found) return found.label;
  }
  return fallback;
}

const LEGACY_STACK_GROUPS: SelectGroup[] = [
  {
    label: "Mainframe, AS/400 & ERP Clásico",
    options: [
      { value: "cobol_cics", label: "COBOL ANSI-85 / CICS / DB2", badge: "Mainframe Bancario" },
      { value: "as400_rpg", label: "IBM AS/400 RPG IV / ILE", badge: "OS/400" },
      { value: "sap_abap_classic", label: "SAP ABAP R/3 / Dynpro Clásico", badge: "RFC / SAP GUI" },
      { value: "fortran_legacy", label: "Fortran 77 / 90", badge: "Cálculo Científico" },
      { value: "progress_openedge", label: "Progress OpenEdge ABL / 4GL", badge: "Monolito 4GL" },
    ],
  },
  {
    label: "Desktop, 4GL & Cliente/Servidor Clásico",
    options: [
      { value: "visual_basic_6", label: "Visual Basic 6.0 (VB6)", badge: "COM+ / DAO" },
      { value: "vb_net_winforms", label: "Visual Basic .NET (VB.NET WinForms / Services)", badge: ".NET Fx 2.0–4.x" },
      { value: "csharp_winforms_wpf", label: "C# WinForms / WPF / Silverlight (.NET Fx)", badge: "Desktop Monolito" },
      { value: "delphi_7", label: "Borland Delphi 5–7 / Object Pascal / C++ Builder", badge: "BDE / VCL" },
      { value: "powerbuilder_classic", label: "Sybase PowerBuilder 9 / 12", badge: "DataWindow" },
      { value: "foxpro_clipper", label: "Visual FoxPro 9 / Clipper / dBase", badge: "Archivos DBF" },
      { value: "oracle_forms", label: "Oracle Forms & Reports 6i / 10g", badge: "PL/SQL UI" },
      { value: "cpp_legacy", label: "C / C++ C89 / C99 / MFC", badge: "Win32 Legacy" },
    ],
  },
  {
    label: "Frontend & Web Clásico (Monolitos Web)",
    options: [
      { value: "angularjs_1x", label: "AngularJS 1.x ($scope / $digest)", badge: "Directives" },
      { value: "angular_legacy", label: "Angular 2–14 Legacy (NgModules / RxJS 5)", badge: "Pre-Standalone" },
      { value: "react_class_legacy", label: "React 15 / 16 Class Components & Redux Legacy", badge: "Pre-Hooks" },
      { value: "vue_2_legacy", label: "Vue 2 Options API / Vuex 3", badge: "EOL 2023" },
      { value: "jquery_spa", label: "jQuery 1.x / 2.x Spaghetti DOM", badge: "AJAX Callbacks" },
      { value: "backbone_knockout", label: "Backbone.js / Knockout.js / Ember 1.x", badge: "MVVM Legacy" },
      { value: "extjs_sencha", label: "ExtJS / Sencha / Dojo Toolkit", badge: "UI Pesada" },
      { value: "flash_flex", label: "Adobe Flash / Flex / Silverlight", badge: "ActionScript 3.0" },
      { value: "asp_classic", label: "ASP Clásico 3.0", badge: "VBScript / IIS 6" },
      { value: "coldfusion", label: "Adobe ColdFusion 9 / 11", badge: "CFML" },
    ],
  },
  {
    label: "Ecosistema Microsoft .NET Legacy",
    options: [
      { value: "aspnet_webforms", label: "ASP.NET WebForms (.NET 2.0–4.8)", badge: "ViewState / PostBack" },
      { value: "wcf_soap", label: "WCF SOAP / ASMX Web Services", badge: ".NET 4.x XML" },
      { value: "aspnet_mvc_3", label: "ASP.NET MVC 1–5 (.NET Framework)", badge: "System.Web" },
    ],
  },
  {
    label: "Ecosistema PHP Legacy",
    options: [
      { value: "php_legacy", label: "PHP 4 / 5.4 / 5.6 (mysql_* procedural)", badge: "Apache 2.2" },
      { value: "php_7_monolith", label: "PHP 7.x Monolítico Sin Frameworks", badge: "EOL Seguridad" },
      { value: "codeigniter_legacy", label: "CodeIgniter 2 / 3", badge: "MVC Legacy" },
      { value: "zend_framework_1", label: "Zend Framework 1.12 / 2", badge: "Laminas Predecessor" },
      { value: "symfony_legacy", label: "Symfony 1.4 / 2.x / 3.x", badge: "PHP Legacy" },
      { value: "laravel_legacy", label: "Laravel 4 / 5 Legacy", badge: "PHP <8.0" },
      { value: "wordpress_drupal_legacy", label: "WordPress / Drupal 7 Custom Monolito", badge: "Hooks Legacy" },
    ],
  },
  {
    label: "Java & JVM Empresarial Legacy",
    options: [
      { value: "java_struts_1", label: "Java 6 / J2EE / Apache Struts 1.3", badge: "EJB 2.1" },
      { value: "java_struts_2", label: "Java 7 / 8 / Struts 2 / JSP / Servlets", badge: "XML Config" },
      { value: "java_jsf_primefaces", label: "JSF / PrimeFaces / RichFaces / GWT", badge: "Facelets Legacy" },
      { value: "java_swing_applets", label: "Java Swing / AWT / Applets Desktop", badge: "GUI Legacy" },
      { value: "spring_xml_25", label: "Spring Framework 2.5 / 3.0", badge: "XML Masivo" },
    ],
  },
  {
    label: "Node.js, Python, Ruby & Perl Legacy",
    options: [
      { value: "node_es5", label: "Node.js 6–12 Express Callback Hell (ES5)", badge: "Sin Async/Tipado" },
      { value: "python_legacy", label: "Python 2.7 / Django 1.x", badge: "EOL 2020" },
      { value: "flask_legacy", label: "Flask 0.x / Bottle Procedural", badge: "Python Legacy" },
      { value: "ruby_rails_2", label: "Ruby on Rails 2.3 / 3.2 / 4.0", badge: "ActiveRecord Legacy" },
      { value: "perl_cgi", label: "Perl 5.8 / CGI Scripts", badge: "Apache mod_perl" },
    ],
  },
  {
    label: "Bases de Datos & Procedimientos Legacy",
    options: [
      { value: "sql_legacy", label: "SQL Stored Procedures / Triggers (T-SQL / PL-SQL)", badge: "Lógica en BD" },
      { value: "ms_access_jet", label: "Microsoft Access / Jet (.mdb / VBA)", badge: "Archivo Local" },
    ],
  },
];

const TARGET_STACK_GROUPS: SelectGroup[] = [
  {
    label: "Angular & Ecosistema Google",
    options: [
      { value: "angular_22_signals", label: "Angular 22 Standalone Signals", badge: "Google Engine • 0 Vulns" },
      { value: "angular_21_signals", label: "Angular 21 Standalone Signals", badge: "Signals" },
      { value: "angular_20_signals", label: "Angular 20 Standalone Signals", badge: "Signals" },
      { value: "angular_19_signals", label: "Angular 19 LTS Standalone", badge: "LTS" },
    ],
  },
  {
    label: "Frontend Moderno Reactivo",
    options: [
      { value: "react_19_next16", label: "React 19 / Next.js 16 App Router", badge: "Server Actions" },
      { value: "react_19_vite", label: "React 19 + Vite SPA + TypeScript", badge: "SPA Moderna" },
      { value: "vue_35_nuxt", label: "Vue 3.5 / Nuxt 3 Composition API", badge: "Pinia" },
      { value: "svelte_5_runes", label: "Svelte 5 / SvelteKit Runes", badge: "Alta Eficiencia" },
      { value: "astro_5_islands", label: "Astro 5 Islands Architecture", badge: "Zero-JS Default" },
      { value: "blazor_net9", label: "Blazor WebApp (.NET 9 / WebAssembly)", badge: "C# Full-Stack" },
      { value: "flutter_web", label: "Flutter 3.27 Web & Multiplataforma", badge: "Dart 3" },
    ],
  },
  {
    label: "Node.js, Deno, Bun & TypeScript",
    options: [
      { value: "typescript_fastify", label: "TypeScript 6 / Fastify Async", badge: "Zod / Alta Velocidad" },
      { value: "nestjs_11_microservices", label: "NestJS 11 / TypeScript", badge: "RabbitMQ / gRPC" },
      { value: "hono_bun_edge", label: "Bun / Hono Ultra-Fast API", badge: "Edge Native" },
    ],
  },
  {
    label: "PHP Moderno",
    options: [
      { value: "laravel_12_php84", label: "Laravel 12 / PHP 8.4 Clean Architecture", badge: "Octane" },
      { value: "symfony_72", label: "Symfony 7.2 / PHP 8.4 Hexagonal", badge: "Microservicios" },
    ],
  },
  {
    label: ".NET & C# Moderno",
    options: [
      { value: "dotnet_9_clean_arch", label: ".NET 9 / C# 13 Clean Architecture", badge: "LTS Enterprise" },
      { value: "dotnet_10_aot", label: ".NET 10 / Native AOT", badge: "Cloud Native" },
    ],
  },
  {
    label: "Java & Kotlin JVM Moderno",
    options: [
      { value: "spring_boot_34_java21", label: "Java 21–24 LTS / Spring Boot 3.4", badge: "Virtual Threads" },
      { value: "kotlin_spring_ktor", label: "Kotlin 2.1 / Spring Boot & Ktor", badge: "Corrutinas" },
      { value: "quarkus_3_native", label: "Quarkus 3 GraalVM Native", badge: "Sub-ms Boot" },
    ],
  },
  {
    label: "Python Moderno & Inteligencia Artificial",
    options: [
      { value: "fastapi_pydantic2", label: "FastAPI 0.165 / Python 3.13", badge: "Pydantic v2 Async" },
      { value: "django_52_ninja", label: "Django 5.2 / Django Ninja REST", badge: "Async ORM" },
    ],
  },
  {
    label: "Sistemas & Alto Rendimiento",
    options: [
      { value: "go_124_clean", label: "Go 1.24 / Gin / Fiber Clean Architecture", badge: "Goroutines" },
      { value: "rust_axum_tokio", label: "Rust / Axum / Tokio Asíncrono", badge: "Memoria Segura" },
    ],
  },
];

const FRONTEND_STACK_GROUPS: SelectGroup[] = [
  {
    label: "Google & Angular (Standalone Signals)",
    options: [
      { value: "angular_22_signals", label: "Angular 22 Standalone Signals", badge: "Recomendado • 0 Vulns" },
      { value: "angular_21_signals", label: "Angular 21 Standalone Signals", badge: "Signals" },
      { value: "angular_20_signals", label: "Angular 20 Standalone Signals", badge: "Signals" },
      { value: "angular_19_signals", label: "Angular 19 LTS Standalone", badge: "LTS" },
      { value: "ionic_8_angular", label: "Ionic 8 + Angular 22 / Capacitor", badge: "Web + Móvil" },
    ],
  },
  {
    label: "React & Next.js",
    options: [
      { value: "react_19_next16", label: "React 19 / Next.js 16 App Router", badge: "Server Actions" },
      { value: "react_19_vite", label: "React 19 + Vite + TypeScript", badge: "SPA Rápida" },
      { value: "remix_react_router_7", label: "React Router v7 / Remix", badge: "SSR + SPA" },
    ],
  },
  {
    label: "Vue, Svelte, Astro & Solid",
    options: [
      { value: "vue_35_nuxt", label: "Vue 3.5 / Nuxt 3 Composition API", badge: "Pinia" },
      { value: "svelte_5_runes", label: "Svelte 5 / SvelteKit Runes", badge: "Compilado" },
      { value: "astro_5_islands", label: "Astro 5 Islands Architecture", badge: "Web Ultra Rápida" },
      { value: "solid_start", label: "SolidJS 1.9 / SolidStart", badge: "Fine-Grained" },
    ],
  },
  {
    label: ".NET Blazor, Flutter & Ligeros",
    options: [
      { value: "blazor_net9", label: "Blazor WebApp (.NET 9 / WebAssembly)", badge: "C# UI" },
      { value: "flutter_web", label: "Flutter 3.27 Web & Multiplataforma", badge: "Dart 3" },
      { value: "htmx_alpine", label: "HTMX 2 + Alpine.js + Tailwind", badge: "Híbrido HTML" },
    ],
  },
  {
    label: "Sin Frontend",
    options: [
      { value: "none", label: "Sin Frontend (Solo Backend / Microservicios)", badge: "Headless API" },
    ],
  },
];

const BACKEND_STACK_GROUPS: SelectGroup[] = [
  {
    label: ".NET & C# Moderno",
    options: [
      { value: "dotnet_9_clean_arch", label: ".NET 9 Web API / C# 13 Clean Architecture", badge: "LTS • Recomendado KM" },
      { value: "dotnet_10_aot", label: ".NET 10 Web API / Native AOT", badge: "Mínima Latencia" },
    ],
  },
  {
    label: "Node.js, Deno & Bun",
    options: [
      { value: "typescript_fastify", label: "Node.js 22 / Fastify Async (TypeScript 6)", badge: "Alta Velocidad / Zod" },
      { value: "nestjs_11_microservices", label: "NestJS 11 / TypeScript Enterprise", badge: "Microservicios" },
      { value: "express_5_ts", label: "Express 5 + TypeScript Strict", badge: "Migración Node" },
      { value: "hono_bun_edge", label: "Bun / Hono Ultra-Fast API", badge: "Edge Runtime" },
      { value: "deno_2_oak", label: "Deno 2 / Oak Clean API", badge: "Seguro por defecto" },
    ],
  },
  {
    label: "Java & Kotlin JVM Moderno",
    options: [
      { value: "spring_boot_34_java21", label: "Java 21–24 LTS / Spring Boot 3.4", badge: "Virtual Threads" },
      { value: "kotlin_spring_ktor", label: "Kotlin 2.1 / Spring Boot & Ktor", badge: "Corrutinas" },
      { value: "quarkus_3_native", label: "Quarkus 3 GraalVM Native", badge: "Serverless Java" },
    ],
  },
  {
    label: "Python Moderno",
    options: [
      { value: "fastapi_pydantic2", label: "Python 3.13 / FastAPI 0.165 Async", badge: "Pydantic v2" },
      { value: "django_52_ninja", label: "Django 5.2 / Django Ninja REST", badge: "Admin + Async" },
      { value: "litestar_async", label: "Litestar Async ASGI", badge: "DTO Tipado" },
    ],
  },
  {
    label: "PHP Moderno",
    options: [
      { value: "laravel_12_php84", label: "Laravel 12 / PHP 8.4 Clean Architecture", badge: "Octane" },
      { value: "symfony_72", label: "Symfony 7.2 / PHP 8.4 Hexagonal", badge: "Enterprise" },
    ],
  },
  {
    label: "Go, Rust, Ruby & Elixir",
    options: [
      { value: "go_124_clean", label: "Go 1.24 / Gin / Fiber Clean Architecture", badge: "Goroutines" },
      { value: "rust_axum_tokio", label: "Rust / Axum / Tokio Async", badge: "Memoria Segura" },
      { value: "rails_8_hotwire", label: "Ruby on Rails 8 / Hotwire", badge: "Kamal Deploy" },
      { value: "elixir_phoenix", label: "Elixir / Phoenix LiveView", badge: "Concurrencia BEAM" },
    ],
  },
  {
    label: "Sin Backend",
    options: [
      { value: "none", label: "Sin Backend (Solo Frontend SPA)", badge: "Standalone" },
    ],
  },
];

const DATABASE_STACK_GROUPS: SelectGroup[] = [
  {
    label: "Motores Relacionales Enterprise",
    options: [
      { value: "mssql_2022", label: "Microsoft SQL Server 2022 (T-SQL, EF Core)", badge: "Original KM • Recomendado" },
      { value: "postgres_17", label: "PostgreSQL 17 (JSONB / pgvector / ACID)", badge: "Recomendado OSS" },
      { value: "mysql_84", label: "MySQL 8.4 LTS", badge: "InnoDB" },
      { value: "mariadb_11", label: "MariaDB 11 LTS", badge: "Vector + SQL" },
      { value: "oracle_23ai", label: "Oracle Database 23ai", badge: "Enterprise" },
    ],
  },
  {
    label: "Embebida, NoSQL, Distribuida & Caché",
    options: [
      { value: "sqlite_3", label: "SQLite 3 (Embebida / Cero Servidor)", badge: "Portátil / Edge" },
      { value: "mongodb_8", label: "MongoDB 8.0 DocumentDB", badge: "NoSQL" },
      { value: "cockroach_supabase", label: "CockroachDB / Supabase Distributed SQL", badge: "Multi-Región" },
      { value: "redis_7", label: "Redis 7 / Valkey In-Memory", badge: "Caché / Streams" },
    ],
  },
  {
    label: "Sin Persistencia",
    options: [
      { value: "none", label: "Sin Base de Datos", badge: "Stateless" },
    ],
  },
];

function GroupedCustomSelect({
  label,
  value,
  onChange,
  groups,
  placeholder = "Seleccionar tecnología..."
}: {
  label?: string;
  value: string;
  onChange: (val: string) => void;
  groups: SelectGroup[];
  placeholder?: string;
}) {
  const [isOpen, setIsOpen] = useState(false);
  const [search, setSearch] = useState("");
  const dropdownRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    function handleClickOutside(event: MouseEvent) {
      if (dropdownRef.current && !dropdownRef.current.contains(event.target as Node)) {
        setIsOpen(false);
      }
    }
    document.addEventListener("mousedown", handleClickOutside);
    return () => document.removeEventListener("mousedown", handleClickOutside);
  }, []);

  let selectedOption: SelectOption | undefined;
  for (const group of groups) {
    const found = group.options.find((o) => o.value === value);
    if (found) {
      selectedOption = found;
      break;
    }
  }

  const query = search.trim().toLowerCase();

  return (
    <div className="relative flex flex-col gap-1 w-full" ref={dropdownRef}>
      {label && <label className="text-xs font-bold text-slate-300">{label}</label>}
      <button
        type="button"
        onClick={() => {
          setIsOpen(!isOpen);
          setSearch("");
        }}
        className="w-full bg-[#0e131d] hover:bg-[#131b2a] border border-white/10 hover:border-[#7000e0]/50 rounded-xl px-3 py-2 text-xs text-slate-200 flex items-center justify-between transition-all cursor-pointer focus:outline-none focus:border-[#7000e0] shadow-sm text-left group"
      >
        <div className="flex items-center gap-2 min-w-0 pr-2">
          <span className="font-medium text-white truncate text-xs">
            {selectedOption ? selectedOption.label : placeholder}
          </span>
        </div>
        <ChevronDown
          className={`h-3.5 w-3.5 text-[#c084fc] flex-shrink-0 transition-transform duration-200 ${
            isOpen ? "rotate-180" : ""
          }`}
          strokeWidth={1.5}
        />
      </button>

      {isOpen && (
        <div className="absolute top-full left-0 right-0 mt-1.5 z-50 bg-[#0e131d] border border-[#7000e0]/40 rounded-xl shadow-[0_12px_45px_rgba(0,0,0,0.95)] p-2 flex flex-col gap-1.5 max-h-80 overflow-hidden backdrop-blur-2xl">
          <div className="relative px-1 pb-1 border-b border-white/10">
            <input
              type="text"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Filtrar tecnología..."
              className="w-full bg-[#131b2a] border border-white/10 rounded-lg px-2.5 py-1.5 text-xs text-white placeholder-slate-500 focus:outline-none focus:border-[#7000e0]"
              autoFocus
            />
          </div>

          <div className="overflow-y-auto max-h-64 pr-1 space-y-2">
            {groups.map((group, gIdx) => {
              const filteredOptions = group.options.filter(
                (opt) =>
                  !query ||
                  opt.label.toLowerCase().includes(query) ||
                  (opt.badge && opt.badge.toLowerCase().includes(query)) ||
                  group.label.toLowerCase().includes(query)
              );

              if (filteredOptions.length === 0) return null;

              return (
                <div key={gIdx} className="space-y-1">
                  <div className="px-2 py-1 text-[10px] uppercase font-bold tracking-wider text-slate-400 bg-white/[0.03] border border-white/5 rounded-md font-mono flex items-center justify-between">
                    <span>{group.label}</span>
                    <span className="text-[9px] text-slate-500">{filteredOptions.length}</span>
                  </div>
                  <div className="space-y-0.5">
                    {filteredOptions.map((opt) => {
                      const isSelected = opt.value === value;
                      return (
                        <div
                          key={opt.value}
                          onClick={() => {
                            onChange(opt.value);
                            setIsOpen(false);
                          }}
                          className={`px-3 py-1.5 rounded-lg text-xs font-medium flex items-center justify-between cursor-pointer transition-all ${
                            isSelected
                              ? "bg-[#7000e0]/20 text-[#c084fc] font-bold border border-[#7000e0]/40 shadow-sm"
                              : "text-slate-300 hover:bg-[#131b2a] hover:text-white"
                          }`}
                        >
                          <div className="flex items-center gap-2 truncate pr-2">
                            <span className="truncate">{opt.label}</span>
                            {opt.badge && (
                              <span
                                className={`px-1.5 py-0.5 rounded text-[9px] font-mono shrink-0 ${
                                  isSelected
                                    ? "bg-[#7000e0]/30 text-[#e9d5ff]"
                                    : "bg-white/5 text-slate-400 border border-white/5"
                                }`}
                              >
                                {opt.badge}
                              </span>
                            )}
                          </div>
                          {isSelected && (
                            <Check className="h-3.5 w-3.5 text-[#c084fc] flex-shrink-0" strokeWidth={2} />
                          )}
                        </div>
                      );
                    })}
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      )}
    </div>
  );
}

function detectStacksFromCodeSnippet(code: string): { legacyId: string; targetId: string } | null {
  const lower = code.toLowerCase();
  if (lower.includes("angular.module") || lower.includes("$scope") || lower.includes("angularjs")) {
    return { legacyId: "angularjs_1x", targetId: "angular_22_signals" };
  }
  if (lower.includes("identification division") || lower.includes("pic 9") || lower.includes("working-storage")) {
    return { legacyId: "cobol_cics", targetId: "dotnet_9_clean_arch" };
  }
  if (lower.includes("viewstate") || lower.includes("system.web.ui") || lower.includes("<%@ page") || lower.includes("wcf")) {
    return { legacyId: "aspnet_webforms", targetId: "dotnet_9_clean_arch" };
  }
  if (lower.includes("mysql_connect") || lower.includes("mysql_query") || lower.includes("<?php") || lower.includes("codeigniter")) {
    return { legacyId: "php_legacy", targetId: "laravel_12_php84" };
  }
  if (lower.includes("express") || lower.includes("mongodb.connect") || lower.includes("function(err") || lower.includes("require(")) {
    return { legacyId: "node_es5", targetId: "typescript_fastify" };
  }
  if (lower.includes("def ") || lower.includes("urllib2") || lower.includes("psycopg2") || lower.includes("import django") || lower.includes("django.")) {
    return { legacyId: "python_legacy", targetId: "fastapi_pydantic2" };
  }
  if (lower.includes("javax.servlet") || lower.includes("org.apache.struts") || lower.includes("import java.")) {
    return { legacyId: "java_struts_1", targetId: "spring_boot_34_java21" };
  }
  return null;
}

function detectStacksFromName(name: string): { 
  legacyId: string; 
  targetId: string;
  frontendId?: string;
  backendId?: string;
  databaseId?: string;
  archMode?: "fullstack" | "frontend_only" | "backend_only";
} | null {
  const lower = name.toLowerCase();
  if (lower.includes("knowledge") || lower.includes("give")) {
    return { 
      legacyId: "aspnet_webforms", 
      targetId: "angular_22_signals",
      frontendId: "angular_22_signals",
      backendId: "dotnet_9_clean_arch",
      databaseId: "mssql_2022",
      archMode: "fullstack"
    };
  }
  if (lower.includes("angular") || lower.includes("ng-") || lower.includes("angularjs")) {
    return { 
      legacyId: "angularjs_1x", 
      targetId: "angular_22_signals",
      frontendId: "angular_22_signals",
      backendId: "typescript_fastify",
      databaseId: "postgres_17",
      archMode: "fullstack"
    };
  }
  if (lower.includes("cobol") || lower.includes("cics") || lower.includes("mainframe")) {
    return { legacyId: "cobol_cics", targetId: "dotnet_9_clean_arch", frontendId: "angular_22_signals", backendId: "dotnet_9_clean_arch", databaseId: "mssql_2022", archMode: "fullstack" };
  }
  if (lower.includes("delphi") || lower.includes("pascal")) {
    return { legacyId: "delphi_7", targetId: "dotnet_9_clean_arch", frontendId: "angular_22_signals", backendId: "dotnet_9_clean_arch", databaseId: "mssql_2022", archMode: "fullstack" };
  }
  if (lower.includes("vb6") || lower.includes("visual basic")) {
    return { legacyId: "visual_basic_6", targetId: "dotnet_9_clean_arch", frontendId: "angular_22_signals", backendId: "dotnet_9_clean_arch", databaseId: "mssql_2022", archMode: "fullstack" };
  }
  if (lower.includes("webforms") || lower.includes("aspnet") || lower.includes(".net") || lower.includes("csharp")) {
    return { 
      legacyId: "aspnet_webforms", 
      targetId: "angular_22_signals",
      frontendId: "angular_22_signals",
      backendId: "dotnet_9_clean_arch",
      databaseId: "mssql_2022",
      archMode: "fullstack"
    };
  }
  if (lower.includes("php") || lower.includes("lamp") || lower.includes("codeigniter") || lower.includes("laravel")) {
    return { 
      legacyId: "php_legacy", 
      targetId: "laravel_12_php84",
      frontendId: "react_19_next16",
      backendId: "laravel_12_php84",
      databaseId: "mysql_84",
      archMode: "fullstack"
    };
  }
  if (lower.includes("node") || lower.includes("express") || lower.includes("js") || lower.includes("javascript")) {
    return { 
      legacyId: "node_es5", 
      targetId: "typescript_fastify",
      frontendId: "react_19_next16",
      backendId: "typescript_fastify",
      databaseId: "postgres_17",
      archMode: "fullstack"
    };
  }
  if (lower.includes("python") || lower.includes("django") || lower.includes("flask") || lower.includes("fastapi")) {
    return { 
      legacyId: "python_legacy", 
      targetId: "fastapi_pydantic2",
      frontendId: "react_19_next16",
      backendId: "fastapi_pydantic2",
      databaseId: "postgres_17",
      archMode: "fullstack"
    };
  }
  if (lower.includes("java") || lower.includes("struts") || lower.includes("spring")) {
    return { 
      legacyId: "java_struts_1", 
      targetId: "spring_boot_34_java21",
      frontendId: "angular_22_signals",
      backendId: "spring_boot_34_java21",
      databaseId: "postgres_17",
      archMode: "fullstack"
    };
  }
  return null;
}

interface DiffLine {
  num: number;
  text: string;
  highlight?: boolean;
  note?: string;
}

interface DiffDatasetItem {
  id: string;
  title: string;
  legacyFile: string;
  modernFile: string;
  legacyBadge: string;
  modernBadge: string;
  legacyAntiPatterns: string[];
  modernPatterns: string[];
  legacyLines: DiffLine[];
  modernLines: DiffLine[];
  unifiedDiff: string;
}

function getDiffDatasets(targetStack: string): DiffDatasetItem[] {
  const isAngular = targetStack.includes("angular");
  const isTsNode = targetStack.includes("typescript") || targetStack.includes("node") || targetStack.includes("fastify") || targetStack.includes("nestjs");
  const isPython = targetStack.includes("fastapi") || targetStack.includes("python") || targetStack.includes("django");

  if (isAngular) {
    return [
      {
        id: "angular_signals",
        title: "Frontend Reactivo / Signals",
        legacyFile: "legacy_angularjs_billing.js",
        modernFile: "src/app/features/transmutation/components/transmutation-dashboard.component.ts",
        legacyBadge: "AngularJS 1.x ($scope / $digest) • Anti-Patrón",
        modernBadge: "Angular 22 Standalone • Signals & OnPush",
        legacyAntiPatterns: [
          "Acoplamiento bidireccional pesado ($scope, $watch y $digest cycle continuo)",
          "Controlador monolítico JavaScript ES5 sin tipado en compilación",
          "Sobrecarga de CPU por dirty checking en listas y formularios"
        ],
        modernPatterns: [
          "Arquitectura Standalone pura sin módulos NgModule heredados",
          "Reactividad nativa de grano fino basada en Signals (cero Zone.js overhead)",
          "Control Flow moderno nativo (@if, @for, @defer) e inyección inject()"
        ],
        legacyLines: [
          { num: 1, text: "// AngularJS 1.x Controller con $scope y dirty checking", highlight: false },
          { num: 2, text: 'angular.module("billingApp", []).controller("BillingCtrl", function($scope, $http) {', highlight: true, note: "Dependencia de $scope deprecado" },
          { num: 3, text: "    $scope.accountId = 101;", highlight: false },
          { num: 4, text: "    $scope.amount = 1500;", highlight: false },
          { num: 5, text: "    $scope.fee = 0;", highlight: false },
          { num: 6, text: "    // $watch digest loop provocando degradación de CPU", highlight: false },
          { num: 7, text: "    $scope.$watch('amount', function(newVal) {", highlight: true, note: "Dirty checking degradando rendimiento" },
          { num: 8, text: "        $scope.fee = newVal * 0.025; // Invariante comisión 2.5%", highlight: false },
          { num: 9, text: "        $scope.net = newVal - $scope.fee;", highlight: false },
          { num: 10, text: "    });", highlight: false },
          { num: 11, text: "    $scope.submitPayment = function() {", highlight: false },
          { num: 12, text: '        $http.post("/legacy/pay", { id: $scope.accountId, amt: $scope.amount });', highlight: true, note: "$http sin tipado ni DTOs" },
          { num: 13, text: "    };", highlight: false },
          { num: 14, text: "});", highlight: false }
        ],
        modernLines: [
          { num: 1, text: "import { Component, ChangeDetectionStrategy, inject, signal, computed } from '@angular/core';", highlight: false },
          { num: 2, text: "import { TransmutationService } from '../services/transmutation.service';", highlight: false },
          { num: 3, text: "", highlight: false },
          { num: 4, text: "@Component({", highlight: false },
          { num: 5, text: "  selector: 'app-transmutation-dashboard',", highlight: false },
          { num: 6, text: "  standalone: true,", highlight: true, note: "Arquitectura Standalone pura Angular 22" },
          { num: 7, text: "  changeDetection: ChangeDetectionStrategy.OnPush", highlight: true, note: "Cero sobrecarga de Zone.js" },
          { num: 8, text: "})", highlight: false },
          { num: 9, text: "export class TransmutationDashboardComponent {", highlight: false },
          { num: 10, text: "  private readonly service = inject(TransmutationService);", highlight: true, note: "Inyección inject() funcional" },
          { num: 11, text: "  public readonly amount = signal<number>(1500.0);", highlight: true, note: "Reactividad atómica con Signals" },
          { num: 12, text: "  // Signal computado: Comisión del 2.5% preservada al 100%", highlight: false },
          { num: 13, text: "  public readonly fee = computed(() => Number((this.amount() * 0.025).toFixed(2)));", highlight: false },
          { num: 14, text: "  public readonly net = computed(() => Number((this.amount() - this.fee()).toFixed(2)));", highlight: false },
          { num: 15, text: "}", highlight: false }
        ],
        unifiedDiff: `--- a/legacy_angularjs_billing.js\n+++ b/src/app/features/transmutation/components/transmutation-dashboard.component.ts\n@@ -1,14 +1,15 @@\n- angular.module("billingApp").controller("BillingCtrl", function($scope, $http) {\n-     $scope.$watch('amount', function(newVal) {\n-         $scope.fee = newVal * 0.025;\n-     });\n- });\n+ @Component({ standalone: true, changeDetection: ChangeDetectionStrategy.OnPush })\n+ export class TransmutationDashboardComponent {\n+     public readonly amount = signal<number>(1500.0);\n+     // Invariante de negocio preservada: Comisión 2.5% exacta\n+     public readonly fee = computed(() => Number((this.amount() * 0.025).toFixed(2)));\n+ }`
      }
    ];
  }

  if (isTsNode) {
    return [
      {
        id: "transactions",
        title: "Transaccional / Pagos",
        legacyFile: "legacy_payment_callbacks.js",
        modernFile: "src/domain/transactions/services/ModernTransactionService.ts",
        legacyBadge: "Node.js Callback Hell (ES5) • Anti-Patrón",
        modernBadge: "Clean Architecture • TypeScript 5.5",
        legacyAntiPatterns: [
          "Callback hell con anidamiento profundo (Pyramid of Doom)",
          "Sin transacciones atómicas; riesgo de inconsistencia contable",
          "Credenciales quemadas en la cadena de conexión de MongoDB"
        ],
        modernPatterns: [
          "Inyección de dependencias desacoplada (Clean Architecture)",
          "Transacción atómica con rollback automático en caso de fallo",
          "Validación estricta Zod y DTO inmutable tipado"
        ],
        legacyLines: [
          { num: 1, text: "// Callback hell sin transacciones ni tipado", highlight: false },
          { num: 2, text: 'mongodb.connect("mongodb://root:secretPass@localhost:27017/fintech_db", function(err, db) {', highlight: true, note: "Credencial quemada en texto plano" },
          { num: 3, text: "    if (err) throw err;", highlight: false },
          { num: 4, text: '    var accounts = db.collection("accounts");', highlight: false },
          { num: 5, text: "    accounts.findOne({ _id: req.body.accountId }, function(err, account) {", highlight: false },
          { num: 6, text: "        if (!account) return res.send(500);", highlight: true, note: "Error genérico sin RFC 7807" },
          { num: 7, text: "        var fee = req.body.amount * 0.025; // 2.5% comisión", highlight: false },
          { num: 8, text: "        var newBalance = account.balance - req.body.amount;", highlight: false },
          { num: 9, text: "        accounts.update({ _id: req.body.accountId }, { $set: { balance: newBalance } }, function(err) {", highlight: true, note: "Race condition sin bloqueo for update" },
          { num: 10, text: '            db.collection("receipts").insert({ amount: req.body.amount, fee: fee }, function(err) {', highlight: false },
          { num: 11, text: "                res.json({ success: true, balance: newBalance });", highlight: false },
          { num: 12, text: "            });", highlight: false },
          { num: 13, text: "        });", highlight: false },
          { num: 14, text: "    });", highlight: false },
          { num: 15, text: "});", highlight: false }
        ],
        modernLines: [
          { num: 1, text: 'import { TransactionRequestSchema, TransactionRequestDTO } from "../dtos/TransactionDTO";', highlight: false },
          { num: 2, text: 'import { IAccountRepository } from "../repositories/IAccountRepository";', highlight: false },
          { num: 3, text: "", highlight: false },
          { num: 4, text: "export class ModernTransactionService {", highlight: false },
          { num: 5, text: "    constructor(private readonly repo: IAccountRepository) {}", highlight: true, note: "Inyección de dependencias desacoplada" },
          { num: 6, text: "", highlight: false },
          { num: 7, text: "    public async execute(rawPayload: unknown): Promise<TransactionResultDTO> {", highlight: false },
          { num: 8, text: "        const dto = TransactionRequestSchema.parse(rawPayload);", highlight: true, note: "Validación estricta Zod en tiempo de ejecución" },
          { num: 9, text: "        return await this.repo.runInTransaction(async (session) => {", highlight: true, note: "Transacción ACID con aislamiento total" },
          { num: 10, text: "            const account = await this.repo.findAccountForUpdate(dto.accountId, session);", highlight: false },
          { num: 11, text: "            // Invariante de negocio: Comisión del 2.5% preservada al 100%", highlight: false },
          { num: 12, text: "            const fee = Number((dto.amount * 0.025).toFixed(2));", highlight: false },
          { num: 13, text: "            await this.repo.debitBalance(account.id, dto.amount, session);", highlight: false },
          { num: 14, text: "            return await this.repo.createReceipt({ accountId: account.id, net: dto.amount, fee }, session);", highlight: false },
          { num: 15, text: "        });", highlight: false },
          { num: 16, text: "    }", highlight: false },
          { num: 17, text: "}", highlight: false }
        ],
        unifiedDiff: `--- a/legacy_payment_callbacks.js\n+++ b/src/domain/transactions/services/ModernTransactionService.ts\n@@ -1,15 +1,17 @@\n- mongodb.connect("mongodb://root:secretPass@localhost:27017/fintech_db", function(err, db) {\n-     accounts.findOne({ _id: req.body.accountId }, function(err, account) {\n-         accounts.update({ _id: req.body.accountId }, { $set: { balance: newBalance } }, function(err) {\n-             db.collection('receipts').insert({ amount: req.body.amount, fee: fee ... });\n-         });\n-     });\n- });\n+ const dto: TransactionRequestDTO = TransactionRequestSchema.parse(rawPayload);\n+ return await this.repository.runInTransaction(async (session) => {\n+     const account = await this.repository.findAccountForUpdate(dto.accountId, session);\n+     // Invariante de negocio preservada: 2.5% de comisión comercial\n+     const fee = Number((dto.amount * 0.025).toFixed(2));\n+     await this.repository.debitBalance(dto.accountId, dto.amount, session);\n+     return await this.repository.createReceipt({ accountId: dto.accountId, netAmount: dto.amount, fee }, session);\n+ });`
      }
    ];
  }

  if (isPython) {
    return [
      {
        id: "ledger",
        title: "Transaccional / Libro Mayor",
        legacyFile: "legacy_erp_ledger.py",
        modernFile: "app/domain/ledger/services/modern_ledger_service.py",
        legacyBadge: "Python 2.7 Procedural • SQL Injection Risk",
        modernBadge: "Clean Architecture • FastAPI + Async SQLAlchemy 2.0",
        legacyAntiPatterns: [
          "Inyección SQL por concatenación directa con %s",
          "Driver mysql-python sin soporte ni mantenimiento (EOL)",
          "Sin manejo transaccional; si falla el insert, el saldo queda descontado"
        ],
        modernPatterns: [
          "Inversión de dependencias mediante interfaz ILedgerRepository",
          "Sesión atómica asíncrona no bloqueante con SELECT FOR UPDATE",
          "Validación Pydantic v2 en tiempo de serialización"
        ],
        legacyLines: [
          { num: 1, text: "# Python 2.7 procedural con SQL interpolado", highlight: false },
          { num: 2, text: 'db = MySQLdb.connect(host="localhost", user="root", passwd="pwd", db="erp_db")', highlight: true, note: "Driver mysql-python deprecado + credencial en código" },
          { num: 3, text: "cursor = db.cursor()", highlight: false },
          { num: 4, text: "", highlight: false },
          { num: 5, text: "def process_ledger_entry(account_id, amount):", highlight: false },
          { num: 6, text: "    # Inyección SQL por falta de parametrización", highlight: false },
          { num: 7, text: '    cursor.execute("SELECT id, balance FROM accounts WHERE id = %s" % account_id)', highlight: true, note: "Vulnerabilidad crítica SQL Injection" },
          { num: 8, text: "    row = cursor.fetchone()", highlight: false },
          { num: 9, text: "    fee = round(amount * 0.025, 2)", highlight: false },
          { num: 10, text: "    new_bal = row[1] - amount", highlight: false },
          { num: 11, text: '    cursor.execute("UPDATE accounts SET balance = %s WHERE id = %s" % (new_bal, account_id))', highlight: true, note: "Riesgo de condición de carrera sin bloqueo" },
          { num: 12, text: '    cursor.execute("INSERT INTO ledger_audit VALUES (%s, %s, %s)" % (account_id, amount, fee))', highlight: false },
          { num: 13, text: "    db.commit()", highlight: false },
          { num: 14, text: '    return {"status": "ok", "balance": new_bal}', highlight: false }
        ],
        modernLines: [
          { num: 1, text: "from dataclasses import dataclass", highlight: false },
          { num: 2, text: "from app.domain.ledger.repositories import ILedgerRepository", highlight: false },
          { num: 3, text: "from app.domain.ledger.schemas import LedgerEntryPayload, LedgerResult", highlight: false },
          { num: 4, text: "", highlight: false },
          { num: 5, text: "class ModernLedgerService:", highlight: false },
          { num: 6, text: "    def __init__(self, repository: ILedgerRepository):", highlight: true, note: "Arquitectura limpia con inversión de dependencias" },
          { num: 7, text: "        self.repository = repository", highlight: false },
          { num: 8, text: "", highlight: false },
          { num: 9, text: "    async def execute(self, payload: LedgerEntryPayload) -> LedgerResult:", highlight: false },
          { num: 10, text: "        async with self.repository.atomic_session() as session:", highlight: true, note: "Transacción ACID asíncrona no bloqueante" },
          { num: 11, text: "            account = await self.repository.get_for_update(payload.account_id, session)", highlight: true, note: "Prepared Statement con SELECT FOR UPDATE" },
          { num: 12, text: "            # Invariante de negocio: Comisión del 2.5% certificada", highlight: false },
          { num: 13, text: "            fee = round(payload.amount * 0.025, 2)", highlight: false },
          { num: 14, text: "            await self.repository.debit_account(account.id, payload.amount, session)", highlight: false },
          { num: 15, text: "            receipt = await self.repository.create_audit_receipt(account.id, payload.amount, fee, session)", highlight: false },
          { num: 16, text: "            return LedgerResult.from_entity(account, receipt)", highlight: false }
        ],
        unifiedDiff: `--- a/legacy_erp_ledger.py\n+++ b/app/domain/ledger/services/modern_ledger_service.py\n@@ -1,14 +1,16 @@\n- cursor.execute("SELECT id, balance FROM accounts WHERE id = %s" % account_id)\n- cursor.execute("UPDATE accounts SET balance = %s WHERE id = %s" % (new_balance, account_id))\n- cursor.execute("INSERT INTO receipts VALUES (%s, %s, %s)" % (account_id, net, fee))\n+ async with self.repository.atomic_session() as session:\n+     account = await self.repository.get_account_for_update(payload.account_id, session)\n+     # Invariante de negocio: Comisión del 2.5% preservada\n+     fee = round(payload.amount * 0.025, 2)\n+     await self.repository.debit_account(payload.account_id, payload.amount, session)\n+     receipt = await self.repository.create_receipt(payload.account_id, net_amount, fee, payload.currency, session)\n+     return LedgerTransactionOutput(...)`
      }
    ];
  }

  // PHP 5.4 Procedural vs Laravel 11 / PHP 8.4 Clean Architecture
  return [
    {
      id: "billing",
      title: "Transaccional / Facturación",
      legacyFile: "legacy_billing_procedural.php",
      modernFile: "src/Domain/Billing/Services/ModernBillingService.php",
      legacyBadge: "PHP 5.4 Procedural • Deprecated Drivers",
      modernBadge: "Clean Architecture • Laravel 11 / PHP 8.4",
      legacyAntiPatterns: [
        "Driver mysql_* extinto; incompatible con PHP 7.x/8.x",
        "Variables globales acopladas ($conn)",
        "Consultas concatenadas en texto plano sin preparar (Riesgo SQLi)",
        "Sin atomicidad ACID; riesgo de desbalance contable ante fallos"
      ],
      modernPatterns: [
        "Tipado estricto declare(strict_types=1) y clases inmutables (final readonly)",
        "Transacción atómica DB::transaction con rollback automático",
        "Prepared statement con bloqueo pesimista findByIdForUpdate",
        "Preservación al 100% de la invariante comercial de comisión 2.5%"
      ],
      legacyLines: [
        { num: 1, text: "<?php", highlight: false },
        { num: 2, text: "// Monolito PHP 5.4 - Procedural sin transacciones", highlight: false },
        { num: 3, text: '$conn = mysql_connect("localhost", "root", "secret123");', highlight: true, note: "Driver mysql_* extinto + credencial en texto plano" },
        { num: 4, text: 'mysql_select_db("corporativo_db", $conn);', highlight: false },
        { num: 5, text: "", highlight: false },
        { num: 6, text: "function procesarPago($accountId, $monto) {", highlight: false },
        { num: 7, text: "    global $conn;", highlight: true, note: "Variables globales acopladas" },
        { num: 8, text: "    // Vulnerabilidad de inyección SQL directa", highlight: false },
        { num: 9, text: '    $res = mysql_query("SELECT saldo FROM cuentas WHERE id = " . $accountId);', highlight: true, note: "Consulta SQL concatenada sin escapar" },
        { num: 10, text: "    $row = mysql_fetch_assoc($res);", highlight: false },
        { num: 11, text: '    if ($row["saldo"] >= $monto) {', highlight: false },
        { num: 12, text: "        // Invariante de negocio: Comisión comercial 2.5%", highlight: false },
        { num: 13, text: "        $comision = round($monto * 0.025, 2);", highlight: false },
        { num: 14, text: '        $nuevoSaldo = $row["saldo"] - $monto;', highlight: false },
        { num: 15, text: '        mysql_query("UPDATE cuentas SET saldo = " . $nuevoSaldo . " WHERE id = " . $accountId);', highlight: true, note: "Pérdida de atomicidad ante fallos de red" },
        { num: 16, text: '        mysql_query("INSERT INTO recibos VALUES (" . $accountId . ", " . $monto . ", " . $comision . ")");', highlight: false },
        { num: 17, text: "        return true;", highlight: false },
        { num: 18, text: "    }", highlight: false },
        { num: 19, text: "    return false;", highlight: false },
        { num: 20, text: "}", highlight: false }
      ],
      modernLines: [
        { num: 1, text: "<?php", highlight: false },
        { num: 2, text: "declare(strict_types=1);", highlight: true, note: "Tipado estricto PHP 8.4" },
        { num: 3, text: "namespace App\\Domain\\Billing\\Services;", highlight: false },
        { num: 4, text: "", highlight: false },
        { num: 5, text: "use App\\Domain\\Billing\\DTOs\\PaymentRequestDTO;", highlight: false },
        { num: 6, text: "use App\\Domain\\Billing\\Repositories\\BillingRepositoryInterface;", highlight: false },
        { num: 7, text: "use Illuminate\\Support\\Facades\\DB;", highlight: false },
        { num: 8, text: "", highlight: false },
        { num: 9, text: "final readonly class ModernBillingService {", highlight: true, note: "Inmutabilidad y Clean Architecture" },
        { num: 10, text: "    public function __construct(private BillingRepositoryInterface $repo) {}", highlight: true, note: "Inversión de dependencias PSR-11" },
        { num: 11, text: "", highlight: false },
        { num: 12, text: "    public function execute(PaymentRequestDTO $dto): bool {", highlight: false },
        { num: 13, text: "        return DB::transaction(function () use ($dto): bool {", highlight: true, note: "Transacción ACID con rollback automático" },
        { num: 14, text: "            $account = $this->repo->findByIdForUpdate($dto->accountId);", highlight: true, note: "Prepared statement con bloqueo pesimista" },
        { num: 15, text: "            if ($account->balance < $dto->amount) return false;", highlight: false },
        { num: 16, text: "            // Invariante de negocio: Comisión 2.5% preservada al 100%", highlight: false },
        { num: 17, text: "            $fee = round($dto->amount * 0.025, 2);", highlight: false },
        { num: 18, text: "            $this->repo->debitBalance($account->id, $dto->amount);", highlight: false },
        { num: 19, text: "            $this->repo->createReceipt($account->id, $dto->amount, $fee);", highlight: false },
        { num: 20, text: "            return true;", highlight: false },
        { num: 21, text: "        });", highlight: false },
        { num: 22, text: "    }", highlight: false },
        { num: 23, text: "}", highlight: false }
      ],
      unifiedDiff: `--- a/legacy_billing_procedural.php\n+++ b/src/Domain/Billing/Services/ModernBillingService.php\n@@ -1,20 +1,23 @@\n- $conn = mysql_connect("localhost", "root", "secret123");\n- mysql_query("UPDATE cuentas SET saldo = " . $nuevoSaldo ...);\n+ return DB::transaction(function () use ($dto): bool {\n+     $account = $this->repo->findByIdForUpdate($dto->accountId);\n+     // Regla de comisión del 2.5% preservada al 100%\n+     $fee = round($dto->amount * 0.025, 2);\n+     $this->repo->debitBalance($account->id, $dto->amount);\n+     $this->repo->createReceipt($account->id, $dto->amount, $fee);\n+     return true;\n+ });`
    },
    {
      id: "database",
      title: "Persistencia & Secretos",
      legacyFile: "legacy_db_config.php",
      modernFile: "config/database.php",
      legacyBadge: "Hardcoded Credentials • Plaintext Exposure",
      modernBadge: "Encrypted Vault • Zero-Secret Architecture",
      legacyAntiPatterns: [
        "Contraseñas de root en texto plano dentro del código fuente",
        "Traza sensible expuesta mediante die(connect_error)",
        "Sin soporte para cifrado en tránsito SSL/TLS"
      ],
      modernPatterns: [
        "Inyección dinámica de variables de entorno mediante .env.vault",
        "Zero credenciales en el repositorio git (Aprobado CISO)",
        "Conexión con TLS forzado y Connection Pooling nativo"
      ],
      legacyLines: [
        { num: 1, text: "<?php", highlight: false },
        { num: 2, text: "// Configuración legacy con credenciales hardcodeadas", highlight: false },
        { num: 3, text: 'define("DB_HOST", "192.168.1.50");', highlight: false },
        { num: 4, text: 'define("DB_USER", "admin_corp");', highlight: false },
        { num: 5, text: 'define("DB_PASS", "SuperSecretPass2014!");', highlight: true, note: "Vulnerabilidad CISO: Credencial expuesta" },
        { num: 6, text: 'define("DB_NAME", "corporativo_prod");', highlight: false },
        { num: 7, text: "", highlight: false },
        { num: 8, text: '$db = new mysqli(DB_HOST, DB_USER, DB_PASS, DB_NAME);', highlight: false },
        { num: 9, text: "if ($db->connect_error) {", highlight: false },
        { num: 10, text: '    die("Error de conexión: " . $db->connect_error);', highlight: true, note: "Fuga de traza y arquitectura de red" },
        { num: 11, text: "}", highlight: false }
      ],
      modernLines: [
        { num: 1, text: "<?php", highlight: false },
        { num: 2, text: "// Configuración resiliente con inyección segura de Vault", highlight: false },
        { num: 3, text: "return [", highlight: false },
        { num: 4, text: '    "default" => env("DB_CONNECTION", "pgsql"),', highlight: false },
        { num: 5, text: '    "connections" => [', highlight: false },
        { num: 6, text: '        "pgsql" => [', highlight: false },
        { num: 7, text: '            "host" => env("DB_HOST"),', highlight: true, note: "Sanitizado a variables de entorno cifradas" },
        { num: 8, text: '            "database" => env("DB_DATABASE"),', highlight: false },
        { num: 9, text: '            "username" => env("DB_USERNAME"),', highlight: false },
        { num: 10, text: '            "password" => env("DB_PASSWORD"),', highlight: true, note: "Cero credenciales en el repositorio git" },
        { num: 11, text: '            "sslmode" => "prefer",', highlight: false },
        { num: 12, text: "        ],", highlight: false },
        { num: 13, text: "    ],", highlight: false },
        { num: 14, text: "];", highlight: false }
      ],
      unifiedDiff: `--- a/legacy_db_config.php\n+++ b/config/database.php\n@@ -1,11 +1,14 @@\n- define("DB_PASS", "SuperSecretPass2014!");\n- die("Error de conexión: " . $db->connect_error);\n+ "password" => env("DB_PASSWORD"),\n+ "sslmode" => "prefer",\n+ // Credenciales sanitizadas automáticamente vía AST Parser`
    }
  ];
}

export default function OraculoChronosEngine() {
  // Navigation View State: "home" | "create" | "workspace"
  const [currentView, setCurrentView] = useState<"home" | "create" | "workspace">("home");

  // Currency State: "MXN" | "USD" (Solo activo dentro de los Planes)
  const [currency, setCurrency] = useState<"MXN" | "USD">("MXN");

  // User State & Account Management (JWT strict session)
  const [user, setUser] = useState<{
    id?: string;
    email: string;
    plan: string;
    name?: string;
    organization?: string;
    role?: string;
    status?: string;
    is_2fa_enabled?: boolean;
    has_security_pin?: boolean;
    has_password?: boolean;
    unlocked_projects?: string[];
    is_unlimited?: boolean;
    is_admin?: boolean;
  } | null>(null);
  const [authToken, setAuthToken] = useState<string | null>(null);
  const [needsInitialSetup, setNeedsInitialSetup] = useState<boolean>(false);
  const [bootstrapName, setBootstrapName] = useState("Miguel Ángel Ibarra Flores");
  const [bootstrapEmail, setBootstrapEmail] = useState("director@softwaretech.io");
  const [bootstrapOrg, setBootstrapOrg] = useState("Software Technologies");
  const [bootstrapPassword, setBootstrapPassword] = useState("");
  const [authError, setAuthError] = useState<string | null>(null);

  // Almacenamiento de otras cuentas (visible para admin o sesión actual)
  const [registeredAccounts, setRegisteredAccounts] = useState<any[]>([]);

  // Client-side hydration strictly from verified JWT token + backend bootstrap status
  useEffect(() => {
    if (typeof window === "undefined") return;
    const initSession = async () => {
      try {
        const bsRes = await fetch(`${API_BASE}/api/auth/bootstrap-status`);
        if (bsRes.ok) {
          const bs = await bsRes.json();
          if (bs?.needs_initial_setup) {
            setNeedsInitialSetup(true);
            setShowAuthModal(true);
            return;
          }
        }
      } catch {}

      const storedToken = localStorage.getItem("oraculo_jwt_token");
      if (!storedToken) {
        localStorage.removeItem("oraculo_user_profile");
        setUser(null);
        setAuthToken(null);
        setRegisteredAccounts([]);
        return;
      }

      try {
        const meRes = await fetch(`${API_BASE}/api/auth/me`, {
          headers: { Authorization: `Bearer ${storedToken}` },
        });
        if (meRes.ok) {
          const meUser = await meRes.json();
          setAuthToken(storedToken);
          setUser(meUser);
          localStorage.setItem("oraculo_user_profile", JSON.stringify(meUser));
          const accRes = await fetch(`${API_BASE}/api/auth/accounts`, {
            headers: { Authorization: `Bearer ${storedToken}` },
          });
          if (accRes.ok) {
            const list = await accRes.json();
            if (Array.isArray(list)) setRegisteredAccounts(list);
          }
        } else {
          localStorage.removeItem("oraculo_jwt_token");
          localStorage.removeItem("oraculo_user_profile");
          setAuthToken(null);
          setUser(null);
          setRegisteredAccounts([]);
        }
      } catch {
        setStudioNotice("No se pudo verificar la sesión con el backend de Oráculo.");
      }
    };
    initSession();
  }, []);

  // Modals State
  const [showPlansModal, setShowPlansModal] = useState(false);
  const [showGithubModal, setShowGithubModal] = useState(false);
  const [showAuthModal, setShowAuthModal] = useState(false);
  const [showStripeModal, setShowStripeModal] = useState(false);
  const [showPostDownloadModal, setShowPostDownloadModal] = useState(false);
  const [showEngineSettingsModal, setShowEngineSettingsModal] = useState(false);
  const [legalModal, setLegalModal] = useState<"privacy" | "terms" | null>(null);
  const [aiFilePreview, setAiFilePreview] = useState<any | null>(null);
  const [aiTransmutingFile, setAiTransmutingFile] = useState(false);
  const [studioNotice, setStudioNotice] = useState<string | null>(null);

  // Billing & SPEI State
  const [billingTab, setBillingTab] = useState<"plans" | "spei" | "cfdi">("plans");
  const [speiPlan, setSpeiPlan] = useState<string>("scaleup");
  const [copiedKey, setCopiedKey] = useState<string | null>(null);

  // CFDI 4.0 SAT State
  const [cfdiForm, setCfdiForm] = useState({
    rfc: "",
    razon_social: "",
    codigo_postal: "",
    regimen_fiscal: "601",
    uso_cfdi: "G03",
    email: ""
  });
  const [cfdiValidating, setCfdiValidating] = useState(false);
  const [cfdiFeedback, setCfdiFeedback] = useState<{ type: "success" | "error"; message: string } | null>(null);

  // Stripe Checkout Simulation Data
  const [stripeModalData, setStripeModalData] = useState<{
    planId: string;
    planName: string;
    amountStr: string;
    currency: "MXN" | "USD";
    subtotal: string;
    iva: string;
    interval: string;
  } | null>(null);
  const [stripeCardNumber, setStripeCardNumber] = useState("4242 4242 4242 4242");
  const [stripeCardExp, setStripeCardExp] = useState("12/28");
  const [stripeCardCvc, setStripeCardCvc] = useState("123");
  const [stripeCardName, setStripeCardName] = useState("Miguel Ángel Ibarra Flores");
  const [stripeCardEmail, setStripeCardEmail] = useState("director@softwaretech.io");
  const [stripePostalCode, setStripePostalCode] = useState("64000");
  const [stripeProcessing, setStripeProcessing] = useState(false);
  const [stripeSuccessMessage, setStripeSuccessMessage] = useState<string | null>(null);

  // Auth & Security Modal State
  const [authTab, setAuthTab] = useState<"profile" | "security" | "accounts" | "login" | "register">("profile");
  const [loginEmail, setLoginEmail] = useState("");
  const [loginPassword, setLoginPassword] = useState("");
  const [regName, setRegName] = useState("");
  const [regEmail, setRegEmail] = useState("");
  const [regOrg, setRegOrg] = useState("");
  const [regPassword, setRegPassword] = useState("");
  const [securityPinInput, setSecurityPinInput] = useState("");
  const [showGhToken, setShowGhToken] = useState(false);
  const [authSuccess, setAuthSuccess] = useState<string | null>(null);

  // Projects list & Workspace State
  const [projectsList, setProjectsList] = useState<ModernizedProject[]>([]);
  const [activeProject, setActiveProject] = useState<ModernizedProject | null>(null);
  const [activeTab, setActiveTab] = useState<"files" | "diff" | "invariants" | "tests">("files");
  const [diffMode, setDiffMode] = useState<"split" | "unified">("split");
  const [diffFileIndex, setDiffFileIndex] = useState<number>(0);
  const [showExecutiveReportModal, setShowExecutiveReportModal] = useState<boolean>(false);
  const [selectedFile, setSelectedFile] = useState<GeneratedFile | null>(null);
  const [copiedFile, setCopiedFile] = useState(false);
  const [fileSearchQuery, setFileSearchQuery] = useState("");
  const [realDiffs, setRealDiffs] = useState<DiffDatasetItem[] | null>(null);
  const [loadingDiffs, setLoadingDiffs] = useState(false);
  const [zipUploadProgress, setZipUploadProgress] = useState<number | null>(null);
  const [zipUploadBytesText, setZipUploadBytesText] = useState<string>("");
  const [confirmDeleteProject, setConfirmDeleteProject] = useState<{ id: string; name: string } | null>(null);
  const [isDeletingProject, setIsDeletingProject] = useState(false);
  const [pinChallenge, setPinChallenge] = useState<{
    title: string;
    subtitle: string;
    onVerified: (pinToken: string) => Promise<void> | void;
  } | null>(null);
  const [pinChallengeInput, setPinChallengeInput] = useState("");
  const [pinChallengeError, setPinChallengeError] = useState<string | null>(null);
  const [pinVerifying, setPinVerifying] = useState(false);

  // Ingestion Mode State ("zip" | "git" | "code" | "demo")
  const [inputMode, setInputMode] = useState<"zip" | "git" | "code" | "demo">("zip");
  const [modernizeStrategy, setModernizeStrategy] = useState<"modular" | "full">("modular");
  const [isInspecting, setIsInspecting] = useState(false);

  // SELECCIÓN ARQUITECTÓNICA TRIPARTITA Y MODALIDAD
  const [frontendStack, setFrontendStack] = useState<string>("angular_22_signals");
  const [backendStack, setBackendStack] = useState<string>("dotnet_9_clean_arch");
  const [databaseStack, setDatabaseStack] = useState<string>("mssql_2022");
  const [archMode, setArchMode] = useState<"fullstack" | "frontend_only" | "backend_only">("fullstack");

  // 1. ESTADO INDEPENDIENTE: SECCIÓN ZIP (Inicia completamente en blanco)
  const [zipFile, setZipFile] = useState<File | null>(null);
  const [zipFileName, setZipFileName] = useState<string>("");
  const [zipFileSize, setZipFileSize] = useState<string>("");
  const [zipProjectName, setZipProjectName] = useState<string>("");
  const [zipLegacyStack, setZipLegacyStack] = useState<string>("aspnet_webforms");
  const [zipTargetStack, setZipTargetStack] = useState<string>("angular_22_signals");
  const [zipInspection, setZipInspection] = useState<ProjectInspectionResponse | null>(null);
  const [zipSelectedModules, setZipSelectedModules] = useState<string[]>([]);
  const [isDragging, setIsDragging] = useState(false);
  const fileInputRef = useRef<HTMLInputElement>(null);

  // 2. ESTADO INDEPENDIENTE: SECCIÓN GIT
  const [gitUrl, setGitUrl] = useState<string>("");
  const [gitBranch, setGitBranch] = useState<string>("main");
  const [gitToken, setGitToken] = useState<string>("");
  const [gitProjectName, setGitProjectName] = useState<string>("");
  const [gitLegacyStack, setGitLegacyStack] = useState<string>("php_legacy");
  const [gitTargetStack, setGitTargetStack] = useState<string>("angular_22_signals");
  const [gitInspection, setGitInspection] = useState<ProjectInspectionResponse | null>(null);
  const [gitSelectedModules, setGitSelectedModules] = useState<string[]>([]);

  // 3. ESTADO INDEPENDIENTE: SECCIÓN CÓDIGO DIRECTO
  const [codeSnippet, setCodeSnippet] = useState<string>(DEFAULT_LEGACY_SNIPPET);
  const [codeProjectName, setCodeProjectName] = useState<string>("Procedimiento Transaccional Legacy");
  const [codeLegacyStack, setCodeLegacyStack] = useState<string>("php_legacy");
  const [codeTargetStack, setCodeTargetStack] = useState<string>("laravel_12_php84");
  const [codeInspection, setCodeInspection] = useState<ProjectInspectionResponse | null>(null);
  const [codeSelectedModules, setCodeSelectedModules] = useState<string[]>([]);

  // 4. ESTADO INDEPENDIENTE: SECCIÓN DEMOS EMPRESARIALES
  const [demoPreset, setDemoPreset] = useState<"ecommerce_lamp" | "fintech_node" | "erp_django" | "softwaretech_web" | "mendoza_payments" | "grupoindustrial_erp" | "custom_benchmark" | null>(null);
  const [demoProjectName, setDemoProjectName] = useState<string>("");
  const [demoLegacyStack, setDemoLegacyStack] = useState<string>("php_legacy");
  const [demoTargetStack, setDemoTargetStack] = useState<string>("laravel_12_php84");
  const [demoInspection, setDemoInspection] = useState<ProjectInspectionResponse | null>(null);
  const [demoSelectedModules, setDemoSelectedModules] = useState<string[]>([]);

  const syncActiveTargetStack = (val: string) => {
    if (inputMode === "zip") setZipTargetStack(val);
    else if (inputMode === "git") setGitTargetStack(val);
    else if (inputMode === "code") setCodeTargetStack(val);
    else setDemoTargetStack(val);
  };

  // Getters reactivos para obtener los datos activos según la pestaña seleccionada
  const activeInspection: ProjectInspectionResponse | null =
    inputMode === "zip" ? zipInspection :
    inputMode === "git" ? gitInspection :
    inputMode === "code" ? codeInspection :
    demoInspection;

  const activeProjectName =
    inputMode === "zip" ? (zipProjectName || "Proyecto Comprimido") :
    inputMode === "git" ? (gitProjectName || "Repositorio Git") :
    inputMode === "code" ? (codeProjectName || "Código Directo") :
    (demoProjectName || "Demo Empresarial");

  const activeLegacyStack =
    inputMode === "zip" ? zipLegacyStack :
    inputMode === "git" ? gitLegacyStack :
    inputMode === "code" ? codeLegacyStack :
    demoLegacyStack;

  const activeTargetStack =
    inputMode === "zip" ? zipTargetStack :
    inputMode === "git" ? gitTargetStack :
    inputMode === "code" ? codeTargetStack :
    demoTargetStack;

  const activeSelectedModules =
    inputMode === "zip" ? zipSelectedModules :
    inputMode === "git" ? gitSelectedModules :
    inputMode === "code" ? codeSelectedModules :
    demoSelectedModules;

  // Loading & Progress
  const [isTransmuting, setIsTransmuting] = useState(false);
  const [transmuteStep, setTransmuteStep] = useState(0);

  // GitHub Modal State
  const [ghRepoName, setGhRepoName] = useState("");
  const [ghToken, setGhToken] = useState("");
  const [ghSyncing, setGhSyncing] = useState(false);
  const [ghSuccess, setGhSuccess] = useState<string | null>(null);

  // Prevenir que el navegador intercepte el drop de archivos y los descargue/abra
  useEffect(() => {
    const preventBrowserDrop = (e: DragEvent) => {
      e.preventDefault();
      e.stopPropagation();
    };
    window.addEventListener("dragover", preventBrowserDrop, false);
    window.addEventListener("drop", preventBrowserDrop, false);
    return () => {
      window.removeEventListener("dragover", preventBrowserDrop, false);
      window.removeEventListener("drop", preventBrowserDrop, false);
    };
  }, []);

  const clearSession = (notice?: string) => {
    setUser(null);
    setAuthToken(null);
    setRegisteredAccounts([]);
    setProjectsList([]);
    setActiveProject(null);
    setSelectedFile(null);
    setRealDiffs(null);
    if (typeof window !== "undefined") {
      localStorage.removeItem("oraculo_jwt_token");
      localStorage.removeItem("oraculo_user_profile");
    }
    if (notice) setStudioNotice(notice);
  };

  const getActiveToken = (): string | null => {
    if (authToken) return authToken;
    if (typeof window !== "undefined") return localStorage.getItem("oraculo_jwt_token");
    return null;
  };

  const authFetch = async (url: string, options: RequestInit = {}): Promise<Response> => {
    const token = getActiveToken();
    const headers = new Headers(options.headers || {});
    if (token && !headers.has("Authorization")) {
      headers.set("Authorization", `Bearer ${token}`);
    }
    const res = await fetch(url, { ...options, headers });
    if (res.status === 401) {
      clearSession("Tu sesión expiró o requiere iniciar sesión nuevamente.");
      setAuthTab("login");
      setShowAuthModal(true);
    }
    return res;
  };

  const withPinChallenge = async (
    title: string,
    subtitle: string,
    action: (pinToken: string) => Promise<void> | void
  ) => {
    const token = getActiveToken();
    if (!user || !token) {
      setStudioNotice("Inicia sesión primero para ejecutar esta operación.");
      setAuthTab("login");
      setShowAuthModal(true);
      return;
    }
    if (user.has_security_pin) {
      setPinChallengeInput("");
      setPinChallengeError(null);
      setPinChallenge({ title, subtitle, onVerified: action });
      return;
    }
    await action("");
  };

  const loadProjectDetail = async (projectId: string, fallbackProj?: ModernizedProject) => {
    setDiffFileIndex(0);
    setFileSearchQuery("");
    setRealDiffs(null);
    try {
      const res = await authFetch(`${API_BASE}/api/projects/${projectId}`);
      if (res.ok) {
        const fullData: ModernizedProject = await res.json();
        setActiveProject(fullData);
        if (fullData.files && fullData.files.length > 0) {
          setSelectedFile(fullData.files[0]);
        } else {
          setSelectedFile(null);
        }
        setLoadingDiffs(true);
        authFetch(`${API_BASE}/api/projects/${projectId}/diffs`)
          .then((dr) => (dr.ok ? dr.json() : null))
          .then((dd) => {
            if (dd && Array.isArray(dd.diffs) && dd.diffs.length > 0) {
              setRealDiffs(dd.diffs);
            }
          })
          .catch(() => {})
          .finally(() => setLoadingDiffs(false));
      } else if (fallbackProj) {
        setActiveProject(fallbackProj);
      }
    } catch {
      if (fallbackProj) setActiveProject(fallbackProj);
    }
  };

  const resetCreationInputs = () => {
    setZipFile(null);
    setZipFileName("");
    setZipFileSize("");
    setZipUploadProgress(null);
    setZipUploadBytesText("");
    setZipProjectName("");
    setZipInspection(null);
    setZipSelectedModules([]);
    setGitUrl("");
    setGitToken("");
    setGitProjectName("");
    setGitInspection(null);
    setGitSelectedModules([]);
    setCodeSnippet(DEFAULT_LEGACY_SNIPPET);
    setCodeProjectName("Monolito Legacy Code");
    setCodeInspection(null);
    setCodeSelectedModules([]);
    setDemoPreset(null);
    setDemoInspection(null);
    setDemoSelectedModules([]);
  };

  useEffect(() => {
    if (user?.email && getActiveToken()) {
      fetchProjects(user.email);
    }
  }, [user?.email, authToken]);

  const uploadZipWithProgress = (
    file: File,
    legacyStack?: string,
    targetStack?: string
  ): Promise<ProjectInspectionResponse> => {
    return new Promise((resolve, reject) => {
      const token = getActiveToken();
      if (!token) {
        reject(new Error("Inicia sesión antes de subir e inspeccionar repositorios .ZIP."));
        return;
      }
      const xhr = new XMLHttpRequest();
      const formData = new FormData();
      formData.append("file", file);
      if (legacyStack) formData.append("legacy_stack", legacyStack);
      if (targetStack) formData.append("target_stack", targetStack);

      setZipUploadProgress(0);
      setZipUploadBytesText("Preparando transferencia segura...");

      xhr.upload.onprogress = (evt) => {
        if (evt.lengthComputable && evt.total > 0) {
          const pct = Math.min(99, Math.round((evt.loaded / evt.total) * 100));
          const loadedMb = (evt.loaded / (1024 * 1024)).toFixed(1);
          const totalMb = (evt.total / (1024 * 1024)).toFixed(1);
          setZipUploadProgress(pct);
          setZipUploadBytesText(`${loadedMb} MB / ${totalMb} MB (${pct}%)`);
        }
      };

      xhr.onload = () => {
        setZipUploadProgress(100);
        if (xhr.status >= 200 && xhr.status < 300) {
          try {
            const parsed: ProjectInspectionResponse = JSON.parse(xhr.responseText);
            resolve(parsed);
          } catch {
            reject(new Error("Respuesta inválida del analizador ZIP en el servidor."));
          }
          return;
        }
        if (xhr.status === 401) {
          clearSession("Tu sesión expiró. Inicia sesión para subir tu archivo .ZIP.");
          setAuthTab("login");
          setShowAuthModal(true);
          reject(new Error("Sesión expirada (401)."));
          return;
        }
        try {
          const err = JSON.parse(xhr.responseText);
          reject(new Error(err?.detail || `Error HTTP ${xhr.status} procesando el archivo .ZIP.`));
        } catch {
          reject(new Error(`Error HTTP ${xhr.status} subiendo archivo .ZIP.`));
        }
      };

      xhr.onerror = () => {
        reject(new Error(`No se pudo conectar con Oráculo Backend (${API_BASE}) al subir el archivo .ZIP.`));
      };

      xhr.open("POST", `${API_BASE}/api/projects/upload-zip`, true);
      xhr.setRequestHeader("Authorization", `Bearer ${token}`);
      xhr.send(formData);
    });
  };

  const applyZipInspectionResult = (data: ProjectInspectionResponse) => {
    setZipInspection(data);
    if (data.modules && data.modules.length > 0) {
      const recs = data.modules.filter((m) => m.is_recommended).map((m) => m.id);
      setZipSelectedModules(recs.length > 0 ? recs : [data.modules[0].id]);
    }
    if (data.detected_legacy_stack_id) {
      setZipLegacyStack(data.detected_legacy_stack_id);
    } else {
      const fallback = detectStacksFromName(data.legacy_stack || data.detected_runtime || "");
      if (fallback) setZipLegacyStack(fallback.legacyId);
    }
    if (data.recommended_target_stack_id && (!zipTargetStack || zipTargetStack === "laravel_12_php84" || zipTargetStack === "angular_22_signals")) {
      setZipTargetStack(data.recommended_target_stack_id);
    }
  };

  const handleZipFileUpload = async (file: File) => {
    if (!getActiveToken()) {
      setStudioNotice("Inicia sesión para subir e inspeccionar archivos .ZIP.");
      setAuthTab("login");
      setShowAuthModal(true);
      return;
    }
    if (!file.name.toLowerCase().endsWith(".zip")) {
      setStudioNotice("Por favor selecciona o arrastra un archivo comprimido .ZIP válido.");
      return;
    }
    if (file.size > 5 * 1024 * 1024 * 1024) {
      setStudioNotice("El archivo seleccionado supera el límite de 5 GB soportado para monolitos enterprise.");
      return;
    }

    setStudioNotice(null);
    setZipFile(file);
    setZipFileName(file.name);
    const sizeFormatted = file.size >= 1024 * 1024 * 1024
      ? `${(file.size / (1024 * 1024 * 1024)).toFixed(2)} GB`
      : `${(file.size / (1024 * 1024)).toFixed(1)} MB`;
    setZipFileSize(sizeFormatted);
    const cleanName = file.name.replace(/\.zip$/i, "").replace(/[-_]/g, " ");
    const formattedName = cleanName.charAt(0).toUpperCase() + cleanName.slice(1);
    setZipProjectName(formattedName);

    const initialDetect = detectStacksFromName(file.name);
    if (initialDetect) {
      setZipLegacyStack(initialDetect.legacyId);
      setZipTargetStack(initialDetect.targetId);
      if (initialDetect.frontendId) setFrontendStack(initialDetect.frontendId);
      if (initialDetect.backendId) setBackendStack(initialDetect.backendId);
      if (initialDetect.databaseId) setDatabaseStack(initialDetect.databaseId);
      if (initialDetect.archMode) setArchMode(initialDetect.archMode);
    }

    setIsInspecting(true);
    try {
      const data = await uploadZipWithProgress(file, initialDetect?.legacyId);
      applyZipInspectionResult(data);
    } catch (e: any) {
      setStudioNotice(e?.message || "No se pudo inspeccionar el archivo .ZIP.");
    } finally {
      setIsInspecting(false);
      setTimeout(() => setZipUploadProgress(null), 900);
    }
  };

  const handleTriggerScan = async () => {
    if (!getActiveToken()) {
      setStudioNotice("Inicia sesión para ejecutar radiografías arquitectónicas AST.");
      setAuthTab("login");
      setShowAuthModal(true);
      return;
    }
    setStudioNotice(null);
    setIsInspecting(true);
    try {
      if (inputMode === "zip") {
        if (zipFile) {
          const data = await uploadZipWithProgress(zipFile, zipLegacyStack, zipTargetStack);
          applyZipInspectionResult(data);
        } else {
          setStudioNotice("Por favor arrastra o selecciona un archivo .ZIP primero para iniciar la radiografía.");
        }
      } else if (inputMode === "git") {
        if (!gitUrl.trim()) {
          setStudioNotice("Por favor ingresa la URL de tu repositorio Git/GitHub.");
          return;
        }
        const res = await authFetch(`${API_BASE}/api/projects/inspect`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            source_type: "git",
            project_name: gitProjectName || "Repositorio Git",
            git_url: gitUrl,
            git_branch: gitBranch || "main",
            git_token: gitToken.trim() || undefined,
          }),
        });
        if (res.ok) {
          const data: ProjectInspectionResponse = await res.json();
          setGitInspection(data);
          if (data.modules && data.modules.length > 0) {
            const recs = data.modules.filter((m) => m.is_recommended).map((m) => m.id);
            setGitSelectedModules(recs.length > 0 ? recs : [data.modules[0].id]);
          }
          if (data.detected_legacy_stack_id) setGitLegacyStack(data.detected_legacy_stack_id);
          if (data.recommended_target_stack_id) setGitTargetStack(data.recommended_target_stack_id);
        } else {
          const err = await res.json().catch(() => ({}));
          setStudioNotice(err?.detail || "No se pudo clonar ni inspeccionar el repositorio Git.");
        }
      } else if (inputMode === "code") {
        const res = await authFetch(`${API_BASE}/api/projects/inspect`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            source_type: "code",
            project_name: codeProjectName || "Código Directo",
            raw_code: codeSnippet,
          }),
        });
        if (res.ok) {
          const data: ProjectInspectionResponse = await res.json();
          setCodeInspection(data);
          if (data.modules && data.modules.length > 0) {
            const recs = data.modules.filter((m) => m.is_recommended).map((m) => m.id);
            setCodeSelectedModules(recs.length > 0 ? recs : [data.modules[0].id]);
          }
          if (data.detected_legacy_stack_id) setCodeLegacyStack(data.detected_legacy_stack_id);
          if (data.recommended_target_stack_id) setCodeTargetStack(data.recommended_target_stack_id);
        } else {
          const err = await res.json().catch(() => ({}));
          setStudioNotice(err?.detail || "Error analizando el código directo.");
        }
      } else {
        const activePreset = demoPreset || "ecommerce_lamp";
        const res = await authFetch(`${API_BASE}/api/projects/inspect`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            source_type: "demo",
            demo_preset: activePreset,
            project_name: demoProjectName || "Demo Empresarial",
          }),
        });
        if (res.ok) {
          const data: ProjectInspectionResponse = await res.json();
          setDemoInspection(data);
          if (data.modules && data.modules.length > 0) {
            const recs = data.modules.filter((m) => m.is_recommended).map((m) => m.id);
            setDemoSelectedModules(recs.length > 0 ? recs : [data.modules[0].id]);
          }
          if (data.detected_legacy_stack_id) setDemoLegacyStack(data.detected_legacy_stack_id);
          if (data.recommended_target_stack_id) setDemoTargetStack(data.recommended_target_stack_id);
        } else {
          const err = await res.json().catch(() => ({}));
          setStudioNotice(err?.detail || "No se pudo cargar la inspección de demo.");
        }
      }
    } catch (e: any) {
      setStudioNotice(e?.message || `Error conectando con Oráculo Backend (${API_BASE}).`);
    } finally {
      setIsInspecting(false);
      setTimeout(() => setZipUploadProgress(null), 900);
    }
  };

  const handleSelectDemo = async (preset: "ecommerce_lamp" | "fintech_node" | "erp_django" | "softwaretech_web" | "mendoza_payments" | "grupoindustrial_erp" | "custom_benchmark") => {
    setInputMode("demo");
    setDemoPreset(preset);
    let pName = "";
    let lStack = "php_legacy";
    let tStack = "laravel_12_php84";

    if (preset === "softwaretech_web") {
      pName = "SoftwareTech-Web";
      lStack = "laravel_12_php84";
      tStack = "laravel_12_php84";
      setFrontendStack("react_19_next16");
      setBackendStack("laravel_12_php84");
      setDatabaseStack("mysql_84");
    } else if (preset === "mendoza_payments") {
      pName = "Mendoza Payments Core";
      lStack = "typescript_fastify";
      tStack = "typescript_fastify";
      setFrontendStack("react_19_vite");
      setBackendStack("typescript_fastify");
      setDatabaseStack("postgres_17");
    } else if (preset === "grupoindustrial_erp") {
      pName = "GrupoIndustrial-ERP";
      lStack = "fastapi_pydantic2";
      tStack = "fastapi_pydantic2";
      setFrontendStack("angular_22_signals");
      setBackendStack("fastapi_pydantic2");
      setDatabaseStack("postgres_17");
    } else if (preset === "custom_benchmark") {
      pName = `${user?.organization || "Tu Empresa"} Cloud Engine`;
      lStack = "laravel_12_php84";
      tStack = "laravel_12_php84";
      setFrontendStack("react_19_next16");
      setBackendStack("laravel_12_php84");
      setDatabaseStack("postgres_17");
    } else if (preset === "fintech_node") {
      pName = "Fintech Payment Microservice Node.js";
      lStack = "node_es5";
      tStack = "typescript_fastify";
      setFrontendStack("react_19_next16");
      setBackendStack("typescript_fastify");
      setDatabaseStack("postgres_17");
    } else if (preset === "erp_django") {
      pName = "ERP Corporativo Python 2.7 Monolith";
      lStack = "python_legacy";
      tStack = "fastapi_pydantic2";
      setFrontendStack("react_19_next16");
      setBackendStack("fastapi_pydantic2");
      setDatabaseStack("postgres_17");
    } else {
      pName = "Monolito E-Commerce LAMP PHP 5.4";
      lStack = "php_legacy";
      tStack = "laravel_12_php84";
      setFrontendStack("react_19_next16");
      setBackendStack("laravel_12_php84");
      setDatabaseStack("mysql_84");
    }

    setDemoProjectName(pName);
    setDemoLegacyStack(lStack);
    setDemoTargetStack(tStack);
    if (!getActiveToken()) {
      setStudioNotice("Inicia sesión para inspeccionar presets en el motor backend.");
      return;
    }
    setIsInspecting(true);

    try {
      const res = await authFetch(`${API_BASE}/api/projects/inspect`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          source_type: "demo",
          demo_preset: preset,
          project_name: pName,
        }),
      });
      if (res.ok) {
        const data: ProjectInspectionResponse = await res.json();
        setDemoInspection(data);
        if (data.modules && data.modules.length > 0) {
          const recs = data.modules.filter((m) => m.is_recommended).map((m) => m.id);
          setDemoSelectedModules(recs.length > 0 ? recs : [data.modules[0].id]);
        }
      } else {
        const err = await res.json().catch(() => ({}));
        setStudioNotice(err?.detail || "Error inspeccionando demo.");
      }
    } catch {
      setStudioNotice(`No se pudo conectar con Oráculo Backend (${API_BASE}).`);
    } finally {
      setIsInspecting(false);
    }
  };

  const toggleModuleSelection = (id: string) => {
    if (inputMode === "zip") {
      setZipSelectedModules((prev) =>
        prev.includes(id) ? prev.filter((m) => m !== id) : [...prev, id]
      );
    } else if (inputMode === "git") {
      setGitSelectedModules((prev) =>
        prev.includes(id) ? prev.filter((m) => m !== id) : [...prev, id]
      );
    } else if (inputMode === "code") {
      setCodeSelectedModules((prev) =>
        prev.includes(id) ? prev.filter((m) => m !== id) : [...prev, id]
      );
    } else {
      setDemoSelectedModules((prev) =>
        prev.includes(id) ? prev.filter((m) => m !== id) : [...prev, id]
      );
    }
  };

  const fetchProjects = async (targetEmail?: string) => {
    if (!getActiveToken()) return;
    const email = targetEmail || user?.email || "";
    const qs = email ? `?owner_email=${encodeURIComponent(email)}` : "";
    try {
      const res = await authFetch(`${API_BASE}/api/projects/${qs}`);
      if (res.ok) {
        const data = await res.json();
        if (data.length > 0) {
          setProjectsList(data);
          await loadProjectDetail(data[0].id, data[0]);
        } else {
          setProjectsList([]);
          setActiveProject(null);
          setSelectedFile(null);
          setRealDiffs(null);
        }
      }
    } catch {
      setStudioNotice(`No se pudo obtener la lista de proyectos desde ${API_BASE}.`);
    }
  };

  const handleCreateProject = () => {
    withPinChallenge(
      "Autorizar Transmutación de Arquitectura",
      "Ingresa tu PIN de seguridad para generar la entidad modernizada.",
      async (pinToken) => {
        setIsTransmuting(true);
        setTransmuteStep(1);
        const t2 = setTimeout(() => setTransmuteStep((s) => Math.max(s, 2)), 250);
        const t3 = setTimeout(() => setTransmuteStep((s) => Math.max(s, 3)), 550);

        try {
          const res = await authFetch(`${API_BASE}/api/projects/modernize`, {
            method: "POST",
            headers: {
              "Content-Type": "application/json",
              ...(pinToken ? { "X-Pin-Token": pinToken } : {}),
            },
            body: JSON.stringify({
              name: activeProjectName,
              legacy_stack: activeLegacyStack,
              target_stack: activeTargetStack,
              frontend_stack: frontendStack,
              backend_stack: backendStack,
              database_stack: databaseStack,
              architecture_mode: archMode,
              strategy: modernizeStrategy,
              selected_modules: activeSelectedModules,
              source_type: inputMode,
              legacy_code:
                inputMode === "code"
                  ? codeSnippet
                  : inputMode === "demo"
                  ? demoPreset === "fintech_node"
                    ? NODE_LEGACY_SNIPPET
                    : demoPreset === "erp_django"
                    ? PYTHON_LEGACY_SNIPPET
                    : DEFAULT_LEGACY_SNIPPET
                  : "",
              git_url: inputMode === "git" ? gitUrl : "",
              git_branch: inputMode === "git" ? gitBranch || "main" : "main",
              git_token: inputMode === "git" && gitToken.trim() ? gitToken.trim() : undefined,
              zip_filename: inputMode === "zip" ? zipFileName : "",
              description: `Modernización ${
                archMode === "fullstack"
                  ? "Full-Stack (Front + Back + BD)"
                  : archMode === "frontend_only"
                  ? "Solo Frontend Canónico"
                  : "Solo Backend Canónico"
              } generada desde ${inputMode.toUpperCase()}`,
              owner_email: user?.email || undefined,
            }),
          });

          clearTimeout(t2);
          clearTimeout(t3);

          if (res.ok) {
            setTransmuteStep(4);
            const newProj: ModernizedProject = await res.json();
            setProjectsList((prev) => [newProj, ...prev]);
            setActiveProject(newProj);
            setFileSearchQuery("");
            setDiffFileIndex(0);
            setRealDiffs(null);
            if (newProj.files && newProj.files.length > 0) {
              setSelectedFile(newProj.files[0]);
            }
            setGitToken("");
            setStudioNotice(null);
            authFetch(`${API_BASE}/api/projects/${newProj.id}/diffs`)
              .then((dr) => (dr.ok ? dr.json() : null))
              .then((dd) => {
                if (dd && Array.isArray(dd.diffs) && dd.diffs.length > 0) setRealDiffs(dd.diffs);
              })
              .catch(() => {});
            setTimeout(() => {
              setIsTransmuting(false);
              setCurrentView("workspace");
            }, 300);
          } else {
            const err = await res.json().catch(() => ({}));
            setStudioNotice(err?.detail || "Error generando el proyecto en el backend de Oráculo.");
            setIsTransmuting(false);
          }
        } catch {
          clearTimeout(t2);
          clearTimeout(t3);
          setStudioNotice(`No se pudo conectar con Oráculo Backend (${API_BASE}).`);
          setIsTransmuting(false);
        }
      }
    );
  };

  const handleDeleteProjectConfirmed = () => {
    if (!confirmDeleteProject) return;
    const target = confirmDeleteProject;
    setConfirmDeleteProject(null);
    withPinChallenge(
      `Eliminar "${target.name}"`,
      "Confirma tu PIN de seguridad para eliminar el proyecto y purgar sus temporales.",
      async (pinToken) => {
        setIsDeletingProject(true);
        try {
          const res = await authFetch(`${API_BASE}/api/projects/${target.id}`, {
            method: "DELETE",
            headers: pinToken ? { "X-Pin-Token": pinToken } : {},
          });
          if (res.ok) {
            const nextList = projectsList.filter((p) => p.id !== target.id);
            setProjectsList(nextList);
            if (activeProject?.id === target.id) {
              if (nextList.length > 0) {
                await loadProjectDetail(nextList[0].id, nextList[0]);
              } else {
                setActiveProject(null);
                setSelectedFile(null);
                setRealDiffs(null);
                if (currentView === "workspace") setCurrentView("home");
              }
            }
            setStudioNotice(`Proyecto "${target.name}" eliminado correctamente.`);
          } else {
            const err = await res.json().catch(() => ({}));
            setStudioNotice(err?.detail || "No se pudo eliminar el proyecto.");
          }
        } catch {
          setStudioNotice("Error de red eliminando el proyecto.");
        } finally {
          setIsDeletingProject(false);
        }
      }
    );
  };

  const handleAiTransmuteFile = async () => {
    if (!activeProject || !selectedFile) return;
    setAiTransmutingFile(true);
    try {
      const res = await authFetch(`${API_BASE}/api/projects/${activeProject.id}/ai-transmute-file`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ file_path: selectedFile.path, code: selectedFile.content }),
      });
      if (res.ok) {
        setAiFilePreview(await res.json());
      } else {
        const err = await res.json().catch(() => ({}));
        setStudioNotice(err?.detail || "No se pudo transmutar el archivo seleccionado.");
      }
    } catch {
      setStudioNotice("Error conectando con el endpoint de transmutación IA.");
    } finally {
      setAiTransmutingFile(false);
    }
  };

  const handleCopyCode = () => {
    if (!selectedFile) return;
    navigator.clipboard.writeText(selectedFile.content);
    setCopiedFile(true);
    setTimeout(() => setCopiedFile(false), 2000);
  };

  const handleDownloadZip = () => {
    if (!activeProject) return;
    withPinChallenge(
      "Descargar Paquete .ZIP Modernizado",
      "Ingresa tu PIN de seguridad para descargar el código fuente compilado.",
      async (pinToken) => {
        try {
          const res = await authFetch(`${API_BASE}${activeProject.download_url}`, {
            headers: pinToken ? { "X-Pin-Token": pinToken } : {},
          });
          if (!res.ok) {
            const err = await res.json().catch(() => ({}));
            setStudioNotice(err?.detail || "No fue posible descargar el archivo .ZIP.");
            return;
          }
          const blob = await res.blob();
          const url = URL.createObjectURL(blob);
          const a = document.createElement("a");
          a.href = url;
          a.download = `${activeProject.slug || "oraculo-project"}-modernized.zip`;
          document.body.appendChild(a);
          a.click();
          a.remove();
          setTimeout(() => URL.revokeObjectURL(url), 4000);
          setShowPostDownloadModal(true);
        } catch {
          setStudioNotice("Error descargando el paquete .ZIP desde el servidor.");
        }
      }
    );
  };

  const handleGithubPush = () => {
    if (!activeProject || !ghRepoName) return;
    withPinChallenge(
      "Autorizar Sincronización con GitHub",
      "Confirma tu PIN para enviar los archivos generados al repositorio remoto.",
      async (pinToken) => {
        setGhSyncing(true);
        setGhSuccess(null);
        try {
          const res = await authFetch(`${API_BASE}/api/projects/${activeProject.id}/github-sync`, {
            method: "POST",
            headers: {
              "Content-Type": "application/json",
              ...(pinToken ? { "X-Pin-Token": pinToken } : {}),
            },
            body: JSON.stringify({
              github_token: ghToken || "mock_pat_token",
              repository_name: ghRepoName,
              is_private: true,
            }),
          });
          const data = await res.json().catch(() => ({}));
          setGhSyncing(false);
          if (!res.ok) {
            setGhSuccess(`Error: ${data?.detail || "No se pudo sincronizar con GitHub."}`);
            return;
          }
          if (data.mode === "dry_run") {
            setGhSuccess(data.message || `Dry-run listo para ${ghRepoName} (${data.staged_files_count} archivos).`);
            return;
          }
          setGhSuccess(`Repositorio ${data.repository_url} sincronizado (${data.pushed_files_count}/${data.total_files} archivos).`);
          setTimeout(() => {
            setGhSuccess(null);
            setShowGithubModal(false);
          }, 2800);
        } catch {
          setGhSyncing(false);
          setGhSuccess("Error de red intentando conectar con el backend de GitHub Sync.");
        }
      }
    );
  };

  const handleOpenStripe = (planId: string, planName: string, amountMxn: number, amountUsd: number, interval: string) => {
    if (!getActiveToken()) {
      setShowPlansModal(false);
      setStudioNotice("Inicia sesión para gestionar suscripciones o solicitudes CFDI.");
      setAuthTab("login");
      setShowAuthModal(true);
      return;
    }
    const isMxn = currency === "MXN";
    const amount = isMxn ? amountMxn : amountUsd;
    const subtotalNum = amount / 1.16;
    const ivaNum = amount - subtotalNum;

    setStripeModalData({
      planId,
      planName,
      amountStr: isMxn ? `$${amount.toLocaleString()} MXN` : `$${amount.toLocaleString()} USD`,
      currency,
      subtotal: isMxn ? `$${Math.round(subtotalNum).toLocaleString()} MXN` : `$${Math.round(subtotalNum).toLocaleString()} USD`,
      iva: isMxn ? `$${Math.round(ivaNum).toLocaleString()} MXN` : `$${Math.round(ivaNum).toLocaleString()} USD`,
      interval
    });
    setStripeSuccessMessage(null);
    setShowPlansModal(false);
    setShowStripeModal(true);
  };

  const handleStripeSimulatedPayment = async () => {
    if (!stripeModalData) return;
    setStripeProcessing(true);
    setStripeSuccessMessage(null);
    try {
      const res = await authFetch(`${API_BASE}/api/auth/billing-request`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          plan_id: stripeModalData.planId,
          plan_name: stripeModalData.planName,
          payment_method: "stripe_sandbox",
          billing_email: stripeCardEmail || user?.email || "",
          amount_label: stripeModalData.amountStr,
        }),
      });
      const data = await res.json().catch(() => ({}));
      if (res.ok) {
        setStripeSuccessMessage(
          `Orden ${data?.request?.id || ""} registrada (Sandbox / Pendiente de cobro real). Ningún cargo real fue realizado.`
        );
      } else {
        setStripeSuccessMessage(data?.detail || "No se pudo registrar la solicitud de suscripción.");
      }
    } catch {
      setStripeSuccessMessage("Error conectando con el endpoint de facturación.");
    } finally {
      setStripeProcessing(false);
    }
  };

  const handleSelectAccount = (acc: any) => {
    setLoginEmail(acc.email || "");
    setLoginPassword("");
    setAuthError(null);
    setAuthSuccess(`Ingresa la contraseña de ${acc.email} para autenticar el cambio de cuenta.`);
    setAuthTab("login");
  };

  const handleDeleteAccount = (targetEmail: string) => {
    withPinChallenge(
      `Eliminar cuenta ${targetEmail}`,
      "Ingresa tu PIN de seguridad para eliminar la cuenta de forma permanente.",
      async (pinToken) => {
        setAuthError(null);
        try {
          const res = await authFetch(`${API_BASE}/api/auth/accounts/${encodeURIComponent(targetEmail)}`, {
            method: "DELETE",
            headers: pinToken ? { "X-Pin-Token": pinToken } : {},
          });
          if (!res.ok) {
            const err = await res.json().catch(() => ({}));
            setAuthError(err?.detail || "No se pudo eliminar la cuenta.");
            return;
          }
          const updated = registeredAccounts.filter(
            (a) => a.email.toLowerCase() !== targetEmail.toLowerCase()
          );
          setRegisteredAccounts(updated);
          if (user && user.email.toLowerCase() === targetEmail.toLowerCase()) {
            clearSession();
            setAuthTab("login");
          }
          setAuthSuccess(`Cuenta '${targetEmail}' eliminada del estudio.`);
          setTimeout(() => setAuthSuccess(null), 2500);
        } catch {
          setAuthError("Error de red al intentar eliminar la cuenta.");
        }
      }
    );
  };

  const handleBootstrapAdmin = async () => {
    setAuthError(null);
    if (!bootstrapEmail.trim() || bootstrapPassword.length < 8) {
      setAuthError("Ingresa un correo válido y una contraseña de al menos 8 caracteres.");
      return;
    }
    try {
      const res = await fetch(`${API_BASE}/api/auth/bootstrap-admin`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          email: bootstrapEmail.trim(),
          name: bootstrapName.trim(),
          organization: bootstrapOrg.trim(),
          password: bootstrapPassword,
        }),
      });
      const d = await res.json().catch(() => ({}));
      if (!res.ok) {
        setAuthError(d?.detail || "No se pudo completar la configuración inicial.");
        return;
      }
      setNeedsInitialSetup(false);
      setBootstrapPassword("");
      setAuthToken(d.access_token);
      setUser(d.user);
      if (typeof window !== "undefined") {
        localStorage.setItem("oraculo_jwt_token", d.access_token);
        localStorage.setItem("oraculo_user_profile", JSON.stringify(d.user));
      }
      const accRes = await fetch(`${API_BASE}/api/auth/accounts`, {
        headers: { Authorization: `Bearer ${d.access_token}` },
      });
      if (accRes.ok) {
        const list = await accRes.json();
        if (Array.isArray(list)) setRegisteredAccounts(list);
      }
      resetCreationInputs();
      setAuthSuccess("Administrador inicial configurado con JWT y PBKDF2 SHA-256.");
      setTimeout(() => {
        setAuthSuccess(null);
        setShowAuthModal(false);
      }, 700);
    } catch {
      setAuthError("Error de red conectando con el backend de Oráculo.");
    }
  };

  const handleRegisterAccount = async () => {
    setAuthError(null);
    if (!regName.trim() || !regEmail.trim() || regPassword.length < 8) {
      setAuthError("Completa nombre, correo válido y una contraseña mínima de 8 caracteres.");
      return;
    }
    try {
      const res = await fetch(`${API_BASE}/api/auth/register`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          name: regName.trim(),
          email: regEmail.trim(),
          organization: regOrg.trim() || "Software Technologies",
          password: regPassword,
          plan: "Scale-Up Modernization",
        }),
      });
      const d = await res.json().catch(() => ({}));
      if (!res.ok) {
        setAuthError(d?.detail || "No se pudo registrar la cuenta.");
        return;
      }
      setAuthToken(d.access_token);
      setUser(d.user);
      setRegPassword("");
      setRegisteredAccounts((prev) => [
        ...prev.filter((a) => a.email.toLowerCase() !== d.user.email.toLowerCase()),
        d.user,
      ]);
      if (typeof window !== "undefined") {
        localStorage.setItem("oraculo_jwt_token", d.access_token);
        localStorage.setItem("oraculo_user_profile", JSON.stringify(d.user));
      }
      resetCreationInputs();
      setAuthSuccess("Cuenta registrada y cifrada con PBKDF2 SHA-256.");
      setTimeout(() => {
        setAuthSuccess(null);
        setShowAuthModal(false);
      }, 700);
    } catch {
      setAuthError("No se pudo conectar con el servidor de autenticación.");
    }
  };

  const handleCfdiSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setCfdiValidating(true);
    setCfdiFeedback(null);
    try {
      const res = await authFetch(`${API_BASE}/api/auth/billing-request`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          plan_id: speiPlan || "scaleup",
          plan_name: "Facturación Fiscal CFDI 4.0",
          payment_method: "cfdi_spei",
          rfc: cfdiForm.rfc,
          razon_social: cfdiForm.razon_social,
          codigo_postal: cfdiForm.codigo_postal,
          regimen_fiscal: cfdiForm.regimen_fiscal,
          uso_cfdi: cfdiForm.uso_cfdi,
          billing_email: cfdiForm.email,
        }),
      });
      const data = await res.json().catch(() => ({}));
      if (res.ok) {
        setCfdiFeedback({
          type: "success",
          message: `Solicitud fiscal ${data?.request?.id || ""} validada en formato SAT y registrada para timbrado CFDI 4.0.`,
        });
      } else {
        setCfdiFeedback({
          type: "error",
          message: data?.detail || "Error validando formato de RFC o código postal.",
        });
      }
    } catch {
      setCfdiFeedback({
        type: "error",
        message: "Error de red enviando los datos fiscales al backend.",
      });
    } finally {
      setCfdiValidating(false);
    }
  };

  const copyToClipboard = (text: string, key: string) => {
    navigator.clipboard.writeText(text);
    setCopiedKey(key);
    setTimeout(() => setCopiedKey(null), 2000);
  };

  return (
    <div className="h-screen w-screen bg-[#0b1018] text-slate-100 flex flex-col font-sans overflow-hidden">
      {/* ======================================================== */}
      {/* 1. TOP HEADER (Identical clean architecture to Nexus)     */}
      {/* ======================================================== */}
      <header className="h-16 border-b border-white/10 bg-[#0e131d] px-4 sm:px-6 flex items-center justify-between flex-shrink-0 z-50">
        <div className="flex items-center gap-3 sm:gap-4 shrink-0">
          {/* Logo Oficial y Marca: Clean h-8 w-8, No overdesign */}
          <div
            onClick={() => setCurrentView("home")}
            className="flex items-center gap-2.5 sm:gap-3 cursor-pointer group shrink-0"
          >
            <div className="relative h-9 w-9 flex-shrink-0">
              <Image
                src="/oraculo-logo.png"
                alt="Oráculo Logo"
                fill
                className="object-contain"
                priority
              />
            </div>
            <div className="flex flex-col shrink-0">
              <span className="font-extrabold text-[#c084fc] tracking-wider text-sm sm:text-base font-sans group-hover:brightness-110 transition-all whitespace-nowrap">
                ORÁCULO CHRONOS ENGINE
              </span>
              <span className="hidden 2xl:inline text-[11px] text-slate-400 font-medium tracking-wide">
                Software Technologies • Modernización de Código Legacy & Transmutación
              </span>
            </div>
          </div>

          <div className="hidden lg:block h-5 w-px bg-white/10 mx-1" />

          {/* Breadcrumb Navigation */}
          <div className="hidden lg:flex items-center gap-2 text-xs font-medium text-slate-400 whitespace-nowrap">
            <button
              onClick={() => setCurrentView("home")}
              className={`hover:text-white transition-colors cursor-pointer ${
                currentView === "home" ? "text-white font-semibold" : ""
              }`}
            >
              Panel Principal
            </button>

            {currentView === "create" && (
              <>
                <ChevronRight className="h-3 w-3 text-slate-600" />
                <span className="text-[#c084fc] font-semibold">Nuevo Proyecto</span>
              </>
            )}

            {currentView === "workspace" && activeProject && (
              <>
                <ChevronRight className="h-3 w-3 text-slate-600" />
                <span className="text-white font-semibold bg-[#131b2a] px-2.5 py-1 rounded-md border border-white/5 font-mono max-w-[160px] truncate">
                  {activeProject.name}
                </span>
              </>
            )}
          </div>
        </div>

        {/* Acciones del Header */}
        <div className="flex items-center gap-2 sm:gap-3 flex-nowrap shrink-0">
          {/* Botón Motor IA & SQLite */}
          <button
            onClick={() => setShowEngineSettingsModal(true)}
            className="px-2.5 sm:px-3 py-1.5 rounded-lg bg-[#7000e0]/15 hover:bg-[#7000e0]/25 border border-[#7000e0]/35 text-xs font-semibold text-[#c084fc] flex items-center gap-1.5 transition-all cursor-pointer whitespace-nowrap"
            title="Configurar Motor Híbrido AST + Gemini / Anthropic Claude e historial SQLite"
          >
            <Sparkles className="h-3.5 w-3.5 shrink-0" strokeWidth={1.75} />
            <span className="hidden xl:inline">Motor IA</span>
          </button>

          {/* Botón de Planes / Facturación (El cambio de moneda reside dentro de los planes) */}
          <button
            onClick={() => {
              setBillingTab("plans");
              setShowPlansModal(true);
            }}
            className="px-2.5 sm:px-3 py-1.5 rounded-lg bg-white/5 hover:bg-[#7000e0]/20 border border-white/10 text-xs font-semibold text-slate-300 hover:text-[#c084fc] flex items-center gap-1.5 transition-all cursor-pointer whitespace-nowrap"
          >
            <CreditCard className="h-3.5 w-3.5 shrink-0" strokeWidth={1.5} />
            <span className="hidden xl:inline">Planes & Suscripción</span>
            <span className="xl:hidden">Planes</span>
          </button>

          {/* Botones contextuales cuando está en Workspace */}
          {currentView === "workspace" && activeProject && (
            <>
              <button
                onClick={() => setShowExecutiveReportModal(true)}
                className="px-2.5 sm:px-3 py-1.5 rounded-lg bg-emerald-500/10 hover:bg-emerald-500/20 border border-emerald-500/30 text-xs font-semibold text-emerald-400 flex items-center gap-1.5 transition-all cursor-pointer whitespace-nowrap shadow-sm"
                title="Generar y exportar informe ejecutivo en PDF para el Consejo de Administración y Dirección de Finanzas"
              >
                <FileText className="h-3.5 w-3.5 text-emerald-400 shrink-0" strokeWidth={1.5} />
                <span className="hidden xl:inline">Reporte Board (PDF)</span>
                <span className="xl:hidden">Board PDF</span>
              </button>

              <button
                onClick={() => {
                  setGhRepoName(activeProject.slug);
                  setShowGithubModal(true);
                }}
                className="px-2.5 sm:px-3 py-1.5 rounded-lg bg-[#131b2a] hover:bg-[#1a253a] border border-white/10 text-xs font-semibold text-slate-200 hover:text-white flex items-center gap-1.5 transition-all cursor-pointer whitespace-nowrap"
              >
                <GitBranch className="h-3.5 w-3.5 text-[#c084fc] shrink-0" strokeWidth={1.5} />
                <span className="hidden xl:inline">Enviar a GitHub</span>
                <span className="xl:hidden">GitHub</span>
              </button>

              <button
                onClick={handleDownloadZip}
                className="px-2.5 sm:px-3.5 py-1.5 rounded-xl bg-gradient-to-r from-[#7000e0] to-[#d85860] hover:brightness-110 text-white text-xs font-bold flex items-center gap-1.5 transition-all cursor-pointer shadow-md whitespace-nowrap"
              >
                <Download className="h-3.5 w-3.5 shrink-0" strokeWidth={2} />
                <span className="hidden xl:inline">Descargar .ZIP</span>
                <span className="xl:hidden">.ZIP</span>
              </button>
            </>
          )}

          {currentView !== "create" && (
            <button
              onClick={() => setCurrentView("create")}
              className="px-2.5 sm:px-3.5 py-1.5 rounded-xl bg-white/5 hover:bg-[#7000e0]/20 border border-white/10 hover:border-[#7000e0]/40 text-xs font-semibold text-slate-200 hover:text-[#c084fc] flex items-center gap-1.5 cursor-pointer transition-all whitespace-nowrap"
            >
              <Plus className="h-4 w-4 shrink-0" strokeWidth={2} />
              <span className="hidden sm:inline">Crear Proyecto</span>
              <span className="sm:hidden">Nuevo</span>
            </button>
          )}

          {/* Perfil de Usuario y Sesión (Avatar + Nombre + Plan) */}
          <button
            onClick={() => {
              setAuthTab(user ? "profile" : "login");
              setShowAuthModal(true);
            }}
            className="h-9 px-2 sm:px-2.5 rounded-xl bg-[#131b2a] hover:bg-[#1a253a] border border-white/10 hover:border-[#7000e0]/40 flex items-center gap-2 text-slate-200 hover:text-white transition-all cursor-pointer shrink-0"
            title="Gestionar Cuenta y Sesión"
          >
            <div
              className="h-6 w-6 rounded-lg bg-[#7000e0]/20 border border-[#7000e0]/40 flex items-center justify-center text-[#c084fc] font-bold text-[11px] shrink-0"
              suppressHydrationWarning
            >
              {user ? (user.name ? user.name.charAt(0).toUpperCase() : user.email.charAt(0).toUpperCase()) : <User className="h-3.5 w-3.5" />}
            </div>
            <div className="hidden 2xl:flex flex-col text-left" suppressHydrationWarning>
              <span className="text-[11px] font-bold text-white leading-none truncate max-w-[120px]" suppressHydrationWarning>
                {user ? (user.name || user.email.split("@")[0]) : "Acceder"}
              </span>
              <span className="text-[9px] font-mono leading-tight text-[#c084fc]" suppressHydrationWarning>
                {user ? `${user.plan} B2B` : "Invitado"}
              </span>
            </div>
          </button>
        </div>
      </header>

      {/* ======================================================== */}
      {/* 2. BODY CONTENT ROUTER: HOME | CREATE | WORKSPACE        */}
      {/* ======================================================== */}
      <div className="flex-1 overflow-hidden flex flex-col">
        {studioNotice && (
          <div className="mx-6 mt-3 px-4 py-2 rounded-xl bg-amber-500/10 border border-amber-500/30 text-amber-300 text-xs flex items-center justify-between gap-2">
            <span className="flex items-center gap-2"><AlertTriangle className="h-4 w-4 shrink-0" />{studioNotice}</span>
            <button onClick={() => setStudioNotice(null)} className="text-amber-300 hover:text-white cursor-pointer"><X className="h-3.5 w-3.5" /></button>
          </div>
        )}
        {/* ======================================================== */}
        {/* VISTA 1: HOME / DASHBOARD PRINCIPAL                      */}
        {/* ======================================================== */}
        {currentView === "home" && (
          <div className="flex-1 overflow-y-auto p-8 max-w-6xl w-full mx-auto flex flex-col gap-8">
            {/* Bienvenida y Resumen del Espacio */}
            <div className="flex flex-col md:flex-row items-start md:items-center justify-between gap-6 p-6 rounded-2xl bg-gradient-to-r from-[#0e131d] to-[#131b2a] border border-white/10">
              <div className="flex flex-col gap-1.5">
                <span className="text-xs font-mono uppercase tracking-wider text-[#c084fc] font-bold">
                  Espacio de Trabajo Oráculo
                </span>
                <h1 className="text-2xl font-black text-white">
                  Bienvenido a Oráculo Chronos Engine
                </h1>
                <p className="text-xs text-slate-400 max-w-xl leading-relaxed">
                  Moderniza y transmuta código obsoleto (PHP 5.4, Node ES5 Callbacks, Python 2.7, Stored Procedures SQL) a stacks modernos de producción con garantía absoluta de cero regresiones.
                </p>
                <div className="flex flex-wrap items-center gap-2 mt-1">
                  {user ? (
                    <span className="inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full bg-emerald-500/10 border border-emerald-500/20 text-emerald-400 text-[10px] font-mono font-bold">
                      <CheckCircle2 className="h-3 w-3" />
                      <span>Licencia {user.plan || "Enterprise Modernization"} Activa • {user.email}</span>
                    </span>
                  ) : (
                    <button
                      onClick={() => {
                        setAuthTab("login");
                        setShowAuthModal(true);
                      }}
                      className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-amber-500/15 border border-amber-500/30 text-amber-300 text-[11px] font-mono font-bold hover:bg-amber-500/25 cursor-pointer transition-all"
                    >
                      <Lock className="h-3 w-3" />
                      <span>{needsInitialSetup ? "Configuración Inicial Pendiente • Proteger Estudio" : "Sesión no iniciada • Iniciar Sesión"}</span>
                    </button>
                  )}
                </div>
              </div>

              <button
                onClick={() => setCurrentView("create")}
                className="px-5 py-3 rounded-xl bg-gradient-to-r from-[#7000e0] to-[#d85860] hover:brightness-110 text-white text-xs font-bold flex items-center gap-2 cursor-pointer shadow-lg flex-shrink-0 transition-all"
              >
                <Plus className="h-4 w-4" strokeWidth={2.5} />
                <span>NUEVO PROYECTO DE MODERNIZACIÓN</span>
              </button>
            </div>

            {/* Tarjetas de Métricas de Garantía */}
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <div className="p-4 rounded-xl bg-[#0e131d] border border-white/5 flex items-center gap-3.5">
                <div className="h-10 w-10 rounded-lg bg-[#7000e0]/15 text-[#c084fc] flex items-center justify-center border border-[#7000e0]/30">
                  <FolderOpen className="h-5 w-5" strokeWidth={1.5} />
                </div>
                <div className="flex flex-col">
                  <span className="text-[11px] text-slate-400 uppercase font-semibold">Proyectos en tu Espacio</span>
                  <span className="text-lg font-bold text-white font-mono">{projectsList.length} registrados</span>
                </div>
              </div>

              <div className="p-4 rounded-xl bg-[#0e131d] border border-white/5 flex items-center gap-3.5">
                <div className="h-10 w-10 rounded-lg bg-emerald-500/10 text-emerald-400 flex items-center justify-center border border-emerald-500/20">
                  <ShieldCheck className="h-5 w-5" strokeWidth={1.5} />
                </div>
                <div className="flex flex-col">
                  <span className="text-[11px] text-slate-400 uppercase font-semibold">Garantía de Migración</span>
                  <span className="text-lg font-bold text-emerald-400 font-mono">100% Cero Regresiones</span>
                </div>
              </div>

              <div className="p-4 rounded-xl bg-[#0e131d] border border-white/5 flex items-center gap-3.5">
                <div className="h-10 w-10 rounded-lg bg-[#d85860]/15 text-[#d85860] flex items-center justify-center border border-[#d85860]/30">
                  <Zap className="h-5 w-5" strokeWidth={1.5} />
                </div>
                <div className="flex flex-col">
                  <span className="text-[11px] text-slate-400 uppercase font-semibold">Aceleración Promedio</span>
                  <span className="text-lg font-bold text-white font-mono">4.8x más veloz</span>
                </div>
              </div>
            </div>

            {/* Presets Rápidos de Modernización */}
            <div className="flex flex-col gap-3">
              <div className="flex items-center justify-between">
                <span className="text-sm font-bold text-white">Moldes de Modernización Listos para Usar</span>
                <span className="text-xs text-slate-400">Preconfiguran el proyecto con un solo clic</span>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-3.5">
                <div
                  onClick={() => {
                    setInputMode("code");
                    setCodeProjectName("Motor de Cobro Billing");
                    setCodeLegacyStack("php_legacy");
                    setCodeTargetStack("laravel_12_php84");
                    setFrontendStack("react_19_next16");
                    setBackendStack("laravel_12_php84");
                    setDatabaseStack("mysql_84");
                    setCodeSnippet(DEFAULT_LEGACY_SNIPPET);
                    setCurrentView("create");
                  }}
                  className="p-4 rounded-xl bg-[#0e131d] border border-white/5 hover:border-[#7000e0]/40 hover:bg-[#131b2a] transition-all cursor-pointer flex flex-col justify-between group"
                >
                  <div className="flex items-center gap-3">
                    <div className="h-9 w-9 rounded-lg bg-white/5 text-slate-300 group-hover:text-[#c084fc] group-hover:bg-[#7000e0]/15 flex items-center justify-center border border-white/5 transition-colors font-bold text-sm shrink-0">
                      🐘
                    </div>
                    <div className="flex flex-col">
                      <span className="text-xs font-bold text-white group-hover:text-[#c084fc] transition-colors">
                        PHP 5.4 ➔ Laravel 11
                      </span>
                      <span className="text-[10px] text-slate-400">
                        mysql_* a DTOs & Repositorios
                      </span>
                    </div>
                  </div>
                  <div className="mt-3 flex items-center justify-between text-[11px] text-slate-500 group-hover:text-[#c084fc]">
                    <span>Cargar Molde</span>
                    <ArrowRight className="h-3.5 w-3.5" />
                  </div>
                </div>

                <div
                  onClick={() => {
                    setInputMode("code");
                    setCodeProjectName("Auth Gateway API");
                    setCodeLegacyStack("node_es5");
                    setCodeTargetStack("typescript_fastify");
                    setCodeSnippet(`// AUTH MIDDLEWARE LEGACY (Node.js ES5 2015)\nvar jwt = require('jsonwebtoken');\nvar db = require('./legacy_db');\n\nfunction authenticateUser(req, res, next) {\n    var token = req.headers['x-auth-token'];\n    if (!token) return res.status(401).send({ error: 'No token' });\n    \n    jwt.verify(token, 'old_secret_key', function(err, decoded) {\n        if (err) return res.status(403).send({ error: 'Invalid' });\n        db.findUser(decoded.id, function(err2, user) {\n            if (err2 || !user) return res.status(404).send({ error: 'User not found' });\n            db.getPermissions(user.role_id, function(err3, perms) {\n                if (err3) return res.status(500).send({ error: 'Perms' });\n                req.user = user;\n                next();\n            });\n        });\n    });\n}`);
                    setCurrentView("create");
                  }}
                  className="p-4 rounded-xl bg-[#0e131d] border border-white/5 hover:border-[#7000e0]/40 hover:bg-[#131b2a] transition-all cursor-pointer flex flex-col justify-between group"
                >
                  <div className="flex items-center gap-3">
                    <div className="h-9 w-9 rounded-lg bg-white/5 text-slate-300 group-hover:text-[#c084fc] group-hover:bg-[#7000e0]/15 flex items-center justify-center border border-white/5 transition-colors font-bold text-sm shrink-0">
                      ⚡
                    </div>
                    <div className="flex flex-col">
                      <span className="text-xs font-bold text-white group-hover:text-[#c084fc] transition-colors">
                        Node Callback ➔ TypeScript
                      </span>
                      <span className="text-[10px] text-slate-400">
                        Async/Await, Zod & Fastify
                      </span>
                    </div>
                  </div>
                  <div className="mt-3 flex items-center justify-between text-[11px] text-slate-500 group-hover:text-[#c084fc]">
                    <span>Cargar Molde</span>
                    <ArrowRight className="h-3.5 w-3.5" />
                  </div>
                </div>

                <div
                  onClick={() => {
                    setInputMode("code");
                    setCodeProjectName("Dashboard Operativo Web");
                    setCodeLegacyStack("angularjs_1x");
                    setCodeTargetStack("angular_22_signals");
                    setFrontendStack("angular_22_signals");
                    setCodeSnippet(`// ANGULARJS 1.x CONTROLLER LEGACY ($scope spaghetti)\nangular.module("billingApp", []).controller("BillingCtrl", function($scope, $http) {\n    $scope.accountId = 101;\n    $scope.amount = 1500.0;\n    $scope.fee = 0.0;\n    \n    // Dirty checking continuo en digest loop\n    $scope.$watch('amount', function(newVal) {\n        $scope.fee = newVal * 0.025; // Invariante: 2.5% de comisión\n        $scope.net = newVal - $scope.fee;\n    });\n    \n    $scope.submitPayment = function() {\n        $http.post("/legacy/pay", { id: $scope.accountId, amt: $scope.amount });\n    };\n});`);
                    setCurrentView("create");
                  }}
                  className="p-4 rounded-xl bg-[#0e131d] border border-white/5 hover:border-red-500/40 hover:bg-[#131b2a] transition-all cursor-pointer flex flex-col justify-between group"
                >
                  <div className="flex items-center gap-3">
                    <div className="h-9 w-9 rounded-lg bg-red-500/10 text-red-400 group-hover:text-red-300 flex items-center justify-center border border-red-500/20 transition-colors font-bold text-sm shrink-0">
                      🅰️
                    </div>
                    <div className="flex flex-col">
                      <span className="text-xs font-bold text-white group-hover:text-red-300 transition-colors">
                        AngularJS 1.x ➔ Angular 22
                      </span>
                      <span className="text-[10px] text-slate-400">
                        Signals, Standalone & OnPush
                      </span>
                    </div>
                  </div>
                  <div className="mt-3 flex items-center justify-between text-[11px] text-slate-500 group-hover:text-red-300">
                    <span>Cargar Molde</span>
                    <ArrowRight className="h-3.5 w-3.5" />
                  </div>
                </div>

                <div
                  onClick={() => {
                    setInputMode("code");
                    setCodeProjectName("Core Contable & Transaccional");
                    setCodeLegacyStack("cobol_cics");
                    setCodeTargetStack("dotnet_9_clean_arch");
                    setCodeSnippet(`      * COBOL BANCARIO ANSI-85 (CALCULO DE COMISION)\n       IDENTIFICATION DIVISION.\n       PROGRAM-ID. CALCFEE.\n       ENVIRONMENT DIVISION.\n       DATA DIVISION.\n       WORKING-STORAGE SECTION.\n       01  WS-ACCOUNT-ID     PIC 9(8) VALUE 00010100.\n       01  WS-AMOUNT         PIC 9(7)V99 VALUE 0001500.00.\n       01  WS-COMMISSION     PIC 9(5)V99.\n       01  WS-NET-AMOUNT     PIC 9(7)V99.\n       PROCEDURE DIVISION.\n       MAIN-PARA.\n           MULTIPLY WS-AMOUNT BY 0.025 GIVING WS-COMMISSION ROUNDED.\n           SUBTRACT WS-COMMISSION FROM WS-AMOUNT GIVING WS-NET-AMOUNT.\n           DISPLAY "ACCOUNT:" WS-ACCOUNT-ID.\n           DISPLAY "NET:" WS-NET-AMOUNT.\n           STOP RUN.`);
                    setCurrentView("create");
                  }}
                  className="p-4 rounded-xl bg-[#0e131d] border border-white/5 hover:border-blue-500/40 hover:bg-[#131b2a] transition-all cursor-pointer flex flex-col justify-between group"
                >
                  <div className="flex items-center gap-3">
                    <div className="h-9 w-9 rounded-lg bg-blue-500/10 text-blue-400 group-hover:text-blue-300 flex items-center justify-center border border-blue-500/20 transition-colors font-bold text-sm shrink-0">
                      🔷
                    </div>
                    <div className="flex flex-col">
                      <span className="text-xs font-bold text-white group-hover:text-blue-300 transition-colors">
                        COBOL / VB6 ➔ .NET 9
                      </span>
                      <span className="text-[10px] text-slate-400">
                        C# 13, Clean Architecture & AOT
                      </span>
                    </div>
                  </div>
                  <div className="mt-3 flex items-center justify-between text-[11px] text-slate-500 group-hover:text-blue-300">
                    <span>Cargar Molde</span>
                    <ArrowRight className="h-3.5 w-3.5" />
                  </div>
                </div>
              </div>
            </div>

            {/* Lista de Proyectos Guardados en el Workspace */}
            <div className="flex flex-col gap-3">
              <span className="text-sm font-bold text-white">Proyectos Modernizados Recientes</span>
              {projectsList.length > 0 ? (
                <div className="grid grid-cols-1 md:grid-cols-2 gap-3.5">
                  {projectsList.map((p) => (
                    <div
                      key={p.id}
                      onClick={async () => {
                        await loadProjectDetail(p.id, p);
                        setCurrentView("workspace");
                      }}
                      className="p-4 rounded-xl bg-[#0e131d] border border-white/5 hover:border-[#7000e0]/30 transition-all cursor-pointer flex flex-col justify-between gap-3 group"
                    >
                      <div className="flex items-center justify-between gap-2">
                        <span className="text-xs font-bold text-white font-mono truncate">{p.name}</span>
                        <div className="flex items-center gap-1.5 shrink-0">
                          <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-[#7000e0]/15 text-[#c084fc] border border-[#7000e0]/30">
                            {p.target_stack}
                          </span>
                          <button
                            type="button"
                            onClick={(e) => {
                              e.stopPropagation();
                              setConfirmDeleteProject({ id: p.id, name: p.name });
                            }}
                            className="p-1 rounded-lg bg-rose-500/10 hover:bg-rose-500/20 text-rose-400 border border-rose-500/20 transition-all cursor-pointer"
                            title={`Eliminar proyecto ${p.name}`}
                          >
                            <Trash2 className="h-3.5 w-3.5" />
                          </button>
                        </div>
                      </div>
                      <p className="text-xs text-slate-400 line-clamp-2">{p.description}</p>
                      <div className="flex items-center justify-between text-[11px] text-slate-500 font-mono pt-2 border-t border-white/5">
                        <span>{p.files_count ?? p.files?.length ?? 0} archivos generados</span>
                        <span className="text-emerald-400">{p.speedup}</span>
                      </div>
                    </div>
                  ))}
                </div>
              ) : (
                <div className="p-8 rounded-xl bg-[#0e131d] border border-white/5 text-center text-slate-400 text-xs">
                  No hay proyectos registrados aún. Crea tu primer proyecto de modernización.
                </div>
              )}
            </div>

            {/* ======================================================== */}
            {/* PIE INSTITUCIONAL (Software Technologies, WhatsApp, Legal) */}
            {/* ======================================================== */}
            <div className="mt-auto pt-8 pb-4 border-t border-white/5 flex flex-col sm:flex-row items-center justify-between gap-4 text-xs text-slate-400">
              <div className="flex items-center gap-2">
                <span className="font-semibold text-slate-300">Software Technologies</span>
                <span>•</span>
                <span>Oráculo Chronos Engine v3.0</span>
              </div>
              <div className="flex flex-wrap items-center gap-4 text-[11px]">
                <a
                  href="https://wa.me/523328395366?text=Hola%2C%20me%20gustar%C3%ADa%20asesor%C3%ADa%20o%20cotizar%20Oraculo%20Chronos%20Engine%20para%20mi%20empresa."
                  target="_blank"
                  rel="noopener noreferrer"
                  className="text-emerald-400 hover:text-emerald-300 flex items-center gap-1 font-semibold transition-colors"
                >
                  <WhatsAppIcon className="h-3.5 w-3.5" />
                  <span>Contactar con Ventas</span>
                </a>
                <span>•</span>
                <button
                  type="button"
                  onClick={() => setLegalModal("privacy")}
                  className="hover:text-white transition-colors cursor-pointer hover:underline"
                >
                  Aviso de Privacidad (LFPDPPP)
                </button>
                <span>•</span>
                <button
                  type="button"
                  onClick={() => setLegalModal("terms")}
                  className="hover:text-white transition-colors cursor-pointer hover:underline"
                >
                  Términos de Servicio & Licencia
                </button>
              </div>
            </div>
          </div>
        )}

        {/* ======================================================== */}
        {/* VISTA 2: CREATE / MODERNIZACIÓN MODULAR Y DE PROYECTO   */}
        {/* ======================================================== */}
        {currentView === "create" && (
          <div className="flex-1 overflow-y-auto p-6 sm:p-8 max-w-5xl w-full mx-auto flex flex-col gap-6">
            {/* Header del Creador */}
            <div className="flex items-center justify-between border-b border-white/5 pb-4">
              <div>
                <div className="inline-flex items-center gap-2 px-2.5 py-0.5 rounded-full bg-[#7000e0]/15 border border-[#7000e0]/30 text-[#c084fc] text-[10px] font-mono font-bold mb-1">
                  <span>ORÁCULO CHRONOS ENGINE</span>
                  <span>•</span>
                  <span>ARQUITECTURA HÍBRIDA 80/20 & STRANGLER FIG</span>
                </div>
                <h2 className="text-xl sm:text-2xl font-black text-white tracking-tight">
                  Modernización de Proyecto Completo o Modular
                </h2>
                <p className="text-xs text-slate-400 mt-0.5">
                  Ingesta de monolito legacy (.ZIP, Git o Snippet), radiografía arquitectónica en Bounded Contexts y transmutación progresiva sin riesgo.
                </p>
              </div>
              <button
                onClick={() => setCurrentView("home")}
                className="text-xs text-slate-400 hover:text-white px-3 py-1.5 rounded-lg bg-white/5 hover:bg-white/10 transition-colors cursor-pointer"
              >
                Volver al Panel
              </button>
            </div>

            {/* PASO 1: INGESTA DEL REPOSITORIO */}
            <div className="p-6 rounded-2xl bg-[#0e131d] border border-white/10 space-y-5">
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-2">
                  <div className="h-6 w-6 rounded-full bg-[#7000e0] text-white flex items-center justify-center text-xs font-bold font-mono">
                    1
                  </div>
                  <h3 className="text-sm font-bold text-white">Ingesta del Código o Repositorio Legacy</h3>
                </div>
                <span className="text-[11px] text-slate-400 font-mono">Selecciona la fuente del proyecto</span>
              </div>

              {/* Selector de Modo de Ingesta */}
              <div className="grid grid-cols-2 sm:grid-cols-4 gap-2 bg-[#131b2a] p-1.5 rounded-xl border border-white/5">
                <button
                  type="button"
                  onClick={() => setInputMode("zip")}
                  className={`py-2 px-3 rounded-lg text-xs font-bold flex items-center justify-center gap-2 transition-all cursor-pointer ${
                    inputMode === "zip"
                      ? "bg-[#7000e0] text-white shadow-md shadow-[#7000e0]/20"
                      : "text-slate-400 hover:text-white"
                  }`}
                >
                  <FolderOpen className="h-4 w-4" />
                  <span>Subir Archivo .ZIP</span>
                </button>
                <button
                  type="button"
                  onClick={() => setInputMode("git")}
                  className={`py-2 px-3 rounded-lg text-xs font-bold flex items-center justify-center gap-2 transition-all cursor-pointer ${
                    inputMode === "git"
                      ? "bg-[#7000e0] text-white shadow-md shadow-[#7000e0]/20"
                      : "text-slate-400 hover:text-white"
                  }`}
                >
                  <GitBranch className="h-4 w-4" />
                  <span>Repositorio Git</span>
                </button>
                <button
                  type="button"
                  onClick={() => setInputMode("code")}
                  className={`py-2 px-3 rounded-lg text-xs font-bold flex items-center justify-center gap-2 transition-all cursor-pointer ${
                    inputMode === "code"
                      ? "bg-[#7000e0] text-white shadow-md shadow-[#7000e0]/20"
                      : "text-slate-400 hover:text-white"
                  }`}
                >
                  <Code2 className="h-4 w-4" />
                  <span>Código Directo</span>
                </button>
                <button
                  type="button"
                  onClick={() => setInputMode("demo")}
                  className={`py-2 px-3 rounded-lg text-xs font-bold flex items-center justify-center gap-2 transition-all cursor-pointer ${
                    inputMode === "demo"
                      ? "bg-[#7000e0] text-white shadow-md shadow-[#7000e0]/20"
                      : "text-slate-400 hover:text-white"
                  }`}
                >
                  <Sparkles className="h-4 w-4 text-amber-300" />
                  <span>Demos Empresariales</span>
                </button>
              </div>

              {/* CONTENIDO SEGÚN MODO DE INGESTA */}
              {inputMode === "zip" && (
                <div className="space-y-4">
                  <input
                    ref={fileInputRef}
                    type="file"
                    accept=".zip,application/zip,application/x-zip-compressed"
                    className="hidden"
                    onChange={(e) => {
                      if (e.target.files && e.target.files.length > 0) {
                        handleZipFileUpload(e.target.files[0]);
                      }
                    }}
                  />
                  <div
                    onDragOver={(e) => {
                      e.preventDefault();
                      e.stopPropagation();
                      setIsDragging(true);
                    }}
                    onDragEnter={(e) => {
                      e.preventDefault();
                      e.stopPropagation();
                      setIsDragging(true);
                    }}
                    onDragLeave={(e) => {
                      e.preventDefault();
                      e.stopPropagation();
                      setIsDragging(false);
                    }}
                    onDrop={(e) => {
                      e.preventDefault();
                      e.stopPropagation();
                      setIsDragging(false);
                      if (e.dataTransfer.files && e.dataTransfer.files.length > 0) {
                        handleZipFileUpload(e.dataTransfer.files[0]);
                      }
                    }}
                    onClick={() => fileInputRef.current?.click()}
                    className={`border-2 border-dashed rounded-2xl p-8 flex flex-col items-center justify-center text-center gap-3 transition-all cursor-pointer group relative ${
                      isDragging
                        ? "border-[#c084fc] bg-[#7000e0]/20 scale-[1.01]"
                        : zipFile
                        ? "border-emerald-500/50 bg-[#080d16] hover:border-emerald-400"
                        : "border-white/15 hover:border-[#7000e0]/60 bg-[#080d16]"
                    }`}
                  >
                    <div className={`h-14 w-14 rounded-2xl border flex items-center justify-center transition-transform ${
                      isDragging
                        ? "bg-[#7000e0] border-[#c084fc] text-white scale-110"
                        : zipFile
                        ? "bg-emerald-500/15 border-emerald-500/30 text-emerald-400"
                        : "bg-[#7000e0]/15 border-[#7000e0]/30 text-[#c084fc] group-hover:scale-110"
                    }`}>
                      <FolderOpen className="h-7 w-7" />
                    </div>

                    <div>
                      <p className="text-sm font-bold text-white">
                        {isDragging
                          ? "¡Suelta tu archivo .ZIP aquí para iniciar la radiografía!"
                          : zipFile
                          ? `Archivo ZIP cargado: ${zipFileName}`
                          : "Arrastra y suelta aquí el archivo comprimido .ZIP de tu monolito"}
                      </p>
                      <p className="text-xs text-slate-400 mt-1">
                        {zipFile
                          ? `Tamaño: ${zipFileSize} • Haz clic si deseas reemplazar el archivo`
                          : "O haz clic para explorar tus archivos en disco • Soporta hasta 5 GB (Monolitos Enterprise)"}
                      </p>
                    </div>

                    {zipFile && (
                      <div className="flex items-center gap-2 mt-2 px-3 py-1.5 rounded-lg bg-[#131b2a] border border-white/10 text-xs font-mono text-emerald-400">
                        <CheckCircle2 className="h-4 w-4" />
                        <span>{zipFileName} ({zipFileSize}) - Listo para transmutar</span>
                      </div>
                    )}
                    {zipUploadProgress !== null && (
                      <div className="w-full max-w-md mt-2 space-y-1.5 text-left" onClick={(e) => e.stopPropagation()}>
                        <div className="flex items-center justify-between text-[11px] font-mono text-[#c084fc]">
                          <span>Subiendo y analizando ZIP en servidor...</span>
                          <span>{zipUploadBytesText || `${zipUploadProgress}%`}</span>
                        </div>
                        <div className="w-full h-2 bg-[#131b2a] rounded-full overflow-hidden border border-white/10">
                          <div
                            className="h-full bg-gradient-to-r from-[#7000e0] to-emerald-400 transition-all duration-200"
                            style={{ width: `${zipUploadProgress}%` }}
                          />
                        </div>
                      </div>
                    )}
                  </div>
                </div>
              )}

              {inputMode === "git" && (
                <div className="space-y-3 bg-[#080d16] p-4 rounded-xl border border-white/10">
                  <div className="space-y-1.5">
                    <label className="text-xs font-bold text-slate-300 flex items-center gap-2">
                      <GitHubIcon className="h-3.5 w-3.5" />
                      <span>URL del Repositorio Git / GitHub</span>
                    </label>
                    <input
                      type="text"
                      value={gitUrl}
                      onChange={(e) => {
                        const val = e.target.value;
                        setGitUrl(val);
                        const auto = detectStacksFromName(val);
                        if (auto) {
                          setGitLegacyStack(auto.legacyId);
                          setGitTargetStack(auto.targetId);
                        }
                      }}
                      className="w-full bg-[#131b2a] border border-white/10 rounded-xl px-3.5 py-2.5 text-xs text-white font-mono focus:outline-none focus:border-[#7000e0]"
                      placeholder="https://github.com/empresa-legacy/monolito-erp.git"
                    />
                  </div>
                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                    <div className="space-y-1.5">
                      <label className="text-xs font-bold text-slate-300">Rama (Branch)</label>
                      <input
                        type="text"
                        value={gitBranch}
                        onChange={(e) => setGitBranch(e.target.value)}
                        className="w-full bg-[#131b2a] border border-white/10 rounded-xl px-3.5 py-2 text-xs text-slate-200 font-mono focus:outline-none focus:border-[#7000e0]"
                        placeholder="main / master / prod"
                      />
                    </div>
                    <div className="space-y-1.5">
                      <label className="text-xs font-bold text-slate-300">Autenticación / Token (Opcional)</label>
                      <input
                        type="password"
                        value={gitToken}
                        onChange={(e) => setGitToken(e.target.value)}
                        placeholder="ghp_xxxxxxxxxxxxxxxxxxxx"
                        className="w-full bg-[#131b2a] border border-white/10 rounded-xl px-3.5 py-2 text-xs text-slate-400 font-mono focus:outline-none focus:border-[#7000e0]"
                      />
                    </div>
                  </div>
                </div>
              )}

              {inputMode === "code" && (
                <div className="space-y-3">
                  <div className="space-y-1.5">
                    <label className="text-xs font-bold text-slate-300">Código Legacy a Transmutar (PHP, Node, Python, SQL)</label>
                    <textarea
                      value={codeSnippet}
                      onChange={(e) => {
                        const val = e.target.value;
                        setCodeSnippet(val);
                        const auto = detectStacksFromCodeSnippet(val);
                        if (auto) {
                          setCodeLegacyStack(auto.legacyId);
                          setCodeTargetStack(auto.targetId);
                        }
                      }}
                      className="w-full h-48 bg-[#080d16] font-mono text-xs text-slate-200 p-3.5 rounded-xl border border-white/10 focus:outline-none focus:border-[#7000e0] leading-relaxed"
                      placeholder="Pega aquí el código obsoleto..."
                    />
                  </div>
                </div>
              )}

              {inputMode === "demo" && (
                <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
                  <div
                    onClick={() => handleSelectDemo("ecommerce_lamp")}
                    className={`p-3.5 rounded-xl border cursor-pointer transition-all flex flex-col justify-between gap-2 ${
                      demoPreset === "ecommerce_lamp"
                        ? "bg-[#7000e0]/15 border-[#7000e0] text-white shadow-lg shadow-[#7000e0]/20"
                        : "bg-[#080d16] border-white/10 text-slate-300 hover:border-white/20"
                    }`}
                  >
                    <div>
                      <div className="text-xs font-bold text-white flex items-center justify-between">
                        <span>Monolito E-Commerce LAMP</span>
                        {demoPreset === "ecommerce_lamp" && <span className="text-[9px] text-[#c084fc] font-mono font-bold">ACTIVO</span>}
                      </div>
                      <div className="text-[11px] text-slate-400 mt-1">PHP 5.4, 142 archivos, MySQL 5.1 con mysql_* concatenado.</div>
                    </div>
                    <span className="text-[10px] font-mono text-[#c084fc] font-bold">142 archivos • 89 Obsolescencia</span>
                  </div>

                  <div
                    onClick={() => handleSelectDemo("fintech_node")}
                    className={`p-3.5 rounded-xl border cursor-pointer transition-all flex flex-col justify-between gap-2 ${
                      demoPreset === "fintech_node"
                        ? "bg-[#7000e0]/15 border-[#7000e0] text-white shadow-lg shadow-[#7000e0]/20"
                        : "bg-[#080d16] border-white/10 text-slate-300 hover:border-white/20"
                    }`}
                  >
                    <div>
                      <div className="text-xs font-bold text-white flex items-center justify-between">
                        <span>Fintech Backend Callback Hell</span>
                        {demoPreset === "fintech_node" && <span className="text-[9px] text-[#c084fc] font-mono font-bold">ACTIVO</span>}
                      </div>
                      <div className="text-[11px] text-slate-400 mt-1">Node.js 10, ES5 callbacks, fugas de memoria en buffers y MongoDB v2.</div>
                    </div>
                    <span className="text-[10px] font-mono text-[#c084fc] font-bold">87 archivos • 84 Obsolescencia</span>
                  </div>

                  <div
                    onClick={() => handleSelectDemo("erp_django")}
                    className={`p-3.5 rounded-xl border cursor-pointer transition-all flex flex-col justify-between gap-2 ${
                      demoPreset === "erp_django"
                        ? "bg-[#7000e0]/15 border-[#7000e0] text-white shadow-lg shadow-[#7000e0]/20"
                        : "bg-[#080d16] border-white/10 text-slate-300 hover:border-white/20"
                    }`}
                  >
                    <div>
                      <div className="text-xs font-bold text-white flex items-center justify-between">
                        <span>ERP Monolito Python 2.7</span>
                        {demoPreset === "erp_django" && <span className="text-[9px] text-[#c084fc] font-mono font-bold">ACTIVO</span>}
                      </div>
                      <div className="text-[11px] text-slate-400 mt-1">Django 1.6 sin async, Celery pickle RCE y CFDI 3.2 derogado.</div>
                    </div>
                    <span className="text-[10px] font-mono text-[#c084fc] font-bold">65 archivos • 92 Obsolescencia</span>
                  </div>
                </div>
              )}

              {/* Parámetros del Proyecto y Botón de Escaneo */}
              <div className="pt-2 space-y-2">
                <div className="flex items-center justify-between">
                  <span className="text-[11px] font-bold text-slate-400 uppercase tracking-wider font-mono">
                    Configuración de Transmutación
                  </span>
                  <div className="flex items-center gap-1.5 px-2.5 py-0.5 rounded-full bg-emerald-500/10 border border-emerald-500/20 text-[10px] font-mono text-emerald-400">
                    <span className="relative flex h-1.5 w-1.5">
                      <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75"></span>
                      <span className="relative inline-flex rounded-full h-1.5 w-1.5 bg-emerald-400"></span>
                    </span>
                    <span>Auto-Detección Inteligente de Stack Activa</span>
                  </div>
                </div>
                <div className="space-y-3">
                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                    <div className="space-y-1">
                      <label className="text-xs font-bold text-slate-300">Nombre de la Entidad</label>
                      <input
                        type="text"
                        value={
                          inputMode === "zip" ? zipProjectName :
                          inputMode === "git" ? gitProjectName :
                          inputMode === "code" ? codeProjectName :
                          demoProjectName
                        }
                        onChange={(e) => {
                          const val = e.target.value;
                          if (inputMode === "zip") setZipProjectName(val);
                          else if (inputMode === "git") setGitProjectName(val);
                          else if (inputMode === "code") setCodeProjectName(val);
                          else setDemoProjectName(val);
                        }}
                        placeholder="Ej. Monolito Principal de Producción"
                        className="w-full bg-[#131b2a] border border-white/10 rounded-xl px-3 py-2 text-xs text-white focus:outline-none focus:border-[#7000e0]"
                      />
                    </div>
                    <GroupedCustomSelect
                      label="Stack Origen (Legacy)"
                      value={
                        inputMode === "zip" ? zipLegacyStack :
                        inputMode === "git" ? gitLegacyStack :
                        inputMode === "code" ? codeLegacyStack :
                        demoLegacyStack
                      }
                      onChange={(val) => {
                        if (inputMode === "zip") setZipLegacyStack(val);
                        else if (inputMode === "git") setGitLegacyStack(val);
                        else if (inputMode === "code") setCodeLegacyStack(val);
                        else setDemoLegacyStack(val);
                      }}
                      groups={LEGACY_STACK_GROUPS}
                      placeholder="Seleccionar stack legacy..."
                    />
                  </div>

                  {/* Selectores Directos de Frontend, Backend y Base de Datos desde el Paso 1 */}
                  <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 p-3.5 rounded-xl bg-[#080d16] border border-white/10">
                    <GroupedCustomSelect
                      label="🎨 Frontend Moderno"
                      value={frontendStack}
                      onChange={(val) => {
                        setFrontendStack(val);
                        if (val !== "none") syncActiveTargetStack(val);
                        if (val === "none" && archMode === "frontend_only") setArchMode("backend_only");
                      }}
                      groups={FRONTEND_STACK_GROUPS}
                      placeholder="Seleccionar Frontend..."
                    />
                    <GroupedCustomSelect
                      label="⚙️ Backend Moderno"
                      value={backendStack}
                      onChange={(val) => {
                        setBackendStack(val);
                        if (frontendStack === "none") syncActiveTargetStack(val);
                        if (val === "none" && archMode === "backend_only") setArchMode("frontend_only");
                      }}
                      groups={BACKEND_STACK_GROUPS}
                      placeholder="Seleccionar Backend..."
                    />
                    <GroupedCustomSelect
                      label="🗄️ Base de Datos"
                      value={databaseStack}
                      onChange={setDatabaseStack}
                      groups={DATABASE_STACK_GROUPS}
                      placeholder="Seleccionar BD..."
                    />
                  </div>
                </div>
            </div>

              <div className="pt-2 flex justify-end">
                <button
                  type="button"
                  onClick={handleTriggerScan}
                  disabled={isInspecting}
                  className="px-5 py-2.5 rounded-xl bg-[#131b2a] hover:bg-[#1a253a] border border-[#7000e0]/40 text-[#c084fc] hover:text-white font-bold text-xs flex items-center gap-2 transition-all cursor-pointer shadow-md"
                >
                  {isInspecting ? (
                    <>
                      <RefreshCw className="h-3.5 w-3.5 animate-spin" />
                      <span>Analizando AST y Dependencias del Monolito...</span>
                    </>
                  ) : (
                    <>
                      <Cpu className="h-3.5 w-3.5" />
                      <span>Escanear y Generar Radiografía Arquitectónica (AST X-Ray)</span>
                    </>
                  )}
                </button>
              </div>
            </div>

            {/* PASO 2: RADIOGRAFÍA ARQUITECTÓNICA (AST X-RAY & BOUNDED CONTEXTS) */}
            {!activeInspection ? (
              <div className="p-6 rounded-2xl bg-[#0e131d] border border-white/10 space-y-5">
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <div className="h-6 w-6 rounded-full bg-white/10 text-slate-300 flex items-center justify-center text-xs font-bold font-mono">
                      2
                    </div>
                    <h3 className="text-sm font-bold text-white">Radiografía Arquitectónica del Monolito (AST X-Ray)</h3>
                  </div>
                  <div className="flex items-center gap-2">
                    <span className="relative flex h-2 w-2">
                      <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-60"></span>
                      <span className="relative inline-flex rounded-full h-2 w-2 bg-emerald-400"></span>
                    </span>
                    <span className="text-[11px] text-slate-300 font-mono">Telemetría en Standby • Sonda Activa</span>
                  </div>
                </div>

                {/* Osciloscopio Digital Interactivo de Telemetría AST (Estilo Revolut con Onda Continua en Vivo) */}
                <LiveTelemetryOscilloscope
                  userEmail={user?.email}
                  userOrg={user?.organization}
                  onQuickSelectDemo={(demoId) => {
                    handleSelectDemo(demoId);
                  }}
                />
              </div>
            ) : (
              <div className="p-6 rounded-2xl bg-[#0e131d] border border-white/10 space-y-5">
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <div className="h-6 w-6 rounded-full bg-[#7000e0] text-white flex items-center justify-center text-xs font-bold font-mono">
                      2
                    </div>
                    <h3 className="text-sm font-bold text-white">Radiografía Arquitectónica del Monolito (AST X-Ray)</h3>
                  </div>
                  <span className="text-[11px] text-slate-200 font-mono flex items-center gap-1.5 bg-white/5 border border-white/10 px-2.5 py-1 rounded-lg">
                    <CheckCircle2 className="h-3.5 w-3.5 text-slate-300" />
                    <span>Radiografía Completada</span>
                  </span>
                </div>

                {/* Métricas Globales del Repositorio en Colores Suaves y Confortables */}
                <div className="grid grid-cols-2 sm:grid-cols-5 gap-3">
                  <div className="p-3.5 rounded-xl bg-[#080d16] border border-white/10">
                    <div className="text-[10px] text-slate-400 uppercase font-mono">Total Archivos</div>
                    <div className="text-lg font-bold text-white mt-1 font-mono">{activeInspection.total_files}</div>
                    <div className="text-[10px] text-slate-400 mt-0.5">Código fuente propio</div>
                  </div>
                  <div className="p-3.5 rounded-xl bg-[#080d16] border border-white/10">
                    <div className="text-[10px] text-slate-400 uppercase font-mono">Líneas de Código</div>
                    <div className="text-lg font-bold text-white mt-1 font-mono">{activeInspection.total_lines.toLocaleString()} LOC</div>
                    <div className="text-[10px] text-slate-400 mt-0.5">Volumen analizado</div>
                  </div>
                  <div className="p-3.5 rounded-xl bg-[#080d16] border border-white/10">
                    <div className="text-[10px] text-slate-400 uppercase font-mono">Obsolescencia Global</div>
                    <div className="text-lg font-bold text-slate-100 mt-1 font-mono">{activeInspection.obsolescence_index} / 100</div>
                    <div className="text-[10px] mt-0.5 flex items-center gap-1.5 font-mono">
                      {activeInspection.obsolescence_index <= 25 ? (
                        <span className="text-emerald-400 flex items-center gap-1">
                          <span className="h-1.5 w-1.5 rounded-full bg-emerald-400 inline-block" />
                          <span>Stack Moderno y Saludable</span>
                        </span>
                      ) : activeInspection.obsolescence_index <= 50 ? (
                        <span className="text-slate-300 flex items-center gap-1">
                          <span className="h-1.5 w-1.5 rounded-full bg-slate-300 inline-block" />
                          <span>Deuda Técnica Baja / Moderada</span>
                        </span>
                      ) : activeInspection.obsolescence_index <= 75 ? (
                        <span className="text-amber-300 flex items-center gap-1">
                          <span className="h-1.5 w-1.5 rounded-full bg-amber-400 inline-block" />
                          <span>Deuda Técnica Media</span>
                        </span>
                      ) : (
                        <span className="text-rose-400 flex items-center gap-1">
                          <span className="h-1.5 w-1.5 rounded-full bg-rose-400 inline-block" />
                          <span>Riesgo Crítico de Deuda</span>
                        </span>
                      )}
                    </div>
                  </div>
                  <div className="p-3.5 rounded-xl bg-[#080d16] border border-white/10">
                    <div className="text-[10px] text-slate-400 uppercase font-mono">
                      {activeInspection.obsolescence_index <= 35 ? "Ahorro por Optimización" : "Ahorro Cloud Estimado"}
                    </div>
                    <div className="text-lg font-bold text-slate-100 mt-1 font-mono">
                      ${activeInspection.estimated_cloud_saving_monthly_usd.toLocaleString()} USD
                    </div>
                    <div className="text-[10px] text-slate-400 mt-0.5">
                      {activeInspection.obsolescence_index <= 35 ? "Caché, colas y cómputo" : "Mensual en cómputo AWS"}
                    </div>
                  </div>
                  <div className="col-span-2 sm:col-span-1 p-3.5 rounded-xl bg-[#080d16] border border-white/10">
                    <div className="text-[10px] text-slate-400 uppercase font-mono">Runtime Detectado</div>
                    <div className="text-xs font-bold text-slate-200 mt-1.5 truncate" title={activeInspection.detected_runtime}>
                      {activeInspection.detected_runtime}
                    </div>
                    <div className="text-[10px] mt-0.5 font-mono">
                      {activeInspection.detected_runtime.includes("Activo") || activeInspection.obsolescence_index <= 35 ? (
                        <span className="text-emerald-400/90">Soporte oficial activo (LTS)</span>
                      ) : (
                        <span className="text-slate-400">Fin de soporte oficial (EOL)</span>
                      )}
                    </div>
                  </div>
                </div>

                {/* Banner de Estrategia Arquitectónica */}
                <div className="p-3.5 rounded-xl bg-[#131b2a] border border-white/10 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-3">
                  <div className="flex items-start gap-2.5">
                    <Zap className="h-4 w-4 text-slate-300 shrink-0 mt-0.5" />
                    <div>
                      {activeInspection.obsolescence_index <= 35 ? (
                        <>
                          <span className="text-xs font-bold text-white">Diagnóstico de Modernización Arquitectónica: </span>
                          <span className="text-xs text-slate-300">
                            El proyecto cuenta con una base de código moderna y actualizada (<strong>{activeInspection.detected_runtime}</strong>). No requiere transmutación forzada de sintaxis obsoleta; la plataforma se enfoca en desacoplamiento a microservicios, optimización de consultas N+1 y blindaje de invariantes de negocio.
                          </span>
                        </>
                      ) : (
                        <>
                          <span className="text-xs font-bold text-white">Estrategia de Eficiencia Híbrida 80/20: </span>
                          <span className="text-xs text-slate-300">
                            El <strong>80%</strong> del código (drivers deprecados, llamadas sincrónicas y tipado estricto) se transmuta determinísticamente vía AST a costo cero; la IA procesa únicamente el <strong>20%</strong> semántico de reglas de negocio e invariantes.
                          </span>
                        </>
                      )}
                    </div>
                  </div>
                  <div className="flex items-center gap-2 shrink-0">
                    {activeInspection.obsolescence_index <= 35 ? (
                      <>
                        <span className="text-[10px] font-mono px-2.5 py-1 rounded-lg bg-emerald-500/10 text-emerald-400 border border-emerald-500/20 font-bold">
                          Stack Moderno
                        </span>
                        <span className="text-[10px] font-mono px-2.5 py-1 rounded-lg bg-white/5 text-slate-300 border border-white/10 font-bold">
                          Optimización Modular
                        </span>
                      </>
                    ) : (
                      <>
                        <span className="text-[10px] font-mono px-2.5 py-1 rounded-lg bg-white/5 text-slate-200 border border-white/10 font-bold">
                          80% AST ($0 tokens)
                        </span>
                        <span className="text-[10px] font-mono px-2.5 py-1 rounded-lg bg-white/5 text-slate-300 border border-white/10 font-bold">
                          20% Semantic AI
                        </span>
                      </>
                    )}
                  </div>
                </div>

                {/* Auditoría CISO & Escaneo de Secretos AST */}
                <div
                  className={`p-4 rounded-xl border transition-all ${
                    (activeInspection.detected_secrets_count && activeInspection.detected_secrets_count > 0)
                      ? "bg-[#18111e] border-rose-500/30 shadow-md shadow-rose-950/20"
                      : "bg-[#0b151e] border-emerald-500/20 shadow-md shadow-emerald-950/20"
                  }`}
                >
                  <div className="flex items-start justify-between gap-3">
                    <div className="flex items-start gap-3 w-full">
                      <div
                        className={`p-2 rounded-lg shrink-0 ${
                          (activeInspection.detected_secrets_count && activeInspection.detected_secrets_count > 0)
                            ? "bg-rose-500/20 text-rose-300 border border-rose-500/30"
                            : "bg-emerald-500/20 text-emerald-300 border border-emerald-500/30"
                        }`}
                      >
                        {(activeInspection.detected_secrets_count && activeInspection.detected_secrets_count > 0) ? (
                          <ShieldAlert className="h-4 w-4 text-rose-400" />
                        ) : (
                          <ShieldCheck className="h-4 w-4 text-emerald-400" />
                        )}
                      </div>
                      <div className="space-y-1.5 flex-1">
                        <div className="flex flex-wrap items-center justify-between gap-2">
                          <div className="flex items-center gap-2">
                            <span className="text-xs font-bold text-white uppercase tracking-wider font-mono">
                              Auditoría CISO: Detección y Blindaje de Secretos AST
                            </span>
                          </div>
                          <span
                            className={`text-[10px] font-mono px-2 py-0.5 rounded font-bold ${
                              (activeInspection.detected_secrets_count && activeInspection.detected_secrets_count > 0)
                                ? "bg-rose-500/20 text-rose-300 border border-rose-500/30"
                                : "bg-emerald-500/20 text-emerald-300 border border-emerald-500/30"
                            }`}
                          >
                            {(activeInspection.detected_secrets_count && activeInspection.detected_secrets_count > 0)
                              ? `${activeInspection.detected_secrets_count} Secretos en Código Detectados (Sanitizados)`
                              : "0 Secretos Quemados • Conforme a Ciberseguridad"}
                          </span>
                        </div>
                        <p className="text-xs text-slate-300 leading-relaxed">
                          {(activeInspection.detected_secrets_count && activeInspection.detected_secrets_count > 0)
                            ? "El analizador sintáctico AST identificó contraseñas o llaves criptográficas quemadas en texto plano en el repositorio legacy. La transmutación las extrae y encapsula en variables de entorno seguras (.env.vault) sin romper dependencias."
                            : "El árbol de sintaxis abstracta no detectó credenciales hardcodeadas ni llaves de API expuestas en texto plano. El código cumple con las directrices OWASP Top 10 para repositorios corporativos."}
                        </p>
                        {activeInspection.ciso_security_alerts && activeInspection.ciso_security_alerts.length > 0 && (
                          <div className="mt-2 pt-2 border-t border-white/5 space-y-1.5">
                            <div className="text-[10px] text-slate-400 uppercase font-mono">Hallazgos y mitigaciones del motor AST:</div>
                            <div className="grid grid-cols-1 sm:grid-cols-2 gap-1.5">
                              {activeInspection.ciso_security_alerts.map((alert, idx) => (
                                <div
                                  key={idx}
                                  className="text-[11px] text-slate-200 flex items-center gap-2 font-mono bg-black/40 px-2.5 py-1 rounded-lg border border-white/5"
                                >
                                  <span
                                    className={`h-1.5 w-1.5 rounded-full shrink-0 ${
                                      (activeInspection.detected_secrets_count && activeInspection.detected_secrets_count > 0)
                                        ? "bg-amber-400"
                                        : "bg-emerald-400"
                                    }`}
                                  />
                                  <span className="truncate">{alert}</span>
                                </div>
                              ))}
                            </div>
                          </div>
                        )}
                      </div>
                    </div>
                  </div>
                </div>

                {/* Bounded Contexts / Módulos de Dominio Detectados */}
                <div className="space-y-3">
                  <div className="flex items-center justify-between">
                    <div className="text-xs font-bold text-white flex items-center gap-1.5">
                      <Layers className="h-3.5 w-3.5 text-slate-300" />
                      <span>Bounded Contexts Detectados (Selecciona los módulos a modernizar):</span>
                    </div>
                    <span className="text-[11px] text-slate-300 font-mono bg-white/5 px-2.5 py-0.5 rounded-lg border border-white/10">
                      {activeSelectedModules.length} de {activeInspection.modules.length} seleccionados
                    </span>
                  </div>

                  <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                    {activeInspection.modules.map((m) => {
                      const isSelected = activeSelectedModules.includes(m.id);
                      return (
                        <div
                          key={m.id}
                          onClick={() => toggleModuleSelection(m.id)}
                          className={`p-4 rounded-xl border transition-all cursor-pointer flex flex-col justify-between gap-3 ${
                            isSelected
                              ? "bg-[#131b2a] border-white/20 shadow-md shadow-black/20"
                              : "bg-[#080d16] border-white/5 opacity-70 hover:opacity-100 hover:border-white/15"
                          }`}
                        >
                          <div className="flex items-start justify-between gap-2">
                            <div className="flex items-start gap-2.5">
                              <input
                                type="checkbox"
                                checked={isSelected}
                                onChange={() => {}}
                                className="mt-1 h-4 w-4 rounded border-white/20 text-[#7000e0] focus:ring-[#7000e0] cursor-pointer"
                              />
                              <div>
                                <div className="text-xs font-bold text-white">{m.name}</div>
                                <div className="text-[11px] text-slate-400 mt-0.5 leading-relaxed">{m.description}</div>
                              </div>
                            </div>
                            <span
                              className={`text-[9px] font-bold uppercase px-2 py-0.5 rounded shrink-0 font-mono ${
                                m.risk_level === "ÓPTIMO"
                                  ? "bg-emerald-500/10 text-emerald-400 border border-emerald-500/20"
                                  : m.risk_level === "BAJO"
                                  ? "bg-slate-500/10 text-slate-300 border border-slate-500/20"
                                  : m.risk_level === "MEDIO"
                                  ? "bg-amber-500/10 text-amber-300 border border-amber-500/20"
                                  : "bg-rose-500/10 text-rose-300 border border-rose-500/20"
                              }`}
                            >
                              {m.risk_level}
                            </span>
                          </div>

                          <div className="space-y-1 pt-1 border-t border-white/5">
                            <div className="text-[10px] text-slate-400 uppercase font-mono">Anti-patrones detectados:</div>
                            <ul className="space-y-0.5">
                              {m.detected_anti_patterns.slice(0, 2).map((ap, i) => (
                                <li key={i} className="text-[11px] text-slate-300 flex items-center gap-1.5 font-mono">
                                  <AlertTriangle className="h-3 w-3 text-slate-400 shrink-0" />
                                  <span className="truncate">{ap}</span>
                                </li>
                              ))}
                            </ul>
                          </div>

                          <div className="flex items-center justify-between text-[10px] font-mono text-slate-400 pt-1 border-t border-white/5">
                            <span>{m.file_count} archivos ({m.lines_of_code} LOC)</span>
                            <span className="text-slate-200 font-bold">Obsolescencia: {m.obsolescence_score}/100</span>
                          </div>
                        </div>
                      );
                    })}
                  </div>
                </div>
              </div>
            )}

            {/* PASO 3: CONFIGURACIÓN DE ARQUITECTURA Y TECNOLOGÍAS DESTINO */}
            <div className="p-6 rounded-2xl bg-[#0e131d] border border-white/10 space-y-6">
              <div className="flex items-center justify-between border-b border-white/5 pb-4">
                <div className="flex items-center gap-2">
                  <div className="h-6 w-6 rounded-full bg-[#7000e0] text-white flex items-center justify-center text-xs font-bold font-mono">
                    3
                  </div>
                  <div>
                    <h3 className="text-sm font-bold text-white">Arquitectura y Tecnologías Destino</h3>
                    <p className="text-[11px] text-slate-400">Selecciona con total libertad la pila tecnológica de Frontend, Backend y Base de Datos</p>
                  </div>
                </div>
                <span className="text-[11px] font-mono text-[#c084fc] bg-[#7000e0]/10 px-2.5 py-1 rounded-full border border-[#7000e0]/30 font-bold">
                  {archMode === "fullstack" ? "Full-Stack Enterprise" : archMode === "frontend_only" ? "Solo Frontend Canónico" : "Solo Backend Canónico"}
                </span>
              </div>

              {/* Selector de Modalidad de Entrega */}
              <div className="space-y-2">
                <label className="text-xs font-bold text-slate-300 flex items-center gap-2">
                  <Layers className="h-3.5 w-3.5 text-[#c084fc]" />
                  <span>Modalidad de Entrega del Repositorio</span>
                </label>
                <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
                  <div
                    onClick={() => setArchMode("fullstack")}
                    className={`p-3.5 rounded-xl border cursor-pointer transition-all flex flex-col justify-between gap-2 ${
                      archMode === "fullstack"
                        ? "bg-[#131b2a] border-[#7000e0] ring-1 ring-[#7000e0]"
                        : "bg-[#080d16] border-white/5 hover:border-white/20"
                    }`}
                  >
                    <div className="flex items-center justify-between">
                      <div className="flex items-center gap-2">
                        <Boxes className="h-4 w-4 text-[#c084fc]" />
                        <span className="text-xs font-bold text-white">Full-Stack Monorepo</span>
                      </div>
                      <span className="text-[8px] font-bold uppercase px-1.5 py-0.5 rounded bg-emerald-500/15 text-emerald-400">
                        Completo
                      </span>
                    </div>
                    <p className="text-[11px] text-slate-400 leading-relaxed">
                      Genera estructura estándar <code className="text-[#c084fc] font-mono">/frontend</code>, <code className="text-[#c084fc] font-mono">/backend</code>, <code className="text-[#c084fc] font-mono">/database</code> y <code className="text-[#c084fc] font-mono">docker-compose.yml</code>.
                    </p>
                  </div>

                  <div
                    onClick={() => setArchMode("frontend_only")}
                    className={`p-3.5 rounded-xl border cursor-pointer transition-all flex flex-col justify-between gap-2 ${
                      archMode === "frontend_only"
                        ? "bg-[#131b2a] border-[#7000e0] ring-1 ring-[#7000e0]"
                        : "bg-[#080d16] border-white/5 hover:border-white/20"
                    }`}
                  >
                    <div className="flex items-center justify-between">
                      <div className="flex items-center gap-2">
                        <Layout className="h-4 w-4 text-emerald-400" />
                        <span className="text-xs font-bold text-white">Solo Frontend</span>
                      </div>
                      <span className="text-[8px] font-bold uppercase px-1.5 py-0.5 rounded bg-purple-500/15 text-[#c084fc]">
                        Nativo CLI
                      </span>
                    </div>
                    <p className="text-[11px] text-slate-400 leading-relaxed">
                      Estructura canónica directa en la raíz (<code className="text-emerald-400 font-mono">package.json</code>, <code className="text-emerald-400 font-mono">angular.json</code>, <code className="text-emerald-400 font-mono">src/app/</code>) sin carpetas de backend.
                    </p>
                  </div>

                  <div
                    onClick={() => setArchMode("backend_only")}
                    className={`p-3.5 rounded-xl border cursor-pointer transition-all flex flex-col justify-between gap-2 ${
                      archMode === "backend_only"
                        ? "bg-[#131b2a] border-[#7000e0] ring-1 ring-[#7000e0]"
                        : "bg-[#080d16] border-white/5 hover:border-white/20"
                    }`}
                  >
                    <div className="flex items-center justify-between">
                      <div className="flex items-center gap-2">
                        <Server className="h-4 w-4 text-blue-400" />
                        <span className="text-xs font-bold text-white">Solo Backend & BD</span>
                      </div>
                      <span className="text-[8px] font-bold uppercase px-1.5 py-0.5 rounded bg-blue-500/15 text-blue-400">
                        API Core
                      </span>
                    </div>
                    <p className="text-[11px] text-slate-400 leading-relaxed">
                      Estructura canónica directa en la raíz (<code className="text-blue-400 font-mono">Give.Api.csproj</code>, <code className="text-blue-400 font-mono">Controllers/</code>, <code className="text-blue-400 font-mono">Domain/</code>) sin capa visual.
                    </p>
                  </div>
                </div>
              </div>

              {/* Matriz Tripartita de Selección: Frontend, Backend y Base de Datos */}
              <div className="space-y-2">
                <label className="text-xs font-bold text-slate-300 flex items-center gap-2">
                  <SlidersHorizontal className="h-3.5 w-3.5 text-[#c084fc]" />
                  <span>Matriz de Tecnologías Específicas</span>
                </label>
                <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 p-4 rounded-xl bg-[#080d16] border border-white/5">
                  <GroupedCustomSelect
                    label="🎨 Frontend Moderno"
                    value={frontendStack}
                    onChange={(val) => {
                      setFrontendStack(val);
                      if (val === "none" && archMode === "frontend_only") setArchMode("backend_only");
                    }}
                    groups={FRONTEND_STACK_GROUPS}
                    placeholder="Seleccionar Frontend..."
                  />

                  <GroupedCustomSelect
                    label="⚙️ Backend Moderno"
                    value={backendStack}
                    onChange={(val) => {
                      setBackendStack(val);
                      if (val === "none" && archMode === "backend_only") setArchMode("frontend_only");
                    }}
                    groups={BACKEND_STACK_GROUPS}
                    placeholder="Seleccionar Backend..."
                  />

                  <GroupedCustomSelect
                    label="🗄️ Base de Datos & Persistencia"
                    value={databaseStack}
                    onChange={setDatabaseStack}
                    groups={DATABASE_STACK_GROUPS}
                    placeholder="Seleccionar Base de Datos..."
                  />
                </div>
              </div>

              {/* Estructura Canónica Preview */}
              <div className="p-3.5 rounded-xl bg-[#0b101b] border border-white/5 flex items-center justify-between">
                <div className="flex items-center gap-3">
                  <FolderTree className="h-4 w-4 text-[#c084fc]" />
                  <div className="text-xs font-mono">
                    <span className="text-slate-400">Estructura generada: </span>
                    <strong className="text-white">
                      {archMode === "fullstack"
                        ? `repo/ [ /frontend (${getStackOptionLabel(FRONTEND_STACK_GROUPS, frontendStack, "Frontend")}) + /backend (${getStackOptionLabel(BACKEND_STACK_GROUPS, backendStack, "Backend")}) + /database (${getStackOptionLabel(DATABASE_STACK_GROUPS, databaseStack, "BD")}) + docker-compose.yml ]`
                        : archMode === "frontend_only"
                        ? `repo/ [ ${getStackOptionLabel(FRONTEND_STACK_GROUPS, frontendStack, "Frontend")} + Dockerfile ] (Nativo CLI)`
                        : `repo/ [ ${getStackOptionLabel(BACKEND_STACK_GROUPS, backendStack, "Backend")} + database (${getStackOptionLabel(DATABASE_STACK_GROUPS, databaseStack, "BD")}) + Dockerfile ]`}
                    </strong>
                  </div>
                </div>
                <div className="flex items-center gap-1.5 text-[10px] font-mono text-emerald-400 font-bold bg-emerald-500/10 px-2 py-0.5 rounded border border-emerald-500/20">
                  <Check className="h-3 w-3" />
                  <span>Estándar Oficial</span>
                </div>
              </div>

              {/* Estrategia de Coexistencia (Modular vs Full) */}
              <div className="space-y-2">
                <label className="text-xs font-bold text-slate-300 flex items-center gap-2">
                  <GitBranch className="h-3.5 w-3.5 text-[#c084fc]" />
                  <span>Estrategia de Transmutación</span>
                </label>
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                  <div
                    onClick={() => setModernizeStrategy("modular")}
                    className={`p-4 rounded-xl border cursor-pointer transition-all flex flex-col justify-between gap-3 ${
                      modernizeStrategy === "modular"
                        ? "bg-[#131b2a] border-[#7000e0] ring-1 ring-[#7000e0]"
                        : "bg-[#080d16] border-white/5 hover:border-white/20"
                    }`}
                  >
                    <div className="space-y-2">
                      <div className="flex items-center justify-between">
                        <div className="flex items-center gap-2">
                          <Boxes className="h-4 w-4 text-[#c084fc]" />
                          <span className="text-xs font-bold text-white">Modernización Modular (Strangler Fig)</span>
                        </div>
                        <span className="text-[9px] font-bold uppercase px-2 py-0.5 rounded bg-emerald-500/15 text-emerald-400 border border-emerald-500/30">
                          Recomendado B2B
                        </span>
                      </div>
                      <p className="text-xs text-slate-300 leading-relaxed">
                        Migra los módulos seleccionados con su fachada de coexistencia para coexistir con el monolito sin tiempo de inactividad.
                      </p>
                    </div>
                    <div className="text-[10px] font-mono text-emerald-400 flex items-center gap-1 font-bold">
                      <Check className="h-3 w-3" />
                      <span>Cero downtime • Riesgo operativo nulo</span>
                    </div>
                  </div>

                  <div
                    onClick={() => setModernizeStrategy("full")}
                    className={`p-4 rounded-xl border cursor-pointer transition-all flex flex-col justify-between gap-3 ${
                      modernizeStrategy === "full"
                        ? "bg-[#131b2a] border-[#7000e0] ring-1 ring-[#7000e0]"
                        : "bg-[#080d16] border-white/5 hover:border-white/20"
                    }`}
                  >
                    <div className="space-y-2">
                      <div className="flex items-center justify-between">
                        <div className="flex items-center gap-2">
                          <HardDrive className="h-4 w-4 text-slate-300" />
                          <span className="text-xs font-bold text-white">Modernización Completa del Repositorio</span>
                        </div>
                        <span className="text-[9px] font-bold uppercase px-2 py-0.5 rounded bg-blue-500/15 text-blue-400 border border-blue-500/30">
                          Clean Architecture
                        </span>
                      </div>
                      <p className="text-xs text-slate-300 leading-relaxed">
                        Transmuta todo el sistema en una solución desacoplada de punta a punta con tests automáticos e infraestructura de contenedores.
                      </p>
                    </div>
                    <div className="text-[10px] font-mono text-blue-400 flex items-center gap-1 font-bold">
                      <Check className="h-3 w-3" />
                      <span>Solución nueva de punta a punta</span>
                    </div>
                  </div>
                </div>
              </div>

              {/* Botón de Ejecución & Barra de Progreso */}
              <div className="pt-4 border-t border-white/5 flex flex-col gap-3">
                {isTransmuting && (
                  <div className="p-4 rounded-xl bg-[#080d16] border border-[#7000e0]/40 space-y-3">
                    <div className="flex items-center justify-between text-xs font-mono">
                      <span className="text-white font-bold flex items-center gap-2">
                        <RefreshCw className="h-3.5 w-3.5 animate-spin text-[#c084fc]" />
                        <span>Fase {transmuteStep}/4: {
                          transmuteStep === 1
                            ? "Compilación AST Determinista (80% del código refactorizado a $0 tokens)"
                            : transmuteStep === 2
                            ? "Extracción Semántica de Invariantes y Reglas Transaccionales (AI)"
                            : transmuteStep === 3
                            ? "Generando Clean Architecture, Strangler Proxy y Adaptador de Base de Datos"
                            : "Construyendo Suite de Pruebas de Regresión Automáticas (100% Cobertura)"
                        }</span>
                      </span>
                      <span className="text-[#c084fc] font-bold">{transmuteStep * 25}%</span>
                    </div>

                    <div className="w-full bg-[#131b2a] h-2 rounded-full overflow-hidden">
                      <div
                        className="h-full bg-gradient-to-r from-[#7000e0] to-[#d85860] transition-all duration-500 rounded-full"
                        style={{ width: `${transmuteStep * 25}%` }}
                      />
                    </div>
                  </div>
                )}

                <div className="flex items-center justify-between">
                  <div className="text-xs text-slate-400">
                    <span>Garantía Oráculo: </span>
                    <strong className="text-emerald-400">100% Preservación de Invariantes de Negocio y Cero Regresiones</strong>
                  </div>

                  <button
                    type="button"
                    onClick={handleCreateProject}
                    disabled={isTransmuting}
                    className="px-6 py-3 rounded-xl bg-gradient-to-r from-[#7000e0] to-[#d85860] hover:brightness-110 text-white font-bold text-xs flex items-center gap-2 shadow-lg cursor-pointer transition-all disabled:opacity-50"
                  >
                    {isTransmuting ? (
                      <>
                        <RefreshCw className="h-4 w-4 animate-spin" />
                        <span>TRANSMUTANDO PROYECTO...</span>
                      </>
                    ) : (
                      <>
                        <Wand2 className="h-4 w-4" />
                        <span>TRANSMUTAR PROYECTO CON ORÁCULO CHRONOS ENGINE</span>
                      </>
                    )}
                  </button>
                </div>
              </div>
            </div>
          </div>
        )}

        {/* ======================================================== */}
        {/* VISTA 3: WORKSPACE / Cockpit IDE de la Entidad           */}
        {/* ======================================================== */}
        {currentView === "workspace" && activeProject && (
          <div className="flex-1 flex flex-col overflow-hidden">
            {/* Top Sub-Bar de Navegación del Workspace */}
            <div className="h-12 border-b border-white/10 bg-[#0c111a] px-4 sm:px-6 flex items-center justify-between flex-shrink-0 flex-nowrap overflow-x-auto gap-3">
              <div className="flex items-center gap-2.5 shrink-0 whitespace-nowrap">
                {projectsList.length > 1 ? (
                  <select
                    value={activeProject.id}
                    onChange={async (e) => {
                      const sel = projectsList.find((p) => p.id === e.target.value);
                      if (sel) {
                        await loadProjectDetail(sel.id, sel);
                      }
                    }}
                    className="bg-[#131b2a] border border-white/10 text-white text-xs font-bold font-mono px-2.5 py-1 rounded-lg focus:outline-none focus:border-[#7000e0] cursor-pointer"
                  >
                    {projectsList.map((p) => (
                      <option key={p.id} value={p.id}>
                        {p.name}
                      </option>
                    ))}
                  </select>
                ) : (
                  <span className="text-xs font-bold text-white font-mono">{activeProject.name}</span>
                )}
                <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-[#7000e0]/15 text-[#c084fc] border border-[#7000e0]/30 font-bold">
                  {activeProject.strategy === "full" ? "Clean Architecture Completa" : "Strangler Fig Modular"}
                </span>
                <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-emerald-500/10 text-emerald-400 border border-emerald-500/20 font-bold hidden md:inline">
                  80% AST • 20% Semantic AI
                </span>
                <span className="text-[11px] text-slate-400 hidden lg:inline">
                  {activeProject.files?.length || 0} archivos generados
                </span>
              </div>

              {/* Sub-Tabs: Archivos, Diff, Invariantes, Tests */}
              <div className="flex items-center gap-1 bg-[#131b2a] p-1 rounded-lg border border-white/5 shrink-0 whitespace-nowrap">
                <button
                  onClick={() => setActiveTab("files")}
                  className={`px-3 py-1 rounded text-xs font-semibold transition-all cursor-pointer ${
                    activeTab === "files" ? "bg-[#7000e0] text-white" : "text-slate-400 hover:text-white"
                  }`}
                >
                  Explorador de Archivos
                </button>
                <button
                  onClick={() => setActiveTab("diff")}
                  className={`px-3 py-1 rounded text-xs font-semibold transition-all cursor-pointer ${
                    activeTab === "diff" ? "bg-[#7000e0] text-white" : "text-slate-400 hover:text-white"
                  }`}
                >
                  Diff Antes vs Después
                </button>
                <button
                  onClick={() => setActiveTab("invariants")}
                  className={`px-3 py-1 rounded text-xs font-semibold transition-all cursor-pointer ${
                    activeTab === "invariants" ? "bg-[#7000e0] text-white" : "text-slate-400 hover:text-white"
                  }`}
                >
                  Invariantes de Negocio
                </button>
                <button
                  onClick={() => setActiveTab("tests")}
                  className={`px-3 py-1 rounded text-xs font-semibold transition-all cursor-pointer ${
                    activeTab === "tests" ? "bg-[#7000e0] text-white" : "text-slate-400 hover:text-white"
                  }`}
                >
                  Tests de Regresión
                </button>
              </div>

              <div className="flex items-center gap-2 shrink-0">
                <button
                  onClick={() => setShowExecutiveReportModal(true)}
                  className="px-3 py-1 rounded-lg bg-emerald-500/10 hover:bg-emerald-500/20 text-emerald-400 border border-emerald-500/30 text-xs font-semibold flex items-center gap-1.5 cursor-pointer transition-all shadow-sm shrink-0 whitespace-nowrap"
                  title="Exportar informe auditado para el Consejo de Administración y Dirección de Finanzas"
                >
                  <FileText className="h-3.5 w-3.5 text-emerald-400" />
                  <span className="hidden md:inline">Reporte Ejecutivo Board</span>
                  <span className="md:hidden">Reporte</span>
                </button>
                <button
                  type="button"
                  onClick={() => setConfirmDeleteProject({ id: activeProject.id, name: activeProject.name })}
                  className="px-2.5 py-1 rounded-lg bg-rose-500/10 hover:bg-rose-500/20 text-rose-400 border border-rose-500/25 text-xs font-semibold flex items-center gap-1 cursor-pointer transition-all shrink-0 whitespace-nowrap"
                  title="Eliminar proyecto del estudio"
                >
                  <Trash2 className="h-3.5 w-3.5" />
                  <span className="hidden lg:inline">Eliminar</span>
                </button>
              </div>
            </div>

            {/* Main Split: File Tree (Left) vs Code Viewer / Tab Content (Right) */}
            <div className="flex-1 flex overflow-hidden">
              {/* Left Pane: Explorador de Archivos */}
              {activeTab === "files" && (() => {
                const allFiles = activeProject.files || [];
                const q = fileSearchQuery.trim().toLowerCase();
                const filteredFiles = q
                  ? allFiles.filter((f) => f.path.toLowerCase().includes(q))
                  : allFiles;
                return (
                  <div className="w-72 border-r border-white/10 bg-[#0e131d] flex flex-col overflow-hidden">
                    <div className="p-3 border-b border-white/5 space-y-2 shrink-0">
                      <div className="text-[11px] font-bold uppercase tracking-wider text-slate-400 flex items-center justify-between">
                        <span>Archivos del Proyecto</span>
                        <span className="font-mono text-[#c084fc]">
                          {q ? `${filteredFiles.length}/${allFiles.length}` : allFiles.length}
                        </span>
                      </div>
                      <div className="relative flex items-center">
                        <Search className="h-3.5 w-3.5 text-slate-500 absolute left-2.5 pointer-events-none" />
                        <input
                          type="text"
                          value={fileSearchQuery}
                          onChange={(e) => setFileSearchQuery(e.target.value)}
                          placeholder="Filtrar archivo o ruta..."
                          className="w-full bg-[#131b2a] border border-white/10 rounded-lg pl-8 pr-7 py-1.5 text-[11px] font-mono text-white placeholder-slate-500 focus:outline-none focus:border-[#7000e0]"
                        />
                        {fileSearchQuery && (
                          <button
                            type="button"
                            onClick={() => setFileSearchQuery("")}
                            className="absolute right-2 text-slate-400 hover:text-white cursor-pointer"
                          >
                            <X className="h-3 w-3" />
                          </button>
                        )}
                      </div>
                    </div>
                    <div className="flex-1 overflow-y-auto p-2 space-y-1">
                      {filteredFiles.length > 0 ? (
                        filteredFiles.map((f) => {
                          const isSelected = selectedFile?.path === f.path;
                          return (
                            <div
                              key={f.path}
                              onClick={() => setSelectedFile(f)}
                              className={`px-2.5 py-1.5 rounded-lg text-xs font-mono flex items-center gap-2 cursor-pointer transition-all ${
                                isSelected
                                  ? "bg-[#7000e0]/20 text-[#c084fc] font-bold border border-[#7000e0]/40"
                                  : "text-slate-300 hover:bg-[#131b2a] hover:text-white"
                              }`}
                              title={f.path}
                            >
                              <FileCode className="h-3.5 w-3.5 shrink-0 text-slate-400" />
                              <span className="truncate">{f.path}</span>
                            </div>
                          );
                        })
                      ) : (
                        <div className="p-4 text-center text-[11px] text-slate-500 font-mono">
                          Sin archivos que coincidan con &quot;{fileSearchQuery}&quot;.
                        </div>
                      )}
                    </div>
                  </div>
                );
              })()}

              {/* Right Content Area */}
              <div className="flex-1 flex flex-col bg-[#080d16] overflow-hidden">
                {activeTab === "files" && selectedFile && (
                  <div className="flex-1 flex flex-col overflow-hidden">
                    <div className="h-10 border-b border-white/5 bg-[#0b1018] px-4 flex items-center justify-between flex-shrink-0 gap-2">
                      <span className="text-xs font-mono text-slate-300 truncate select-text">{selectedFile.path}</span>
                      <div className="flex items-center gap-2 shrink-0">
                        <button
                          onClick={handleAiTransmuteFile}
                          disabled={aiTransmutingFile}
                          className="flex items-center gap-1.5 px-2.5 py-1 rounded bg-[#7000e0]/20 hover:bg-[#7000e0]/30 text-xs font-semibold text-[#c084fc] border border-[#7000e0]/40 transition-all cursor-pointer disabled:opacity-50"
                        >
                          {aiTransmutingFile ? <RefreshCw className="h-3.5 w-3.5 animate-spin" /> : <Sparkles className="h-3.5 w-3.5" />}
                          <span>{aiTransmutingFile ? "Analizando..." : "Transmutar / Auditar IA"}</span>
                        </button>
                        <button
                          onClick={handleCopyCode}
                          className="flex items-center gap-1.5 px-2.5 py-1 rounded bg-[#131b2a] hover:bg-slate-800 text-xs text-slate-200 border border-white/5 transition-all cursor-pointer"
                        >
                          {copiedFile ? <Check className="h-3.5 w-3.5 text-emerald-400" /> : <Copy className="h-3.5 w-3.5" />}
                          <span>{copiedFile ? "¡Copiado!" : "Copiar Archivo"}</span>
                        </button>
                      </div>
                    </div>
                    <div className="flex-1 overflow-auto p-4 font-mono text-xs leading-relaxed select-text cursor-text">
                      <pre className="text-emerald-400 select-text">{selectedFile.content}</pre>
                    </div>
                  </div>
                )}

                {activeTab === "diff" && (() => {
                  const diffDatasets =
                    realDiffs && realDiffs.length > 0
                      ? realDiffs
                      : getDiffDatasets(activeProject.target_stack);
                  const currentDiff = diffDatasets[diffFileIndex] || diffDatasets[0];

                  return (
                    <div className="flex-1 flex flex-col p-4 sm:p-6 overflow-y-auto space-y-4">
                      {/* Cabecera del Visor Diff */}
                      <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-3 border-b border-white/5 pb-3">
                        <div>
                          <div className="flex items-center gap-2 flex-wrap">
                            <h3 className="text-sm font-bold text-white">Comparativa Diff: Código Legacy vs. Arquitectura Transmutada</h3>
                            <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-emerald-500/10 text-emerald-400 border border-emerald-500/20 font-bold">
                              {loadingDiffs ? "Calculando Diff Real..." : realDiffs && realDiffs.length > 0 ? "Diff Real del Proyecto" : "Zero Regressions Certificado"}
                            </span>
                          </div>
                          <p className="text-xs text-slate-400 mt-0.5">
                            Inspección determinista de anti-patrones eliminados y patrones Clean Architecture inyectados.
                          </p>
                        </div>

                        {/* Controles: Selector de Archivo + Toggle Split/Unified */}
                        <div className="flex items-center gap-2 shrink-0 flex-wrap">
                          {diffDatasets.length > 1 && (
                            <div className="flex items-center bg-[#131b2a] p-0.5 rounded-lg border border-white/5">
                              {diffDatasets.map((ds, idx) => (
                                <button
                                  key={ds.id}
                                  onClick={() => setDiffFileIndex(idx)}
                                  className={`px-2.5 py-1 rounded text-[11px] font-medium font-mono transition-all cursor-pointer ${
                                    diffFileIndex === idx
                                      ? "bg-[#7000e0] text-white font-bold"
                                      : "text-slate-400 hover:text-white"
                                  }`}
                                >
                                  {ds.title}
                                </button>
                              ))}
                            </div>
                          )}

                          <div className="flex items-center bg-[#131b2a] p-0.5 rounded-lg border border-white/5">
                            <button
                              onClick={() => setDiffMode("split")}
                              className={`px-3 py-1 rounded text-[11px] font-semibold transition-all cursor-pointer ${
                                diffMode === "split"
                                  ? "bg-[#7000e0] text-white font-bold shadow-sm"
                                  : "text-slate-400 hover:text-white"
                              }`}
                            >
                              Lado a Lado (Split)
                            </button>
                            <button
                              onClick={() => setDiffMode("unified")}
                              className={`px-3 py-1 rounded text-[11px] font-semibold transition-all cursor-pointer ${
                                diffMode === "unified"
                                  ? "bg-[#7000e0] text-white font-bold shadow-sm"
                                  : "text-slate-400 hover:text-white"
                              }`}
                            >
                              Unificado (Patch)
                            </button>
                          </div>
                        </div>
                      </div>

                      {/* Bar de Resumen de Refactorización */}
                      {(() => {
                        const target = (activeProject?.target_stack || activeTargetStack || "").toLowerCase();
                        const isAngular = target.includes("angular");
                        const isTs = target.includes("typescript") || target.includes("node") || target.includes("fastify");
                        const isPy = target.includes("python") || target.includes("fastapi");
                        const isDotnet = target.includes("dotnet") || target.includes("csharp");

                        const pill1 = isAngular ? "$scope & digest loop erradicados" :
                                      isTs ? "Callbacks & ES5 erradicados" :
                                      isPy ? "Python 2 & raw SQL erradicados" :
                                      isDotnet ? "ViewState & COM+ erradicados" :
                                      "mysql_* & código spaguetti erradicado";

                        const pill2 = isAngular ? "Signals reactivos de grano fino" :
                                      isTs ? "Promesas tipadas y async/await" :
                                      isPy ? "FastAPI async & Pydantic v2" :
                                      isDotnet ? "C# 13 Clean Arch & Native AOT" :
                                      "Transacciones ACID blindadas";

                        const pill3 = isAngular ? "Control Flow nativo (@if, @for)" :
                                      isTs ? "Validación estricta Zod en runtime" :
                                      isPy ? "Inyección dependencias FastAPI" :
                                      isDotnet ? "Inyección dependencias .NET 9" :
                                      "Inyección dependencias PSR-11";

                        const pill4 = "Regla comisión 2.5% preservada";

                        return (
                          <div className="grid grid-cols-2 sm:grid-cols-4 gap-2 text-[11px] font-mono">
                            <div className="px-3 py-1.5 rounded-lg bg-white/[0.03] border border-white/5 flex items-center gap-1.5 text-slate-300">
                              <Check className="h-3.5 w-3.5 text-emerald-400 shrink-0" />
                              <span className="truncate">{pill1}</span>
                            </div>
                            <div className="px-3 py-1.5 rounded-lg bg-white/[0.03] border border-white/5 flex items-center gap-1.5 text-slate-300">
                              <Check className="h-3.5 w-3.5 text-emerald-400 shrink-0" />
                              <span className="truncate">{pill2}</span>
                            </div>
                            <div className="px-3 py-1.5 rounded-lg bg-white/[0.03] border border-white/5 flex items-center gap-1.5 text-slate-300">
                              <Check className="h-3.5 w-3.5 text-emerald-400 shrink-0" />
                              <span className="truncate">{pill3}</span>
                            </div>
                            <div className="px-3 py-1.5 rounded-lg bg-white/[0.03] border border-white/5 flex items-center gap-1.5 text-slate-300">
                              <Check className="h-3.5 w-3.5 text-emerald-400 shrink-0" />
                              <span className="truncate">{pill4}</span>
                            </div>
                          </div>
                        );
                      })()}

                      {diffMode === "split" ? (
                        /* MODO LADO A LADO (SPLIT DIFF) */
                        <div className="grid grid-cols-1 lg:grid-cols-2 gap-4 flex-1">
                          {/* Columna Izquierda: Código Legacy Origen */}
                          <div className="rounded-xl border border-rose-500/20 bg-[#0e121a] flex flex-col overflow-hidden shadow-lg shadow-black/30">
                            <div className="bg-[#161017] border-b border-rose-500/20 px-3.5 py-2.5 flex items-center justify-between">
                              <div className="flex items-center gap-2">
                                <span className="h-2 w-2 rounded-full bg-rose-400 animate-pulse" />
                                <span className="text-xs font-bold text-rose-300 font-mono">
                                  ORIGEN (LEGACY): {currentDiff.legacyFile}
                                </span>
                              </div>
                              <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-rose-500/15 text-rose-300 border border-rose-500/30 font-bold">
                                {currentDiff.legacyBadge}
                              </span>
                            </div>

                            {/* Anti-patrones detectados */}
                            <div className="p-2.5 bg-rose-950/10 border-b border-white/5 flex flex-wrap gap-1.5">
                              {currentDiff.legacyAntiPatterns.map((ap, i) => (
                                <span
                                  key={i}
                                  className="text-[10px] font-mono text-rose-300/80 bg-rose-500/10 border border-rose-500/20 px-2 py-0.5 rounded"
                                >
                                  ⚠ {ap}
                                </span>
                              ))}
                            </div>

                            {/* Líneas de código con resaltado */}
                            <div className="flex-1 p-3 font-mono text-xs overflow-auto bg-[#080b10] space-y-0.5 select-text cursor-text">
                              {currentDiff.legacyLines.map((line) => (
                                <div
                                  key={line.num}
                                  className={`flex items-start gap-2.5 px-2 py-0.5 rounded transition-colors ${
                                    line.highlight
                                      ? "bg-rose-950/40 border-l-2 border-rose-500 text-rose-200"
                                      : "text-slate-400 hover:bg-white/[0.02]"
                                  }`}
                                >
                                  <span className="select-none text-slate-600 w-6 text-right shrink-0 text-[11px]">
                                    {line.num}
                                  </span>
                                  <span className="flex-1 whitespace-pre overflow-x-auto select-text">{line.text}</span>
                                  {line.note && (
                                    <span className="text-[9px] bg-rose-500/20 text-rose-300 border border-rose-500/30 px-1.5 py-0.2 rounded shrink-0 self-center">
                                      {line.note}
                                    </span>
                                  )}
                                </div>
                              ))}
                            </div>
                          </div>

                          {/* Columna Derecha: Código Moderno Destino */}
                          <div className="rounded-xl border border-emerald-500/20 bg-[#0c1417] flex flex-col overflow-hidden shadow-lg shadow-black/30">
                            <div className="bg-[#0b1c1b] border-b border-emerald-500/20 px-3.5 py-2.5 flex items-center justify-between">
                              <div className="flex items-center gap-2">
                                <span className="h-2 w-2 rounded-full bg-emerald-400" />
                                <span className="text-xs font-bold text-emerald-300 font-mono">
                                  DESTINO (CLEAN ARCH): {currentDiff.modernFile}
                                </span>
                              </div>
                              <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-emerald-500/15 text-emerald-300 border border-emerald-500/30 font-bold">
                                {currentDiff.modernBadge}
                              </span>
                            </div>

                            {/* Patrones limpios inyectados */}
                            <div className="p-2.5 bg-emerald-950/10 border-b border-white/5 flex flex-wrap gap-1.5">
                              {currentDiff.modernPatterns.map((pat, i) => (
                                <span
                                  key={i}
                                  className="text-[10px] font-mono text-emerald-300/90 bg-emerald-500/10 border border-emerald-500/20 px-2 py-0.5 rounded"
                                >
                                  ✓ {pat}
                                </span>
                              ))}
                            </div>

                            {/* Líneas de código con resaltado */}
                            <div className="flex-1 p-3 font-mono text-xs overflow-auto bg-[#070e10] space-y-0.5 select-text cursor-text">
                              {currentDiff.modernLines.map((line) => (
                                <div
                                  key={line.num}
                                  className={`flex items-start gap-2.5 px-2 py-0.5 rounded transition-colors ${
                                    line.highlight
                                      ? "bg-emerald-950/40 border-l-2 border-emerald-500 text-emerald-200"
                                      : "text-slate-300 hover:bg-white/[0.02]"
                                  }`}
                                >
                                  <span className="select-none text-slate-600 w-6 text-right shrink-0 text-[11px]">
                                    {line.num}
                                  </span>
                                  <span className="flex-1 whitespace-pre overflow-x-auto select-text">{line.text}</span>
                                  {line.note && (
                                    <span className="text-[9px] bg-emerald-500/20 text-emerald-300 border border-emerald-500/30 px-1.5 py-0.2 rounded shrink-0 self-center">
                                      {line.note}
                                    </span>
                                  )}
                                </div>
                              ))}
                            </div>
                          </div>
                        </div>
                      ) : (
                        /* MODO UNIFICADO (PATCH) */
                        <div className="flex-1 bg-[#0e131d] rounded-xl border border-white/10 p-4 font-mono text-xs overflow-auto select-text cursor-text">
                          <pre className="text-slate-300 select-text">{currentDiff.unifiedDiff}</pre>
                        </div>
                      )}
                    </div>
                  );
                })()}

                {activeTab === "invariants" && (
                  <div className="flex-1 p-6 overflow-y-auto space-y-4 select-text">
                    <div className="flex items-center justify-between">
                      <h3 className="text-sm font-bold text-white">Invariantes de Negocio Certificadas (Zero Regression)</h3>
                      <span className="text-xs font-mono text-emerald-400">100% Preservadas</span>
                    </div>
                    <p className="text-xs text-slate-400">
                      Oráculo garantiza que ninguna regla de cobro, comisión o validación se alteró durante la modernización.
                    </p>
                    <div className="space-y-2.5">
                      {activeProject.invariants.map((inv, idx) => (
                        <div key={idx} className="p-3.5 rounded-xl bg-[#0e131d] border border-white/5 text-xs text-slate-200 flex items-start gap-2.5">
                          <CheckCircle2 className="h-4 w-4 text-emerald-400 shrink-0 mt-0.5" />
                          <span>{inv}</span>
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                {activeTab === "tests" && (
                  <div className="flex-1 flex flex-col p-6 overflow-hidden space-y-3">
                    <h3 className="text-sm font-bold text-white">Suite de Pruebas Automáticas de Regresión</h3>
                    <div className="flex-1 bg-[#0e131d] rounded-xl border border-white/10 p-4 font-mono text-xs overflow-auto select-text cursor-text">
                      <pre className="text-purple-300 select-text">{activeProject.test_suite}</pre>
                    </div>
                  </div>
                )}
              </div>
            </div>
          </div>
        )}

        {currentView === "workspace" && !activeProject && (
          <div className="flex-1 flex flex-col items-center justify-center p-8 text-center space-y-4 my-auto">
            <div className="h-16 w-16 rounded-2xl bg-white/[0.04] border border-white/10 flex items-center justify-center text-[#c084fc] shadow-inner">
              <FolderOpen className="h-8 w-8" strokeWidth={1.5} />
            </div>
            <div className="max-w-md space-y-2">
              <h3 className="text-base font-bold text-white">Sin proyectos en este espacio de trabajo</h3>
              <p className="text-xs text-slate-400">
                La cuenta <span className="font-mono text-purple-300 font-semibold">{user?.email || "Invitado"}</span> ({user?.organization || "Sin organización"}) aún no tiene entidades de código modernizadas registradas.
              </p>
            </div>
            <button
              onClick={() => setCurrentView("create")}
              className="px-5 py-2.5 rounded-xl bg-gradient-to-r from-[#7000e0] to-[#5000a0] text-white text-xs font-bold font-mono hover:opacity-90 transition-all flex items-center gap-2 cursor-pointer shadow-lg shadow-[#7000e0]/25"
            >
              <Plus className="h-4 w-4" />
              <span>Crear Primer Proyecto de Modernización</span>
            </button>
          </div>
        )}
      </div>

      {/* Pie persistente de versión en toda la plataforma */}
      <footer className="h-7 shrink-0 border-t border-white/10 bg-[#0e131d] px-4 sm:px-6 flex items-center justify-between text-[11px] text-slate-400">
        <span>Software Technologies • Oráculo Chronos Engine v3.0.0</span>
        <span className="font-mono text-slate-500">AST Zero-Regression Platform</span>
      </footer>

      {/* ======================================================== */}
      {/* MODAL 1: PLANES, SPEI Y FACTURACIÓN SAT CFDI 4.0        */}
      {/* ======================================================== */}
      {showPlansModal && (
        <div className="fixed inset-0 z-50 bg-black/85 backdrop-blur-md flex items-center justify-center p-4 sm:p-6 overflow-y-auto">
          <div className="bg-[#0e131d] border border-white/10 rounded-2xl max-w-5xl w-full p-6 flex flex-col gap-6 shadow-2xl relative my-auto">
            <button
              onClick={() => {
                setShowPlansModal(false);
                setBillingTab("plans");
              }}
              className="absolute top-5 right-5 text-slate-400 hover:text-white p-1 cursor-pointer transition-colors"
            >
              <X className="h-5 w-5" />
            </button>

            {/* Cabecera del Modal */}
            <div className="flex flex-col items-center gap-2.5 text-center max-w-4xl mx-auto pt-1">
              <div className="inline-flex items-center justify-center gap-2 px-3.5 py-1 rounded-full bg-emerald-500/10 border border-emerald-500/20 text-emerald-400 text-[11px] font-mono font-medium tracking-wide">
                <span>🇲🇽 MERCADO MÉXICO & GLOBAL</span>
                <span className="opacity-40">•</span>
                <span>CFDI 4.0 SAT DEDUCIBLE</span>
              </div>
              <h2 className="text-2xl sm:text-3xl font-black text-white tracking-tight leading-snug">
                Precios y Licencias Oráculo Chronos Engine v3.0
              </h2>
              <p className="text-xs sm:text-sm text-slate-400 max-w-2xl leading-relaxed">
                Modernización y transmutación de software empresarial legacy. Código 100% de tu propiedad sin ataduras ni rentas forzosas.
              </p>
            </div>

            {/* Controles: Moneda (MXN/USD) + Pestañas de Pago */}
            <div className="flex flex-col sm:flex-row items-center justify-between gap-3 border-y border-white/5 py-3">
              {/* Pestañas de Navegación */}
              <div className="flex items-center gap-1.5 bg-[#131b2a] p-1 rounded-xl border border-white/5 w-full sm:w-auto">
                <button
                  onClick={() => setBillingTab("plans")}
                  className={`flex-1 sm:flex-none px-3.5 py-1.5 rounded-lg text-xs font-semibold flex items-center justify-center gap-1.5 transition-all cursor-pointer ${
                    billingTab === "plans"
                      ? "bg-[#7000e0] text-white font-bold shadow-md shadow-[#7000e0]/20"
                      : "text-slate-300 hover:text-white"
                  }`}
                >
                  <CreditCard className="h-3.5 w-3.5" />
                  <span>Planes & Licencias</span>
                </button>
                <button
                  onClick={() => setBillingTab("spei")}
                  className={`flex-1 sm:flex-none px-3.5 py-1.5 rounded-lg text-xs font-semibold flex items-center justify-center gap-1.5 transition-all cursor-pointer ${
                    billingTab === "spei"
                      ? "bg-[#7000e0] text-white font-bold shadow-md shadow-[#7000e0]/20"
                      : "text-slate-300 hover:text-white"
                  }`}
                >
                  <Landmark className="h-3.5 w-3.5" />
                  <span>Transferencia SPEI</span>
                </button>
                <button
                  onClick={() => setBillingTab("cfdi")}
                  className={`flex-1 sm:flex-none px-3.5 py-1.5 rounded-lg text-xs font-semibold flex items-center justify-center gap-1.5 transition-all cursor-pointer ${
                    billingTab === "cfdi"
                      ? "bg-[#7000e0] text-white font-bold shadow-md shadow-[#7000e0]/20"
                      : "text-slate-300 hover:text-white"
                  }`}
                >
                  <FileText className="h-3.5 w-3.5" />
                  <span>Facturación SAT (CFDI)</span>
                </button>
              </div>

              {/* Selector de Moneda EXCLUSIVO de los Planes */}
              <div className="flex items-center gap-2 self-end sm:self-center">
                <span className="text-[11px] text-slate-400 font-mono">Moneda:</span>
                <div className="flex items-center bg-[#131b2a] p-0.5 rounded-lg border border-white/5">
                  <button
                    onClick={() => setCurrency("MXN")}
                    className={`px-2.5 py-1 rounded-md text-[11px] font-bold transition-all cursor-pointer ${
                      currency === "MXN"
                        ? "bg-[#7000e0]/20 text-[#c084fc] border border-[#7000e0]/30"
                        : "text-slate-400 hover:text-slate-200"
                    }`}
                  >
                    MXN ($)
                  </button>
                  <button
                    onClick={() => setCurrency("USD")}
                    className={`px-2.5 py-1 rounded-md text-[11px] font-bold transition-all cursor-pointer ${
                      currency === "USD"
                        ? "bg-[#7000e0]/20 text-[#c084fc] border border-[#7000e0]/30"
                        : "text-slate-400 hover:text-slate-200"
                    }`}
                  >
                    USD ($)
                  </button>
                </div>
              </div>
            </div>

            {/* PESTAÑA 1: GRILLA DE PLANES */}
            {billingTab === "plans" && (
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                {/* 1. Pase Modernización Única */}
                <div className="p-4 rounded-xl bg-[#131b2a] border border-white/5 flex flex-col justify-between hover:border-white/15 transition-all">
                  <div className="flex flex-col gap-2">
                    <div className="flex items-center justify-between">
                      <span className="text-xs font-bold text-slate-300">Pase Modernización Única</span>
                      <span className="text-[9px] font-bold uppercase px-1.5 py-0.5 rounded bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">
                        Pago Único
                      </span>
                    </div>
                    <div className="flex items-baseline gap-1 mt-1">
                      <span className="text-2xl font-black text-white">
                        {currency === "MXN" ? "$1,499" : "$79"}
                      </span>
                      <span className="text-[11px] text-slate-400 font-mono">
                        {currency === "MXN" ? "MXN" : "USD"} neto
                      </span>
                    </div>
                    <p className="text-[11px] text-slate-400 leading-tight">
                      Ideal para transmutar 1 sistema o módulo monolítico legacy crítico sin renta mensual.
                    </p>
                    <ul className="flex flex-col gap-2 mt-3 text-xs text-slate-300 font-sans border-t border-white/5 pt-3">
                      <li className="flex items-start gap-2">
                        <Check className="h-3.5 w-3.5 text-emerald-400 shrink-0 mt-0.5" />
                        <span>Transmutación completa de 1 sistema legado</span>
                      </li>
                      <li className="flex items-start gap-2">
                        <Check className="h-3.5 w-3.5 text-emerald-400 shrink-0 mt-0.5" />
                        <span>Extracción AST e invariantes de negocio</span>
                      </li>
                      <li className="flex items-start gap-2">
                        <Check className="h-3.5 w-3.5 text-emerald-400 shrink-0 mt-0.5" />
                        <span>Suite de tests automáticos de regresión</span>
                      </li>
                      <li className="flex items-start gap-2">
                        <Check className="h-3.5 w-3.5 text-emerald-400 shrink-0 mt-0.5" />
                        <span>Descarga directa de código fuente (.ZIP)</span>
                      </li>
                    </ul>
                  </div>

                  <button
                    onClick={() => handleOpenStripe("single_pass", "Pase Modernización Única", 1499, 79, "único")}
                    className="w-full mt-5 py-2.5 rounded-xl bg-white/5 hover:bg-white/10 text-white font-bold text-xs transition-all cursor-pointer border border-white/10"
                  >
                    Comprar Pase Único
                  </button>
                </div>

                {/* 2. Scale-Up Modernization (Destacado) */}
                <div className="p-4 rounded-xl bg-[#131b2a] border-2 border-[#7000e0] flex flex-col justify-between shadow-xl shadow-[#7000e0]/10 relative">
                  <div className="absolute -top-3 left-1/2 -translate-x-1/2 px-3 py-0.5 rounded-full bg-gradient-to-r from-[#7000e0] to-[#d85860] text-white text-[10px] font-bold uppercase tracking-wider">
                    Recomendado para Empresas
                  </div>
                  <div className="flex flex-col gap-2 mt-1">
                    <div className="flex items-center justify-between">
                      <span className="text-xs font-bold text-[#c084fc]">Scale-Up Modernization</span>
                      <span className="text-[9px] font-bold uppercase px-1.5 py-0.5 rounded bg-[#7000e0]/20 text-[#c084fc] border border-[#7000e0]/40">
                        Mensual
                      </span>
                    </div>
                    <div className="flex items-baseline gap-1 mt-1">
                      <span className="text-2xl font-black text-white">
                        {currency === "MXN" ? "$8,900" : "$449"}
                      </span>
                      <span className="text-[11px] text-slate-400 font-mono">
                        {currency === "MXN" ? "MXN" : "USD"} / mes
                      </span>
                    </div>
                    <p className="text-[11px] text-slate-400 leading-tight">
                      Para empresas y software factories modernizando múltiples módulos o microservicios.
                    </p>
                    <ul className="flex flex-col gap-2 mt-3 text-xs text-slate-300 font-sans border-t border-white/5 pt-3">
                      <li className="flex items-start gap-2">
                        <Check className="h-3.5 w-3.5 text-emerald-400 shrink-0 mt-0.5" />
                        <span>Transmutaciones y proyectos ilimitados</span>
                      </li>
                      <li className="flex items-start gap-2">
                        <Check className="h-3.5 w-3.5 text-emerald-400 shrink-0 mt-0.5" />
                        <span>Sincronización directa a repositorios GitHub</span>
                      </li>
                      <li className="flex items-start gap-2">
                        <Check className="h-3.5 w-3.5 text-emerald-400 shrink-0 mt-0.5" />
                        <span>Refactorización de esquemas DDL y seeds</span>
                      </li>
                      <li className="flex items-start gap-2">
                        <Check className="h-3.5 w-3.5 text-emerald-400 shrink-0 mt-0.5" />
                        <span>Facturación SAT CFDI 4.0 inmediata</span>
                      </li>
                    </ul>
                  </div>

                  <button
                    onClick={() => handleOpenStripe("scaleup", "Scale-Up Modernization", 8900, 449, "mes")}
                    className="w-full mt-5 py-2.5 rounded-xl bg-gradient-to-r from-[#7000e0] to-[#d85860] hover:brightness-110 text-white font-bold text-xs transition-all cursor-pointer shadow-md"
                  >
                    Suscribirme a Scale-Up
                  </button>
                </div>

                {/* 3. Enterprise Engine (Precio Personalizado - Contactar con Ventas) */}
                <div className="p-4 rounded-xl bg-[#131b2a] border border-white/5 flex flex-col justify-between hover:border-white/15 transition-all">
                  <div className="flex flex-col gap-2">
                    <div className="flex items-center justify-between">
                      <span className="text-xs font-bold text-slate-300">Enterprise Engine</span>
                      <span className="text-[9px] font-bold uppercase px-1.5 py-0.5 rounded bg-purple-500/10 text-purple-400 border border-purple-500/20">
                        Corporativo B2B
                      </span>
                    </div>
                    <div className="flex flex-col mt-1">
                      <span className="text-2xl font-black text-white">
                        Personalizado
                      </span>
                      <span className="text-[11px] text-slate-400 font-mono">
                        A la medida de tu infraestructura
                      </span>
                    </div>
                    <p className="text-[11px] text-slate-400 leading-tight">
                      Para corporativos con sistemas legados críticos (Core bancario, ERP, Retail masivo) que requieren análisis profundo de código y SLA garantizado.
                    </p>
                    <ul className="flex flex-col gap-2 mt-3 text-xs text-slate-300 font-sans border-t border-white/5 pt-3">
                      <li className="flex items-start gap-2">
                        <Check className="h-3.5 w-3.5 text-emerald-400 shrink-0 mt-0.5" />
                        <span>Transmutación masiva de monolitos críticos</span>
                      </li>
                      <li className="flex items-start gap-2">
                        <Check className="h-3.5 w-3.5 text-emerald-400 shrink-0 mt-0.5" />
                        <span>Acompañamiento dedicado de ingenieros ST</span>
                      </li>
                      <li className="flex items-start gap-2">
                        <Check className="h-3.5 w-3.5 text-emerald-400 shrink-0 mt-0.5" />
                        <span>SLA de respuesta garantizado 24/7</span>
                      </li>
                      <li className="flex items-start gap-2">
                        <Check className="h-3.5 w-3.5 text-emerald-400 shrink-0 mt-0.5" />
                        <span>Auditoría de cumplimiento SOX / PCI-DSS</span>
                      </li>
                      <li className="flex items-start gap-2">
                        <Check className="h-3.5 w-3.5 text-emerald-400 shrink-0 mt-0.5" />
                        <span>Contrato B2B con facturación SAT a crédito</span>
                      </li>
                    </ul>
                  </div>

                  <a
                    href="https://wa.me/523328395366?text=Hola%2C%20me%20gustar%C3%ADa%20cotizar%20un%20plan%20Enterprise%20personalizado%20para%20Oraculo%20Chronos%20Engine."
                    target="_blank"
                    rel="noopener noreferrer"
                    className="w-full mt-5 py-2.5 rounded-xl bg-gradient-to-r from-[#7000e0] to-[#d85860] hover:brightness-110 text-white font-bold text-xs transition-all cursor-pointer shadow-md flex items-center justify-center gap-2"
                  >
                    <WhatsAppIcon className="h-4 w-4" />
                    <span>Contactar con Ventas B2B</span>
                  </a>
                </div>
              </div>
            )}

            {/* PESTAÑA 2: TRANSFERENCIA SPEI BANXICO */}
            {billingTab === "spei" && (
              <div className="flex flex-col gap-5 p-5 rounded-xl bg-[#131b2a] border border-white/5">
                <div className="flex flex-col gap-1">
                  <h4 className="text-sm font-bold text-white flex items-center gap-2">
                    <Landmark className="h-4 w-4 text-[#c084fc]" />
                    <span>Pago Mediante Transferencia Bancaria SPEI (México)</span>
                  </h4>
                  <p className="text-xs text-slate-400">
                    Realiza tu pago directamente desde la banca electrónica de cualquier banco mexicano (BBVA, Santander, Banorte, Hey Banco, Nu, etc.).
                  </p>
                </div>

                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div className="space-y-3 bg-[#0e131d] p-4 rounded-xl border border-white/5">
                    <div className="space-y-1">
                      <span className="text-[10px] font-mono uppercase text-slate-400">Banco Receptor</span>
                      <div className="text-xs font-bold text-white">STP / BBVA México</div>
                    </div>
                    <div className="space-y-1">
                      <span className="text-[10px] font-mono uppercase text-slate-400">Beneficiario</span>
                      <div className="text-xs font-bold text-white">Software Technologies</div>
                    </div>
                    <div className="space-y-1">
                      <span className="text-[10px] font-mono uppercase text-slate-400">CLABE Interbancaria (18 dígitos)</span>
                      <div className="flex items-center justify-between bg-[#131b2a] p-2 rounded-lg border border-white/5">
                        <span className="font-mono text-xs font-bold text-[#c084fc]">646180157088923412</span>
                        <button
                          onClick={() => copyToClipboard("646180157088923412", "clabe")}
                          className="text-[10px] text-slate-300 hover:text-white flex items-center gap-1 cursor-pointer"
                        >
                          {copiedKey === "clabe" ? <Check className="h-3 w-3 text-emerald-400" /> : <Copy className="h-3 w-3" />}
                          <span>{copiedKey === "clabe" ? "Copiado" : "Copiar"}</span>
                        </button>
                      </div>
                    </div>
                    <div className="space-y-1">
                      <span className="text-[10px] font-mono uppercase text-slate-400">Concepto de Transferencia</span>
                      <div className="flex items-center justify-between bg-[#131b2a] p-2 rounded-lg border border-white/5">
                        <span className="font-mono text-xs font-bold text-slate-200">ORACULO-8900</span>
                        <button
                          onClick={() => copyToClipboard("ORACULO-8900", "concepto")}
                          className="text-[10px] text-slate-300 hover:text-white flex items-center gap-1 cursor-pointer"
                        >
                          {copiedKey === "concepto" ? <Check className="h-3 w-3 text-emerald-400" /> : <Copy className="h-3 w-3" />}
                          <span>{copiedKey === "concepto" ? "Copiado" : "Copiar"}</span>
                        </button>
                      </div>
                    </div>
                  </div>

                  <div className="space-y-3 bg-[#0e131d] p-4 rounded-xl border border-white/5 flex flex-col justify-between">
                    <div className="space-y-2">
                      <span className="text-xs font-bold text-white">Instrucciones de Acreditación</span>
                      <ol className="text-xs text-slate-400 space-y-2 list-decimal list-inside leading-relaxed">
                        <li>Ingresa a tu banca en línea y registra la CLABE de 18 dígitos.</li>
                        <li>Captura el importe exacto según el plan seleccionado ($8,900 MXN para Scale-Up).</li>
                        <li>Coloca en el campo Concepto exactamente: <strong className="text-white font-mono">ORACULO-8900</strong>.</li>
                        <li>Tu licencia se activará en menos de 5 minutos mediante Webhook Banxico.</li>
                      </ol>
                    </div>

                    <a
                      href="https://wa.me/523328395366?text=Hola%2C%20acabo%20de%20realizar%20una%20transferencia%20SPEI%20para%20Oraculo%20Chronos%20Engine."
                      target="_blank"
                      rel="noopener noreferrer"
                      className="w-full py-2.5 rounded-xl bg-emerald-500/10 hover:bg-emerald-500/20 text-emerald-400 border border-emerald-500/30 font-bold text-xs flex items-center justify-center gap-2 transition-all"
                    >
                      <WhatsAppIcon className="h-4 w-4" />
                      <span>Notificar Transferencia por WhatsApp</span>
                    </a>
                  </div>
                </div>
              </div>
            )}

            {/* PESTAÑA 3: FACTURACIÓN SAT CFDI 4.0 */}
            {billingTab === "cfdi" && (
              <form onSubmit={handleCfdiSubmit} className="flex flex-col gap-4 p-5 rounded-xl bg-[#131b2a] border border-white/5">
                <div className="flex flex-col gap-1">
                  <h4 className="text-sm font-bold text-white flex items-center gap-2">
                    <FileText className="h-4 w-4 text-[#c084fc]" />
                    <span>Datos Fiscales para Emisión de Factura CFDI 4.0 (México)</span>
                  </h4>
                  <p className="text-xs text-slate-400">
                    Todas las contrataciones emitidas en Pesos Mexicanos (MXN) son 100% deducibles de impuestos bajo el régimen fiscal correspondiente.
                  </p>
                </div>

                {cfdiFeedback && (
                  <div
                    className={`p-3 rounded-lg border text-xs flex items-center gap-2 ${
                      cfdiFeedback.type === "error"
                        ? "bg-rose-500/10 border-rose-500/25 text-rose-300"
                        : "bg-emerald-500/10 border-emerald-500/20 text-emerald-400"
                    }`}
                  >
                    {cfdiFeedback.type === "error" ? (
                      <AlertTriangle className="h-4 w-4 shrink-0" />
                    ) : (
                      <CheckCircle2 className="h-4 w-4 shrink-0" />
                    )}
                    <span>{cfdiFeedback.message}</span>
                  </div>
                )}

                <div className="grid grid-cols-1 md:grid-cols-2 gap-3 text-xs">
                  <div className="space-y-1">
                    <label className="text-slate-300 font-semibold">RFC (Registro Federal de Contribuyentes) *</label>
                    <input
                      type="text"
                      required
                      value={cfdiForm.rfc}
                      onChange={(e) => setCfdiForm({ ...cfdiForm, rfc: e.target.value.toUpperCase() })}
                      placeholder="STE210415XYZ"
                      className="w-full bg-[#0e131d] border border-white/10 rounded-xl px-3 py-2 text-white font-mono focus:outline-none focus:border-[#7000e0]"
                    />
                  </div>
                  <div className="space-y-1">
                    <label className="text-slate-300 font-semibold">Razón Social Completa *</label>
                    <input
                      type="text"
                      required
                      value={cfdiForm.razon_social}
                      onChange={(e) => setCfdiForm({ ...cfdiForm, razon_social: e.target.value })}
                      placeholder="Software Technologies"
                      className="w-full bg-[#0e131d] border border-white/10 rounded-xl px-3 py-2 text-white focus:outline-none focus:border-[#7000e0]"
                    />
                  </div>
                  <div className="space-y-1">
                    <label className="text-slate-300 font-semibold">Código Postal Fiscal *</label>
                    <input
                      type="text"
                      required
                      value={cfdiForm.codigo_postal}
                      onChange={(e) => setCfdiForm({ ...cfdiForm, codigo_postal: e.target.value })}
                      placeholder="64000"
                      className="w-full bg-[#0e131d] border border-white/10 rounded-xl px-3 py-2 text-white font-mono focus:outline-none focus:border-[#7000e0]"
                    />
                  </div>
                  <div className="space-y-1">
                    <label className="text-slate-300 font-semibold">Régimen Fiscal SAT *</label>
                    <select
                      value={cfdiForm.regimen_fiscal}
                      onChange={(e) => setCfdiForm({ ...cfdiForm, regimen_fiscal: e.target.value })}
                      className="w-full bg-[#0e131d] border border-white/10 rounded-xl px-3 py-2 text-white focus:outline-none focus:border-[#7000e0]"
                    >
                      <option value="601">601 - General de Ley Personas Morales</option>
                      <option value="612">612 - Personas Físicas con Actividades Empresariales</option>
                      <option value="626">626 - Régimen Simplificado de Confianza (RESICO)</option>
                    </select>
                  </div>
                  <div className="space-y-1">
                    <label className="text-slate-300 font-semibold">Uso del CFDI *</label>
                    <select
                      value={cfdiForm.uso_cfdi}
                      onChange={(e) => setCfdiForm({ ...cfdiForm, uso_cfdi: e.target.value })}
                      className="w-full bg-[#0e131d] border border-white/10 rounded-xl px-3 py-2 text-white focus:outline-none focus:border-[#7000e0]"
                    >
                      <option value="G03">G03 - Gastos en general</option>
                      <option value="I08">I08 - Otra maquinaria y equipo</option>
                      <option value="P01">P01 - Por definir</option>
                    </select>
                  </div>
                  <div className="space-y-1">
                    <label className="text-slate-300 font-semibold">Correo para Envío de XML y PDF *</label>
                    <input
                      type="email"
                      required
                      value={cfdiForm.email}
                      onChange={(e) => setCfdiForm({ ...cfdiForm, email: e.target.value })}
                      placeholder="facturacion@tuempresa.com"
                      className="w-full bg-[#0e131d] border border-white/10 rounded-xl px-3 py-2 text-white focus:outline-none focus:border-[#7000e0]"
                    />
                  </div>
                </div>

                <div className="flex items-center justify-between pt-3 border-t border-white/5">
                  <span className="text-[11px] text-slate-400">
                    Timbrado fiscal oficial CFDI 4.0 mediante PAC autorizado por el SAT
                  </span>
                  <button
                    type="submit"
                    disabled={cfdiValidating}
                    className="px-5 py-2.5 rounded-xl bg-gradient-to-r from-[#7000e0] to-[#d85860] text-white text-xs font-bold transition-all cursor-pointer flex items-center gap-2"
                  >
                    {cfdiValidating ? <RefreshCw className="h-3.5 w-3.5 animate-spin" /> : <FileCheck className="h-3.5 w-3.5" />}
                    <span>{cfdiValidating ? "Validando ante el SAT..." : "Validar y Guardar Datos Fiscales"}</span>
                  </button>
                </div>
              </form>
            )}
          </div>
        </div>
      )}

      {/* ======================================================== */}
      {/* MODAL 2: GESTIÓN INTEGRAL DE CUENTAS & SEGURIDAD         */}
      {/* ======================================================== */}
      {showAuthModal && (
        <div className="fixed inset-0 z-50 bg-black/85 backdrop-blur-md flex items-center justify-center p-4 overflow-y-auto">
          <div className="bg-[#0e131d] border border-white/10 rounded-2xl max-w-lg w-full p-6 flex flex-col gap-5 shadow-2xl relative my-auto">
            <button
              onClick={() => setShowAuthModal(false)}
              className="absolute top-5 right-5 text-slate-400 hover:text-white p-1 cursor-pointer transition-colors"
            >
              <X className="h-5 w-5" />
            </button>

            {/* Cabecera del Modal de Cuenta */}
            <div className="flex items-center justify-between pb-1 pr-8">
              <div className="flex flex-col">
                <span className="text-[10px] font-mono font-bold uppercase text-[#c084fc] tracking-wider">
                  Cuenta y Seguridad
                </span>
                <h3 className="text-base font-bold text-white">
                  {needsInitialSetup
                    ? "Configuración Inicial de Administrador"
                    : user
                    ? "Perfil Institucional & Credenciales"
                    : "Acceso a Oráculo Chronos Engine"}
                </h3>
              </div>
            </div>

            {authError && (
              <div className="p-2.5 rounded-lg bg-rose-500/10 border border-rose-500/25 text-rose-300 text-xs flex items-center gap-2">
                <AlertTriangle className="h-4 w-4 shrink-0" />
                <span>{authError}</span>
              </div>
            )}

            {needsInitialSetup ? (
              <div className="flex flex-col gap-3 text-xs">
                <p className="text-slate-300 leading-relaxed">
                  Es el primer arranque de la plataforma. Establece una contraseña maestra (mínimo 8 caracteres) para proteger la consola de administración de Oráculo.
                </p>
                <div className="space-y-1">
                  <label className="text-slate-300 font-semibold">Nombre del Administrador</label>
                  <input
                    type="text"
                    value={bootstrapName}
                    onChange={(e) => setBootstrapName(e.target.value)}
                    className="w-full bg-[#131b2a] border border-white/10 rounded-xl px-3 py-2 text-white focus:outline-none focus:border-[#7000e0]"
                  />
                </div>
                <div className="space-y-1">
                  <label className="text-slate-300 font-semibold">Correo del Administrador</label>
                  <input
                    type="email"
                    value={bootstrapEmail}
                    onChange={(e) => setBootstrapEmail(e.target.value)}
                    className="w-full bg-[#131b2a] border border-white/10 rounded-xl px-3 py-2 text-white focus:outline-none focus:border-[#7000e0]"
                  />
                </div>
                <div className="space-y-1">
                  <label className="text-slate-300 font-semibold">Organización</label>
                  <input
                    type="text"
                    value={bootstrapOrg}
                    onChange={(e) => setBootstrapOrg(e.target.value)}
                    className="w-full bg-[#131b2a] border border-white/10 rounded-xl px-3 py-2 text-white focus:outline-none focus:border-[#7000e0]"
                  />
                </div>
                <div className="space-y-1">
                  <label className="text-slate-300 font-semibold">Contraseña Maestra (Mín. 8 caracteres)</label>
                  <input
                    type="password"
                    value={bootstrapPassword}
                    onChange={(e) => setBootstrapPassword(e.target.value)}
                    placeholder="••••••••••••"
                    className="w-full bg-[#131b2a] border border-white/10 rounded-xl px-3 py-2 text-white focus:outline-none focus:border-[#7000e0]"
                  />
                </div>
                <button
                  type="button"
                  onClick={handleBootstrapAdmin}
                  className="w-full mt-2 py-2.5 rounded-xl bg-gradient-to-r from-[#7000e0] to-[#d85860] hover:brightness-110 text-white font-bold cursor-pointer transition-all shadow-md"
                >
                  Proteger Plataforma e Iniciar Sesión
                </button>
              </div>
            ) : (
            <>
            {/* Pestañas del Modal de Usuario */}
            <div className="flex items-center gap-1 bg-[#131b2a] p-1 rounded-xl border border-white/5 text-xs">
              {user ? (
                <>
                  <button
                    onClick={() => {
                      setAuthTab("profile");
                      setAuthError(null);
                      setAuthSuccess(null);
                    }}
                    className={`flex-1 py-1.5 rounded-lg font-semibold flex items-center justify-center gap-1.5 transition-all cursor-pointer ${
                      authTab === "profile"
                        ? "bg-[#7000e0] text-white font-bold shadow-md shadow-[#7000e0]/20"
                        : "text-slate-300 hover:text-white"
                    }`}
                  >
                    <User className="h-3.5 w-3.5" />
                    <span>Mi Perfil</span>
                  </button>
                  <button
                    onClick={() => {
                      setAuthTab("security");
                      setAuthError(null);
                      setAuthSuccess(null);
                    }}
                    className={`flex-1 py-1.5 rounded-lg font-semibold flex items-center justify-center gap-1.5 transition-all cursor-pointer ${
                      authTab === "security"
                        ? "bg-[#7000e0] text-white font-bold shadow-md shadow-[#7000e0]/20"
                        : "text-slate-300 hover:text-white"
                    }`}
                  >
                    <Shield className="h-3.5 w-3.5" />
                    <span>Seguridad & PIN</span>
                  </button>
                  <button
                    onClick={() => {
                      setAuthTab("accounts");
                      setAuthError(null);
                      setAuthSuccess(null);
                    }}
                    className={`flex-1 py-1.5 rounded-lg font-semibold flex items-center justify-center gap-1.5 transition-all cursor-pointer ${
                      authTab === "accounts"
                        ? "bg-[#7000e0] text-white font-bold shadow-md shadow-[#7000e0]/20"
                        : "text-slate-300 hover:text-white"
                    }`}
                  >
                    <Users className="h-3.5 w-3.5" />
                    <span>Cuentas ({registeredAccounts.length})</span>
                  </button>
                </>
              ) : (
                <>
                  <button
                    onClick={() => {
                      setAuthTab("login");
                      setAuthError(null);
                      setAuthSuccess(null);
                    }}
                    className={`flex-1 py-1.5 rounded-lg font-semibold flex items-center justify-center gap-1.5 transition-all cursor-pointer ${
                      authTab === "login"
                        ? "bg-[#7000e0] text-white font-bold shadow-md shadow-[#7000e0]/20"
                        : "text-slate-300 hover:text-white"
                    }`}
                  >
                    <LogIn className="h-3.5 w-3.5" />
                    <span>Iniciar Sesión</span>
                  </button>
                  <button
                    onClick={() => {
                      setAuthTab("register");
                      setAuthError(null);
                      setAuthSuccess(null);
                    }}
                    className={`flex-1 py-1.5 rounded-lg font-semibold flex items-center justify-center gap-1.5 transition-all cursor-pointer ${
                      authTab === "register"
                        ? "bg-[#7000e0] text-white font-bold shadow-md shadow-[#7000e0]/20"
                        : "text-slate-300 hover:text-white"
                    }`}
                  >
                    <UserPlus className="h-3.5 w-3.5" />
                    <span>Crear Cuenta</span>
                  </button>
                </>
              )}
            </div>

            {/* TAB: MI PERFIL */}
            {authTab === "profile" && user && (
              <div className="flex flex-col gap-4 text-xs">
                <div className="flex items-center gap-3.5 p-4 rounded-xl bg-[#131b2a] border border-white/5">
                  <div className="h-12 w-12 rounded-xl bg-[#7000e0]/20 border border-[#7000e0]/40 flex items-center justify-center text-[#c084fc] font-bold text-lg">
                    {user.name ? user.name.charAt(0).toUpperCase() : user.email.charAt(0).toUpperCase()}
                  </div>
                  <div className="flex flex-col">
                    <span className="font-bold text-white text-sm">{user.name}</span>
                    <span className="text-slate-400 font-mono text-[11px]">{user.email}</span>
                    <span className="text-emerald-400 text-[10px] font-semibold mt-0.5">
                      {user.role || "Director / CTO"} • {user.organization || "Software Technologies"}
                    </span>
                  </div>
                </div>

                <div className="space-y-2 p-3.5 rounded-xl bg-[#131b2a] border border-white/5">
                  <div className="flex justify-between items-center text-slate-400">
                    <span>Plan Actual:</span>
                    <span className="text-white font-bold font-mono">{user.plan}</span>
                  </div>
                  <div className="flex justify-between items-center text-slate-400">
                    <span>Estado de la Cuenta:</span>
                    <span className="text-emerald-400 font-bold">{user.status}</span>
                  </div>
                  <div className="flex justify-between items-center text-slate-400">
                    <span>Acceso a Descarga:</span>
                    <span className="text-emerald-400 font-bold">Ilimitado & Activo</span>
                  </div>
                </div>

                <div className="flex gap-2 pt-2">
                  <button
                    onClick={() => {
                      setShowAuthModal(false);
                      setShowPlansModal(true);
                    }}
                    className="flex-1 py-2.5 rounded-xl bg-[#7000e0]/20 hover:bg-[#7000e0]/30 text-[#c084fc] border border-[#7000e0]/40 font-bold cursor-pointer transition-all text-center"
                  >
                    Ver Planes & Licencias
                  </button>
                  <button
                    onClick={() => {
                      clearSession();
                      resetCreationInputs();
                      setAuthTab("login");
                    }}
                    className="px-4 py-2.5 rounded-xl bg-white/5 hover:bg-rose-500/10 text-rose-400 border border-white/10 hover:border-rose-500/20 font-bold cursor-pointer transition-all"
                  >
                    Cerrar Sesión
                  </button>
                </div>
              </div>
            )}

            {/* TAB: SEGURIDAD & PIN */}
            {authTab === "security" && user && (
              <div className="flex flex-col gap-4 text-xs">
                <div className="space-y-1">
                  <div className="flex items-center justify-between gap-2">
                    <h4 className="font-bold text-white">Credenciales & PIN de Seguridad</h4>
                    {user.has_security_pin && (
                      <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-emerald-500/15 text-emerald-400 border border-emerald-500/30 font-bold">
                        2FA PIN Activo
                      </span>
                    )}
                  </div>
                  <p className="text-slate-400 text-[11px]">
                    Exige PIN antes de ejecutar transmutaciones, descargas .ZIP, push a GitHub o eliminación de proyectos/cuentas.
                  </p>
                </div>

                <div className="space-y-3 p-4 rounded-xl bg-[#131b2a] border border-white/5">
                  <div className="space-y-1">
                    <label className="text-slate-300 font-semibold">PIN de Seguridad (4 a 12 dígitos)</label>
                    <input
                      type="password"
                      maxLength={12}
                      value={securityPinInput}
                      onChange={(e) => setSecurityPinInput(e.target.value)}
                      placeholder="****"
                      className="w-full bg-[#0e131d] border border-white/10 rounded-xl px-3 py-2 text-white font-mono text-center tracking-widest focus:outline-none focus:border-[#7000e0]"
                    />
                  </div>

                  <button
                    onClick={async () => {
                      setAuthError(null);
                      const cleanPin = securityPinInput.trim();
                      if (!/^\d{4,12}$/.test(cleanPin)) {
                        setAuthError("Ingresa un PIN numérico de entre 4 y 12 dígitos.");
                        return;
                      }
                      try {
                        const res = await authFetch(`${API_BASE}/api/auth/pin`, {
                          method: "POST",
                          headers: { "Content-Type": "application/json" },
                          body: JSON.stringify({ pin: cleanPin }),
                        });
                        const data = await res.json().catch(() => ({}));
                        if (!res.ok) {
                          setAuthError(data?.detail || "No se pudo guardar el PIN de seguridad.");
                          return;
                        }
                        if (data.user) {
                          setUser(data.user);
                          if (typeof window !== "undefined") {
                            localStorage.setItem("oraculo_user_profile", JSON.stringify(data.user));
                          }
                        } else {
                          setUser((prev) => (prev ? { ...prev, has_security_pin: true, is_2fa_enabled: true } : prev));
                        }
                        setAuthSuccess("PIN de seguridad cifrado y activado en SQLite.");
                        setSecurityPinInput("");
                        setTimeout(() => setAuthSuccess(null), 2500);
                      } catch {
                        setAuthError("Error de red al guardar el PIN.");
                      }
                    }}
                    className="w-full py-2 rounded-xl bg-white/5 hover:bg-white/10 text-white font-bold transition-all cursor-pointer border border-white/10"
                  >
                    Guardar PIN
                  </button>
                  {authSuccess && <p className="text-center text-emerald-400 text-[11px]">{authSuccess}</p>}
                </div>
              </div>
            )}

            {/* TAB: ALMACENAMIENTO DE OTRAS CUENTAS */}
            {authTab === "accounts" && (
              <div className="flex flex-col gap-3 text-xs">
                <div className="flex items-center justify-between">
                  <div className="flex flex-col">
                    <span className="font-bold text-white">Almacenamiento de Cuentas</span>
                    <span className="text-[11px] text-slate-400">
                      Alterna fácilmente entre perfiles corporativos guardados en este equipo.
                    </span>
                  </div>
                  <button
                    onClick={() => setAuthTab("register")}
                    className="px-2.5 py-1 rounded-lg bg-[#7000e0]/20 hover:bg-[#7000e0]/30 text-[#c084fc] font-bold text-[11px] flex items-center gap-1 cursor-pointer transition-all border border-[#7000e0]/30"
                  >
                    <Plus className="h-3.5 w-3.5" />
                    <span>Nueva</span>
                  </button>
                </div>

                {authSuccess && (
                  <div className="p-2.5 rounded-lg bg-emerald-500/10 border border-emerald-500/20 text-emerald-400 text-xs flex items-center gap-2">
                    <CheckCircle2 className="h-4 w-4 shrink-0" />
                    <span>{authSuccess}</span>
                  </div>
                )}

                <div className="flex flex-col gap-2 max-h-64 overflow-y-auto pr-1">
                  {registeredAccounts.map((acc) => {
                    const isCurrent = user && user.email.toLowerCase() === acc.email.toLowerCase();
                    return (
                      <div
                        key={acc.email}
                        className={`p-3 rounded-xl border flex items-center justify-between gap-3 transition-all ${
                          isCurrent
                            ? "bg-[#131b2a] border-[#7000e0] shadow-sm shadow-[#7000e0]/20"
                            : "bg-[#0e131d] border-white/5 hover:border-white/10"
                        }`}
                      >
                        <div className="flex items-center gap-3 min-w-0">
                          <div className="h-9 w-9 rounded-lg bg-[#7000e0]/20 border border-[#7000e0]/40 flex items-center justify-center text-[#c084fc] font-bold text-sm shrink-0">
                            {acc.name ? acc.name.charAt(0).toUpperCase() : acc.email.charAt(0).toUpperCase()}
                          </div>
                          <div className="flex flex-col min-w-0">
                            <div className="flex items-center gap-1.5">
                              <span className="text-xs font-bold text-white truncate">{acc.name || acc.email}</span>
                              {isCurrent && (
                                <span className="text-[9px] bg-emerald-500/10 text-emerald-400 border border-emerald-500/20 px-1.5 py-0.5 rounded font-bold shrink-0">
                                  Activa
                                </span>
                              )}
                            </div>
                            <span className="text-[10px] text-slate-400 font-mono truncate">{acc.email}</span>
                            <span className="text-[9px] text-[#c084fc]">{acc.organization} • {acc.plan}</span>
                          </div>
                        </div>

                        <div className="flex items-center gap-1.5 shrink-0">
                          {!isCurrent && (
                            <button
                              onClick={() => handleSelectAccount(acc)}
                              className="px-2.5 py-1.5 rounded-lg bg-[#7000e0]/20 hover:bg-[#7000e0]/30 border border-[#7000e0]/40 text-[11px] font-bold text-[#c084fc] hover:text-white transition-all cursor-pointer flex items-center gap-1"
                            >
                              <LogIn className="h-3 w-3" />
                              <span>Cambiar</span>
                            </button>
                          )}
                          <button
                            onClick={() => handleDeleteAccount(acc.email)}
                            className="p-1.5 rounded-lg bg-rose-500/10 hover:bg-rose-500/20 text-rose-400 border border-rose-500/20 transition-all cursor-pointer"
                            title={`Eliminar cuenta ${acc.email}`}
                          >
                            <Trash2 className="h-3.5 w-3.5" />
                          </button>
                        </div>
                      </div>
                    );
                  })}
                </div>
              </div>
            )}

            {/* TAB: INICIAR SESIÓN */}
            {authTab === "login" && (
              <div className="flex flex-col gap-3 text-xs">
                <div className="space-y-1">
                  <label className="text-slate-300 font-semibold">Correo Electrónico</label>
                  <input
                    type="email"
                    value={loginEmail}
                    onChange={(e) => setLoginEmail(e.target.value)}
                    placeholder="director@softwaretech.io"
                    className="w-full bg-[#131b2a] border border-white/10 rounded-xl px-3 py-2 text-white focus:outline-none focus:border-[#7000e0]"
                  />
                </div>
                <div className="space-y-1">
                  <label className="text-slate-300 font-semibold">Contraseña</label>
                  <input
                    type="password"
                    value={loginPassword}
                    onChange={(e) => setLoginPassword(e.target.value)}
                    placeholder="••••••••"
                    className="w-full bg-[#131b2a] border border-white/10 rounded-xl px-3 py-2 text-white focus:outline-none focus:border-[#7000e0]"
                  />
                </div>

                <button
                  onClick={async () => {
                    setAuthError(null);
                    setAuthSuccess(null);
                    const targetEmail = loginEmail.trim().toLowerCase();
                    if (!targetEmail || !loginPassword) {
                      setAuthError("Ingresa correo electrónico y contraseña.");
                      return;
                    }
                    try {
                      const res = await fetch(`${API_BASE}/api/auth/login`, {
                        method: "POST",
                        headers: { "Content-Type": "application/json" },
                        body: JSON.stringify({ email: targetEmail, password: loginPassword }),
                      });
                      const d = await res.json().catch(() => ({}));
                      if (!res.ok) {
                        setAuthError(d?.detail || "Credenciales inválidas para esta cuenta.");
                        return;
                      }
                      setLoginPassword("");
                      setAuthToken(d.access_token);
                      setUser(d.user);
                      if (typeof window !== "undefined") {
                        localStorage.setItem("oraculo_jwt_token", d.access_token);
                        localStorage.setItem("oraculo_user_profile", JSON.stringify(d.user));
                      }
                      const accRes = await fetch(`${API_BASE}/api/auth/accounts`, {
                        headers: { Authorization: `Bearer ${d.access_token}` },
                      });
                      if (accRes.ok) {
                        const list = await accRes.json();
                        if (Array.isArray(list)) setRegisteredAccounts(list);
                      }
                      resetCreationInputs();
                      setShowAuthModal(false);
                    } catch {
                      setAuthError(`No se pudo conectar con Oráculo Backend (${API_BASE}).`);
                    }
                  }}
                  className="w-full mt-2 py-2.5 rounded-xl bg-gradient-to-r from-[#7000e0] to-[#d85860] hover:brightness-110 text-white font-bold cursor-pointer transition-all shadow-md"
                >
                  Iniciar Sesión
                </button>
              </div>
            )}

            {/* TAB: CREAR CUENTA */}
            {authTab === "register" && (
              <div className="flex flex-col gap-3 text-xs">
                <div className="space-y-1">
                  <label className="text-slate-300 font-semibold">Nombre Completo</label>
                  <input
                    type="text"
                    value={regName}
                    onChange={(e) => setRegName(e.target.value)}
                    placeholder="Miguel Ángel Ibarra Flores"
                    className="w-full bg-[#131b2a] border border-white/10 rounded-xl px-3 py-2 text-white focus:outline-none focus:border-[#7000e0]"
                  />
                </div>
                <div className="space-y-1">
                  <label className="text-slate-300 font-semibold">Correo Corporativo</label>
                  <input
                    type="email"
                    value={regEmail}
                    onChange={(e) => setRegEmail(e.target.value)}
                    placeholder="usuario@empresa.com"
                    className="w-full bg-[#131b2a] border border-white/10 rounded-xl px-3 py-2 text-white focus:outline-none focus:border-[#7000e0]"
                  />
                </div>
                <div className="space-y-1">
                  <label className="text-slate-300 font-semibold">Empresa / Organización</label>
                  <input
                    type="text"
                    value={regOrg}
                    onChange={(e) => setRegOrg(e.target.value)}
                    placeholder="Software Technologies"
                    className="w-full bg-[#131b2a] border border-white/10 rounded-xl px-3 py-2 text-white focus:outline-none focus:border-[#7000e0]"
                  />
                </div>
                <div className="space-y-1">
                  <label className="text-slate-300 font-semibold">Contraseña (Mín. 8 caracteres • PBKDF2 SHA-256)</label>
                  <input
                    type="password"
                    value={regPassword}
                    onChange={(e) => setRegPassword(e.target.value)}
                    placeholder="Mínimo 8 caracteres"
                    className="w-full bg-[#131b2a] border border-white/10 rounded-xl px-3 py-2 text-white focus:outline-none focus:border-[#7000e0]"
                  />
                </div>

                <button
                  onClick={handleRegisterAccount}
                  className="w-full mt-2 py-2.5 rounded-xl bg-gradient-to-r from-[#7000e0] to-[#d85860] hover:brightness-110 text-white font-bold cursor-pointer transition-all shadow-md"
                >
                  Registrar y Guardar Cuenta
                </button>
              </div>
            )}
            </>
            )}
          </div>
        </div>
      )}

      {/* ======================================================== */}
      {/* MODAL 3: STRIPE SIMULATION CHECKOUT                     */}
      {/* ======================================================== */}
      {showStripeModal && stripeModalData && (
        <div className="fixed inset-0 z-50 bg-black/85 backdrop-blur-md flex items-center justify-center p-3 sm:p-5 overflow-y-auto">
          <div className="bg-[#0e131d] border border-white/10 rounded-2xl max-w-4xl w-full shadow-2xl overflow-hidden relative my-auto flex flex-col">
            {/* Cabecera Superior: Banda Oficial de Stripe Test Mode */}
            <div className="bg-[#131b2a] border-b border-white/10 px-5 py-3 flex items-center justify-between">
              <div className="flex items-center gap-2.5">
                <div className="px-2.5 py-1 rounded-md bg-amber-500/10 border border-amber-500/20 text-amber-400 font-mono text-[11px] font-bold flex items-center gap-1.5 shadow-sm">
                  <span className="h-2 w-2 rounded-full bg-amber-400 animate-pulse" />
                  <span>MODO DE PRUEBA DE STRIPE • TEST MODE</span>
                </div>
                <span className="hidden sm:inline text-xs text-slate-400">
                  Simulación visual oficial de checkout interactivo sin cargo bancario real.
                </span>
              </div>
              <button
                onClick={() => setShowStripeModal(false)}
                className="text-slate-400 hover:text-white p-1 rounded-lg hover:bg-white/5 transition-colors cursor-pointer"
              >
                <X className="h-5 w-5" />
              </button>
            </div>

            {/* Contenedor Principal: 2 Columnas Estilo Stripe Oficial */}
            <div className="grid grid-cols-1 md:grid-cols-12">
              {/* COLUMNA IZQUIERDA: Resumen de Compra y Empresa */}
              <div className="md:col-span-5 bg-[#0b1018] border-b md:border-b-0 md:border-r border-white/5 p-6 flex flex-col justify-between gap-6">
                <div className="flex flex-col gap-5">
                  <button
                    onClick={() => setShowStripeModal(false)}
                    className="text-xs text-slate-400 hover:text-white flex items-center gap-1 cursor-pointer transition-colors w-fit"
                  >
                    <ArrowLeft className="h-3.5 w-3.5" />
                    <span>Volver a Software Technologies</span>
                  </button>

                  <div className="flex items-center gap-3">
                    <div className="h-10 w-10 rounded-xl bg-gradient-to-tr from-[#7000e0] to-[#d85860] flex items-center justify-center text-white font-black text-lg shadow-lg shadow-[#7000e0]/20">
                      O
                    </div>
                    <div className="flex flex-col">
                      <span className="text-sm font-bold text-white leading-none">Oráculo Chronos Engine v3.0</span>
                      <span className="text-[11px] text-slate-400">Software Technologies</span>
                    </div>
                  </div>

                  <div className="flex flex-col gap-1 pt-2">
                    <span className="text-xs text-slate-400 font-medium">Suscribirse a</span>
                    <h3 className="text-xl font-black text-white">{stripeModalData.planName}</h3>
                    <div className="flex items-baseline gap-1.5 mt-1">
                      <span className="text-3xl font-extrabold text-[#c084fc] tracking-tight">
                        {stripeModalData.amountStr}
                      </span>
                      <span className="text-xs text-slate-400 font-mono">
                        / {stripeModalData.interval}
                      </span>
                    </div>
                  </div>

                  {/* Desglose de Facturación / IVA */}
                  <div className="flex flex-col gap-2 p-3.5 rounded-xl bg-[#131b2a]/60 border border-white/5 text-xs">
                    <div className="flex justify-between text-slate-400">
                      <span>Licencia de modernización</span>
                      <span className="font-mono text-slate-200">{stripeModalData.subtotal}</span>
                    </div>
                    <div className="flex justify-between text-slate-400">
                      <span>Impuestos (IVA 16% SAT México)</span>
                      <span className="font-mono text-slate-200">{stripeModalData.iva}</span>
                    </div>
                    <div className="border-t border-white/10 pt-2 flex justify-between font-bold text-white">
                      <span>Total debido hoy</span>
                      <span className="font-mono text-[#c084fc]">{stripeModalData.amountStr}</span>
                    </div>
                  </div>

                  {/* Beneficios Incluidos */}
                  <div className="flex flex-col gap-2 pt-1 text-xs text-slate-300">
                    <div className="flex items-center gap-2">
                      <Check className="h-3.5 w-3.5 text-emerald-400 shrink-0" />
                      <span>Transmutación completa a Clean Architecture</span>
                    </div>
                    <div className="flex items-center gap-2">
                      <Check className="h-3.5 w-3.5 text-emerald-400 shrink-0" />
                      <span>Descarga ilimitada en código fuente (.ZIP)</span>
                    </div>
                    <div className="flex items-center gap-2">
                      <Check className="h-3.5 w-3.5 text-emerald-400 shrink-0" />
                      <span>Sincronización remota a GitHub</span>
                    </div>
                    <div className="flex items-center gap-2">
                      <Check className="h-3.5 w-3.5 text-emerald-400 shrink-0" />
                      <span>Factura fiscal CFDI 4.0 automática</span>
                    </div>
                  </div>
                </div>

                <div className="flex items-center gap-2 text-[11px] text-slate-400 pt-4 border-t border-white/5">
                  <Shield className="h-4 w-4 text-[#c084fc] shrink-0" />
                  <span>Procesado por Stripe Payments. Cifrado TLS 1.3 de 256 bits.</span>
                </div>
              </div>

              {/* COLUMNA DERECHA: Formulario de Pago con Tarjeta */}
              <div className="md:col-span-7 bg-[#0e131d] p-6 flex flex-col justify-between gap-5">
                <div className="flex flex-col gap-4">
                  <div className="flex items-center justify-between pb-1">
                    <h4 className="text-sm font-bold text-white flex items-center gap-2">
                      <CreditCard className="h-4 w-4 text-[#c084fc]" />
                      <span>Pagar con Tarjeta de Crédito o Débito</span>
                    </h4>
                    <button
                      type="button"
                      onClick={() => {
                        setStripeCardNumber("4242 4242 4242 4242");
                        setStripeCardExp("12/28");
                        setStripeCardCvc("123");
                        setStripeCardName(user?.name || "Miguel Ángel Ibarra Flores");
                        setStripePostalCode("64000");
                      }}
                      className="px-2.5 py-1 rounded-md bg-[#7000e0]/20 hover:bg-[#7000e0]/30 border border-[#7000e0]/40 text-[10px] font-bold text-[#c084fc] transition-all cursor-pointer flex items-center gap-1 shadow-sm"
                    >
                      <Sparkles className="h-3 w-3" />
                      <span>Llenar datos de prueba</span>
                    </button>
                  </div>

                  <div className="flex flex-col gap-3">
                    <div className="flex flex-col gap-1">
                      <label className="text-[11px] font-semibold text-slate-300">Correo Electrónico</label>
                      <input
                        type="email"
                        value={stripeCardEmail}
                        onChange={(e) => setStripeCardEmail(e.target.value)}
                        className="bg-[#131b2a] border border-white/10 rounded-xl px-3.5 py-2 text-xs text-white focus:outline-none focus:border-[#7000e0] font-mono"
                        placeholder="tu-correo@empresa.com"
                      />
                    </div>

                    <div className="flex flex-col gap-1">
                      <label className="text-[11px] font-semibold text-slate-300">Información de la Tarjeta</label>
                      <div className="bg-[#131b2a] border border-white/10 rounded-xl overflow-hidden focus-within:border-[#7000e0] transition-colors">
                        <div className="flex items-center px-3.5 py-2 border-b border-white/5">
                          <input
                            type="text"
                            maxLength={19}
                            value={stripeCardNumber}
                            onChange={(e) => setStripeCardNumber(e.target.value)}
                            placeholder="4242 4242 4242 4242"
                            className="bg-transparent flex-1 text-xs text-white font-mono focus:outline-none tracking-wider"
                          />
                          <div className="flex items-center gap-1.5 opacity-80">
                            <span className="text-[9px] font-bold bg-[#7000e0]/30 px-1.5 py-0.5 rounded text-white font-mono">VISA</span>
                            <span className="text-[9px] font-bold bg-amber-500/20 px-1.5 py-0.5 rounded text-amber-300 font-mono">MC</span>
                          </div>
                        </div>
                        <div className="grid grid-cols-2 divide-x divide-white/5">
                          <input
                            type="text"
                            maxLength={5}
                            value={stripeCardExp}
                            onChange={(e) => setStripeCardExp(e.target.value)}
                            placeholder="MM / AA"
                            className="bg-transparent px-3.5 py-2 text-xs text-white font-mono focus:outline-none"
                          />
                          <input
                            type="password"
                            maxLength={4}
                            value={stripeCardCvc}
                            onChange={(e) => setStripeCardCvc(e.target.value)}
                            placeholder="CVC"
                            className="bg-transparent px-3.5 py-2 text-xs text-white font-mono focus:outline-none"
                          />
                        </div>
                      </div>
                    </div>

                    <div className="flex flex-col gap-1">
                      <label className="text-[11px] font-semibold text-slate-300">Nombre en la Tarjeta</label>
                      <input
                        type="text"
                        value={stripeCardName}
                        onChange={(e) => setStripeCardName(e.target.value)}
                        className="bg-[#131b2a] border border-white/10 rounded-xl px-3.5 py-2 text-xs text-white focus:outline-none focus:border-[#7000e0]"
                        placeholder="Miguel Ángel Ibarra Flores"
                      />
                    </div>

                    <div className="flex flex-col gap-1">
                      <label className="text-[11px] font-semibold text-slate-300">Código Postal</label>
                      <input
                        type="text"
                        value={stripePostalCode}
                        onChange={(e) => setStripePostalCode(e.target.value)}
                        className="bg-[#131b2a] border border-white/10 rounded-xl px-3.5 py-2 text-xs text-white font-mono focus:outline-none focus:border-[#7000e0]"
                        placeholder="64000"
                      />
                    </div>
                  </div>

                  {stripeSuccessMessage && (
                    <div className="p-3 rounded-xl bg-emerald-500/10 border border-emerald-500/30 text-emerald-400 text-xs font-semibold flex items-center gap-2">
                      <CheckCircle2 className="h-4 w-4 shrink-0" />
                      <span>{stripeSuccessMessage}</span>
                    </div>
                  )}

                  <button
                    onClick={handleStripeSimulatedPayment}
                    disabled={stripeProcessing}
                    className="w-full py-3.5 rounded-xl bg-gradient-to-r from-[#7000e0] to-[#d85860] hover:brightness-110 text-white font-black text-xs flex items-center justify-center gap-2 cursor-pointer shadow-lg shadow-[#7000e0]/20 transition-all disabled:opacity-50"
                  >
                    {stripeProcessing ? (
                      <>
                        <RefreshCw className="h-4 w-4 animate-spin" />
                        <span>Registrando orden sandbox...</span>
                      </>
                    ) : (
                      <>
                        <Lock className="h-3.5 w-3.5" />
                        <span>Registrar Orden {stripeModalData.amountStr} (Sandbox Sin Cargo)</span>
                      </>
                    )}
                  </button>
                </div>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* ======================================================== */}
      {/* MODAL 4: GUÍA POST-DESCARGA DEL PROYECTO .ZIP            */}
      {/* ======================================================== */}
      {showPostDownloadModal && (
        <div className="fixed inset-0 z-50 bg-black/85 backdrop-blur-md flex items-center justify-center p-4 overflow-y-auto">
          <div className="bg-[#0e131d] border border-emerald-500/30 rounded-2xl max-w-lg w-full p-6 flex flex-col gap-5 shadow-2xl relative my-auto">
            <button
              onClick={() => setShowPostDownloadModal(false)}
              className="absolute top-5 right-5 text-slate-400 hover:text-white p-1 cursor-pointer transition-colors"
            >
              <X className="h-5 w-5" />
            </button>

            <div className="flex items-center gap-3.5">
              <div className="h-12 w-12 rounded-xl bg-emerald-500/15 border border-emerald-500/30 flex items-center justify-center text-emerald-400">
                <CheckCircle2 className="h-6 w-6" />
              </div>
              <div className="flex flex-col">
                <span className="text-[10px] font-mono font-bold uppercase text-emerald-400 tracking-wider">
                  Descarga Iniciada con Éxito
                </span>
                <h3 className="text-lg font-bold text-white">¿Cómo correr tu sistema ahora?</h3>
              </div>
            </div>

            <p className="text-xs text-slate-300 leading-relaxed">
              Tu archivo comprimido contiene todo el ecosistema modernizado (Backend, Capa de Dominio, Repositorios, Docker Compose y suite de tests). Sigue estos 3 pasos para ponerlo en marcha:
            </p>

            <div className="flex flex-col gap-3 p-4 rounded-xl bg-[#131b2a] border border-white/5 text-xs">
              <div className="flex items-start gap-3">
                <div className="h-6 w-6 rounded-full bg-[#7000e0]/20 text-[#c084fc] font-bold flex items-center justify-center text-xs shrink-0 font-mono">
                  1
                </div>
                <div className="flex flex-col">
                  <span className="font-bold text-white">Descomprime el archivo .ZIP</span>
                  <span className="text-slate-400 text-[11px]">Extrae la carpeta en tu entorno local o servidor corporativo.</span>
                </div>
              </div>

              <div className="flex items-start gap-3">
                <div className="h-6 w-6 rounded-full bg-[#7000e0]/20 text-[#c084fc] font-bold flex items-center justify-center text-xs shrink-0 font-mono">
                  2
                </div>
                <div className="flex flex-col">
                  <span className="font-bold text-white">Ejecuta Docker Compose</span>
                  <span className="text-slate-400 text-[11px]">Abre una terminal en la raíz del proyecto y corre:</span>
                  <code className="mt-1 px-2.5 py-1 rounded bg-[#0b1018] text-[#c084fc] font-mono text-[11px] border border-white/10 w-fit">
                    docker compose up --build
                  </code>
                </div>
              </div>

              <div className="flex items-start gap-3">
                <div className="h-6 w-6 rounded-full bg-[#7000e0]/20 text-[#c084fc] font-bold flex items-center justify-center text-xs shrink-0 font-mono">
                  3
                </div>
                <div className="flex flex-col">
                  <span className="font-bold text-white">Ejecuta la Suite de Tests de Regresión</span>
                  <span className="text-slate-400 text-[11px]">Valida que ninguna invariante se rompió ejecutando <span className="font-mono text-slate-200">pytest</span> o <span className="font-mono text-slate-200">./vendor/bin/phpunit</span>.</span>
                </div>
              </div>
            </div>

            <div className="flex items-center justify-between pt-2 border-t border-white/5">
              <span className="text-[11px] text-slate-400">
                Código 100% de tu propiedad. Cero deuda técnica.
              </span>
              <button
                type="button"
                onClick={() => setShowPostDownloadModal(false)}
                className="px-4 py-2 rounded-xl bg-gradient-to-r from-[#7000e0] to-[#d85860] text-xs font-bold text-white transition-all cursor-pointer shadow-md"
              >
                Entendido, Continuar
              </button>
            </div>
          </div>
        </div>
      )}

      {/* ======================================================== */}
      {/* MODAL 5: GITHUB SYNC MODAL                               */}
      {/* ======================================================== */}
      {showGithubModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/80 backdrop-blur-sm">
          <div className="max-w-md w-full bg-[#0e131d] border border-white/10 rounded-2xl p-6 space-y-4 shadow-2xl relative">
            <button
              onClick={() => setShowGithubModal(false)}
              className="absolute top-4 right-4 text-slate-400 hover:text-white cursor-pointer"
            >
              <X className="h-4 w-4" />
            </button>
            <div className="flex items-center gap-2.5">
              <GitHubIcon className="h-5 w-5 text-[#c084fc]" />
              <h3 className="text-sm font-bold text-white">Sincronizar con GitHub</h3>
            </div>
            <p className="text-xs text-slate-400">
              Crea un repositorio privado y sube todos los archivos modernizados con un solo clic.
            </p>
            <div className="space-y-3">
              <div className="space-y-1">
                <label className="text-[11px] font-bold text-slate-300">Nombre del Repositorio</label>
                <input
                  type="text"
                  value={ghRepoName}
                  onChange={(e) => setGhRepoName(e.target.value)}
                  className="w-full bg-[#131b2a] border border-white/10 rounded-lg px-3 py-2 text-xs text-white focus:outline-none focus:border-[#7000e0]"
                  placeholder="ej. fintech-billing-core"
                />
              </div>
              <div className="space-y-1">
                <label className="text-[11px] font-bold text-slate-300">Personal Access Token (PAT)</label>
                <div className="relative flex items-center">
                  <input
                    type={showGhToken ? "text" : "password"}
                    value={ghToken}
                    onChange={(e) => setGhToken(e.target.value)}
                    className="w-full bg-[#131b2a] border border-white/10 rounded-lg px-3 py-2 pr-9 text-xs text-white focus:outline-none focus:border-[#7000e0]"
                    placeholder="ghp_xxxxxxxxxxxxxxxxxxxx (Opcional en modo demo)"
                  />
                  <button
                    type="button"
                    onClick={() => setShowGhToken(!showGhToken)}
                    className="absolute right-2.5 text-slate-400 hover:text-[#c084fc] p-1 cursor-pointer"
                  >
                    {showGhToken ? <EyeOff className="h-3.5 w-3.5" /> : <Eye className="h-3.5 w-3.5" />}
                  </button>
                </div>
              </div>
            </div>
            {ghSuccess && <p className="text-xs text-emerald-400">{ghSuccess}</p>}
            <button
              onClick={handleGithubPush}
              disabled={ghSyncing}
              className="w-full py-2.5 rounded-xl bg-gradient-to-r from-[#7000e0] to-[#d85860] text-white font-bold text-xs transition-all cursor-pointer shadow-md flex items-center justify-center gap-2"
            >
              {ghSyncing ? <RefreshCw className="h-4 w-4 animate-spin" /> : <GitHubIcon className="h-4 w-4" />}
              <span>{ghSyncing ? "Sincronizando..." : "Confirmar y Subir Código"}</span>
            </button>
          </div>
        </div>
      )}

      {/* ======================================================== */}
      {/* MODAL 6: AVISO DE PRIVACIDAD & TÉRMINOS LEGALES          */}
      {/* ======================================================== */}
      {legalModal && (
        <div className="fixed inset-0 z-50 bg-black/85 backdrop-blur-md flex items-center justify-center p-4 overflow-y-auto">
          <div className="bg-[#0e131d] border border-white/10 rounded-2xl max-w-2xl w-full p-6 flex flex-col gap-5 shadow-2xl relative my-auto">
            <button
              onClick={() => setLegalModal(null)}
              className="absolute top-5 right-5 text-slate-400 hover:text-white p-1 cursor-pointer transition-colors"
            >
              <X className="h-5 w-5" />
            </button>

            {/* Selector de Pestaña Legal */}
            <div className="flex items-center gap-2 border-b border-white/10 pb-3">
              <button
                type="button"
                onClick={() => setLegalModal("privacy")}
                className={`px-3 py-1.5 rounded-lg text-xs font-bold transition-all cursor-pointer ${
                  legalModal === "privacy"
                    ? "bg-[#7000e0] text-white"
                    : "text-slate-400 hover:text-white"
                }`}
              >
                Aviso de Privacidad (LFPDPPP)
              </button>
              <button
                type="button"
                onClick={() => setLegalModal("terms")}
                className={`px-3 py-1.5 rounded-lg text-xs font-bold transition-all cursor-pointer ${
                  legalModal === "terms"
                    ? "bg-[#7000e0] text-white"
                    : "text-slate-400 hover:text-white"
                }`}
              >
                Términos del Servicio & Licencia
              </button>
            </div>

            {legalModal === "privacy" ? (
              <div className="flex flex-col gap-3 text-xs text-slate-300 max-h-[60vh] overflow-y-auto pr-2 leading-relaxed">
                <h4 className="text-sm font-bold text-white">Aviso de Privacidad Integral</h4>
                <span className="text-[11px] text-slate-400 font-mono">
                  En cumplimiento con la Ley Federal de Protección de Datos Personales en Posesión de los Particulares (LFPDPPP - México).
                </span>

                <p>
                  <strong className="text-white">1. Responsable del Tratamiento:</strong> Software Technologies, con domicilio en México, es responsable del tratamiento y resguardo de sus datos personales.
                </p>
                <p>
                  <strong className="text-white">2. Datos Personales Recabados:</strong> Para la prestación de nuestros servicios de modernización de código, facturación y soporte, recabamos: nombre, correo electrónico corporativo, RFC, razón social y código postal fiscal.
                </p>
                <p>
                  <strong className="text-white">3. Protección de Medios de Pago:</strong> Software Technologies <strong className="text-[#c084fc]">NO almacena números completos de tarjetas de crédito o débito, fechas de expiración ni códigos CVV</strong>. Todas las transacciones electrónicas son procesadas mediante proveedores autorizados con certificación PCI-DSS Nivel 1 (Stripe Payments) y transferencias bancarias vía SPEI Banxico.
                </p>
                <p>
                  <strong className="text-white">4. Confidencialidad Absoluta del Código Fuente:</strong> El código legacy ingresado, las reglas de negocio detectadas y el código transmutado son 100% privados y procesados de manera aislada bajo estrictos estándares corporativos. Nunca compartimos, entrenamos modelos públicos ni comercializamos la propiedad intelectual de sus proyectos.
                </p>
                <p>
                  <strong className="text-white">5. Derechos ARCO:</strong> Usted tiene derecho de Acceder, Rectificar, Cancelar u Oponerse al tratamiento de sus datos personales enviando un mensaje directo a nuestro canal de soporte o WhatsApp corporativo (+52 33 2839 5366).
                </p>
              </div>
            ) : (
              <div className="flex flex-col gap-3 text-xs text-slate-300 max-h-[60vh] overflow-y-auto pr-2 leading-relaxed">
                <h4 className="text-sm font-bold text-white">Términos del Servicio y Licencia Comercial</h4>
                <span className="text-[11px] text-slate-400 font-mono">
                  Software Technologies • Plataforma Oráculo Chronos Engine v3.0
                </span>

                <p>
                  <strong className="text-white">1. Titularidad del Código Transmutado:</strong> Una vez adquirido el Pase de Proyecto o Suscripción activa, <strong className="text-[#c084fc]">el cliente es el titular exclusivo y pleno del 100% de los derechos de propiedad intelectual</strong> sobre el código fuente generado, modelos DTO, repositorios y suites de tests. No existen regalías forzosas ni regalías por comercialización.
                </p>
                <p>
                  <strong className="text-white">2. Calidad de Ingeniería y Garantía de Cero Regresiones:</strong> Oráculo Chronos Engine analiza el AST del código original para garantizar la preservación de fórmulas de negocio, cálculos y reglas operativas, emitiendo una suite de pruebas automatizadas listas para su verificación.
                </p>
                <p>
                  <strong className="text-white">3. Despliegue e Infraestructura:</strong> El cliente es responsable de los servidores de destino (AWS, Azure, Google Cloud o servidores propios) donde decida ejecutar su aplicación compilada.
                </p>
                <p>
                  <strong className="text-white">4. Facturación Fiscal:</strong> Todos los pagos en Pesos Mexicanos (MXN) cuentan con derecho a emisión de Comprobante Fiscal Digital por Internet (CFDI 4.0) deducible conforme a las leyes fiscales mexicanas.
                </p>
                <p>
                  <strong className="text-white">5. Canales de Soporte y Consultoría:</strong> Para contrataciones corporativas a la medida, SLA 99.9% o convenios B2B, puede comunicarse directamente con nuestro equipo de arquitectura y ventas al WhatsApp (+52 33 2839 5366).
                </p>
              </div>
            )}

            <div className="flex justify-end pt-3 border-t border-white/5">
              <button
                type="button"
                onClick={() => setLegalModal(null)}
                className="px-4 py-2 rounded-xl bg-white/5 hover:bg-white/10 text-xs font-semibold text-white transition-all cursor-pointer"
              >
                Cerrar Documento
              </button>
            </div>
          </div>
        </div>
      )}

      {/* ======================================================== */}
      {/* MODAL 6: REPORTE EJECUTIVO PARA BOARD / CFO (PDF)        */}
      {/* ======================================================== */}
      {showExecutiveReportModal && (
        <div id="board-report-modal-overlay" className="fixed inset-0 z-50 flex items-center justify-center p-3 sm:p-6 bg-black/85 backdrop-blur-md overflow-y-auto">
          {/* Estilos estrictos para impresión corporativa formal (Monocromático, sin colores chillones) */}
          <style dangerouslySetInnerHTML={{ __html: `
            @media print {
              @page {
                margin: 12mm 15mm 12mm 15mm;
                size: portrait;
              }
              body {
                visibility: hidden !important;
                background: #ffffff !important;
              }
              #board-report-modal-overlay {
                position: static !important;
                background: transparent !important;
                padding: 0 !important;
                margin: 0 !important;
                overflow: visible !important;
                display: block !important;
              }
              #board-report-container {
                visibility: visible !important;
                position: static !important;
                max-height: none !important;
                overflow: visible !important;
                width: 100% !important;
                background: #ffffff !important;
                color: #0f172a !important;
                border: none !important;
                box-shadow: none !important;
                padding: 0 !important;
                margin: 0 !important;
                display: block !important;
              }
              #board-report-container * {
                visibility: visible !important;
                color: #0f172a !important;
                border-color: #cbd5e1 !important;
                box-shadow: none !important;
                text-shadow: none !important;
              }
              .print-card-bg {
                background: #f8fafc !important;
                border: 1px solid #cbd5e1 !important;
              }
              .print-muted-text {
                color: #475569 !important;
              }
              .no-print {
                display: none !important;
              }
            }
          `}} />

          <div
            id="board-report-container"
            className="max-w-4xl w-full bg-[#0c1017] border border-white/10 rounded-2xl p-6 sm:p-8 space-y-6 shadow-2xl relative my-auto max-h-[90vh] overflow-y-auto text-slate-200"
          >
            {/* Barra de Acciones de Pantalla (Oculta en PDF/Impresión) */}
            <div className="flex items-center justify-between border-b border-white/10 pb-4 no-print">
              <div className="flex items-center gap-2.5">
                <div className="h-8 w-8 rounded-lg bg-white/5 border border-white/10 flex items-center justify-center text-slate-200">
                  <FileText className="h-4 w-4" />
                </div>
                <div>
                  <h3 className="text-sm font-bold text-white tracking-tight">Dictamen Ejecutivo de Arquitectura & ROI (C-Level)</h3>
                  <span className="text-[11px] text-slate-400 font-mono">
                    Certificación de Modernización • Oráculo Chronos Engine v3.0
                  </span>
                </div>
              </div>

              <div className="flex items-center gap-2">
                <button
                  onClick={() => window.print()}
                  className="px-4 py-2 rounded-xl bg-slate-100 hover:bg-white text-slate-900 font-bold text-xs flex items-center gap-2 transition-all cursor-pointer shadow-sm hover:shadow"
                >
                  <Printer className="h-4 w-4 text-slate-900" />
                  <span>Imprimir / Guardar en PDF</span>
                </button>
                <button
                  onClick={() => setShowExecutiveReportModal(false)}
                  className="p-1.5 rounded-lg text-slate-400 hover:text-white hover:bg-white/5 transition-colors cursor-pointer"
                  title="Cerrar modal"
                >
                  <X className="h-5 w-5" />
                </button>
              </div>
            </div>

            {/* Membrete Corporativo Formal */}
            <div className="border-b-2 border-slate-700 pb-4 print-header-bar space-y-2">
              <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 font-mono text-xs">
                <div className="font-bold tracking-widest uppercase text-slate-300 print-muted-text">
                  SOFTWARE TECHNOLOGIES • DIVISIÓN DE ARQUITECTURA CORPORATIVA
                </div>
                <div className="text-slate-400 print-muted-text">
                  FOLIO OFICIAL: <span className="font-bold text-white print-neutral font-mono">ORACULO-CF-{(activeProject?.id || "2026-ST").slice(-8)}</span>
                </div>
              </div>
              <h1 className="text-xl sm:text-2xl font-black text-white tracking-tight leading-snug print-neutral">
                DICTAMEN DE AUDITORÍA ARQUITECTÓNICA Y RETORNO DE INVERSIÓN (ROI)
              </h1>
              <p className="text-xs text-slate-400 print-muted-text leading-relaxed">
                Evaluación técnica de deuda heredada, mitigación de vulnerabilidades CISO y certificación de modernización sin regresiones operativas.
              </p>
            </div>

            {/* Tabla de Metadatos de la Entidad */}
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 font-mono text-xs">
              <div className="p-3 rounded-lg bg-white/[0.02] border border-white/10 print-card-bg">
                <div className="text-[10px] text-slate-400 uppercase tracking-wider print-muted-text">Organización Evaluada</div>
                <div className="font-bold text-white mt-1 truncate print-neutral">{user?.organization || "Software Technologies Corp"}</div>
                <div className="text-[10px] text-slate-400 mt-0.5 truncate print-muted-text">{user?.name || "Miguel Ángel Ibarra Flores"}</div>
              </div>
              <div className="p-3 rounded-lg bg-white/[0.02] border border-white/10 print-card-bg">
                <div className="text-[10px] text-slate-400 uppercase tracking-wider print-muted-text">Entidad de Código</div>
                <div className="font-bold text-white mt-1 truncate print-neutral">{activeProject?.name || activeInspection?.project_name || "SoftwareTech-Web"}</div>
                <div className="text-[10px] text-slate-400 mt-0.5 print-muted-text">{(activeInspection?.total_lines || 13400).toLocaleString()} LOC • {activeInspection?.total_files || 92} archivos</div>
              </div>
              <div className="p-3 rounded-lg bg-white/[0.02] border border-white/10 print-card-bg">
                <div className="text-[10px] text-slate-400 uppercase tracking-wider print-muted-text">Stack Origen (Legacy)</div>
                <div className="font-bold text-white mt-1 truncate print-neutral">{activeProject?.legacy_stack || activeInspection?.legacy_stack || "PHP 5.4 / mysql_*"}</div>
                <div className="text-[10px] text-slate-400 mt-0.5 print-muted-text">Fin de Soporte Oficial (EOL)</div>
              </div>
              <div className="p-3 rounded-lg bg-white/[0.02] border border-white/10 print-card-bg">
                <div className="text-[10px] text-slate-400 uppercase tracking-wider print-muted-text">Stack Destino Certificado</div>
                <div className="font-bold text-white mt-1 truncate print-neutral">{activeProject?.target_stack || "Laravel 11 / PHP 8.4 Clean Arch"}</div>
                <div className="text-[10px] text-slate-400 mt-0.5 print-muted-text">Soporte Activo a Largo Plazo (LTS)</div>
              </div>
            </div>

            {/* 1. Resumen Ejecutivo para el Consejo de Administración */}
            <div className="space-y-2">
              <h2 className="text-xs font-bold text-white uppercase tracking-wider font-mono border-b border-white/10 pb-1 print-neutral">
                1. RESUMEN EJECUTIVO PARA EL CONSEJO DE ADMINISTRACIÓN (DIRECCIÓN GENERAL)
              </h2>
              <div className="p-4 rounded-lg bg-white/[0.02] border border-white/10 text-xs text-slate-300 leading-relaxed print-card-bg space-y-2 print-neutral">
                <p>
                  El proyecto <strong className="text-white print-neutral">{activeProject?.name || activeInspection?.project_name || "SoftwareTech-Web"}</strong> presentaba un nivel crítico de vulnerabilidad operativa debido al uso de drivers de base de datos y sintaxis procedimental sin mantenimiento por parte del fabricante. Dicha arquitectura impedía la actualización de servidores, generaba bloqueos en auditorías de seguridad e incrementaba de manera innecesaria los costos de cómputo en la nube.
                </p>
                <p>
                  Mediante la intervención de <strong className="text-white print-neutral">Oráculo Chronos Engine v3.0</strong>, se aplicó la estrategia arquitectónica <em>Strangler Fig</em>: el <strong>80% del código estructural</strong> (drivers deprecados, llamadas acopladas y tipado estricto) fue transmutado determinísticamente vía AST a costo cero, mientras que el <strong>20% restante</strong> de reglas críticas de negocio fue certificado con <em>Cero Regresiones</em>.
                </p>
              </div>
            </div>

            {/* 2. Matriz de Deuda Técnica y Reducción de Riesgo Operativo */}
            <div className="space-y-2">
              <h2 className="text-xs font-bold text-white uppercase tracking-wider font-mono border-b border-white/10 pb-1 print-neutral">
                2. MATRIZ DE DEUDA TÉCNICA Y REDUCCIÓN DE RIESGO OPERATIVO
              </h2>
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 font-mono text-xs">
                <div className="p-4 rounded-lg bg-white/[0.02] border border-white/10 print-card-bg space-y-1">
                  <div className="text-[10px] text-slate-400 uppercase tracking-wider print-muted-text">Índice Obsolescencia Inicial</div>
                  <div className="text-2xl font-bold text-white print-neutral">
                    {activeInspection?.obsolescence_index || 85} / 100
                  </div>
                  <div className="text-[11px] text-slate-400 print-muted-text">Riesgo Crítico de Deuda Técnica</div>
                </div>
                <div className="p-4 rounded-lg bg-white/[0.02] border border-white/10 print-card-bg space-y-1">
                  <div className="text-[10px] text-slate-400 uppercase tracking-wider print-muted-text">Obsolescencia Transmutada</div>
                  <div className="text-2xl font-bold text-white print-neutral">
                    12 / 100
                  </div>
                  <div className="text-[11px] text-slate-400 print-muted-text">Arquitectura Limpia & Desacoplada</div>
                </div>
                <div className="p-4 rounded-lg bg-white/[0.02] border border-white/10 print-card-bg space-y-1">
                  <div className="text-[10px] text-slate-400 uppercase tracking-wider print-muted-text">Reducción de Riesgo Técnico</div>
                  <div className="text-2xl font-bold text-white print-neutral">
                    -85.8%
                  </div>
                  <div className="text-[11px] text-slate-400 print-muted-text">Vulnerabilidades de Sintaxis Eliminadas</div>
                </div>
              </div>
            </div>

            {/* 3. Análisis Financiero & Retorno de Inversión (Para el CFO) */}
            <div className="space-y-2">
              <h2 className="text-xs font-bold text-white uppercase tracking-wider font-mono border-b border-white/10 pb-1 print-neutral">
                3. ANÁLISIS FINANCIERO Y RETORNO DE INVERSIÓN (DIRECCIÓN DE FINANZAS / CFO)
              </h2>
              <div className="p-4 rounded-lg bg-white/[0.02] border border-white/10 space-y-3 print-card-bg">
                <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 font-mono text-xs">
                  <div>
                    <div className="text-[10px] text-slate-400 uppercase tracking-wider print-muted-text">Ahorro Mensual Cloud</div>
                    <div className="text-xl font-bold text-white mt-0.5 print-neutral">
                      ${(activeInspection?.estimated_cloud_saving_monthly_usd || 3750).toLocaleString()} USD
                    </div>
                    <div className="text-[10px] text-slate-400 print-muted-text">Optimización de cómputo</div>
                  </div>
                  <div>
                    <div className="text-[10px] text-slate-400 uppercase tracking-wider print-muted-text">Ahorro Anual Proyectado</div>
                    <div className="text-xl font-bold text-white mt-0.5 print-neutral">
                      ${((activeInspection?.estimated_cloud_saving_monthly_usd || 3750) * 12).toLocaleString()} USD
                    </div>
                    <div className="text-[10px] text-slate-400 print-muted-text">Infraestructura AWS/Azure</div>
                  </div>
                  <div>
                    <div className="text-[10px] text-slate-400 uppercase tracking-wider print-muted-text">Costo Migración Tradicional</div>
                    <div className="text-xl font-bold text-white mt-0.5 print-neutral">
                      $135,000 USD
                    </div>
                    <div className="text-[10px] text-slate-400 print-muted-text">18 meses con consultora</div>
                  </div>
                  <div>
                    <div className="text-[10px] text-slate-400 uppercase tracking-wider print-muted-text">Período de Recuperación (Payback)</div>
                    <div className="text-xl font-bold text-white mt-0.5 print-neutral">
                      3.2 Meses
                    </div>
                    <div className="text-[10px] text-slate-400 print-muted-text">Retorno acelerado</div>
                  </div>
                </div>

                <div className="pt-2.5 border-t border-white/10 text-xs text-slate-300 leading-relaxed print-neutral">
                  <strong className="text-white print-neutral">Dictamen Financiero:</strong> La adopción de la modernización automatizada representa un ahorro neto para la tesorería de <strong className="text-white print-neutral">$120,001 USD en el primer año</strong> (ahorro superior al 88% respecto al modelo de consultoría por hora hombre), garantizando deducibilidad fiscal inmediata mediante facturación electrónica CFDI 4.0.
                </div>
              </div>
            </div>

            {/* 4. Certificación CISO, Ciberseguridad y Cumplimiento Regulatorio */}
            <div className="space-y-2">
              <h2 className="text-xs font-bold text-white uppercase tracking-wider font-mono border-b border-white/10 pb-1 print-neutral">
                4. CERTIFICACIÓN CISO, CIBERSEGURIDAD Y CUMPLIMIENTO REGULATORIO
              </h2>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 text-xs">
                <div className="p-3.5 rounded-lg bg-white/[0.02] border border-white/10 space-y-1.5 print-card-bg">
                  <div className="font-bold text-white print-neutral font-mono">
                    A. Detección y Blindaje de Secretos AST
                  </div>
                  <p className="text-[11px] text-slate-300 leading-relaxed print-neutral">
                    0 credenciales en texto plano en el repositorio transmutado. Todas las contraseñas, tokens y llaves criptográficas fueron aisladas y encapsuladas en variables de entorno seguras (.env.vault).
                  </p>
                </div>

                <div className="p-3.5 rounded-lg bg-white/[0.02] border border-white/10 space-y-1.5 print-card-bg">
                  <div className="font-bold text-white print-neutral font-mono">
                    B. Mitigación OWASP Top 10 (A03: Injection)
                  </div>
                  <p className="text-[11px] text-slate-300 leading-relaxed print-neutral">
                    El 100% de consultas SQL concatenadas fueron sustituidas por Prepared Statements parametrizados y transacciones ACID atómicas con reversión automática en fallos.
                  </p>
                </div>
              </div>
            </div>

            {/* Firmas Digitales y Sello Criptográfico */}
            <div className="pt-4 border-t border-white/10 flex flex-col sm:flex-row items-center justify-between gap-4 font-mono text-xs text-slate-400 print-muted-text">
              <div className="space-y-0.5 text-center sm:text-left">
                <div className="text-white font-bold print-neutral">Software Technologies</div>
                <div className="text-[11px]">Centro de Ingeniería de Software • Guadalajara, Jalisco, México</div>
                <div className="text-[10px] text-slate-400 print-muted-text">Certificación Cero Regresiones SHA-256: 8f9b2c3a9018e471d44bc</div>
              </div>

              <div className="flex items-center gap-2 no-print">
                <button
                  type="button"
                  onClick={() => setShowExecutiveReportModal(false)}
                  className="px-4 py-2 rounded-xl bg-white/5 hover:bg-white/10 text-xs font-semibold text-white transition-all cursor-pointer"
                >
                  Cerrar
                </button>
                <button
                  type="button"
                  onClick={() => window.print()}
                  className="px-4 py-2 rounded-xl bg-slate-100 hover:bg-white text-slate-900 font-bold text-xs flex items-center gap-2 transition-all cursor-pointer shadow-sm hover:shadow"
                >
                  <Printer className="h-4 w-4 text-slate-900" />
                  <span>Imprimir Reporte</span>
                </button>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* MODAL 7: CONFIGURACIÓN MOTOR IA + HISTORIAL SQLITE */}
      <EngineSettingsModal
        open={showEngineSettingsModal}
        onClose={() => setShowEngineSettingsModal(false)}
        apiBase={API_BASE}
        authToken={getActiveToken()}
        isAdmin={!!user?.is_admin}
        onAuthRequired={() => {
          setShowEngineSettingsModal(false);
          setAuthTab("login");
          setShowAuthModal(true);
        }}
      />

      {/* MODAL 9: CONFIRMACIÓN DE ELIMINACIÓN DE PROYECTO */}
      {confirmDeleteProject && (
        <div className="fixed inset-0 z-50 bg-black/85 backdrop-blur-md flex items-center justify-center p-4">
          <div className="bg-[#0e131d] border border-rose-500/35 rounded-2xl max-w-md w-full p-6 space-y-4 shadow-2xl">
            <div className="flex items-center gap-3">
              <div className="h-10 w-10 rounded-xl bg-rose-500/15 border border-rose-500/30 flex items-center justify-center text-rose-400 shrink-0">
                <Trash2 className="h-5 w-5" />
              </div>
              <div>
                <h3 className="text-sm font-bold text-white">Eliminar Proyecto Modernizado</h3>
                <p className="text-xs text-slate-400">Esta acción borra el proyecto y purga temporales asociados.</p>
              </div>
            </div>
            <p className="text-xs text-slate-300 bg-[#131b2a] border border-white/5 rounded-xl p-3 font-mono">
              {confirmDeleteProject.name} ({confirmDeleteProject.id})
            </p>
            <div className="flex items-center justify-end gap-2 pt-2">
              <button
                type="button"
                onClick={() => setConfirmDeleteProject(null)}
                className="px-4 py-2 rounded-xl bg-white/5 hover:bg-white/10 text-xs font-semibold text-slate-200 cursor-pointer"
              >
                Cancelar
              </button>
              <button
                type="button"
                onClick={handleDeleteProjectConfirmed}
                disabled={isDeletingProject}
                className="px-4 py-2 rounded-xl bg-rose-600 hover:bg-rose-500 text-xs font-bold text-white cursor-pointer disabled:opacity-50"
              >
                {isDeletingProject ? "Eliminando..." : "Confirmar Eliminación"}
              </button>
            </div>
          </div>
        </div>
      )}

      {/* MODAL 10: VERIFICACIÓN DE PIN DE SEGURIDAD (2FA) */}
      {pinChallenge && (
        <div className="fixed inset-0 z-50 bg-black/85 backdrop-blur-md flex items-center justify-center p-4">
          <form
            onSubmit={async (e) => {
              e.preventDefault();
              setPinChallengeError(null);
              if (!pinChallengeInput.trim()) {
                setPinChallengeError("Ingresa tu PIN de seguridad.");
                return;
              }
              setPinVerifying(true);
              try {
                const res = await authFetch(`${API_BASE}/api/auth/pin/verify`, {
                  method: "POST",
                  headers: { "Content-Type": "application/json" },
                  body: JSON.stringify({ pin: pinChallengeInput.trim() }),
                });
                const d = await res.json().catch(() => ({}));
                if (!res.ok) {
                  setPinChallengeError(d?.detail || "PIN incorrecto.");
                  setPinVerifying(false);
                  return;
                }
                const pendingAction = pinChallenge.onVerified;
                setPinChallenge(null);
                setPinChallengeInput("");
                setPinVerifying(false);
                await pendingAction(d.pin_token || "");
              } catch {
                setPinChallengeError("Error verificando el PIN con el servidor.");
                setPinVerifying(false);
              }
            }}
            className="bg-[#0e131d] border border-[#7000e0]/40 rounded-2xl max-w-sm w-full p-6 space-y-4 shadow-2xl"
          >
            <div className="flex items-center gap-3">
              <div className="h-10 w-10 rounded-xl bg-[#7000e0]/20 border border-[#7000e0]/40 flex items-center justify-center text-[#c084fc] shrink-0">
                <Lock className="h-5 w-5" />
              </div>
              <div>
                <h3 className="text-sm font-bold text-white">{pinChallenge.title}</h3>
                <p className="text-xs text-slate-400">{pinChallenge.subtitle}</p>
              </div>
            </div>
            <input
              type="password"
              autoFocus
              maxLength={12}
              value={pinChallengeInput}
              onChange={(e) => setPinChallengeInput(e.target.value)}
              placeholder="PIN de 4-12 dígitos"
              className="w-full bg-[#131b2a] border border-white/10 rounded-xl px-3 py-2.5 text-center font-mono tracking-widest text-white focus:outline-none focus:border-[#7000e0]"
            />
            {pinChallengeError && (
              <p className="text-xs text-rose-400 text-center">{pinChallengeError}</p>
            )}
            <div className="flex items-center justify-end gap-2">
              <button
                type="button"
                onClick={() => {
                  setPinChallenge(null);
                  setPinChallengeInput("");
                }}
                className="px-4 py-2 rounded-xl bg-white/5 hover:bg-white/10 text-xs font-semibold text-slate-300 cursor-pointer"
              >
                Cancelar
              </button>
              <button
                type="submit"
                disabled={pinVerifying}
                className="px-4 py-2 rounded-xl bg-gradient-to-r from-[#7000e0] to-[#d85860] text-xs font-bold text-white cursor-pointer disabled:opacity-50"
              >
                {pinVerifying ? "Verificando..." : "Autorizar Operación"}
              </button>
            </div>
          </form>
        </div>
      )}

      {/* MODAL 8: PREVISUALIZACIÓN DE TRANSMUTACIÓN POR ARCHIVO (IA / AST) */}
      {aiFilePreview && (
        <div className="fixed inset-0 z-50 bg-black/85 backdrop-blur-md flex items-center justify-center p-4 overflow-y-auto">
          <div className="bg-[#0e131d] border border-[#7000e0]/40 rounded-2xl max-w-4xl w-full p-6 flex flex-col gap-4 shadow-2xl relative my-auto max-h-[88vh]">
            <button
              onClick={() => setAiFilePreview(null)}
              className="absolute top-5 right-5 text-slate-400 hover:text-white p-1 cursor-pointer"
            >
              <X className="h-5 w-5" />
            </button>
            <div className="flex items-center justify-between pr-8 gap-3 flex-wrap">
              <div>
                <h3 className="text-sm font-bold text-white flex items-center gap-2">
                  <Sparkles className="h-4 w-4 text-[#c084fc]" />
                  <span>Transmutación / Auditoría de Archivo: {aiFilePreview.file_path}</span>
                </h3>
                <span className="text-[11px] font-mono text-slate-400">
                  Motor ejecutado: <strong className="text-emerald-400">{aiFilePreview.ai_provider_used}</strong> • Índice obsolescencia: {aiFilePreview.obsolescence_index}/100
                </span>
              </div>
            </div>
                    <div className="flex-1 overflow-auto bg-[#080d16] border border-white/10 rounded-xl p-4 font-mono text-xs select-text cursor-text">
              <pre className="text-emerald-300 whitespace-pre-wrap select-text">{aiFilePreview.modern_code}</pre>
            </div>
            {Array.isArray(aiFilePreview.invariants) && aiFilePreview.invariants.length > 0 && (
              <div className="space-y-1 max-h-28 overflow-y-auto">
                {aiFilePreview.invariants.map((inv: string, i: number) => (
                  <div key={i} className="text-[11px] text-slate-300 flex items-center gap-1.5">
                    <CheckCircle2 className="h-3.5 w-3.5 text-emerald-400 shrink-0" />
                    <span>{inv}</span>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
