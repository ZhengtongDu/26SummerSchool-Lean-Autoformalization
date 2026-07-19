const modulePage = document.querySelector("[data-module-page]");

if (modulePage) {
  const progressKey = "ai4math:tutorial:modules:v1";
  const requestedId = new URLSearchParams(location.search).get("id") || "lean-loop";
  const title = modulePage.querySelector("[data-module-page-title]");
  const category = modulePage.querySelector("[data-module-category]");
  const meta = modulePage.querySelector("[data-module-meta]");
  const refresh = modulePage.querySelector("[data-module-refresh]");
  const prerequisites = modulePage.querySelector("[data-module-prerequisites]");
  const next = modulePage.querySelector("[data-module-next]");
  const complete = modulePage.querySelector("[data-module-complete]");
  const prevLink = modulePage.querySelector("[data-module-prev]");
  const nextLink = modulePage.querySelector("[data-module-next-link]");
  const articles = [...modulePage.querySelectorAll("[data-module-content]")];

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

  function paintButton(module) {
    const state = readProgress()[module.id];
    const done = Boolean(state && state.complete);
    complete.textContent = done ? "已完成，点击撤销" : "完成本模块";
    complete.setAttribute("aria-pressed", String(done));
    complete.classList.toggle("is-complete", done);
  }

  fetch("data/tutorial-modules.json", { cache: "no-store" })
    .then((response) => response.json())
    .then((modules) => {
      const module = modules.find((item) => item.id === requestedId) || modules[0];
      const index = modules.indexOf(module);
      const article = articles.find((item) => item.dataset.moduleContent === module.id);
      articles.forEach((item) => { item.hidden = item !== article; });
      if (!article) throw new Error(`找不到模块正文：${module.id}`);

      const checks = [...article.querySelectorAll("[data-module-check]")];
      const checkKey = `ai4math:tutorial:checks:${module.id}`;
      let savedChecks = {};
      try {
        savedChecks = JSON.parse(localStorage.getItem(checkKey)) || {};
      } catch {
        savedChecks = {};
      }
      checks.forEach((check) => {
        check.checked = savedChecks[check.dataset.moduleCheck] === true;
        check.addEventListener("change", () => {
          savedChecks[check.dataset.moduleCheck] = check.checked;
          localStorage.setItem(checkKey, JSON.stringify(savedChecks));
          if (checks.length && checks.every((item) => item.checked)) {
            const progress = readProgress();
            progress[module.id] = { complete: true, updatedAt: new Date().toISOString() };
            writeProgress(progress);
            paintButton(module);
          }
        });
      });

      document.title = `${module.title} · Lean 完整教程`;
      title.textContent = module.title;
      category.textContent = module.category;
      meta.textContent = `${module.minutes} 分钟 · ${module.source}`;
      refresh.textContent = module.refresh || "本模块会在正文中补齐最小前置。";
      prerequisites.innerHTML = module.prerequisites.length
        ? module.prerequisites.map((id) => {
          const item = modules.find((candidate) => candidate.id === id);
          return `<li><a href="tutorial-module.html?id=${encodeURIComponent(id)}">${item?.title || id}</a></li>`;
        }).join("")
        : "<li>没有前置模块</li>";
      next.innerHTML = module.next.length
        ? module.next.map((id) => {
          const item = modules.find((candidate) => candidate.id === id);
          return `<li><a href="tutorial-module.html?id=${encodeURIComponent(id)}">${item?.title || id}</a></li>`;
        }).join("")
        : "<li>已到完整路线末尾</li>";

      if (index > 0) {
        prevLink.href = `tutorial-module.html?id=${encodeURIComponent(modules[index - 1].id)}`;
        prevLink.textContent = `上一模块：${modules[index - 1].title}`;
      } else {
        prevLink.href = "tutorial.html";
        prevLink.textContent = "返回模块地图";
      }
      if (index < modules.length - 1) {
        nextLink.href = `tutorial-module.html?id=${encodeURIComponent(modules[index + 1].id)}`;
        nextLink.textContent = `下一模块：${modules[index + 1].title}`;
      } else {
        nextLink.href = "tutorial.html";
        nextLink.textContent = "返回模块地图";
      }

      paintButton(module);
      complete.addEventListener("click", () => {
        const progress = readProgress();
        progress[module.id] = {
          complete: !(progress[module.id] && progress[module.id].complete),
          updatedAt: new Date().toISOString(),
        };
        writeProgress(progress);
        paintButton(module);
      });
    })
    .catch((error) => {
      const target = articles[0]?.parentElement;
      if (target) target.innerHTML = `<div class="warning"><p>${error.message}</p></div>`;
    });
}
