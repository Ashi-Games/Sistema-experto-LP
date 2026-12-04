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
      </tr>`)
    .join("");
}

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
    await cargarDatos();
    cargarEvaluacion();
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
    await cargarDatos();
    cargarEvaluacion();
  } catch (err) {
    estado("#msgForm", err.message, "error");
  }
};

// ---------- Puestos ----------
function pintarPuestos() {
  $("#listaPuestos").innerHTML = datos.puestos
    .map((p) => `
      <div class="card puesto">
        <span class="id">${esc(p.id)}</span>
        <h2>${esc(p.nombre)}</h2>
        <dl>
          <dt>Experiencia mínima</dt><dd>${p.exp_min} años</dd>
          <dt>Estudios mínimos</dt><dd>${esc(ESTUDIOS[p.estudios_min] || p.estudios_min)}</dd>
          <dt>Nota mínima</dt><dd>${p.nota_min}</dd>
          <dt>Habilidades</dt><dd><div class="habs">${p.requisitos.map((r) => `<span class="chip acc">${esc(r)}</span>`).join("")}</div></dd>
        </dl>
      </div>`)
    .join("");
}

// ---------- Inicio ----------
$("#selPuesto").onchange = pintarEvaluacion;
$("#btnEvaluar").onclick = cargarEvaluacion;
cargarDatos()
  .then(cargarEvaluacion)
  .catch((e) => estado("#estadoEval", e.message, "error"));
