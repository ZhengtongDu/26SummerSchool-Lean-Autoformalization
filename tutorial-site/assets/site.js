const STORAGE = {
  sessions: "ai4math:study-sessions:v1",
  active: "ai4math:active-session:v1",
};

const boxes = [...document.querySelectorAll("[data-progress]")];
const fill = document.querySelector("[data-progress-fill]");
const label = document.querySelector("[data-progress-label]");

function updateProgress() {
  const done = boxes.filter((box) => box.checked).length;
  const total = boxes.length;
  const pct = total ? Math.round((done / total) * 100) : 0;
  if (fill) fill.style.width = `${pct}%`;
  if (label) label.textContent = `${done}/${total} 个检查点`;
}

boxes.forEach((box) => {
  const key = `ai4math:${location.pathname}:${box.id}`;
  box.checked = localStorage.getItem(key) === "1";
  box.addEventListener("change", () => {
    localStorage.setItem(key, box.checked ? "1" : "0");
    updateProgress();
    window.dispatchEvent(new CustomEvent("ai4math:progress"));
  });
});

updateProgress();

function readJson(key, fallback) {
  try {
    return JSON.parse(localStorage.getItem(key)) ?? fallback;
  } catch {
    return fallback;
  }
}

function writeJson(key, value) {
  localStorage.setItem(key, JSON.stringify(value));
}

function escapeHtml(value) {
  return String(value ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

function pageCourse(path = location.pathname) {
  if (path.includes("tutorial-module")) return "完整教程模块";
  if (path.includes("tutorial")) return "完整教程";
  if (path.includes("basic-10h")) return "基础班";
  if (path.includes("chapter0-reader")) return "Chapter 0 精读";
  if (path.includes("lean-lab")) return "Lean 实验室";
  if (path.includes("advanced-5h")) return "提高班";
  if (path.includes("resources")) return "资源阅读";
  if (path.includes("study-log")) return "学习复盘";
  return "课程总览";
}

function currentLearningTarget() {
  if (document.querySelector("[data-module-page]")) {
    const id = new URLSearchParams(location.search).get("id") || "lean-loop";
    return { moduleId: id, moduleTitle: document.querySelector("[data-module-page-title]")?.textContent.trim() || id };
  }
  const modules = [...document.querySelectorAll(".module[id], [data-note-section][id], [data-module-content]")];
  if (modules.length) {
    const viewportAnchor = Math.min(window.innerHeight * 0.38, 320);
    const current = modules.reduce((best, item) => {
      const distance = Math.abs(item.getBoundingClientRect().top - viewportAnchor);
      return distance < best.distance ? { item, distance } : best;
    }, { item: modules[0], distance: Infinity }).item;
    const heading = current.querySelector("h3, h2")?.textContent.trim() || current.id || current.dataset.moduleContent;
    return { moduleId: current.id || current.dataset.moduleContent, moduleTitle: heading };
  }
  return {
    moduleId: "page",
    moduleTitle: document.querySelector("h1")?.textContent.trim() || document.title,
  };
}

function formatDuration(seconds) {
  const safe = Math.max(0, Math.floor(Number(seconds) || 0));
  const hours = Math.floor(safe / 3600);
  const minutes = Math.floor((safe % 3600) / 60);
  const secs = safe % 60;
  return [hours, minutes, secs].map((part) => String(part).padStart(2, "0")).join(":");
}

function formatMinutes(seconds) {
  const minutes = (Number(seconds) || 0) / 60;
  if (minutes < 1) return `${Math.max(0, Math.round(Number(seconds) || 0))} 秒`;
  if (minutes < 60) return `${Math.round(minutes)} 分钟`;
  const hours = Math.floor(minutes / 60);
  const rest = Math.round(minutes % 60);
  return rest ? `${hours} 小时 ${rest} 分` : `${hours} 小时`;
}

function localDateTime(iso) {
  return new Intl.DateTimeFormat("zh-CN", {
    month: "2-digit",
    day: "2-digit",
    hour: "2-digit",
    minute: "2-digit",
    hour12: false,
  }).format(new Date(iso));
}

function progressSnapshot() {
  const ids = [
    ...Array.from({ length: 10 }, (_, i) => `basic-h${i + 1}`),
    ...Array.from({ length: 5 }, (_, i) => `adv-c0-${i + 1}`),
    ...Array.from({ length: 9 }, (_, i) => `reader-c0-${i + 1}`),
  ];
  const isDone = (id) => Object.keys(localStorage).some(
    (key) => key.endsWith(`:${id}`) && localStorage.getItem(key) === "1",
  );
  const basicDone = ids.slice(0, 10).filter(isDone).length;
  const advancedDone = ids.slice(10, 15).filter(isDone).length;
  const readerDone = ids.slice(15).filter(isDone).length;
  let moduleDone = 0;
  try {
    const modules = JSON.parse(localStorage.getItem("ai4math:tutorial:modules:v1")) || {};
    moduleDone = Object.values(modules).filter((item) => item && item.complete === true).length;
  } catch {
    moduleDone = 0;
  }
  return { basicDone, advancedDone, readerDone, moduleDone, totalDone: basicDone + advancedDone + readerDone + moduleDone, total: 39 };
}

async function persistSession(session) {
  const sessions = readJson(STORAGE.sessions, []);
  const existing = sessions.findIndex((item) => item.id === session.id);
  if (existing >= 0) sessions[existing] = session;
  else sessions.unshift(session);
  writeJson(STORAGE.sessions, sessions.slice(0, 1000));

  if (location.protocol === "http:" || location.protocol === "https:") {
    try {
      const response = await fetch("/api/study-log", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(session),
      });
      return response.ok;
    } catch {
      return false;
    }
  }
  return false;
}

function mountTimer() {
  const timer = document.createElement("aside");
  timer.className = "study-timer";
  timer.setAttribute("aria-label", "学习计时器");
  timer.innerHTML = `
    <button class="timer-collapse" type="button" aria-expanded="true" aria-label="收起学习计时器" title="收起计时器">
      <span aria-hidden="true">−</span>
    </button>
    <div class="timer-heading">
      <div>
        <p class="timer-kicker"><span class="timer-status-dot" aria-hidden="true"></span>Study session</p>
        <h2>学习计时</h2>
      </div>
      <a class="timer-log-link" href="study-log.html">查看日志</a>
    </div>
    <div class="timer-display" data-timer-display>00:00:00</div>
    <p class="timer-target" data-timer-target>准备开始本页学习</p>
    <label class="timer-field">
      <span>本次总结 <small>自动保存</small></span>
      <textarea data-timer-summary rows="3" placeholder="记下刚理解的内容、卡点，以及下一步。"></textarea>
    </label>
    <div class="timer-metrics">
      <label class="timer-field timer-focus">
        <span>专注程度 <output data-focus-output>4 / 5</output></span>
        <input data-timer-focus type="range" min="1" max="5" step="1" value="4">
      </label>
      <label class="timer-field timer-interruptions">
        <span>中断次数</span>
        <input data-timer-interruptions type="number" min="0" max="99" step="1" value="0" inputmode="numeric">
      </label>
    </div>
    <button class="timer-toggle" data-timer-toggle type="button"><span class="timer-play" aria-hidden="true"></span><span data-timer-button-label>开始计时</span></button>
    <p class="timer-save-state" data-timer-save-state>停止后写入本地学习日志</p>
  `;
  document.body.append(timer);

  const display = timer.querySelector("[data-timer-display]");
  const target = timer.querySelector("[data-timer-target]");
  const summary = timer.querySelector("[data-timer-summary]");
  const focus = timer.querySelector("[data-timer-focus]");
  const focusOutput = timer.querySelector("[data-focus-output]");
  const interruptions = timer.querySelector("[data-timer-interruptions]");
  const toggle = timer.querySelector("[data-timer-toggle]");
  const buttonLabel = timer.querySelector("[data-timer-button-label]");
  const saveState = timer.querySelector("[data-timer-save-state]");
  const collapse = timer.querySelector(".timer-collapse");
  let active = readJson(STORAGE.active, null);
  let ticker = null;

  function elapsed() {
    return active ? Math.max(0, Math.floor((Date.now() - active.startedAtMs) / 1000)) : 0;
  }

  function saveDraft() {
    if (!active) return;
    active.summary = summary.value;
    active.focus = Number(focus.value);
    active.interruptions = Math.max(0, Number(interruptions.value) || 0);
    writeJson(STORAGE.active, active);
  }

  function paint() {
    const running = Boolean(active);
    timer.classList.toggle("is-running", running);
    toggle.classList.toggle("is-stop", running);
    buttonLabel.textContent = running ? "结束并记录" : "开始计时";
    display.textContent = formatDuration(elapsed());
    target.textContent = running
      ? `${active.course} · ${active.moduleTitle}`
      : "开始时会自动记录当前阅读位置";
    if (running && document.activeElement !== summary) summary.value = active.summary || "";
    if (running && document.activeElement !== focus) focus.value = active.focus || 4;
    if (running && document.activeElement !== interruptions) interruptions.value = active.interruptions || 0;
    focusOutput.textContent = `${focus.value} / 5`;
  }

  function startTicker() {
    clearInterval(ticker);
    ticker = setInterval(() => {
      paint();
      if (elapsed() % 5 === 0) saveDraft();
    }, 1000);
  }

  function startSession() {
    const learningTarget = currentLearningTarget();
    active = {
      id: crypto.randomUUID ? crypto.randomUUID() : `${Date.now()}-${Math.random().toString(16).slice(2)}`,
      startedAt: new Date().toISOString(),
      startedAtMs: Date.now(),
      page: location.pathname.split("/").pop() || "index.html",
      pageTitle: document.title,
      course: pageCourse(),
      moduleId: learningTarget.moduleId,
      moduleTitle: learningTarget.moduleTitle,
      summary: summary.value.trim(),
      focus: Number(focus.value),
      interruptions: Math.max(0, Number(interruptions.value) || 0),
    };
    writeJson(STORAGE.active, active);
    saveState.textContent = "计时中，刷新或切换教程页不会丢失";
    paint();
    startTicker();
  }

  async function stopSession() {
    saveDraft();
    const endedAt = new Date().toISOString();
    const session = {
      ...active,
      endedAt,
      durationSeconds: elapsed(),
      summary: summary.value.trim(),
      focus: Number(focus.value),
      interruptions: Math.max(0, Number(interruptions.value) || 0),
      progress: progressSnapshot(),
    };
    active = null;
    localStorage.removeItem(STORAGE.active);
    clearInterval(ticker);
    paint();
    toggle.disabled = true;
    saveState.textContent = "正在写入学习日志…";
    const wroteFile = await persistSession(session);
    saveState.textContent = wroteFile
      ? `已记录 ${formatMinutes(session.durationSeconds)}，并写入 data/study-log.jsonl`
      : `已记录 ${formatMinutes(session.durationSeconds)}（浏览器本地存储）`;
    summary.value = "";
    interruptions.value = "0";
    toggle.disabled = false;
    window.dispatchEvent(new CustomEvent("ai4math:session-saved", { detail: session }));
  }

  toggle.addEventListener("click", () => active ? stopSession() : startSession());
  summary.addEventListener("input", saveDraft);
  focus.addEventListener("input", () => { focusOutput.textContent = `${focus.value} / 5`; saveDraft(); });
  interruptions.addEventListener("input", saveDraft);
  collapse.addEventListener("click", () => {
    const collapsed = timer.classList.toggle("is-collapsed");
    collapse.setAttribute("aria-expanded", String(!collapsed));
    collapse.setAttribute("aria-label", collapsed ? "展开学习计时器" : "收起学习计时器");
    collapse.title = collapsed ? "展开计时器" : "收起计时器";
    collapse.querySelector("span").textContent = collapsed ? "+" : "−";
    localStorage.setItem("ai4math:timer-collapsed", collapsed ? "1" : "0");
  });

  const collapsePreference = localStorage.getItem("ai4math:timer-collapsed");
  if (collapsePreference === "1" || document.body.classList.contains("reader-page") || document.body.classList.contains("tutorial-page") || (collapsePreference === null && matchMedia("(max-width: 680px)").matches)) {
    collapse.click();
  }
  if (active) {
    summary.value = active.summary || "";
    focus.value = active.focus || 4;
    interruptions.value = active.interruptions || 0;
    saveState.textContent = "已恢复上一次未结束的计时";
    startTicker();
  }
  paint();
  addEventListener("pagehide", saveDraft);
  document.addEventListener("visibilitychange", () => { if (document.hidden) saveDraft(); });
}

function downloadFile(filename, content, type) {
  const blob = new Blob([content], { type });
  const url = URL.createObjectURL(blob);
  const anchor = document.createElement("a");
  anchor.href = url;
  anchor.download = filename;
  document.body.append(anchor);
  anchor.click();
  anchor.remove();
  URL.revokeObjectURL(url);
}

function csvCell(value) {
  return `"${String(value ?? "").replaceAll('"', '""')}"`;
}

async function loadSessions() {
  const local = readJson(STORAGE.sessions, []);
  let server = [];
  if (location.protocol.startsWith("http")) {
    try {
      const response = await fetch("/api/study-log", { cache: "no-store" });
      if (response.ok) server = await response.json();
    } catch {
      server = [];
    }
  }
  const merged = new Map();
  [...local, ...server].forEach((session) => merged.set(session.id, session));
  return [...merged.values()]
    .filter((session) => !session.isTest)
    .sort((a, b) => new Date(b.startedAt) - new Date(a.startedAt));
}

function dateKey(iso) {
  const date = new Date(iso);
  return `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, "0")}-${String(date.getDate()).padStart(2, "0")}`;
}

function recentDays(count) {
  return Array.from({ length: count }, (_, index) => {
    const date = new Date();
    date.setHours(0, 0, 0, 0);
    date.setDate(date.getDate() - (count - index - 1));
    return {
      key: dateKey(date.toISOString()),
      label: new Intl.DateTimeFormat("zh-CN", { weekday: "short" }).format(date),
    };
  });
}

function mountLogDashboard() {
  const root = document.querySelector("[data-log-dashboard]");
  if (!root) return;
  let courseFilter = "全部";
  let sessions = [];

  function render() {
    const visible = courseFilter === "全部" ? sessions : sessions.filter((item) => item.course === courseFilter);
    const totalSeconds = visible.reduce((sum, item) => sum + Number(item.durationSeconds || 0), 0);
    const averageSeconds = visible.length ? totalSeconds / visible.length : 0;
    const averageFocus = visible.length
      ? visible.reduce((sum, item) => sum + Number(item.focus || 0), 0) / visible.length
      : 0;
    const interruptions = visible.reduce((sum, item) => sum + Number(item.interruptions || 0), 0);
    const interruptionsPerHour = totalSeconds ? interruptions / (totalSeconds / 3600) : 0;
    const progress = progressSnapshot();
    const days = recentDays(7);
    const dayMinutes = new Map(days.map((day) => [day.key, 0]));
    visible.forEach((item) => {
      const key = dateKey(item.startedAt);
      if (dayMinutes.has(key)) dayMinutes.set(key, dayMinutes.get(key) + Number(item.durationSeconds || 0) / 60);
    });
    const maxMinutes = Math.max(1, ...dayMinutes.values());

    root.innerHTML = `
      <div class="log-toolbar">
        <div class="segmented" role="group" aria-label="课程筛选">
          ${["全部", "基础班", "提高班", "资源阅读"].map((name) => `<button type="button" data-course-filter="${name}" class="${courseFilter === name ? "active" : ""}">${name}</button>`).join("")}
        </div>
        <div class="log-actions">
          <button type="button" class="quiet-button" data-export="csv">导出 CSV</button>
          <button type="button" class="quiet-button" data-export="json">导出 JSON</button>
        </div>
      </div>
      <div class="study-stats">
        <div class="study-stat"><span>累计学习</span><strong>${formatMinutes(totalSeconds)}</strong></div>
        <div class="study-stat"><span>学习会话</span><strong>${visible.length}</strong></div>
        <div class="study-stat"><span>平均会话</span><strong>${formatMinutes(averageSeconds)}</strong></div>
        <div class="study-stat"><span>平均专注</span><strong>${averageFocus ? averageFocus.toFixed(1) : "—"}<small>${averageFocus ? " / 5" : ""}</small></strong></div>
        <div class="study-stat"><span>中断频率</span><strong>${totalSeconds ? interruptionsPerHour.toFixed(1) : "—"}<small>${totalSeconds ? " 次/小时" : ""}</small></strong></div>
        <div class="study-stat"><span>课程检查点</span><strong>${progress.totalDone}<small> / ${progress.total}</small></strong></div>
      </div>
      <section class="log-analysis">
        <div>
          <p class="eyebrow">Last seven days</p>
          <h2>近 7 天投入</h2>
          <p class="analysis-copy">${visible.length
            ? `最近的平均专注评分为 ${averageFocus.toFixed(1)}，每小时约中断 ${interruptionsPerHour.toFixed(1)} 次。把它和总结里的具体卡点一起看，比单看总时长更接近真实学习质量。`
            : "结束第一次学习计时后，这里会出现时长、专注和中断趋势。"}</p>
        </div>
        <div class="week-chart" aria-label="近七天学习分钟数">
          ${days.map((day) => {
            const minutes = dayMinutes.get(day.key);
            const height = Math.max(minutes ? 8 : 2, Math.round((minutes / maxMinutes) * 100));
            return `<div class="day-column"><span class="day-value">${minutes ? Math.round(minutes) : ""}</span><div class="day-track"><span style="height:${height}%"></span></div><span>${day.label}</span></div>`;
          }).join("")}
        </div>
      </section>
      <section class="log-list-section">
        <div class="log-list-heading"><div><p class="eyebrow">Session history</p><h2>学习记录</h2></div><p>${visible.length ? "总结保留当时的理解和卡点，复盘时优先读这一列。" : "还没有记录。"}</p></div>
        ${visible.length ? `
          <div class="session-list">
            ${visible.map((item) => `
              <article class="session-row">
                <div class="session-time"><strong>${localDateTime(item.startedAt)}</strong><span>${formatMinutes(item.durationSeconds)}</span></div>
                <div class="session-main"><span class="session-course">${escapeHtml(item.course)}</span><h3>${escapeHtml(item.moduleTitle)}</h3><p>${escapeHtml(item.summary || "本次没有填写总结。")}</p></div>
                <dl class="session-measures"><div><dt>专注</dt><dd>${Number(item.focus || 0)} / 5</dd></div><div><dt>中断</dt><dd>${Number(item.interruptions || 0)} 次</dd></div></dl>
              </article>`).join("")}
          </div>` : `<div class="empty-log"><strong>从一次真实学习开始</strong><p>打开基础班或提高班教程，点击右下角“开始计时”。</p><a href="basic-10h.html">进入基础班教程</a></div>`}
      </section>
    `;

    root.querySelectorAll("[data-course-filter]").forEach((button) => {
      button.addEventListener("click", () => { courseFilter = button.dataset.courseFilter; render(); });
    });
    root.querySelectorAll("[data-export]").forEach((button) => {
      button.addEventListener("click", () => {
        const stamp = dateKey(new Date().toISOString());
        if (button.dataset.export === "json") {
          downloadFile(`ai4math-study-log-${stamp}.json`, JSON.stringify(sessions, null, 2), "application/json");
          return;
        }
        const columns = ["started_at", "ended_at", "duration_seconds", "course", "module", "focus_1_to_5", "interruptions", "summary"];
        const rows = sessions.map((item) => [item.startedAt, item.endedAt, item.durationSeconds, item.course, item.moduleTitle, item.focus, item.interruptions, item.summary].map(csvCell).join(","));
        downloadFile(`ai4math-study-log-${stamp}.csv`, `\uFEFF${columns.join(",")}\n${rows.join("\n")}`, "text/csv;charset=utf-8");
      });
    });
  }

  loadSessions().then((items) => { sessions = items; render(); });
  window.addEventListener("ai4math:session-saved", (event) => {
    sessions = [event.detail, ...sessions.filter((item) => item.id !== event.detail.id)];
    render();
  });
  window.addEventListener("ai4math:progress", render);
}

if (!document.body.hasAttribute("data-no-timer")) mountTimer();
mountLogDashboard();
