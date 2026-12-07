// Solo se guardan recursos estáticos; las páginas se piden a red con fallback.
const NOMBRE_CACHE = "modnoticias-static-v35";
const ARCHIVOS_PUBLICOS = [
  "/static/estilos.css?v=33",
  "/static/js/interfaz.js?v=24",
  "/static/js/biblioteca.js?v=19",
  "/static/assets/vendor/bootstrap/bootstrap.min.css",
  "/static/assets/logo-modnoticias.svg",
  "/static/assets/stories/cities.jpg",
  "/static/assets/stories/blender.jpg",
  "/static/assets/stories/stardew.jpg",
  "/static/assets/stories/retro.jpg",
  "/static/assets/stories/godfather.png",
  "/static/offline.html",
];
self.addEventListener("install", (event) => {
  event.waitUntil(
    caches
      .open(NOMBRE_CACHE)
      .then((cache) => cache.addAll(ARCHIVOS_PUBLICOS))
      .then(() => self.skipWaiting()),
  );
});
self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches
      .keys()
      .then((keys) =>
        Promise.all(
          keys
            .filter(
              (key) => key.startsWith("modnoticias-") && key !== NOMBRE_CACHE,
            )
            .map((key) => caches.delete(key)),
        ),
      )
      .then(() => self.clients.claim()),
  );
});
self.addEventListener("fetch", (event) => {
  const url = new URL(event.request.url);
  if (
    event.request.method !== "GET" ||
    url.origin !== self.location.origin
  )
    return;

  // Nunca se guardan páginas, sesiones ni respuestas de la biblioteca personal.
  // Si no hay red, las navegaciones reciben una pantalla pública de cortesía.
  if (event.request.mode === "navigate") {
    event.respondWith(
      fetch(event.request).catch(() => caches.match("/static/offline.html")),
    );
    return;
  }

  if (!url.pathname.startsWith("/static/")) return;
  event.respondWith(
    caches
      .match(event.request)
      .then((cached) => cached || fetch(event.request)),
  );
});
