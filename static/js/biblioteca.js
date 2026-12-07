// La biblioteca de invitado sigue siendo local. Django solo proporciona los metadatos.
async function iniciarBiblioteca() {
  let catalogoMods = {};
  let datosArticulos = {};
  const cuerpo = document.body;
  const esCuenta = cuerpo.dataset.authenticated === "true";
  const propietario = esCuenta ? cuerpo.dataset.libraryOwner : "guest";
  const gl = document.documentElement.lang.startsWith("gl");
  const en = document.documentElement.lang.startsWith("en");
  const texto = en
    ? {
        removeStory: "Remove story from saved items", saveStory: "Save story",
        saved: "Saved", saveForLater: "Save for later", removeCollection: "Delete collection",
        remove: "Remove", emptyCollection: "This collection is empty. Add mods from the catalogue.",
        addedTo: (title, collection) => `“${title}” was added to “${collection}”.`,
        created: "Collection saved to your account.", createdLocal: "Collection created in this browser.",
        synced: "Synced with your account.", offlineChanges: "Offline: changes are saved on this device.",
        offlineCopy: "Offline: using the copy on this device.",
        syncError: "Could not sync your library.", loadError: "Could not load your library.",
        importError: "Could not import your library.", catalogError: "Could not load the library catalogue.",
        libraryError: "Could not open the library. Reload the page to try again.",
        backupName: "modnoticias-library", backupDownloaded: "Backup downloaded.",
        importSuccess: "Backup merged with this library.",
        invalidBackup: "This file is not a valid ModNoticias library backup.",
        backupTooLarge: "The file is too large (maximum 2 MB).",
        backupLimit: "This backup exceeds the library limits (100 collections and 500 items per list).",
        importPartial: "The backup was merged, but some new items were skipped because the library reached its limits.",
        importFailure: "Could not import the backup. Check that the browser has storage available.",
        collectionLimit: "A library can contain up to 100 collections.",
        count: (n) => `${n} ${n === 1 ? "story" : "stories"}`,
      }
    : gl
    ? {
        removeStory: "Quitar a historia dos elementos gardados", saveStory: "Gardar a historia",
        saved: "Gardada", saveForLater: "Gardar para máis tarde", removeCollection: "Eliminar a colección",
        remove: "Quitar", emptyCollection: "Esta colección está baleira. Engade mods desde o catálogo.",
        addedTo: (title, collection) => `Engadiuse «${title}» a «${collection}».`,
        created: "Colección gardada na túa conta.", createdLocal: "Colección creada neste navegador.",
        synced: "Sincronizado coa túa conta.", offlineChanges: "Sen conexión: os cambios gárdanse neste dispositivo.",
        offlineCopy: "Sen conexión: estase a usar a copia deste dispositivo.",
        syncError: "Non se puido sincronizar a biblioteca.", loadError: "Non se puido cargar a biblioteca.",
        importError: "Non se puido importar a biblioteca.", catalogError: "Non se puido cargar o catálogo da biblioteca.",
        libraryError: "Non se puido abrir a biblioteca. Actualiza a páxina para tentalo de novo.",
        backupName: "modnoticias-biblioteca", backupDownloaded: "Copia descargada.",
        importSuccess: "Copia combinada con esta biblioteca.",
        invalidBackup: "O ficheiro non é unha copia válida da biblioteca de ModNoticias.",
        backupTooLarge: "O ficheiro é demasiado grande (máximo 2 MB).",
        backupLimit: "A copia supera os límites da biblioteca (100 coleccións e 500 elementos por lista).",
        importPartial: "A copia combinouse, pero omitíronse algúns elementos novos ao alcanzar os límites da biblioteca.",
        importFailure: "Non se puido importar a copia. Comproba que o navegador teña espazo dispoñible.",
        collectionLimit: "A biblioteca admite ata 100 coleccións.",
        count: (n) => `${n} ${n === 1 ? "historia" : "historias"}`,
      }
    : {
        removeStory: "Quitar historia de guardados", saveStory: "Guardar historia",
        saved: "Guardada", saveForLater: "Guardar para después", removeCollection: "Eliminar colección",
        remove: "Quitar", emptyCollection: "Esta colección está vacía. Añade mods desde el catálogo.",
        addedTo: (title, collection) => `«${title}» se ha añadido a «${collection}».`,
        created: "Colección guardada en tu cuenta.", createdLocal: "Colección creada en este navegador.",
        synced: "Sincronizado con tu cuenta.", offlineChanges: "Sin conexión: los cambios quedan guardados en este dispositivo.",
        offlineCopy: "Sin conexión: se está usando la copia de este dispositivo.",
        syncError: "No se pudo sincronizar la biblioteca.", loadError: "No se pudo cargar la biblioteca.",
        importError: "No se pudo importar la biblioteca.", catalogError: "No se pudo cargar el catálogo de la biblioteca.",
        libraryError: "No se ha podido abrir la biblioteca. Recarga la página para volver a intentarlo.",
        backupName: "modnoticias-biblioteca", backupDownloaded: "Copia descargada.",
        importSuccess: "Copia combinada con esta biblioteca.",
        invalidBackup: "El archivo no es una copia válida de la biblioteca de ModNoticias.",
        backupTooLarge: "El archivo es demasiado grande (máximo 2 MB).",
        backupLimit: "La copia supera los límites de la biblioteca (100 colecciones y 500 elementos por lista).",
        importPartial: "La copia se ha combinado, pero se han omitido elementos nuevos al alcanzar los límites de la biblioteca.",
        importFailure: "No se pudo importar la copia. Comprueba que el navegador tenga espacio disponible.",
        collectionLimit: "La biblioteca admite hasta 100 colecciones.",
        count: (n) => `${n} ${n === 1 ? "historia" : "historias"}`,
      };
  const sufijo = esCuenta ? `-${propietario}` : "";
  // Separa los guardados de cada usuario en este navegador.
  const claveHistoriasGuardadas = `modnoticias-saved-stories${sufijo}`;
  const claveColecciones = `modnoticias-collections${sufijo}`;
  const claveModsFavoritos = `modnoticias-mod-favorites${sufijo}`;
  let sincronizacionActiva = false;
  let colaSincronizacion = Promise.resolve();
  // Conserva los datos guardados por las versiones anteriores de la web.
  const idsHistoriasAntiguas = [
    "genesis",
    "skyrim",
    "cities",
    "blender",
    "stardew",
    "retro",
  ];

  function normalizarIdHistoria(id) {
    return id === "skyrim" ? "genesis" : id;
  }

  function leerHistoriasGuardadas() {
    try {
      const stored = localStorage.getItem(claveHistoriasGuardadas);
      if (stored !== null) {
        const parsed = JSON.parse(stored);
        return Array.isArray(parsed)
          ? [
              ...new Set(
                parsed
                  .filter((id) => typeof id === "string")
                  .map(normalizarIdHistoria),
              ),
            ]
          : [];
      }
      const migrated = [
        ...new Set(
          idsHistoriasAntiguas
            .filter(
              (id) => !esCuenta && localStorage.getItem(`modnoticias-saved-${id}`) === "yes",
            )
            .map(normalizarIdHistoria),
        ),
      ];
      localStorage.setItem(claveHistoriasGuardadas, JSON.stringify(migrated));
      return migrated;
    } catch {
      return [];
    }
  }

  function guardarHistorias(ids) {
    const idsUnicos = [...new Set(ids)];
    try {
      localStorage.setItem(claveHistoriasGuardadas, JSON.stringify(idsUnicos));
      if (!esCuenta) {
        idsHistoriasAntiguas.forEach((id) =>
          localStorage.setItem(
            `modnoticias-saved-${id}`,
            idsUnicos.includes(normalizarIdHistoria(id)) ? "yes" : "no",
          ),
        );
      }
    } catch {
      // Si el navegador bloquea el almacenamiento, la lista no podrá persistirse.
    }
    sincronizarCuenta();
  }

  function actualizarBotonHistoria(button) {
    const id = button.dataset.bookmark;
    if (!id) return;
    const saved = leerHistoriasGuardadas().includes(id);
    button.classList.toggle("saved", saved);
    button.setAttribute("aria-pressed", String(saved));
    button.setAttribute(
      "aria-label",
      saved ? texto.removeStory : texto.saveStory,
    );
    const label = button.querySelector("span");
    if (label) label.textContent = saved ? texto.saved : texto.saveForLater;
  }

  const idsModsAntiguos = {
    "camino-tamriel": "nfsu2-revived",
    "calles-vivas": "godfather-reborn",
    estaciones: "age-of-the-ring",
    frecuencia: "genesis",
  };
  function normalizarIdMod(id) {
    return idsModsAntiguos[id] || id;
  }

  // Importa los guardados de invitado a la cuenta una sola vez por navegador.
  if (esCuenta && localStorage.getItem(`modnoticias-imported-${propietario}`) !== "yes") {
    [
      ["modnoticias-collections", claveColecciones],
      ["modnoticias-mod-favorites", claveModsFavoritos],
      ["modnoticias-saved-stories", claveHistoriasGuardadas],
    ].forEach(([origen, destino]) => {
      if (localStorage.getItem(destino) === null && localStorage.getItem(origen) !== null)
        localStorage.setItem(destino, localStorage.getItem(origen));
    });
    if (localStorage.getItem(claveHistoriasGuardadas) === null) {
      const legadas = idsHistoriasAntiguas.filter((id) => localStorage.getItem(`modnoticias-saved-${id}`) === "yes");
      localStorage.setItem(claveHistoriasGuardadas, JSON.stringify(legadas.map(normalizarIdHistoria)));
    }
    localStorage.setItem(`modnoticias-imported-${propietario}`, "yes");
  }

  // Los identificadores antiguos se convierten antes de mostrar los guardados.
  function normalizarIdsMods(ids) {
    if (!Array.isArray(ids)) return [];
    const idsConocidos = ids.map(normalizarIdMod).filter((id) => catalogoMods[id]);
    return [...new Set(idsConocidos)];
  }

  // Persistencia local; las consultas al servidor solo completan los nombres y las URL.
  function leerColecciones() {
    try {
      const stored = localStorage.getItem(claveColecciones) || "[]";
      const collections = JSON.parse(stored);
      if (!Array.isArray(collections)) return [];

      return collections.map((collection) => {
        const mods = normalizarIdsMods(collection.mods);
        const primerMod = catalogoMods[mods[0]];
        const game = primerMod ? primerMod.game : collection.game;
        let name = collection.name;

        // Actualiza solo los nombres automáticos; conserva los que escribió el lector.
        if (name === `Mi colección de ${collection.game}` || name === `My ${collection.game} collection`) {
          name = en ? `My ${game} collection` : gl ? `A miña colección de ${game}` : `Mi colección de ${game}`;
        }
        return { ...collection, mods, game, name };
      });
    } catch {
      return [];
    }
  }

  function guardarColecciones(collections) {
    localStorage.setItem(claveColecciones, JSON.stringify(collections));
    sincronizarCuenta();
  }

  function leerModsFavoritos() {
    try {
      const stored = localStorage.getItem(claveModsFavoritos) || "[]";
      return normalizarIdsMods(JSON.parse(stored));
    } catch {
      return [];
    }
  }

  function guardarModsFavoritos(favorites) {
    localStorage.setItem(claveModsFavoritos, JSON.stringify(favorites));
    sincronizarCuenta();
  }

  function anadirModAColeccion(modId) {
    const mod = catalogoMods[modId];
    if (!mod) return;
    const collections = leerColecciones();
    let collection = collections.find((item) => item.game === mod.game);
    if (!collection) {
      if (collections.length >= 100) {
        const message = document.querySelector(".collection-feedback");
        if (message) message.textContent = texto.collectionLimit;
        return;
      }
      collection = {
        id: `collection-${Date.now()}`,
        name: en ? `My ${mod.game} collection` : gl ? `A miña colección de ${mod.game}` : `Mi colección de ${mod.game}`,
        game: mod.game,
        mods: [],
      };
      collections.push(collection);
    }
    if (!collection.mods.includes(modId)) collection.mods.push(modId);
    guardarColecciones(collections);
    mostrarColecciones();
    const message = document.querySelector(".collection-feedback");
    if (message)
      message.textContent = texto.addedTo(mod.title, collection.name);
  }
  // El contenido del lector se crea con nodos y textContent, nunca con HTML recibido.
  function mostrarColecciones() {
    const container = document.querySelector("[data-collection-list]");
    const empty = document.querySelector("[data-collection-empty]");
    if (!container) return;
    const collections = leerColecciones();
    container.innerHTML = "";
    if (empty) empty.hidden = collections.length > 0;
    collections.forEach((collection) => {
      const section = document.createElement("section");
      section.className = "user-collection";
      const heading = document.createElement("div");
      heading.className = "user-collection-heading";
      const bloqueTitulo = document.createElement("div");
      const etiquetaJuego = document.createElement("span");
      etiquetaJuego.className = "eyebrow";
      etiquetaJuego.textContent = collection.game;
      const title = document.createElement("h3");
      title.textContent = collection.name;
      bloqueTitulo.append(etiquetaJuego, title);
      const botonEliminar = document.createElement("button");
      botonEliminar.className = "delete-collection";
      botonEliminar.dataset.deleteCollection = collection.id;
      botonEliminar.setAttribute("aria-label", texto.removeCollection);
      botonEliminar.textContent = "×";
      heading.append(bloqueTitulo, botonEliminar);
      section.append(heading);
      const list = document.createElement("div");
      list.className = "collection-mod-list";
      collection.mods.forEach((modId) => {
        const mod = catalogoMods[modId];
        if (!mod) return;
        const card = document.createElement("div");
        card.className = "collection-mod-item";
        const link = document.createElement("a");
        link.href = mod.url;
        const name = document.createElement("b");
        name.textContent = mod.title;
        const game = document.createElement("span");
        game.textContent = mod.game;
        link.append(name, game);
        const botonQuitar = document.createElement("button");
        botonQuitar.dataset.removeMod = modId;
        botonQuitar.dataset.fromCollection = collection.id;
        botonQuitar.textContent = texto.remove;
        card.append(link, botonQuitar);
        list.append(card);
      });
      if (!collection.mods.length) {
        const emptyMessage = document.createElement("p");
        emptyMessage.textContent = texto.emptyCollection;
        list.replaceChildren(emptyMessage);
      }
      section.append(list);
      container.append(section);
    });
    document.querySelectorAll("[data-delete-collection]").forEach((button) =>
      button.addEventListener("click", () => {
        guardarColecciones(
          leerColecciones().filter(
            (item) => item.id !== button.dataset.deleteCollection,
          ),
        );
        mostrarColecciones();
      }),
    );
    document.querySelectorAll("[data-remove-mod]").forEach((button) =>
      button.addEventListener("click", () => {
        const updated = leerColecciones().map((item) =>
          item.id === button.dataset.fromCollection
            ? {
                ...item,
                mods: item.mods.filter((id) => id !== button.dataset.removeMod),
              }
            : item,
        );
        guardarColecciones(updated);
        mostrarColecciones();
      }),
    );
  }
  function mostrarModsFavoritos() {
    const container = document.querySelector("[data-mod-favorites]");
    const empty = document.querySelector("[data-favorites-empty]");
    if (!container) return;
    const favorites = leerModsFavoritos();
    container.innerHTML = "";
    if (empty) empty.hidden = favorites.length > 0;
    favorites.forEach((id) => {
      const mod = catalogoMods[id];
      if (!mod) return;
      const item = document.createElement("div");
      item.className = "favorite-mod-item";
      const link = document.createElement("a");
      link.href = mod.url;
      const title = document.createElement("b");
      title.textContent = mod.title;
      const game = document.createElement("span");
      game.textContent = mod.game;
      link.append(title, game);
      const remove = document.createElement("button");
      remove.dataset.removeFavorite = id;
      remove.textContent = texto.remove;
      item.append(link, remove);
      container.append(item);
    });
    container.querySelectorAll("[data-remove-favorite]").forEach((button) =>
      button.addEventListener("click", () => {
        guardarModsFavoritos(
          leerModsFavoritos().filter(
            (id) => id !== button.dataset.removeFavorite,
          ),
        );
        mostrarModsFavoritos();
      }),
    );
  }

  function mostrarHistoriasGuardadas() {
    const container = document.querySelector("[data-saved-stories]");
    if (!container) return;
    const empty = document.querySelector("[data-saved-stories-empty]");
    const count = document.querySelector("[data-saved-story-count]");
    const stories = leerHistoriasGuardadas().filter((id) => datosArticulos[id]);
    container.replaceChildren();
    if (empty) empty.hidden = stories.length > 0;
    if (count)
      count.textContent = texto.count(stories.length);

    stories
      .slice()
      .reverse()
      .forEach((id) => {
        const article = datosArticulos[id];
        const item = document.createElement("article");
        item.className = "saved-story-item";

        const link = document.createElement("a");
        link.href = article.url;
        const category = document.createElement("span");
        category.className = "eyebrow";
        category.textContent = article.category;
        const title = document.createElement("b");
        title.textContent = article.title;
        const byline = document.createElement("span");
        byline.className = "saved-story-byline";
        byline.textContent = article.byline;
        link.append(category, title, byline);

        const remove = document.createElement("button");
        remove.type = "button";
        remove.className = "saved-story-remove";
        remove.textContent = texto.remove;
        remove.setAttribute(
          "aria-label",
          en ? `Remove “${article.title}” from saved stories` : gl ? `Quitar «${article.title}» das historias gardadas` : `Quitar «${article.title}» de historias guardadas`,
        );
        remove.addEventListener("click", () => {
          guardarHistorias(
            leerHistoriasGuardadas().filter((savedId) => savedId !== id),
          );
          mostrarHistoriasGuardadas();
          document
            .querySelectorAll(".bookmark-button")
            .forEach(actualizarBotonHistoria);
        });

        item.append(link, remove);
        container.append(item);
      });
  }

  // Solo pedimos las fichas visibles y los identificadores guardados en este navegador.
  function leerLista(key) {
    try {
      const value = JSON.parse(localStorage.getItem(key) || "[]");
      return Array.isArray(value) ? value : [];
    } catch {
      return [];
    }
  }

  function estadoActual() {
    return {
      collections: leerLista(claveColecciones).map((item) => ({
        ...item,
        mods: Array.isArray(item?.mods) ? item.mods.map(normalizarIdMod) : [],
      })),
      favorites: leerLista(claveModsFavoritos).map(normalizarIdMod),
      stories: leerHistoriasGuardadas(),
    };
  }

  function tokenCsrf() {
    const cookie = document.cookie.split(";").map((item) => item.trim())
      .find((item) => item.startsWith("csrftoken="));
    return cookie ? decodeURIComponent(cookie.slice("csrftoken=".length)) : "";
  }

  // Serializa escrituras para que dos cambios rápidos no se pisen.
  function sincronizarCuenta() {
    if (!esCuenta || !sincronizacionActiva) return;
    colaSincronizacion = colaSincronizacion
      .catch(() => {})
      .then(async () => {
        const respuesta = await fetch(cuerpo.dataset.accountLibraryUrl, {
          method: "PUT", credentials: "same-origin",
          headers: { "Content-Type": "application/json", "X-CSRFToken": tokenCsrf() },
          body: JSON.stringify(estadoActual()),
        });
        if (!respuesta.ok) throw new Error(texto.syncError);
        const estado = document.querySelector("[data-account-sync-status]");
        if (estado) estado.textContent = texto.synced;
      })
      .catch(() => {
        const estado = document.querySelector("[data-account-sync-status]");
        if (estado) estado.textContent = texto.offlineChanges;
      });
  }

  function combinarBibliotecas(remota, local) {
    const colecciones = new Map();
    [...(remota.collections || []), ...(local.collections || [])].forEach((item) => {
      if (!item || typeof item.id !== "string") return;
      const anterior = colecciones.get(item.id);
      colecciones.set(item.id, anterior
        ? { ...anterior, ...item, mods: [...new Set([...(anterior.mods || []), ...(item.mods || [])])] }
        : { ...item, mods: Array.isArray(item.mods) ? [...item.mods] : [] });
    });
    return {
      collections: [...colecciones.values()],
      favorites: [...new Set([...(remota.favorites || []), ...(local.favorites || [])])],
      stories: [...new Set([...(remota.stories || []), ...(local.stories || [])])],
    };
  }

  function escribirEstado(estado) {
    localStorage.setItem(claveColecciones, JSON.stringify(estado.collections));
    localStorage.setItem(claveModsFavoritos, JSON.stringify(estado.favorites));
    guardarHistorias(estado.stories);
  }

  function estadoExportable() {
    return {
      format: "modnoticias-library",
      version: 1,
      exportedAt: new Date().toISOString(),
      library: estadoActual(),
    };
  }

  function validarCopia(data) {
    const library = data?.format === "modnoticias-library" && data?.version === 1
      ? data.library
      : null;
    if (
      !library ||
      !Array.isArray(library.collections) ||
      !Array.isArray(library.favorites) ||
      !Array.isArray(library.stories)
    ) return null;
    const superaLimites = library.collections.length > 100
      || library.favorites.length > 500
      || library.stories.length > 500
      || library.collections.some(
        (item) => Array.isArray(item?.mods) && item.mods.length > 500,
      );
    if (superaLimites) throw new Error(texto.backupLimit);
    const collections = library.collections.flatMap((item) => {
      if (
        !item ||
        typeof item.id !== "string" ||
        typeof item.name !== "string" ||
        typeof item.game !== "string" ||
        !Array.isArray(item.mods)
      ) return [];
      const id = item.id.trim().slice(0, 80);
      const name = item.name.trim().slice(0, 60);
      const game = item.game.trim().slice(0, 100);
      if (!id || !name || !game) return [];
      const mods = item.mods
        .filter((modId) => typeof modId === "string" && modId.trim() && modId.length <= 100)
        .map((modId) => modId.trim());
      return [{ id, name, game, mods: [...new Set(mods)].slice(0, 500) }];
    });
    return {
      collections,
      favorites: [...new Set(
        library.favorites
          .filter((id) => typeof id === "string" && id.trim() && id.length <= 100)
          .map((id) => id.trim()),
      )].slice(0, 500),
      stories: [...new Set(
        library.stories
          .filter((id) => typeof id === "string" && id.trim() && id.length <= 100)
          .map((id) => id.trim()),
      )].slice(0, 500),
    };
  }

  const exportButton = document.querySelector("[data-library-export]");
  const importInput = document.querySelector("[data-library-import]");
  const importButton = document.querySelector("[data-library-import-button]");
  const toolsFeedback = document.querySelector("[data-library-tools-feedback]");
  importButton?.addEventListener("click", () => importInput?.click());
  exportButton?.addEventListener("click", () => {
    const contenido = JSON.stringify(estadoExportable(), null, 2);
    const blob = new Blob([contenido], { type: "application/json" });
    if (blob.size > 2 * 1024 * 1024) {
      if (toolsFeedback) toolsFeedback.textContent = texto.backupTooLarge;
      return;
    }
    const url = URL.createObjectURL(blob);
    const anchor = document.createElement("a");
    anchor.href = url;
    anchor.download = `${texto.backupName}-${new Date().toISOString().slice(0, 10)}.json`;
    document.body.append(anchor);
    anchor.click();
    anchor.remove();
    window.setTimeout(() => URL.revokeObjectURL(url), 1000);
    if (toolsFeedback) toolsFeedback.textContent = texto.backupDownloaded;
  });
  importInput?.addEventListener("change", async () => {
    const file = importInput.files?.[0];
    if (!file) return;
    try {
      if (file.size > 2 * 1024 * 1024) throw new Error(texto.backupTooLarge);
      const imported = validarCopia(JSON.parse(await file.text()));
      if (!imported) throw new Error(texto.invalidBackup);
      const current = estadoActual();
      const combined = combinarBibliotecas(current, imported);
      const existingCollections = new Map(current.collections.map((item) => [item.id, item]));
      combined.collections = combined.collections.map((item) => {
        const existing = existingCollections.get(item.id);
        return existing ? { ...item, name: existing.name, game: existing.game } : item;
      });
      const parcial = combined.collections.length > 100
        || combined.collections.some((item) => item.mods.length > 500)
        || combined.favorites.length > 500
        || combined.stories.length > 500;
      combined.collections = combined.collections
        .slice(0, 100)
        .map((item) => ({ ...item, mods: item.mods.slice(0, 500) }));
      combined.favorites = combined.favorites.slice(0, 500);
      combined.stories = combined.stories.slice(0, 500);
      escribirEstado(combined);
      mostrarColecciones();
      mostrarModsFavoritos();
      mostrarHistoriasGuardadas();
      if (toolsFeedback) toolsFeedback.textContent = parcial ? texto.importPartial : texto.importSuccess;
    } catch (error) {
      const mensaje = error instanceof SyntaxError ? texto.invalidBackup : error.message;
      const conocidos = [texto.invalidBackup, texto.backupTooLarge, texto.backupLimit];
      if (toolsFeedback) {
        toolsFeedback.textContent = conocidos.includes(mensaje)
          ? mensaje
          : texto.importFailure;
      }
    } finally {
      importInput.value = "";
    }
  });

  // La copia remota se combina con la local en el primer acceso a cada dispositivo.
  if (esCuenta) {
    const estadoIndicador = document.querySelector("[data-account-sync-status]");
    try {
      const respuesta = await fetch(cuerpo.dataset.accountLibraryUrl, { credentials: "same-origin" });
      if (!respuesta.ok) throw new Error(texto.loadError);
      const remoto = await respuesta.json();
      const claveImportada = `modnoticias-cloud-ready-${propietario}`;
      const combinado = localStorage.getItem(claveImportada) === "yes"
        ? remoto
        : combinarBibliotecas(remoto, estadoActual());
      escribirEstado(combinado);
      const guardado = await fetch(cuerpo.dataset.accountLibraryUrl, {
        method: "PUT", credentials: "same-origin",
        headers: { "Content-Type": "application/json", "X-CSRFToken": tokenCsrf() },
        body: JSON.stringify(combinado),
      });
      if (!guardado.ok) throw new Error(texto.importError);
      localStorage.setItem(claveImportada, "yes");
      sincronizacionActiva = true;
      if (estadoIndicador) estadoIndicador.textContent = texto.synced;
    } catch {
      if (estadoIndicador) estadoIndicador.textContent = texto.offlineCopy;
    }
  }
  // Espera a cerrar la combinación inicial de cuenta antes de permitir importar.
  if (exportButton) exportButton.disabled = false;
  if (importButton) importButton.disabled = false;

  // Descarga por lotes las fichas referenciadas en la página y en los guardados.
  const coleccionesGuardadas = leerLista(claveColecciones);
  const idsModsGuardados = coleccionesGuardadas.flatMap((item) =>
    Array.isArray(item?.mods) ? item.mods : [],
  );
  const idsModsVisibles = [...document.querySelectorAll("[data-add-mod]")].map(
    (button) => button.dataset.addMod,
  );
  const idsMods = [
    ...new Set(
      [...idsModsGuardados, ...leerLista(claveModsFavoritos), ...idsModsVisibles].map(
        normalizarIdMod,
      ),
    ),
  ];
  const idsHistorias = leerHistoriasGuardadas();
  // Se divide la consulta para no descartar guardados cuando la biblioteca crezca.
  for (
    let offset = 0;
    offset < Math.max(idsMods.length, idsHistorias.length);
    offset += 200
  ) {
    const params = new URLSearchParams({
      mods: idsMods.slice(offset, offset + 200).join(","),
      stories: idsHistorias.slice(offset, offset + 200).join(","),
    });
    const response = await fetch(
      `${document.body.dataset.libraryUrl}?${params}`,
    );
    if (!response.ok) throw new Error(texto.catalogError);
    const payload = await response.json();
    Object.assign(catalogoMods, payload.mods);
    Object.assign(datosArticulos, payload.articles);
  }
  // Conecta los controles de la página después de preparar los datos que necesitan.
  document.querySelectorAll(".bookmark-button").forEach((button) => {
    actualizarBotonHistoria(button);
    button.addEventListener("click", () => {
      const id = button.dataset.bookmark;
      if (!id) return;
      const saved = leerHistoriasGuardadas();
      guardarHistorias(
        saved.includes(id)
          ? saved.filter((item) => item !== id)
          : [...saved, id],
      );
      actualizarBotonHistoria(button);
      mostrarHistoriasGuardadas();
    });
  });

  // Formularios y botones de la biblioteca personal.
  const formularioColeccion = document.querySelector(".collection-form");
  formularioColeccion?.addEventListener("submit", (event) => {
    event.preventDefault();
    const datosFormulario = new FormData(formularioColeccion);
    const name = String(datosFormulario.get("name") || "").trim();
    const game = String(datosFormulario.get("game") || "").trim();
    if (!name || !game) return;
    const collections = leerColecciones();
      if (collections.length >= 100) {
        const message = formularioColeccion.querySelector(".form-message");
        if (message) message.textContent = texto.collectionLimit;
        return;
      }
    collections.push({ id: `collection-${Date.now()}`, name, game, mods: [] });
    guardarColecciones(collections);
    formularioColeccion.reset();
    const message = formularioColeccion.querySelector(".form-message");
    if (message) message.textContent = esCuenta ? texto.created : texto.createdLocal;
    mostrarColecciones();
  });

  document
    .querySelectorAll("[data-add-mod]")
    .forEach((button) =>
      button.addEventListener("click", () =>
        anadirModAColeccion(button.dataset.addMod),
      ),
    );

  document.querySelectorAll("[data-toggle-mod-favorite]").forEach((button) => {
    const id = button.dataset.toggleModFavorite;
    if (leerModsFavoritos().includes(id)) button.classList.add("saved");
    button.addEventListener("click", () => {
      const favorites = leerModsFavoritos();
      const next = favorites.includes(id)
        ? favorites.filter((item) => item !== id)
        : [...favorites, id];
      guardarModsFavoritos(next);
      button.classList.toggle("saved", next.includes(id));
      button.setAttribute(
        "aria-label",
        next.includes(id) ? (en ? "Remove from favourites" : gl ? "Quitar dos favoritos" : "Quitar de favoritos") : (en ? "Save to favourites" : gl ? "Gardar nos favoritos" : "Guardar en favoritos"),
      );
      mostrarModsFavoritos();
    });
  });
  mostrarColecciones();
  mostrarModsFavoritos();
  mostrarHistoriasGuardadas();
}
iniciarBiblioteca().catch((error) => {
  console.error(error);
  const message = document.querySelector(
    ".collection-feedback, .collection-empty",
  );
  if (message) {
    const language = document.documentElement.lang;
    message.textContent = language.startsWith("en")
      ? "Could not open the library. Reload the page to try again."
      : language.startsWith("gl")
        ? "Non se puido abrir a biblioteca. Actualiza a páxina para tentalo de novo."
        : "No se ha podido abrir la biblioteca. Recarga la página para volver a intentarlo.";
  }
});
