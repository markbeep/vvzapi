/** preload links on mouse down */
function pre(ev) {
  if (
    ev.target.tagName === "A" &&
    ev.target.href &&
    ev.target.href.startsWith(window.location.origin)
  ) {
    if (ev.target.hasAttribute("fx-action")) {
      if (ev.target.hasAttribute("no-preload")) return;
      fetch(ev.target.getAttribute("fx-action"), {
        method: "GET",
        headers: { "FX-Request": "true" },
      });
    } else {
      fetch(ev.target.href, { method: "GET", mode: "no-cors" });
    }
  }
}
document.addEventListener("mousedown", pre);
document.addEventListener("touchstart", pre);
