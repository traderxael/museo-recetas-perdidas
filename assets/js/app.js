(() => {
  "use strict";

  const grid = document.getElementById("grid");
  const count = document.getElementById("filter-count");
  const errorBox = document.getElementById("error");
  const errorDetail = document.getElementById("error-detail");
  const filterButtons = Array.from(document.querySelectorAll("[data-filter]"));

  const state = {
    filter: "all",
    recipes: []
  };

  function element(tag, className, text) {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined) node.textContent = text;
    return node;
  }

  function fact(label, value) {
    const wrapper = element("div");
    wrapper.append(element("dt", "", label), element("dd", "", value));
    return wrapper;
  }

  function renderCard(recipe, index) {
    const card = element("article", "card");
    card.dataset.culture = recipe.cultureKey;
    card.style.setProperty("--accent", recipe.accent || "var(--ink)");
    card.setAttribute("aria-labelledby", `title-${recipe.id}`);

    const media = element("div", "card-media");
    const viewer = document.createElement("model-viewer");
    viewer.setAttribute("src", recipe.model);
    viewer.setAttribute("poster", recipe.poster);
    viewer.setAttribute("alt", recipe.modelLabel || recipe.title);
    viewer.setAttribute("aria-label", recipe.modelLabel || recipe.title);
    viewer.setAttribute("camera-controls", "");
    viewer.setAttribute("touch-action", "pan-y");
    viewer.setAttribute("loading", index === 0 ? "eager" : "lazy");
    viewer.setAttribute("shadow-intensity", "0.6");
    viewer.setAttribute("exposure", "1");
    viewer.append(element("span", "model-fallback", recipe.modelLabel || recipe.title));
    media.append(viewer, element("span", "model-hint", "arrastra · gira · zoom"));

    const body = element("div", "card-body");
    const eyebrow = element("p", "card-eyebrow", `${recipe.culture} · ${recipe.era}`);
    const title = element("h2", "", recipe.title);
    title.id = `title-${recipe.id}`;
    const subtitle = element("p", "card-subtitle", recipe.subtitle);
    const summary = element("p", "card-summary", recipe.summary);

    const facts = element("dl", "facts");
    facts.append(
      fact("Ingredientes", recipe.ingredients),
      fact("Estado", recipe.status),
      fact("Hoy", recipe.usefulToday),
      fact("Investigación", recipe.research)
    );

    const details = element("details");
    details.append(element("summary", "", "Fuentes"));
    const sources = element("ul");
    recipe.sources.forEach((source) => sources.append(element("li", "", source)));
    details.append(sources);

    const safety = element("p", "safety");
    safety.append(element("strong", "", "Seguridad: "), document.createTextNode(recipe.safety));

    body.append(eyebrow, title, subtitle, summary, facts, details, safety);
    card.append(media, body);
    return card;
  }

  function render(recipes) {
    const fragment = document.createDocumentFragment();
    recipes.forEach((recipe, index) => fragment.append(renderCard(recipe, index)));
    grid.replaceChildren(fragment);
    grid.setAttribute("aria-busy", "false");
    applyFilter(state.filter);
  }

  function applyFilter(filter) {
    state.filter = filter;
    filterButtons.forEach((button) => {
      button.setAttribute("aria-pressed", String(button.dataset.filter === filter));
    });

    const cards = Array.from(grid.querySelectorAll(".card"));
    let visible = 0;
    cards.forEach((card) => {
      const show = filter === "all" || card.dataset.culture === filter;
      card.hidden = !show;
      if (show) visible += 1;
    });

    const noun = visible === 1 ? "pieza" : "piezas";
    count.textContent = `${visible} ${noun}`;
  }

  filterButtons.forEach((button) => {
    button.addEventListener("click", () => applyFilter(button.dataset.filter));
  });

  fetch("data/recipes.json")
    .then((response) => {
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      return response.json();
    })
    .then((data) => {
      state.recipes = data.recipes;
      render(state.recipes);
    })
    .catch((error) => {
      grid.setAttribute("aria-busy", "false");
      errorBox.hidden = false;
      errorDetail.textContent = `No se pudo cargar data/recipes.json (${error.message}). Sirve la carpeta por HTTP, por ejemplo con: python -m http.server 8000`;
    });
})();