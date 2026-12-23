#!/usr/bin/env node
/* Validador sin dependencias para data/recipes.json, data/tools.json,
   modelos GLB, pósters e informes académicos.
   Uso: node tools/validate-data.mjs */
"use strict";

import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const MAX_TOOL_GLB_BYTES = 3 * 1024 * 1024;
const errors = [];

function assert(cond, msg) {
  if (!cond) {
    errors.push(msg);
    console.error(`✗ ${msg}`);
  } else {
    console.log(`✓ ${msg}`);
  }
}

const indexPath = path.join(ROOT, "index.html");
const indexHtml = fs.readFileSync(indexPath, "utf8");
const filterKeys = new Set(
  [...indexHtml.matchAll(/data-filter="([^"]+)"/g)].map((m) => m[1])
);
assert(filterKeys.size > 0, `Botones data-filter detectados: ${[...filterKeys].join(", ")}`);

const recipes = JSON.parse(fs.readFileSync(path.join(ROOT, "data", "recipes.json"), "utf8")).recipes;
const tools = JSON.parse(fs.readFileSync(path.join(ROOT, "data", "tools.json"), "utf8")).tools;

assert(Array.isArray(recipes) && recipes.length === 4, `data/recipes.json contiene ${recipes?.length} recetas (esperado 4)`);
assert(Array.isArray(tools) && tools.length === 7, `data/tools.json contiene ${tools?.length} herramientas (esperado 7)`);

const seenIds = new Set();
const commonFields = [
  "id", "culture", "cultureKey", "title", "subtitle", "era", "status",
  "summary", "usefulToday", "research", "sources", "safety",
  "model", "poster", "modelLabel", "accent"
];

for (const item of recipes) {
  for (const field of [...commonFields, "ingredients"]) {
    assert(Boolean(item[field]), `recipe:${item.id} campo '${field}' presente`);
  }
  assert(!seenIds.has(item.id), `ID único: ${item.id}`);
  seenIds.add(item.id);
  assert(filterKeys.has(item.cultureKey), `recipe:${item.id} cultureKey '${item.cultureKey}' tiene botón de filtro`);
  assert(fs.existsSync(path.join(ROOT, item.model)), `recipe:${item.id} modelo existe (${item.model})`);
  assert(fs.existsSync(path.join(ROOT, item.poster)), `recipe:${item.id} póster existe (${item.poster})`);
}

const requiredHeaders = [
  "## 1. Ficha básica",
  "## 2. Descripción formal",
  "## 3. Contexto arqueológico e histórico",
  "## 4. Comparanda",
  "## 5. Cronología y cultura",
  "## 6. Función y uso probable",
  "## 7. Tecnología y materiales",
  "## 8. Procedencia y legalidad",
  "## 9. Controversias y debates",
  "## 10. Preguntas abiertas y líneas futuras",
  "## 11. Bibliografía y fuentes verificables",
  "## Cronología breve",
  "## Glosario técnico"
];

for (const item of tools) {
  for (const field of [...commonFields, "certainty", "materials", "recreate", "report"]) {
    assert(Boolean(item[field]), `tool:${item.id} campo '${field}' presente`);
  }
  assert(["alta", "media", "baja"].includes(item.certainty), `tool:${item.id} certeza válida (${item.certainty})`);
  assert(Array.isArray(item.sources) && item.sources.length >= 3, `tool:${item.id} tiene >= 3 fuentes`);
  assert(!seenIds.has(item.id), `ID único: ${item.id}`);
  seenIds.add(item.id);
  assert(filterKeys.has(item.cultureKey), `tool:${item.id} cultureKey '${item.cultureKey}' tiene botón de filtro`);

  const modelPath = path.join(ROOT, item.model);
  assert(fs.existsSync(modelPath), `tool:${item.id} GLB existe (${item.model})`);
  if (fs.existsSync(modelPath)) {
    const buf = fs.readFileSync(modelPath);
    const magic = buf.subarray(0, 4).toString("ascii");
    assert(magic === "glTF", `tool:${item.id} GLB tiene magia 'glTF'`);
    assert(buf.length <= MAX_TOOL_GLB_BYTES, `tool:${item.id} GLB pesa ${(buf.length / 1024).toFixed(1)} KB (<= 3072 KB)`);
  }

  const posterPath = path.join(ROOT, item.poster);
  assert(fs.existsSync(posterPath), `tool:${item.id} póster existe (${item.poster})`);
  if (fs.existsSync(posterPath)) {
    const size = fs.statSync(posterPath).size;
    assert(size > 0 && size <= 400 * 1024, `tool:${item.id} póster SVG pesa ${(size / 1024).toFixed(1)} KB (<= 400 KB)`);
  }

  const reportPath = path.join(ROOT, item.report);
  assert(fs.existsSync(reportPath), `tool:${item.id} informe existe (${item.report})`);
  if (fs.existsSync(reportPath)) {
    const md = fs.readFileSync(reportPath, "utf8");
    const missing = requiredHeaders.filter((h) => !md.includes(h));
    assert(missing.length === 0, `tool:${item.id} informe contiene todos los encabezados requeridos${missing.length ? ` (faltan: ${missing.join("; ")})` : ""}`);
  }
}

assert(fs.existsSync(path.join(ROOT, "docs", "informes", "README.md")), "Índice docs/informes/README.md existe");

if (errors.length > 0) {
  console.error(`\nVALIDACIÓN FALLIDA: ${errors.length} error(es).`);
  process.exit(1);
}
console.log("\nVALIDACIÓN OK: todas las comprobaciones pasaron.");
