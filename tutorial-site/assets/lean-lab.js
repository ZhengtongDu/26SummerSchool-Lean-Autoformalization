const lab = document.querySelector("[data-lean-lab]");

if (lab) {
  const exampleSelect = lab.querySelector("[data-lab-example]");
  const editor = lab.querySelector("[data-lean-editor]");
  const lines = lab.querySelector("[data-editor-lines]");
  const stdin = lab.querySelector("[data-lab-stdin]");
  const compilerState = lab.querySelector("[data-compiler-state]");
  const compilerLabel = lab.querySelector("[data-compiler-label]");
  const checkButton = lab.querySelector("[data-lab-check]");
  const runButton = lab.querySelector("[data-lab-run]");
  const resetButton = lab.querySelector("[data-lab-reset]");
  const output = lab.querySelector("[data-lab-output]");
  const outputTitle = lab.querySelector("[data-output-title]");
  const outputDuration = lab.querySelector("[data-output-duration]");
  const jumpError = lab.querySelector("[data-jump-error]");
  const editorState = lab.querySelector("[data-editor-state]");
  const cursorPosition = lab.querySelector("[data-cursor-position]");
  const sourceSize = lab.querySelector("[data-source-size]");
  const moduleLink = lab.querySelector("[data-module-link]");
  const moduleByExample = {
    "number-guessing": "Chapter0/NumberGuessing.lean",
    "monads-do": "Chapter0/MonadsAndDo.lean",
    "lists-fold": "Chapter0/ListsAndFold.lean",
    comprehension: "Chapter0/Comprehension.lean",
    "lawful-monad": "Chapter0/LawfulMonad.lean",
    "proofs-vec": "Chapter0/ProofsAndVec.lean",
    "state-identity": "Chapter0/StateAndIdentity.lean",
    "lean-loop": "Chapter0/TutorialModules.lean",
    "terms-types": "Chapter0/TutorialModules.lean",
    propositions: "Chapter0/TutorialModules.lean",
    "equality-rewriting": "Chapter0/TutorialModules.lean",
    "inductive-data": "Chapter0/TutorialModules.lean",
    "classes-instances": "Chapter0/TutorialModules.lean",
    "typed-invariants": "Chapter0/TutorialModules.lean",
    "functional-effects": "Chapter0/TutorialModules.lean",
    "mathlib-api": "Chapter0/TutorialModules.lean",
    "syntax-objects": "Chapter0/TutorialModules.lean",
    elaboration: "Chapter0/TutorialModules.lean",
    "meta-services": "Chapter0/TutorialModules.lean",
    "tactic-state": "Chapter0/TutorialModules.lean",
    "error-triage": "Chapter0/TutorialModules.lean",
    "research-workflow": "Chapter0/TutorialModules.lean",
  };
  let examples = [];
  let current = null;
  let pristineCode = "";
  let firstDiagnostic = null;
  let available = false;

  function draftKey(id) {
    return `ai4math:lean-lab:draft:${id}`;
  }

  function stdinKey(id) {
    return `ai4math:lean-lab:stdin:${id}`;
  }

  function setCompilerState(state, label) {
    compilerState.dataset.state = state;
    compilerLabel.textContent = label;
  }

  function updateEditorMetrics() {
    const lineCount = editor.value.split("\n").length;
    lines.textContent = Array.from({ length: lineCount }, (_, index) => index + 1).join("\n");
    sourceSize.textContent = `${editor.value.length} chars`;
    const beforeCursor = editor.value.slice(0, editor.selectionStart);
    const parts = beforeCursor.split("\n");
    cursorPosition.textContent = `Ln ${parts.length}, Col ${parts.at(-1).length + 1}`;
    if (current) {
      const changed = editor.value !== pristineCode;
      editorState.textContent = changed ? "本地草稿" : "示例源码";
      localStorage.setItem(draftKey(current.id), editor.value);
    }
  }

  function syncEditorScroll() {
    lines.scrollTop = editor.scrollTop;
  }

  function setBusy(busy, mode = "") {
    checkButton.disabled = busy || !available;
    runButton.disabled = busy || !available;
    resetButton.disabled = busy || !current;
    exampleSelect.disabled = busy;
    if (busy) {
      outputTitle.textContent = mode === "run" ? "正在运行" : "正在检查";
      output.textContent = "Lean 正在处理当前源码...";
      output.parentElement.dataset.state = "running";
      outputDuration.textContent = "-- ms";
    }
  }

  function moveCursorTo(line, column) {
    const rows = editor.value.split("\n");
    const offset = rows.slice(0, Math.max(0, line - 1)).reduce((sum, row) => sum + row.length + 1, 0)
      + Math.max(0, column - 1);
    editor.focus();
    editor.setSelectionRange(offset, offset);
    updateEditorMetrics();
    const lineHeight = Number.parseFloat(getComputedStyle(editor).lineHeight) || 22;
    editor.scrollTop = Math.max(0, (line - 4) * lineHeight);
    syncEditorScroll();
  }

  function renderResult(result) {
    const combined = [result.stdout, result.stderr].filter(Boolean).join(result.stdout && result.stderr ? "\n" : "");
    output.parentElement.dataset.state = result.ok ? "success" : "error";
    outputTitle.textContent = result.ok
      ? (result.mode === "run" ? "运行完成" : "检查通过")
      : (result.timedOut ? "运行超时" : "Lean 返回错误");
    output.textContent = combined.trim() || (result.ok ? "编译通过。Lean 没有返回诊断信息。" : "Lean 未返回可显示的诊断。");
    outputDuration.textContent = `${result.durationMs ?? 0} ms`;
    const match = combined.match(/Main\.lean:(\d+):(\d+)/);
    firstDiagnostic = match ? { line: Number(match[1]), column: Number(match[2]) } : null;
    jumpError.hidden = !firstDiagnostic;
  }

  async function compile(mode) {
    if (!available) return;
    setBusy(true, mode);
    try {
      const response = await fetch("/api/lean/run", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ code: editor.value, stdin: stdin.value, mode }),
      });
      const result = await response.json();
      if (!response.ok) throw new Error(result.error || `HTTP ${response.status}`);
      renderResult(result);
    } catch (error) {
      output.parentElement.dataset.state = "error";
      outputTitle.textContent = "无法连接编译器";
      output.textContent = `${error.message}\n\n请通过 serve.py 打开本站，而不是直接双击 HTML。`;
      outputDuration.textContent = "-- ms";
    } finally {
      setBusy(false);
    }
  }

  async function loadExample(id) {
    const next = examples.find((example) => example.id === id) || examples[0];
    if (!next) return;
    current = next;
    exampleSelect.value = next.id;
    const response = await fetch(`lean-playground/${next.file}`, { cache: "no-store" });
    pristineCode = await response.text();
    editor.value = localStorage.getItem(draftKey(next.id)) ?? pristineCode;
    stdin.value = localStorage.getItem(stdinKey(next.id)) ?? next.stdin ?? "";
    moduleLink.href = `lean-playground/${moduleByExample[next.id]}`;
    output.parentElement.dataset.state = "idle";
    outputTitle.textContent = "等待编译";
    output.textContent = next.mode === "run"
      ? "此示例带有 main，可以直接运行。"
      : "此示例用于类型检查；也可以添加 main 后运行。";
    outputDuration.textContent = "-- ms";
    jumpError.hidden = true;
    updateEditorMetrics();
    history.replaceState(null, "", `?example=${encodeURIComponent(next.id)}`);
  }

  async function initialize() {
    try {
      const [statusResponse, examplesResponse] = await Promise.all([
        fetch("/api/lean/status", { cache: "no-store" }),
        fetch("lean-playground/examples.json", { cache: "no-store" }),
      ]);
      const status = await statusResponse.json();
      examples = await examplesResponse.json();
      available = Boolean(status.available);
      setCompilerState(available ? "ready" : "error", available ? status.version.split(",")[0] : status.error);
      exampleSelect.innerHTML = examples.map((example) => `<option value="${example.id}">${example.title}</option>`).join("");
      const requested = new URLSearchParams(location.search).get("example");
      await loadExample(requested);
    } catch (error) {
      setCompilerState("error", "本地 Lean 服务未连接");
      output.parentElement.dataset.state = "error";
      outputTitle.textContent = "无法载入实验室";
      output.textContent = `${error.message}\n\n请运行 python3 serve.py --port 8787。`;
    } finally {
      setBusy(false);
    }
  }

  editor.addEventListener("input", updateEditorMetrics);
  editor.addEventListener("click", updateEditorMetrics);
  editor.addEventListener("keyup", updateEditorMetrics);
  editor.addEventListener("scroll", syncEditorScroll);
  editor.addEventListener("keydown", (event) => {
    if (event.key !== "Tab") return;
    event.preventDefault();
    const start = editor.selectionStart;
    editor.setRangeText("  ", start, editor.selectionEnd, "end");
    updateEditorMetrics();
  });
  stdin.addEventListener("input", () => {
    if (current) localStorage.setItem(stdinKey(current.id), stdin.value);
  });
  exampleSelect.addEventListener("change", () => loadExample(exampleSelect.value));
  checkButton.addEventListener("click", () => compile("check"));
  runButton.addEventListener("click", () => compile("run"));
  resetButton.addEventListener("click", () => {
    if (!current) return;
    localStorage.removeItem(draftKey(current.id));
    editor.value = pristineCode;
    stdin.value = current.stdin || "";
    localStorage.setItem(stdinKey(current.id), stdin.value);
    updateEditorMetrics();
    editor.focus();
  });
  jumpError.addEventListener("click", () => {
    if (firstDiagnostic) moveCursorTo(firstDiagnostic.line, firstDiagnostic.column);
  });

  setBusy(true);
  initialize();
}
