const toggle = document.querySelector(".contrast");
const root = document.documentElement;

function applyContrast(enabled) {
  root.classList.toggle("high-contrast", enabled);
  toggle.setAttribute("aria-pressed", String(enabled));
}

try {
  applyContrast(localStorage.getItem("shima-contrast") === "true");
} catch {
  applyContrast(false);
}

toggle.hidden = false;
toggle.addEventListener("click", () => {
  const enabled = toggle.getAttribute("aria-pressed") !== "true";
  applyContrast(enabled);
  try {
    localStorage.setItem("shima-contrast", String(enabled));
  } catch {
    // A alternância continua disponível quando o armazenamento está bloqueado.
  }
});
