const form = document.getElementById("formLogin");
const msg = document.getElementById("msgLogin");

form.onsubmit = async (e) => {
  e.preventDefault();
  const boton = form.querySelector("button");
  boton.disabled = true;
  msg.className = "estado cargando";
  msg.textContent = "Verificando…";
  try {
    const r = await fetch("/api/login", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(Object.fromEntries(new FormData(form))),
    });
    const j = await r.json();
    if (!r.ok) throw new Error(j.error || "No se pudo iniciar sesión");
    location.href = "/";
  } catch (err) {
    msg.className = "estado error";
    msg.textContent = err.message;
    form.clave.value = "";
    form.clave.focus();
  } finally {
    boton.disabled = false;
  }
};
