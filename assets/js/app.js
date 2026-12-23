(() => {
  "use strict";

  const gridRecipes = document.getElementById("grid");
  const gridTools = document.getElementById("grid-tools");
  const sectionRecipes = document.getElementById("section-recipes");
  const sectionTools = document.getElementById("section-tools");
  const count = document.getElementById("filter-count");
  const errorBox = document.getElementById("error");
  const errorDetail = document.getElementById("error-detail");
  const filterButtons = Array.from(document.querySelectorAll("[data-filter]"));

  const state = {
    filter: "all",
    recipes: [],
    tools: []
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

  function renderCard(item, index, kind) {
    const card = element("article", "card");
    card.dataset.culture = item.cultureKey;
    card.dataset.kind = kind;
    card.style.setProperty("--accent", item.accent || "var(--ink)");
    card.setAttribute("aria-labelledby", `title-${item.id}`);

    const media = element("div", "card-media");
    const viewer = document.createElement("model-viewer");
    viewer.setAttribute("src", item.model);
    viewer.setAttribute("poster", item.poster);
    viewer.setAttribute("alt", item.modelLabel || item.title);
    viewer.setAttribute("aria-label", item.modelLabel || item.title);
    viewer.setAttribute("camera-controls", "");
    viewer.setAttribute("touch-action", "pan-y");
    viewer.setAttribute("loading", kind === "recipe" && index === 0 ? "eager" : "lazy");
    viewer.setAttribute("shadow-intensity", "0.6");
    viewer.setAttribute("exposure", "1");
    viewer.append(element("span", "model-fallback", item.modelLabel || item.title));
    media.append(viewer, element("span", "model-hint", "arrastra · gira · zoom"));

    const body = element("div", "card-body");
    const eyebrow = element("p", "card-eyebrow", `${item.culture} · ${item.era}`);
    const title = element("h3", "", item.title);
    title.id = `title-${item.id}`;
    const subtitle = element("p", "card-subtitle", item.subtitle);
    const summary = element("p", "card-summary", item.summary);

    const facts = element("dl", "facts");
    if (kind === "tool") {
      facts.append(
        fact("Materiales", item.materials),
        fact("Estado", item.status),
        fact("Certeza", item.certainty),
        fact("Hoy", item.usefulToday),
        fact("Investigación", item.research),
        fact("Recreación", item.recreate)
      );
    } else {
      facts.append(
        fact("Ingredientes", item.ingredients),
        fact("Estado", item.status),
        fact("Hoy", item.usefulToday),
        fact("Investigación", item.research)
      );
    }

    const details = element("details");
    details.append(element("summary", "", "Fuentes"));
    const sources = element("ul");
    item.sources.forEach((source) => sources.append(element("li", "", source)));
    details.append(sources);

    const actions = [];
    if (item.report) {
      const reportLink = element("a", "report-link", "Informe completo");
      reportLink.setAttribute("href", item.report);
      actions.push(reportLink);
    }

    const safety = element("p", "safety");
    safety.append(element("strong", "", "Seguridad: "), document.createTextNode(item.safety));

    body.append(eyebrow, title, subtitle, summary, facts, details, ...actions, safety);
    card.append(media, body);
    return card;
  }

  function renderGrid(container, items, kind) {
    if (!container) return;
    const fragment = document.createDocumentFragment();
    items.forEach((item, index) => fragment.append(renderCard(item, index, kind)));
    container.replaceChildren(fragment);
    container.setAttribute("aria-busy", "false");
  }

  function applyFilter(filter) {
    state.filter = filter;
    filterButtons.forEach((button) => {
      button.setAttribute("aria-pressed", String(button.dataset.filter === filter));
    });

    let totalVisible = 0;
    const sections = [
      { section: sectionRecipes, container: gridRecipes },
      { section: sectionTools, container: gridTools }
    ];

    sections.forEach(({ section, container }) => {
      if (!container) return;
      const cards = Array.from(container.querySelectorAll(".card"));
      let visibleInSection = 0;
      cards.forEach((card) => {
        const show = filter === "all" || card.dataset.culture === filter;
        card.hidden = !show;
        if (show) visibleInSection += 1;
      });
      if (section) {
        section.hidden = visibleInSection === 0;
      }
      totalVisible += visibleInSection;
    });

    const noun = totalVisible === 1 ? "pieza" : "piezas";
    count.textContent = `${totalVisible} ${noun}`;
  }

  filterButtons.forEach((button) => {
    button.addEventListener("click", () => applyFilter(button.dataset.filter));
  });

  function loadJson(url) {
    return fetch(url).then((response) => {
      if (!response.ok) throw new Error(`${url}: HTTP ${response.status}`);
      return response.json();
    });
  }

  Promise.allSettled([loadJson("data/recipes.json"), loadJson("data/tools.json")]).then(
    ([recipesRes, toolsRes]) => {
      const notices = [];

      if (recipesRes.status === "fulfilled") {
        state.recipes = recipesRes.value.recipes || [];
        renderGrid(gridRecipes, state.recipes, "recipe");
      } else {
        gridRecipes.setAttribute("aria-busy", "false");
        notices.push(`No se pudo cargar data/recipes.json (${recipesRes.reason.message}).`);
      }

      if (toolsRes.status === "fulfilled") {
        state.tools = toolsRes.value.tools || [];
        renderGrid(gridTools, state.tools, "tool");
      } else if (gridTools) {
        gridTools.setAttribute("aria-busy", "false");
        notices.push(`No se pudo cargar data/tools.json (${toolsRes.reason.message}).`);
      }

      applyFilter(state.filter);

      if (notices.length > 0) {
        errorBox.hidden = false;
        errorDetail.textContent = `${notices.join(" ")} Sirve la carpeta por HTTP, por ejemplo con: python3 -m http.server 8000`;
      }
    }
  );
})();
