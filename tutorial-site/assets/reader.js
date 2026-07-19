const NOTES_STORAGE = "ai4math:chapter0-notes:v1";

const LEAN_GLOSSARY = {
  inductive: ["Lean 关键字", "inductive Name ... where", "定义归纳类型；该类型的值只能由列出的构造器生成。"],
  where: ["Lean 关键字", "... where", "开始声明结构字段、归纳构造器或一组局部定义。"],
  def: ["Lean 关键字", "def name : Type := value", "定义一个可计算的常量或函数。"],
  match: ["Lean 关键字", "match value with ...", "按构造器分析一个值；Lean 会检查分支是否覆盖完整。"],
  with: ["Lean 关键字", "match value with", "连接被分析的值与模式匹配分支。"],
  do: ["Lean 语法", "do ...", "顺序书写 monadic computation；核心绑定步骤会展开为 bind。"],
  let: ["Lean 关键字", "let x := value", "引入局部名字；带左箭头时从 monadic action 绑定结果。"],
  fun: ["Lean 关键字", "fun x => body", "构造匿名函数，也就是 lambda abstraction。"],
  by: ["Lean 关键字", "term := by ...", "进入 tactic mode，由 tactic 逐步构造目标类型的项。"],
  intro: ["Tactic", "intro x", "当目标是函数或蕴含时，引入参数并把它加入局部上下文。"],
  constructor: ["Tactic", "constructor", "使用目标类型的构造器，并为每个构造器参数建立子目标。"],
  exact: ["Tactic", "exact term", "提供一个类型与当前目标匹配的项并关闭目标。"],
  pure: ["Monad 操作", "pure : a → m a", "把普通值放进 monadic context，不额外引入效果。"],
  bind: ["Monad 操作", "bind : m a → (a → m b) → m b", "运行第一步，并把成功结果交给依赖它的后续计算。"],
  map: ["Functor 操作", "map : (a → b) → m a → m b", "把普通函数提升到 context 内部，不改变 context 的形状。"],
  join: ["Monad 操作", "join : m (m a) → m a", "把两层相同的 monadic context 压成一层。"],
  id: ["标准函数", "id : a → a", "恒等函数，原样返回输入。"],
  compare: ["标准函数", "compare : Nat → Nat → Ordering", "比较两个自然数并返回 lt、eq 或 gt。"],
  Option: ["归纳类型", "Option a", "表示可能缺失的值：none 或 some value。"],
  Result: ["结果类型", "Result error value", "表示成功值或带类型的失败原因；本教程用它解释错误传播。"],
  IO: ["效果类型", "IO a", "描述与外部世界交互、最终产生 a 的计算。"],
  Unit: ["基础类型", "Unit", "只有一个值 ()；用于表示成功但没有额外结果。"],
  Nat: ["基础类型", "Nat", "自然数类型；构造上由 zero 和 succ 生成。"],
  Int: ["基础类型", "Int", "整数类型。"],
  List: ["归纳类型", "List a", "同类型元素组成的有限列表，由 nil 与 cons 构造。"],
  Vec: ["索引归纳族", "Vec a n : Type", "长度 n 出现在类型索引中的向量；长度不变量由类型检查器维护。"],
  StateM: ["Monad", "StateM state value", "显式传递 state 并产生 value 的状态计算。"],
  foldl: ["列表操作", "List.foldl : (acc → a → acc) → acc → List a → acc", "从左到右更新 accumulator。"],
  reverseWithFold: ["本页定义", "reverseWithFold : List a → List a", "把每个元素 cons 到 accumulator 前端，因此结果顺序反转。"],
  swapPair: ["本页定义", "swapPair : Int × Int → Int × Int", "交换整数对的两个分量；函数体由 tactic 构造。"],
  judge: ["本页定义", "judge : Nat → Nat → Result GuessError Unit", "比较猜测与秘密数字，成功时返回 Unit，失败时返回具体原因。"],
  GuessError: ["归纳类型", "GuessError : Type", "枚举猜数游戏中的可预期失败。"],
  "parseNat?": ["解析函数", "parseNat? : String → Option Nat", "把字符串解析为自然数；无法解析时返回 none。"],
  safeDiv: ["部分函数", "safeDiv : Nat → Nat → Option Nat", "执行自然数除法，并用 Option 拒绝除数为零。"],
  "#guard": ["编译期命令", "#guard condition", "在编译时求值并检查条件；为 false 时构建失败，但它不是一般命题证明。"],
  ".lt": ["Ordering 构造器", "Ordering.lt", "表示左侧值小于右侧值。"],
  ".eq": ["Ordering 构造器", "Ordering.eq", "表示两个值相等。"],
  ".gt": ["Ordering 构造器", "Ordering.gt", "表示左侧值大于右侧值。"],
  ".error": ["Result 构造器", "Result.error : error → Result error value", "构造失败结果并保留错误值。"],
  ".ok": ["Result 构造器", "Result.ok : value → Result error value", "构造成功结果。"],
  "::": ["List 构造器记号", "a → List a → List a", "把一个元素放到列表头部。"],
  "←": ["do-notation 绑定", "let x ← action", "运行 monadic action，并在后续计算中把结果命名为 x。"],
  "→": ["函数类型", "a → b", "从 a 到 b 的函数类型；箭头向右结合。"],
  ":=": ["定义符号", "name := value", "把右侧 term 指定为左侧声明的定义。"],
  "=>": ["分支/函数符号", "pattern => body", "连接模式或函数参数与其结果表达式。"],
  ">>=": ["bind 中缀记号", "action >>= continuation", "把 monadic action 的结果交给 continuation。"],
};

const LEAN_LOCALS = {
  "guessing-game": {
    secret: ["局部变量", "secret : Nat", "游戏预先选定的秘密数字。"],
    guess: ["局部变量", "guess : Nat", "已经成功解析、等待比较的玩家猜测。"],
    notANumber: ["GuessError 构造器", "GuessError.notANumber", "输入无法解析为自然数。"],
    tooSmall: ["GuessError 构造器", "GuessError.tooSmall", "猜测小于秘密数字。"],
    tooLarge: ["GuessError 构造器", "GuessError.tooLarge", "猜测大于秘密数字。"],
  },
  "monad-ops": {
    x: ["局部变量", "x : m a", "第一个带 context 的计算。"],
    k: ["Continuation", "k : a → m b", "接收前一步结果并描述后续计算。"],
    f: ["局部函数", "f : a → b", "不额外引入 monadic effect 的普通函数。"],
  },
  "do-notation": {
    s: ["局部变量", "s : String", "第一个等待解析的输入字符串。"],
    t: ["局部变量", "t : String", "第二个等待解析的输入字符串。"],
    x: ["局部变量", "x : Nat", "第一次解析成功后绑定的自然数。"],
    y: ["局部变量", "y : Nat", "第二次解析成功后绑定的自然数。"],
  },
  "lists-fold": {
    xs: ["局部变量", "xs : List a", "等待左折叠的输入列表。"],
    acc: ["Accumulator", "acc : List a", "已经处理部分的累计状态。"],
    a: ["隐式类型变量", "a : Type", "列表元素的任意类型。"],
  },
  "props-types": {
    p: ["局部变量", "p : Int × Int", "输入整数对；p.1 与 p.2 是两个投影。"],
  },
  "list-theorems": {
    a: ["类型参数", "a : Type", "向量元素的类型。"],
    n: ["索引变量", "n : Nat", "编码在 Vec 类型中的长度。"],
    nil: ["Vec 构造器", "Vec.nil : Vec a 0", "长度为零的向量。"],
    cons: ["Vec 构造器", "Vec.cons : a → Vec a n → Vec a (n + 1)", "在向量头部增加元素，并在类型中增加长度。"],
  },
};

function leanTokenInfo(token, sectionId) {
  if (LEAN_LOCALS[sectionId]?.[token]) return LEAN_LOCALS[sectionId][token];
  if (LEAN_GLOSSARY[token]) return LEAN_GLOSSARY[token];
  if (/^[A-Z][A-Za-z0-9_']*$/.test(token)) {
    return ["类型或构造器", token, "这个大写标识符通常命名类型、namespace 或数据构造器；具体类型由当前声明决定。"];
  }
  if (/^[a-z][A-Za-z0-9_?']*$/.test(token)) {
    return ["局部标识符", token, "由参数、let 绑定或附近定义引入；将鼠标移到所在声明可结合上下文读取其类型。"];
  }
  return null;
}

function mountLeanInspector() {
  const codeNodes = [...document.querySelectorAll(".reader-content code")];
  if (!codeNodes.length) return;

  const inspector = document.createElement("aside");
  inspector.className = "lean-inspector";
  inspector.id = "lean-code-inspector";
  inspector.setAttribute("role", "tooltip");
  inspector.hidden = true;
  inspector.innerHTML = `
    <span class="lean-inspector-kind"></span>
    <strong class="lean-inspector-token"></strong>
    <code class="lean-inspector-signature"></code>
    <p class="lean-inspector-copy"></p>
  `;
  document.body.append(inspector);
  const kindNode = inspector.querySelector(".lean-inspector-kind");
  const tokenNode = inspector.querySelector(".lean-inspector-token");
  const signatureNode = inspector.querySelector(".lean-inspector-signature");
  const copyNode = inspector.querySelector(".lean-inspector-copy");
  let pinnedToken = null;

  function positionInspector(target) {
    const targetBox = target.getBoundingClientRect();
    const inspectorBox = inspector.getBoundingClientRect();
    const margin = 10;
    const left = Math.max(margin, Math.min(targetBox.left, innerWidth - inspectorBox.width - margin));
    const below = targetBox.bottom + 8;
    const top = below + inspectorBox.height <= innerHeight - margin
      ? below
      : Math.max(margin, targetBox.top - inspectorBox.height - 8);
    inspector.style.left = `${left}px`;
    inspector.style.top = `${top}px`;
  }

  function showInspector(target, pin = false) {
    const info = JSON.parse(target.dataset.leanInfo);
    kindNode.textContent = info[0];
    tokenNode.textContent = target.textContent;
    signatureNode.textContent = info[1];
    copyNode.textContent = info[2];
    inspector.hidden = false;
    if (pin) pinnedToken = target;
    requestAnimationFrame(() => positionInspector(target));
  }

  function hideInspector(target) {
    if (pinnedToken && pinnedToken === target) return;
    inspector.hidden = true;
  }

  const tokenPattern = /(--[^\n]*|"(?:\\.|[^"\\])*"|#(?:guard|check|eval)|\.[A-Za-z][A-Za-z0-9_?']*|[A-Za-z][A-Za-z0-9_?']*|>>=|::|:=|=>|→|←)/g;
  codeNodes.forEach((code) => {
    const sectionId = code.closest("[data-note-section]")?.dataset.noteSection || "";
    const source = code.textContent;
    const fragment = document.createDocumentFragment();
    let cursor = 0;
    source.replace(tokenPattern, (token, _capture, offset) => {
      fragment.append(document.createTextNode(source.slice(cursor, offset)));
      cursor = offset + token.length;
      if (token.startsWith("--") || token.startsWith("\"")) {
        fragment.append(document.createTextNode(token));
        return token;
      }
      const info = leanTokenInfo(token, sectionId);
      if (!info) {
        fragment.append(document.createTextNode(token));
        return token;
      }
      const span = document.createElement("span");
      span.className = `lean-hover lean-${info[0].includes("关键字") || info[0].includes("语法") ? "keyword" : info[0].includes("局部") || info[0].includes("变量") || info[0].includes("Accumulator") ? "local" : "symbol"}`;
      span.textContent = token;
      span.tabIndex = 0;
      span.dataset.leanInfo = JSON.stringify(info);
      span.setAttribute("aria-describedby", inspector.id);
      span.addEventListener("mouseenter", () => showInspector(span));
      span.addEventListener("mouseleave", () => hideInspector(span));
      span.addEventListener("focus", () => showInspector(span));
      span.addEventListener("blur", () => hideInspector(span));
      span.addEventListener("click", (event) => {
        event.stopPropagation();
        if (pinnedToken === span) {
          pinnedToken = null;
          inspector.hidden = true;
        } else {
          pinnedToken = span;
          showInspector(span, true);
        }
      });
      fragment.append(span);
      return token;
    });
    fragment.append(document.createTextNode(source.slice(cursor)));
    code.replaceChildren(fragment);
  });

  document.addEventListener("click", () => {
    pinnedToken = null;
    inspector.hidden = true;
  });
  addEventListener("scroll", () => {
    if (pinnedToken) positionInspector(pinnedToken);
    else inspector.hidden = true;
  }, { passive: true });
  addEventListener("resize", () => {
    if (pinnedToken) positionInspector(pinnedToken);
  });
}

const notePanel = document.querySelector("[data-notes-panel]");

if (notePanel) {
  const sectionMeta = [...document.querySelectorAll("[data-note-section]")].map((section) => ({
    id: section.dataset.noteSection,
    title: section.dataset.noteTitle,
    element: section,
  }));
  const titleById = new Map(sectionMeta.map((section) => [section.id, section.title]));
  const select = notePanel.querySelector("[data-note-select]");
  const textarea = notePanel.querySelector("[data-note-text]");
  const question = notePanel.querySelector("[data-note-question]");
  const stateLabel = notePanel.querySelector("[data-notes-state]");
  const copyButton = notePanel.querySelector("[data-notes-copy]");
  const downloadButton = notePanel.querySelector("[data-notes-download]");
  let saveTimer = null;
  let currentSection = select.value;
  let notes = loadLocalNotes();

  function emptyNotes() {
    return { version: 1, updatedAt: null, sections: {} };
  }

  function normalizeNotes(value) {
    const normalized = emptyNotes();
    if (!value || typeof value !== "object") return normalized;
    normalized.updatedAt = typeof value.updatedAt === "string" ? value.updatedAt : null;
    if (!value.sections || typeof value.sections !== "object") return normalized;
    sectionMeta.forEach(({ id }) => {
      const entry = value.sections[id];
      if (!entry || typeof entry !== "object") return;
      normalized.sections[id] = {
        text: typeof entry.text === "string" ? entry.text : "",
        question: Boolean(entry.question),
      };
    });
    return normalized;
  }

  function loadLocalNotes() {
    try {
      return normalizeNotes(JSON.parse(localStorage.getItem(NOTES_STORAGE)));
    } catch {
      return emptyNotes();
    }
  }

  function setState(message, className = "") {
    stateLabel.textContent = message;
    stateLabel.className = `notes-state ${className}`.trim();
  }

  function entryFor(id) {
    return notes.sections[id] || { text: "", question: false };
  }

  function paintEditor(id) {
    currentSection = id;
    select.value = id;
    const entry = entryFor(id);
    textarea.value = entry.text;
    question.checked = entry.question;
  }

  function updateCurrentEntry() {
    notes.sections[currentSection] = {
      text: textarea.value,
      question: question.checked,
    };
    notes.updatedAt = new Date().toISOString();
    localStorage.setItem(NOTES_STORAGE, JSON.stringify(notes));
    setState("本地已保存", "is-dirty");
    clearTimeout(saveTimer);
    saveTimer = setTimeout(saveToServer, 700);
  }

  async function saveToServer() {
    if (!location.protocol.startsWith("http")) {
      setState("浏览器已保存", "is-saved");
      return;
    }
    try {
      const response = await fetch("/api/chapter-notes", {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(notes),
      });
      if (!response.ok) throw new Error("save failed");
      setState("已同步到 Markdown", "is-saved");
    } catch {
      setState("仅保存在浏览器", "is-dirty");
    }
  }

  async function loadServerNotes() {
    if (!location.protocol.startsWith("http")) {
      paintEditor(currentSection);
      setState("浏览器已保存", "is-saved");
      return;
    }
    try {
      const response = await fetch("/api/chapter-notes", { cache: "no-store" });
      if (!response.ok) throw new Error("load failed");
      const serverNotes = normalizeNotes(await response.json());
      const localTime = notes.updatedAt ? Date.parse(notes.updatedAt) : 0;
      const serverTime = serverNotes.updatedAt ? Date.parse(serverNotes.updatedAt) : 0;
      if (serverTime > localTime) {
        notes = serverNotes;
        localStorage.setItem(NOTES_STORAGE, JSON.stringify(notes));
      } else if (localTime > serverTime) {
        saveToServer();
      }
      paintEditor(currentSection);
      setState("已同步到 Markdown", "is-saved");
    } catch {
      paintEditor(currentSection);
      setState("仅保存在浏览器", "is-dirty");
    }
  }

  function notesMarkdown() {
    const updated = notes.updatedAt ? new Date(notes.updatedAt).toLocaleString("zh-CN", { hour12: false }) : "尚未记录";
    const questionSections = sectionMeta.filter(({ id }) => entryFor(id).question);
    const body = sectionMeta.map(({ id, title }) => {
      const entry = entryFor(id);
      const marker = entry.question ? "\n> [!question] 待答疑\n" : "";
      return `## ${title}\n${marker}\n${entry.text.trim() || "_暂无笔记_"}`;
    }).join("\n\n");
    const questions = questionSections.length
      ? questionSections.map(({ title }) => `- ${title}`).join("\n")
      : "- 暂无";
    return `# Chapter 0 · Functional Programming in Lean 学习笔记\n\n- 来源：https://initial-algebra.net/zju-26-07/0-functional-programming/\n- 最近更新：${updated}\n\n## 待答疑索引\n\n${questions}\n\n${body}\n`;
  }

  function downloadMarkdown() {
    const blob = new Blob([notesMarkdown()], { type: "text/markdown;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const anchor = document.createElement("a");
    anchor.href = url;
    anchor.download = "chapter0-functional-programming-notes.md";
    document.body.append(anchor);
    anchor.click();
    anchor.remove();
    URL.revokeObjectURL(url);
    setState("已导出 Markdown", "is-saved");
  }

  async function copyMarkdown() {
    try {
      await navigator.clipboard.writeText(notesMarkdown());
      setState("已复制，可直接发给 Codex", "is-saved");
    } catch {
      setState("复制失败，请使用导出", "is-dirty");
    }
  }

  function activateSection(id, focus = false) {
    if (!titleById.has(id) || id === currentSection) {
      if (focus) textarea.focus();
      return;
    }
    paintEditor(id);
    if (focus) textarea.focus();
  }

  select.addEventListener("change", () => activateSection(select.value));
  textarea.addEventListener("input", updateCurrentEntry);
  question.addEventListener("change", updateCurrentEntry);
  copyButton.addEventListener("click", copyMarkdown);
  downloadButton.addEventListener("click", downloadMarkdown);
  document.querySelectorAll("[data-open-notes]").forEach((button) => {
    button.addEventListener("click", () => {
      activateSection(button.dataset.openNotes, true);
      if (matchMedia("(max-width: 900px)").matches) notePanel.scrollIntoView({ behavior: "smooth", block: "start" });
    });
  });

  const tocLinks = new Map([...document.querySelectorAll(".reader-toc a")].map((link) => [link.hash.slice(1), link]));
  const observer = new IntersectionObserver((entries) => {
    const visible = entries
      .filter((entry) => entry.isIntersecting)
      .sort((a, b) => Math.abs(a.boundingClientRect.top) - Math.abs(b.boundingClientRect.top))[0];
    if (!visible) return;
    const id = visible.target.dataset.noteSection;
    tocLinks.forEach((link) => link.classList.toggle("is-current", link.hash === `#${visible.target.id}`));
    if (document.activeElement !== textarea && document.activeElement !== select) activateSection(id);
  }, { rootMargin: "-18% 0px -62% 0px", threshold: 0 });

  sectionMeta.forEach(({ element }) => observer.observe(element));
  paintEditor(currentSection);
  loadServerNotes();
}

mountLeanInspector();
