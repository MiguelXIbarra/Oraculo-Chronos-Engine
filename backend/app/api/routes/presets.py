from fastapi import APIRouter
from typing import List
from app.schemas.oraculo_schemas import ModernizationPreset

router = APIRouter(prefix="/presets", tags=["Modernization Presets"])

PRESETS: List[ModernizationPreset] = [
    ModernizationPreset(
        id="php5-to-laravel11",
        title="PHP 5.4 Procedural con mysql_query -> Laravel 11 & PHP 8.4 Clean Architecture",
        legacy_tech="PHP 5.4 / mysql_* / Superglobales",
        target_tech="Laravel 11 / PHP 8.4 Strict Types / Repositories",
        business_fear="Terror de la empresa: El sistema de facturación fue escrito en 2014 con mysql_query y variables globales. Temen que actualizarlo deje a miles de clientes sin cobrar.",
        legacy_code="""<?php
// SCRIPT DE COBRO LEGACY (PHP 5.4 - AÑO 2014)
// ADVERTENCIA: Nadie en la empresa se atreve a tocar este archivo

$conn = mysql_connect("localhost", "root", "secret123");
mysql_select_db("billing_db", $conn);

$account_id = $_GET['account_id'];
$amount = $_POST['amount'];

// Consulta vulnerable a inyección SQL y con API mysql_* deprecada
$query = "SELECT * FROM accounts WHERE id = " . $account_id;
$result = mysql_query($query, $conn);
$account = mysql_fetch_assoc($result);

if ($account['balance'] < $amount) {
    echo "ERROR: Saldo insuficiente";
    exit;
}

// Cálculo de comisión en código espagueti
$fee = $amount * 0.025; // 2.5% de comisión
$net = $amount - $fee;

// Mutación directa sin transacción ni bloqueo pesimista
$new_balance = $account['balance'] - $amount;
mysql_query("UPDATE accounts SET balance = " . $new_balance . " WHERE id = " . $account_id, $conn);
mysql_query("INSERT INTO receipts (account_id, amount, fee) VALUES (" . $account_id . ", " . $net . ", " . $fee . ")", $conn);

echo "SUCCESS: Pago procesado";
?>""",
        target_code="""<?php
// Código Transmutado por Oráculo a Laravel 11 + PHP 8.4
declare(strict_types=1);

namespace App\\Domain\\Billing\\Services;
...
""",
        category="Backend & Fintech"
    ),
    ModernizationPreset(
        id="node-callback-to-async",
        title="Node.js Callback Hell (Express 3.x) -> TypeScript 5.5 + Async/Await & Zod",
        legacy_tech="Node.js ES5 / var / Callbacks Anidados",
        target_tech="TypeScript 5.5 / Fastify / Async-Await / Zod",
        business_fear="Terror de la empresa: El flujo de autenticación tiene 5 niveles de callbacks anidados. Si falla en algún punto, el proceso se cae sin dejar rastro en logs.",
        legacy_code="""// AUTH MIDDLEWARE LEGACY (Node.js 2015)
var jwt = require('jsonwebtoken');
var db = require('./legacy_db');

function authenticateUser(req, res, next) {
    var token = req.headers['x-auth-token'];
    if (!token) {
        return res.status(401).send({ error: 'No token' });
    }
    
    jwt.verify(token, 'old_secret_key', function(err, decoded) {
        if (err) {
            return res.status(403).send({ error: 'Invalid token' });
        }
        
        db.findUser(decoded.id, function(err2, user) {
            if (err2) {
                return res.status(500).send({ error: 'DB error' });
            }
            if (!user) {
                return res.status(404).send({ error: 'User not found' });
            }
            
            db.getPermissions(user.role_id, function(err3, perms) {
                if (err3) {
                    return res.status(500).send({ error: 'Perms error' });
                }
                
                req.user = user;
                req.permissions = perms;
                next();
            });
        });
    });
}""",
        target_code="""// Código Transmutado por Oráculo a TypeScript 5.5 con Async/Await
import { z } from 'zod';
...
""",
        category="Microservicios & APIs"
    ),
    ModernizationPreset(
        id="python2-to-fastapi",
        title="Python 2.7 Monolito Legacy -> FastAPI 0.115 + Pydantic v2 Async",
        legacy_tech="Python 2.7 / urllib2 / Threading Bloqueante",
        target_tech="Python 3.12+ / FastAPI / Pydantic v2 / AsyncIO",
        business_fear="Terror de la empresa: El algoritmo de scoring y riesgo crediticio corre en Python 2.7 porque temen que la división de enteros o strings en Python 3 altere los resultados numéricos.",
        legacy_code="""# CALCULO DE RIESGO CREDITICIO (Python 2.7 - 2013)
import urllib2
import json

def calculate_score(user_data):
    # urllib2 bloqueante y sin tipado defensivo
    req = urllib2.Request("http://legacy-credit-bureau.local/score", json.dumps(user_data))
    response = urllib2.urlopen(req)
    data = json.loads(response.read())
    
    income = float(user_data.get('monthly_income', 0))
    debt = float(user_data.get('existing_debt', 0))
    
    if income <= 0:
        return {'eligible': False, 'score': 0.0}
        
    ratio = debt / income
    final_score = (1.0 - ratio) * 100
    
    return {
        'score': final_score,
        'eligible': final_score >= 60.0
    }""",
        target_code="""# Código Transmutado por Oráculo a FastAPI + Pydantic v2
from fastapi import FastAPI
from pydantic import BaseModel, Field
...
""",
        category="Data & Algoritmos"
    )
]

@router.get("", response_model=List[ModernizationPreset])
def list_presets():
    return PRESETS
