// Interacciones comunes; el contenido se sirve desde las vistas de Django.
const fechasMenu = document.querySelectorAll(".nav-date");
function actualizarFecha() {
  if (!fechasMenu.length) return;
  const idioma = document.documentElement.lang;
  const ingles = idioma.startsWith("en");
  const etiquetaFecha = ingles ? "Current date" : idioma.startsWith("gl") ? "Data actual" : "Fecha actual";
  const fechaFormateada = new Intl.DateTimeFormat(ingles ? "en-GB" : idioma.startsWith("gl") ? "gl-ES" : "es-ES", {
    weekday: "long", day: "numeric", month: "long", year: "numeric", timeZone: "Europe/Madrid",
  }).format(new Date()).toUpperCase();
  fechasMenu.forEach((date) => {
    date.textContent = fechaFormateada;
    date.setAttribute("aria-label", `${etiquetaFecha}: ${fechaFormateada}`);
  });
}
actualizarFecha();
if (fechasMenu.length) window.setInterval(actualizarFecha, 60_000);

// Conserva las fichas navegables y reemplaza las imágenes que no carguen.
function reemplazarImagenFallida(imagen) {
  const contenedor = imagen.parentElement;
  if (!contenedor) return;
  const portadaPublicacion = imagen.closest(".publication-cover");
  if (portadaPublicacion) {
    const marcador = document.createElement("span");
    marcador.className = "publication-cover-placeholder";
    marcador.setAttribute("aria-hidden", "true");
    marcador.textContent = "✳";
    imagen.replaceWith(marcador);
    portadaPublicacion.querySelector(".publication-credit")?.remove();
  } else if (contenedor.classList.contains("mod-detail-cover")) {
    const marcador = document.createElement("div");
    marcador.className = "mod-detail-cover-placeholder";
    marcador.setAttribute("aria-hidden", "true");
    marcador.textContent = "✳";
    imagen.replaceWith(marcador);
  } else if (contenedor.classList.contains("article-visual")) {
    (contenedor.closest(".mod-detail-section") || contenedor).remove();
  } else if (contenedor.classList.contains("related-mod-card")) {
    imagen.remove();
    contenedor.classList.remove("has-image");
  } else if (contenedor.classList.contains("creator-art")) {
    imagen.remove();
    const marcador = contenedor.querySelector(".creator-fallback");
    if (marcador) marcador.hidden = false;
  } else if (contenedor.classList.contains("card-art")) {
    const marcador = document.createElement("span");
    marcador.className = "card-image-placeholder";
    marcador.setAttribute("aria-hidden", "true");
    marcador.textContent = "✳";
    imagen.replaceWith(marcador);
  }
}
document.querySelectorAll(
  ".publication-cover-image, .story-cover-image, .article-cover-image, .mod-detail-cover-image, .related-mod-card > img, .creator-feature-image",
).forEach((imagen) => {
  if (imagen.loading !== "lazy" && imagen.complete && imagen.naturalWidth === 0) {
    reemplazarImagenFallida(imagen);
  } else {
    imagen.addEventListener("error", () => reemplazarImagenFallida(imagen), { once: true });
  }
});

const campoBusqueda = document.querySelector("#search-input");
const panelBusqueda = document.querySelector(".search-panel");
const botonBusqueda = document.querySelector(".search-toggle");

function cerrarBusqueda(devolverFoco = false) {
  panelBusqueda?.classList.remove("open");
  panelBusqueda?.setAttribute("aria-hidden", "true");
  botonBusqueda?.setAttribute("aria-expanded", "false");
  if (devolverFoco) botonBusqueda?.focus();
}

botonBusqueda?.addEventListener("click", () => {
  const abierta = !panelBusqueda?.classList.contains("open");
  panelBusqueda?.classList.toggle("open", abierta);
  panelBusqueda?.setAttribute("aria-hidden", String(!abierta));
  botonBusqueda.setAttribute("aria-expanded", String(abierta));
  if (abierta) campoBusqueda?.focus();
});
document.querySelector(".search-close")?.addEventListener("click", () => {
  cerrarBusqueda(true);
});
document.addEventListener("click", (event) => {
  if (
    panelBusqueda?.classList.contains("open") &&
    !panelBusqueda.contains(event.target) &&
    !botonBusqueda?.contains(event.target)
  ) {
    cerrarBusqueda();
  }
});
// Tema de color: se recuerda en este navegador.
const botonTema = document.querySelector(".theme-toggle");
function leerTemaGuardado() {
  try {
    return localStorage.getItem("modnoticias-theme");
  } catch {
    return null;
  }
}
function aplicarTema(dark) {
  document.body.classList.toggle("dark", dark);
  document.body.setAttribute("data-bs-theme", dark ? "dark" : "light");
  if (botonTema) {
    const label = dark ? botonTema.dataset.dayLabel : botonTema.dataset.nightLabel;
    botonTema.setAttribute("aria-label", label);
    botonTema.title = label;
  }
  document
    .querySelector('meta[name="theme-color"]')
    ?.setAttribute("content", dark ? "#29253a" : "#fbf2ee");
}
botonTema?.addEventListener("click", () => {
  const dark = !document.body.classList.contains("dark");
  aplicarTema(dark);
  try {
    localStorage.setItem("modnoticias-theme", dark ? "dark" : "light");
  } catch {
    // El tema se aplica aunque el navegador no permita guardarlo.
  }
});
const temaGuardado = leerTemaGuardado();
if (temaGuardado === "dark" || temaGuardado === "light")
  aplicarTema(temaGuardado === "dark");

const selectorIdioma = document.querySelector(".language-switch");
document.addEventListener("click", (event) => {
  if (selectorIdioma && !selectorIdioma.contains(event.target))
    selectorIdioma.open = false;
});

const botonMenu = document.querySelector(".menu-toggle");
const menuSecciones = document.querySelector("#section-nav");

function actualizarMenu(abierto) {
  menuSecciones?.classList.toggle("mobile-open", abierto);
  botonMenu?.setAttribute("aria-expanded", String(abierto));
  if (botonMenu) {
    botonMenu.setAttribute(
      "aria-label",
      abierto ? botonMenu.dataset.closeLabel : botonMenu.dataset.openLabel,
    );
  }
}

botonMenu?.addEventListener("click", () => {
  actualizarMenu(!menuSecciones?.classList.contains("mobile-open"));
});
menuSecciones?.querySelectorAll("a").forEach((enlace) => {
  enlace.addEventListener("click", () => actualizarMenu(false));
});
document.addEventListener("click", (event) => {
  if (
    menuSecciones?.classList.contains("mobile-open") &&
    !menuSecciones.contains(event.target) &&
    !botonMenu?.contains(event.target)
  ) {
    actualizarMenu(false);
  }
});
const vistaEscritorio = window.matchMedia?.("(min-width: 601px)");
vistaEscritorio?.addEventListener?.("change", (event) => {
  if (event.matches) actualizarMenu(false);
});

document.addEventListener("keydown", (event) => {
  if (event.key !== "Escape") return;
  if (panelBusqueda?.classList.contains("open")) cerrarBusqueda(true);
  if (menuSecciones?.classList.contains("mobile-open")) {
    actualizarMenu(false);
    botonMenu?.focus();
  }
  const idiomaAbierto = document.querySelector(".language-switch[open]");
  if (idiomaAbierto) {
    idiomaAbierto.open = false;
    idiomaAbierto.querySelector("summary")?.focus();
  }
});

// El carrusel recibe sus publicaciones ya renderizadas por Django.
const carousel = document.querySelector("[data-publication-carousel]");
if (carousel) {
  const track = carousel.querySelector("[data-publication-track]");
  const controls = carousel.nextElementSibling;
  const slides = track ? [...track.children] : [];
  const dots = controls
    ? [...controls.querySelectorAll("[data-publication-index]")]
    : [];
  const previous = carousel.querySelector("[data-publication-prev]");
  const next = carousel.querySelector("[data-publication-next]");
  const position = controls?.querySelector("[data-publication-position]");
  const rotationButton = controls?.querySelector("[data-publication-rotation]");
  const rotationText = rotationButton?.querySelector(
    "[data-publication-rotation-text]",
  );
  const viewport = carousel.querySelector(".publication-viewport");
  const interactionRegion = carousel.closest(".publications-section") || carousel;
  const motionPreference = window.matchMedia?.(
    "(prefers-reduced-motion: reduce)",
  );
  let indiceActivo = 0;
  let timerRotacion = null;
  let pausaManual = motionPreference?.matches ?? false;
  let punteroDentro = false;
  let focoDentro = false;
  let inicioGesto = null;
  let ignorarClickHasta = 0;

  function actualizarBotonRotacion() {
    if (!rotationButton) return;
    const label = pausaManual
      ? rotationButton.dataset.resumeLabel
      : rotationButton.dataset.pauseLabel;
    const text = pausaManual
      ? rotationButton.dataset.resumeText
      : rotationButton.dataset.pauseText;
    rotationButton.setAttribute("aria-label", label);
    rotationButton.setAttribute("aria-pressed", String(pausaManual));
    if (rotationText) rotationText.textContent = text;
    const icon = rotationButton.querySelector("[aria-hidden='true']");
    if (icon) icon.textContent = pausaManual ? "▶" : "Ⅱ";
  }

  function puedeRotar() {
    return (
      slides.length > 1 &&
      !pausaManual &&
      !punteroDentro &&
      !focoDentro &&
      !document.hidden
    );
  }

  // Reinicia los seis segundos después de cada cambio y se detiene al interactuar.
  function programarRotacion() {
    window.clearTimeout(timerRotacion);
    if (!puedeRotar()) return;
    timerRotacion = window.setTimeout(() => {
      mostrarPublicacion(indiceActivo + 1);
    }, 6000);
  }

  function mostrarPublicacion(index) {
    if (!slides.length || !track) return;
    indiceActivo = (index + slides.length) % slides.length;
    track.style.transform = `translateX(-${indiceActivo * 100}%)`;
    dots.forEach((dot, index) => {
      const active = index === indiceActivo;
      dot.classList.toggle("active", active);
      dot.setAttribute("aria-current", String(active));
    });
    if (position) position.textContent = `${indiceActivo + 1} / ${slides.length}`;
    if (previous) previous.disabled = slides.length < 2;
    if (next) next.disabled = slides.length < 2;
    programarRotacion();
  }

  dots.forEach((dot, index) =>
    dot.addEventListener("click", () => mostrarPublicacion(index)),
  );
  previous?.addEventListener("click", () => mostrarPublicacion(indiceActivo - 1));
  next?.addEventListener("click", () => mostrarPublicacion(indiceActivo + 1));
  rotationButton?.addEventListener("click", () => {
    pausaManual = !pausaManual;
    actualizarBotonRotacion();
    programarRotacion();
  });

  carousel.addEventListener("keydown", (event) => {
    if (event.key === "ArrowLeft") mostrarPublicacion(indiceActivo - 1);
    if (event.key === "ArrowRight") mostrarPublicacion(indiceActivo + 1);
  });

  interactionRegion.addEventListener("pointerenter", () => {
    punteroDentro = true;
    programarRotacion();
  });
  interactionRegion.addEventListener("pointerleave", () => {
    punteroDentro = false;
    programarRotacion();
  });
  interactionRegion.addEventListener("focusin", (event) => {
    focoDentro = event.target !== rotationButton;
    programarRotacion();
  });
  interactionRegion.addEventListener("focusout", (event) => {
    focoDentro =
      interactionRegion.contains(event.relatedTarget) &&
      event.relatedTarget !== rotationButton;
    programarRotacion();
  });
  document.addEventListener("visibilitychange", programarRotacion);
  motionPreference?.addEventListener("change", (event) => {
    if (event.matches) pausaManual = true;
    actualizarBotonRotacion();
    programarRotacion();
  });

  // Pointer Events detecta el gesto táctil sin bloquear el desplazamiento vertical.
  viewport?.addEventListener("pointerdown", (event) => {
    if (event.pointerType === "mouse" || event.button !== 0) return;
    inicioGesto = {
      id: event.pointerId,
      x: event.clientX,
      y: event.clientY,
    };
  });
  window.addEventListener("pointerup", (event) => {
    if (!inicioGesto || inicioGesto.id !== event.pointerId) return;
    const deltaX = event.clientX - inicioGesto.x;
    const deltaY = event.clientY - inicioGesto.y;
    inicioGesto = null;
    const umbral = Math.max(40, Math.min(80, (viewport?.clientWidth ?? 320) * 0.12));
    if (Math.abs(deltaX) < umbral || Math.abs(deltaX) <= Math.abs(deltaY)) return;
    // Evita que el fin del gesto active por accidente el enlace de la portada.
    ignorarClickHasta = Date.now() + 500;
    mostrarPublicacion(indiceActivo + (deltaX < 0 ? 1 : -1));
  });
  window.addEventListener("pointercancel", () => {
    inicioGesto = null;
  });
  viewport?.addEventListener(
    "click",
    (event) => {
      if (Date.now() >= ignorarClickHasta) return;
      event.preventDefault();
      event.stopPropagation();
    },
    true,
  );

  if (slides.length < 2 && rotationButton) rotationButton.hidden = true;
  actualizarBotonRotacion();
  mostrarPublicacion(0);
}

// Los filtros se envían a Django y conservan su valor al cambiar de página.
document.querySelectorAll(".catalog-category").forEach((selector) => {
  selector.addEventListener("change", (event) => {
    event.target.form?.requestSubmit();
  });
});

// Compartir usa el menú nativo cuando existe y copia el enlace como alternativa.
document.querySelectorAll("[data-print-page]").forEach((button) => {
  button.addEventListener("click", () => window.print());
  button.hidden = false;
});

const botonCompartir = document.querySelector("[data-share-page]");
if (botonCompartir) {
  const contenedorCompartir = botonCompartir.closest(".page-share");
  const estadoCompartir = contenedorCompartir?.querySelector(
    "[data-share-feedback]",
  );
  const puedeCompartir = typeof navigator.share === "function";
  const puedeCopiar = typeof navigator.clipboard?.writeText === "function";

  if (contenedorCompartir && estadoCompartir) {
    if (puedeCompartir || puedeCopiar) contenedorCompartir.hidden = false;
    botonCompartir.addEventListener("click", async () => {
      const titulo =
        document.querySelector("main h1")?.textContent?.trim() || document.title;
      try {
        if (puedeCompartir) {
          await navigator.share({
            title: titulo,
            text: titulo,
            url: window.location.href,
          });
          return;
        }
        await navigator.clipboard.writeText(window.location.href);
        estadoCompartir.textContent = botonCompartir.dataset.success;
      } catch (error) {
        if (error?.name === "AbortError") return;
        if (puedeCopiar) {
          try {
            await navigator.clipboard.writeText(window.location.href);
            estadoCompartir.textContent = botonCompartir.dataset.success;
            return;
          } catch {
            // Si también falla el portapapeles, se informa con el mensaje accesible.
          }
        }
        estadoCompartir.textContent = botonCompartir.dataset.error;
      }
    });
  }
}

// Instalación de la aplicación y ayuda para cada dispositivo.
function prepararInstalacion() {
  const ingles = document.documentElement.lang.startsWith("en");
  const actions = document.querySelector(".masthead-actions");
  const aplicacionIndependiente =
    window.matchMedia?.("(display-mode: standalone)").matches ||
    navigator.standalone === true;
  if (
    !actions ||
    aplicacionIndependiente ||
    actions.querySelector(".install-app-button")
  )
    return null;

  let instalacionPendiente = null;
  window.addEventListener("beforeinstallprompt", (event) => {
    event.preventDefault();
    instalacionPendiente = event;
  });

  const dialog = document.createElement("dialog");
  dialog.className = "install-app-dialog";
  dialog.setAttribute("aria-labelledby", "install-app-title");
  dialog.innerHTML = ingles ? `
    <div class="install-dialog-top">
      <div><span class="install-kicker">MODNOTICIAS ON YOUR PHONE</span><h2 id="install-app-title">Take the magazine with you</h2></div>
      <button class="install-dialog-close" type="button" aria-label="Close">×</button>
    </div>
    <p>Installing ModNoticias adds its own icon and opens it in a separate window.</p>
    <div class="install-platform-list">
      <section><h3>Android</h3><p>In Chrome, open the <strong>⋮</strong> menu and choose <strong>Install app</strong> or <strong>Add to Home screen</strong>.</p></section>
      <section><h3>iPhone and iPad</h3><p>In Safari, tap <strong>Share → Add to Home Screen</strong>. If shown, turn on <strong>Open as Web App</strong>.</p></section>
    </div>
    <p class="install-requirement">Installation options depend on browser and device compatibility.</p>` : `
    <div class="install-dialog-top">
      <div><span class="install-kicker">MODNOTICIAS EN TU MÓVIL</span><h2 id="install-app-title">Llévate la revista contigo</h2></div>
      <button class="install-dialog-close" type="button" aria-label="Cerrar">×</button>
    </div>
    <p>Al instalarla, ModNoticias tendrá un icono propio y se abrirá en una ventana independiente.</p>
    <div class="install-platform-list">
      <section><h3>Android</h3><p>En Chrome, abre el menú <strong>⋮</strong> y elige <strong>Instalar aplicación</strong> o <strong>Añadir a pantalla de inicio</strong>.</p></section>
      <section><h3>iPhone y iPad</h3><p>En Safari, toca <strong>Compartir → Añadir a pantalla de inicio</strong>. Si aparece, activa <strong>Abrir como app web</strong>.</p></section>
    </div>
    <p class="install-requirement">La opción de instalación depende de la compatibilidad del navegador y del dispositivo.</p>`;
  document.body.append(dialog);

  const button = document.createElement("button");
  button.className = "install-app-button";
  button.type = "button";
  button.setAttribute("aria-haspopup", "dialog");
  button.innerHTML =
    `<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3v11m0 0 4-4m-4 4-4-4M5 16v4h14v-4"></path></svg><span>${ingles ? "Install" : "Instalar"}</span>`;
  actions.insertBefore(button, actions.querySelector(".subscribe-link"));

  const botonCerrar = dialog.querySelector(".install-dialog-close");
  botonCerrar?.addEventListener("click", () => dialog.close());
  dialog.addEventListener("click", (event) => {
    if (event.target === dialog) dialog.close();
  });
  button.addEventListener("click", async () => {
    if (instalacionPendiente) {
      const eventoInstalacion = instalacionPendiente;
      instalacionPendiente = null;
      await eventoInstalacion.prompt();
      await eventoInstalacion.userChoice;
      return;
    }
    if (typeof dialog.showModal === "function") dialog.showModal();
    else dialog.setAttribute("open", "");
  });
  window.addEventListener("appinstalled", () => {
    button.hidden = true;
  });
  return button;
}

prepararInstalacion();

// Los recursos públicos tienen caché; las páginas privadas nunca se almacenan.
if ("serviceWorker" in navigator && window.isSecureContext) {
  window.addEventListener("load", () => {
    navigator.serviceWorker.register("/service-worker.js").catch(() => {});
  });
}
