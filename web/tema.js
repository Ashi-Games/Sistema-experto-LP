// Tema claro / oscuro (compartido por index.html y login.html)
const oscuroSistema = matchMedia("(prefers-color-scheme: dark)");
const temaActual = () => document.documentElement.dataset.tema || (oscuroSistema.matches ? "oscuro" : "claro");
function pintarBotonTema() {
  const oscuro = temaActual() === "oscuro";
  document.getElementById("btnTema").textContent = oscuro ? "☀" : "☾";
  document.getElementById("btnTema").title = oscuro ? "Cambiar a modo claro" : "Cambiar a modo oscuro";
}
document.getElementById("btnTema").onclick = () => {
  const nuevo = temaActual() === "oscuro" ? "claro" : "oscuro";
  document.documentElement.dataset.tema = nuevo;
  try { localStorage.setItem("tema", nuevo); } catch (e) {}
  pintarBotonTema();
};
oscuroSistema.addEventListener("change", pintarBotonTema);
pintarBotonTema();
