const $ = (s) => document.querySelector(s);
const esc = (t) => String(t).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

const ETIQUETA = { Apto: "Apto", Recomendado: "Recomendado", EnEvaluacion: "En evaluación", NoApto: "No apto" };
const COLOR = { Apto: "ok", Recomendado: "ok", EnEvaluacion: "warn", NoApto: "bad" };
const ESTUDIOS = { tecnico: "Técnico", bachiller: "Bachiller", licenciado: "Licenciado", maestria: "Maestría" };

let datos = { candidatos: [], puestos: [] };
let evaluacion = null;

// ---------- API ----------
async function api(ruta, opciones) {
  const r = await fetch(ruta, opciones);
  if (r.status === 401) {               // sesión vencida o no iniciada
    location.href = "/login.html";
    throw new Error("Inicia sesión para continuar");
  }
  const j = await r.json();
  if (!r.ok) throw new Error(j.error || "Error del servidor");
  return j;
}

function estado(sel, texto, clase = "") {
  const el = $(sel);
  el.textContent = texto;
  el.className = "estado " + clase;
}

const badge = (c) => `<span class="badge ${COLOR[c]}">${ETIQUETA[c]}</span>`;

// ---------- Pestañas ----------
document.querySelectorAll("#tabs button").forEach((b) => {
  b.onclick = () => {
    document.querySelectorAll("#tabs button").forEach((x) => x.classList.toggle("activo", x === b));
    document.querySelectorAll(".vista").forEach((v) => v.classList.toggle("activa", v.id === b.dataset.tab));
    if (b.dataset.tab === "estadisticas") cargarEstadisticas();
  };
});

// ---------- Carga ----------
async function cargarDatos() {
  datos = await api("/api/datos");
  const sel = $("#selPuesto");
  const actual = sel.value;
  sel.innerHTML = datos.puestos.map((p) => `<option value="${esc(p.id)}">${esc(p.id)} · ${esc(p.nombre)}</option>`).join("");
  if (actual) sel.value = actual;
  pintarCandidatos();
  pintarPuestos();
}

// Después de registrar o eliminar algo
async function refrescar() {
  await cargarDatos();
  await cargarEvaluacion();
  if ($("#estadisticas").classList.contains("activa")) cargarEstadisticas();
}

async function cargarEvaluacion() {
  const btn = $("#btnEvaluar");
  btn.disabled = true;
  estado("#estadoEval", "Evaluando con Scala y Prolog…", "cargando");
  try {
    const t0 = performance.now();
    evaluacion = await api("/api/evaluar");
    estado("#estadoEval", `Listo en ${((performance.now() - t0) / 1000).toFixed(1)} s`);
    pintarEvaluacion();
  } catch (e) {
    estado("#estadoEval", e.message, "error");
  } finally {
    btn.disabled = false;
  }
}

// ---------- Evaluación ----------
function pintarEvaluacion() {
  if (!evaluacion) return;
  const bloque = evaluacion.find((e) => e.puesto.id === $("#selPuesto").value) || evaluacion[0];
  if (!bloque) return;
  const p = bloque.puesto;
  const f = bloque.filas;
  const cuenta = (fn) => f.filter(fn).length;
  const coinciden = cuenta((x) => x.ok);

  const metricas = [
    ["Recomendados (Prolog)", cuenta((x) => x.prolog === "Recomendado"), "ok"],
    ["Aptos", cuenta((x) => x.scala === "Apto"), "ok"],
    ["En evaluación", cuenta((x) => x.scala === "EnEvaluacion"), "warn"],
    ["No aptos", cuenta((x) => x.scala === "NoApto"), "bad"],
    ["Scala = Prolog", `${coinciden}/${f.length}`, coinciden === f.length ? "ok" : "bad"],
  ];
  $("#metricas").innerHTML = metricas
    .map(([t, v, c]) => `<div class="metrica ${c}"><span>${t}</span><strong>${v}</strong></div>`)
    .join("");

  $("#requisitos").innerHTML =
    `Requisitos: <span class="chip">${p.exp_min}+ años</span>` +
    `<span class="chip">${esc(ESTUDIOS[p.estudios_min] || p.estudios_min)} o más</span>` +
    `<span class="chip">nota ≥ ${p.nota_min}</span>` +
    p.requisitos.map((r) => `<span class="chip acc">${esc(r)}</span>`).join("");

  const habilidades = Object.fromEntries(datos.candidatos.map((c) => [c.id, c.habilidades]));
  $("#filasEval").innerHTML = f
    .map((x, i) => `
      <tr>
        <td class="num">${i + 1}</td>
        <td><strong>${esc(x.nombre)}</strong>
          <div class="habs">${(habilidades[x.id] || [])
            .map((h) => `<span class="chip ${p.requisitos.includes(h) ? "acc" : ""}">${esc(h)}</span>`)
            .join("")}</div></td>
        <td><div class="puntaje"><div class="barra-pts"><div class="${COLOR[x.scala]}" style="width:${x.puntaje}%"></div></div><span>${x.puntaje}</span></div></td>
        <td>${badge(x.scala)}</td>
        <td>${badge(x.prolog)}</td>
        <td class="${x.ok ? "si" : "no"}">${x.ok ? "✓ sí" : "✗ no"}</td>
        <td><button class="porque" data-fila="${i}" aria-expanded="false">¿Por qué?</button></td>
      </tr>
      <tr class="detalle" id="detalle-${i}" hidden>
        <td></td>
        <td colspan="6">${explicacion(x, p)}</td>
      </tr>`)
    .join("");
}

// Texto del módulo de explicación (motivos que devuelve Prolog)
function explicacion(x, p) {
  if (!x.motivos || x.motivos.length === 0) {
    const extra = x.prolog === "Recomendado" ? " Además su nota es ≥ 85, por eso Prolog lo <b>recomienda</b>." : "";
    return `<div class="motivos ok">✓ Cumple todos los requisitos de ${esc(p.nombre)}: experiencia, estudios, nota y habilidades.${extra}</div>`;
  }
  const regla = x.scala === "EnEvaluacion"
    ? "Cumple experiencia y estudios, así que queda <b>en evaluación</b>, pero le falta:"
    : "No cumple los requisitos básicos (experiencia o estudios), por eso es <b>no apto</b>:";
  return `<div class="motivos">${regla}<ul>${x.motivos.map((m) => `<li>✗ ${esc(m)}</li>`).join("")}</ul></div>`;
}

$("#filasEval").onclick = (e) => {
  const b = e.target.closest(".porque");
  if (!b) return;
  const det = $(`#detalle-${b.dataset.fila}`);
  det.hidden = !det.hidden;
  b.setAttribute("aria-expanded", String(!det.hidden));
  b.classList.toggle("abierto", !det.hidden);
};

// ---------- Candidatos ----------
function pintarCandidatos() {
  $("#filasCand").innerHTML = datos.candidatos
    .map((c) => `
      <tr>
        <td class="num">${esc(c.id)}</td>
        <td><strong>${esc(c.nombre)}</strong></td>
        <td>${c.anios_exp}</td>
        <td>${esc(ESTUDIOS[c.estudios] || c.estudios)}</td>
        <td>${c.nota}</td>
        <td><div class="habs">${c.habilidades.map((h) => `<span class="chip">${esc(h)}</span>`).join("")}</div></td>
        <td><button class="borrar" data-id="${esc(c.id)}" title="Eliminar">Eliminar</button></td>
      </tr>`)
    .join("");
}

$("#filasCand").onclick = async (e) => {
  const id = e.target.dataset.id;
  if (!id || !confirm(`¿Eliminar al candidato ${id}?`)) return;
  try {
    await api(`/api/candidatos/${encodeURIComponent(id)}`, { method: "DELETE" });
    estado("#msgForm", `Candidato ${id} eliminado`, "ok");
    refrescar();
  } catch (err) {
    estado("#msgForm", err.message, "error");
  }
};

$("#formCand").onsubmit = async (e) => {
  e.preventDefault();
  const cuerpo = Object.fromEntries(new FormData(e.target));
  try {
    const nuevo = await api("/api/candidatos", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(cuerpo),
    });
    estado("#msgForm", `Registrado: ${nuevo.nombre} (${nuevo.id}). Revisa la pestaña Evaluación.`, "ok");
    e.target.reset();
    refrescar();
  } catch (err) {
    estado("#msgForm", err.message, "error");
  }
};

// ---------- Puestos ----------
function pintarPuestos() {
  $("#listaPuestos").innerHTML = datos.puestos
    .map((p) => `
      <div class="card puesto">
        <div class="cab-p">
          <div><span class="id">${esc(p.id)}</span><h2>${esc(p.nombre)}</h2></div>
          <button class="borrar" data-id="${esc(p.id)}" title="Eliminar puesto">Eliminar</button>
        </div>
        <dl>
          <dt>Experiencia mínima</dt><dd>${p.exp_min} años</dd>
          <dt>Estudios mínimos</dt><dd>${esc(ESTUDIOS[p.estudios_min] || p.estudios_min)}</dd>
          <dt>Nota mínima</dt><dd>${p.nota_min}</dd>
          <dt>Habilidades</dt><dd><div class="habs">${p.requisitos.map((r) => `<span class="chip acc">${esc(r)}</span>`).join("")}</div></dd>
        </dl>
      </div>`)
    .join("");
}

$("#listaPuestos").onclick = async (e) => {
  const id = e.target.dataset.id;
  if (!id || !confirm(`¿Eliminar el puesto ${id}?`)) return;
  try {
    await api(`/api/puestos/${encodeURIComponent(id)}`, { method: "DELETE" });
    estado("#msgPuesto", `Puesto ${id} eliminado`, "ok");
    refrescar();
  } catch (err) {
    estado("#msgPuesto", err.message, "error");
  }
};

$("#formPuesto").onsubmit = async (e) => {
  e.preventDefault();
  const cuerpo = Object.fromEntries(new FormData(e.target));
  try {
    const nuevo = await api("/api/puestos", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(cuerpo),
    });
    estado("#msgPuesto", `Registrado: ${nuevo.nombre} (${nuevo.id}). Ya aparece en Evaluación.`, "ok");
    e.target.reset();
    await cargarDatos();
    $("#selPuesto").value = nuevo.id;
    refrescar();
  } catch (err) {
    estado("#msgPuesto", err.message, "error");
  }
};

// ---------- Estadísticas (pandas + numpy en Python) ----------
async function cargarEstadisticas() {
  estado("#estadoStats", "Calculando estadísticas…", "cargando");
  try {
    pintarEstadisticas(await api("/api/estadisticas"));
    estado("#estadoStats", "");
  } catch (e) {
    estado("#estadoStats", e.message, "error");
  }
}

function pintarEstadisticas(s) {
  const g = s.general;
  if (!g.evaluaciones) {
    $("#statsGeneral").innerHTML = "";
    $("#statsPuestos").innerHTML = $("#statsMejor").innerHTML = $("#statsMatriz").innerHTML = "";
    estado("#estadoStats", "No hay evaluaciones todavía.");
    return;
  }
  const c = g.por_clasificacion;
  $("#statsGeneral").innerHTML = [
    ["Evaluaciones", g.evaluaciones, ""],
    ["Puntaje promedio", g.promedio, ""],
    ["Desviación estándar", g.desviacion, ""],
    ["Aptos / En eval. / No aptos", `${c.Apto || 0} / ${c.EnEvaluacion || 0} / ${c.NoApto || 0}`, "warn"],
    ["Coincidencia Scala-Prolog", `${g.coincidencia}%`, g.coincidencia === 100 ? "ok" : "bad"],
  ].map(([t, v, k]) => `<div class="metrica ${k}"><span>${t}</span><strong>${v}</strong></div>`).join("");

  $("#statsPuestos").innerHTML = s.puestos.map((p) => `
    <div class="stat-puesto">
      <div class="cab"><strong>${esc(p.nombre)}</strong><span class="estado">mejor: ${esc(p.mejor)}</span></div>
      <div class="rango" title="Rango de puntajes (mín–máx) y promedio">
        <div class="tramo" style="left:${p.minimo}%;width:${p.maximo - p.minimo}%"></div>
        <div class="prom" style="left:calc(${p.promedio}% - 1px)"></div>
      </div>
      <div class="datos">
        <span>Prom. <b>${p.promedio}</b></span><span>Mediana <b>${p.mediana}</b></span>
        <span>Desv. <b>${p.desviacion}</b></span><span>Mín–máx <b>${p.minimo}–${p.maximo}</b></span>
        <span>${badge("Apto")} ${p.aptos}</span><span>${badge("EnEvaluacion")} ${p.en_evaluacion}</span><span>${badge("NoApto")} ${p.no_aptos}</span>
      </div>
    </div>`).join("");

  const nombrePuesto = Object.fromEntries(datos.puestos.map((p) => [p.id, p.nombre]));
  $("#statsMejor").innerHTML = s.mejor_puesto.map((m) => `
    <tr><td><strong>${esc(m.nombre)}</strong></td><td>${esc(m.puesto)}</td>
    <td class="num">${m.puntaje}</td><td>${badge(m.clasificacion)}</td></tr>`).join("");

  const celda = (v) => v === null ? `<td>–</td>`
    : `<td style="background:color-mix(in srgb, var(--acc) ${Math.round(v * 0.85)}%, transparent);color:${v > 60 ? "#fff" : "var(--txt)"}">${v}</td>`;
  $("#statsMatriz").innerHTML = `<div style="overflow-x:auto"><table class="matriz">
    <tr><th>Candidato</th>${s.matriz.puestos.map((id) => `<th title="${esc(nombrePuesto[id] || id)}">${esc(nombrePuesto[id] || id)}</th>`).join("")}</tr>
    ${s.matriz.filas.map((f) => `<tr><td class="nom">${esc(f.nombre)}</td>${f.puntajes.map(celda).join("")}</tr>`).join("")}
  </table></div>`;
}

// ---------- Sesión ----------
async function cargarSesion() {
  const u = await api("/api/sesion");
  $("#usuarioActual").innerHTML = `${esc(u.nombre)} <span class="rol ${u.rol}">${u.rol === "admin" ? "admin" : "evaluador"}</span>`;
  document.body.classList.toggle("solo-lectura", !u.puede_editar);
}

$("#btnSalir").onclick = async () => {
  await fetch("/api/logout", { method: "POST" });
  location.href = "/login.html";
};

// ---------- Inicio ----------
$("#selPuesto").onchange = pintarEvaluacion;
$("#btnEvaluar").onclick = cargarEvaluacion;
cargarSesion()
  .then(cargarDatos)
  .then(cargarEvaluacion)
  .catch((e) => estado("#estadoEval", e.message, "error"));
