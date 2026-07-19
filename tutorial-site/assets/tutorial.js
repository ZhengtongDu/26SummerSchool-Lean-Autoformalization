const tutorialRoot = document.querySelector("[data-tutorial]");

if (tutorialRoot) {
  const moduleGrid = tutorialRoot.querySelector("[data-module-grid]");
  const filter = tutorialRoot.querySelector("[data-module-filter]");
  const search = tutorialRoot.querySelector("[data-module-search]");
  const summary = tutorialRoot.querySelector("[data-module-summary]");
  const routeLinks = tutorialRoot.querySelectorAll("[data-route]");
  const progressKey = "ai4math:tutorial:modules:v1";
  let modules = [];
  let route = new URLSearchParams(location.search).get("route") || "all";

  function readProgress() {
    try {
      const value = JSON.parse(localStorage.getItem(progressKey));
      return value && typeof value === "object" ? value : {};
    } catch {
      return {};
    }
  }

  function writeProgress(value) {
    localStorage.setItem(progressKey, JSON.stringify(value));
    window.dispatchEvent(new CustomEvent("ai4math:progress"));
  }

  function statusFor(module, progress) {
    const state = progress[module.id];
    const complete = state && state.complete === true;
    const prerequisites = module.prerequisites || [];
    const missing = prerequisites.filter((id) => !(progress[id] && progress[id].complete));
    return { complete, missing };
  }

  function routeIds() {
    if (route === "basic") return new Set(modules.slice(0, 7).map((item) => item.id));
    if (route === "advanced") return new Set(["functional-effects", "syntax-objects", "elaboration", "meta-services", "tactic-state"]);
    if (route === "research") return new Set(["syntax-objects", "elaboration", "meta-services", "tactic-state", "error-triage", "research-workflow"]);
    return null;
  }

  function render() {
    const progress = readProgress();
    const query = (search?.value || "").trim().toLowerCase();
    const ids = routeIds();
    const visible = modules.filter((module) => {
      if (ids && !ids.has(module.id)) return false;
      if (filter?.value && module.category !== filter.value) return false;
      if (query && !`${module.title} ${module.category} ${module.source}`.toLowerCase().includes(query)) return false;
      return true;
    });
    const done = modules.filter((module) => statusFor(module, progress).complete).length;
    if (summary) summary.textContent = `${done}/${modules.length} 个模块已完成 · 当前显示 ${visible.length} 个`;
    moduleGrid.innerHTML = visible.map((module, index) => {
      const status = statusFor(module, progress);
      const stateLabel = status.complete ? "已完成" : status.missing.length ? "可跳过前置" : "可开始";
      const stateClass = status.complete ? "is-complete" : status.missing.length ? "is-unlocked" : "is-ready";
      const missingText = status.missing.length
        ? `<p class="module-dependency">建议先看：${status.missing.map((id) => modules.find((item) => item.id === id)?.title || id).join("、")}</p>`
        : `<p class="module-dependency">前置已满足，可以直接开始。</p>`;
      return `<article class="tutorial-module ${stateClass}" data-module-card data-module-id="${module.id}">
        <div class="tutorial-module-number">${String(modules.indexOf(module) + 1).padStart(2, "0")}</div>
        <div class="tutorial-module-body">
          <div class="tutorial-module-topline"><span class="pill">${module.category}</span><span class="module-state">${stateLabel}</span></div>
          <h3>${module.title}</h3>
          <p class="tutorial-module-meta">${module.minutes} 分钟 · ${module.source}</p>
          ${missingText}
          <div class="tutorial-module-actions"><a href="tutorial-module.html?id=${encodeURIComponent(module.id)}">打开模块</a><button type="button" data-complete-module="${module.id}" aria-pressed="${status.complete ? "true" : "false"}">${status.complete ? "标为未完成" : "标记完成"}</button></div>
        </div>
      </article>`;
    }).join("");
    moduleGrid.querySelectorAll("[data-complete-module]").forEach((button) => {
      button.addEventListener("click", () => {
        const value = readProgress();
        const id = button.dataset.completeModule;
        value[id] = { complete: !(value[id] && value[id].complete), updatedAt: new Date().toISOString() };
        writeProgress(value);
        render();
      });
    });
  }

  routeLinks.forEach((link) => link.addEventListener("click", () => {
    routeLinks.forEach((item) => item.classList.remove("active"));
    link.classList.add("active");
    route = link.dataset.route || "all";
    render();
  }));
  filter?.addEventListener("change", render);
  search?.addEventListener("input", render);

  routeLinks.forEach((link) => link.classList.toggle("active", link.dataset.route === route));

  fetch("data/tutorial-modules.json", { cache: "no-store" })
    .then((response) => response.json())
    .then((value) => {
      modules = Array.isArray(value) ? value : [];
      render();
    })
    .catch(() => {
      moduleGrid.innerHTML = `<div class="warning"><p>模块目录暂时无法载入。请确认本站通过 <code>serve.py</code> 打开，并检查 <code>data/tutorial-modules.json</code>。</p></div>`;
    });
}
