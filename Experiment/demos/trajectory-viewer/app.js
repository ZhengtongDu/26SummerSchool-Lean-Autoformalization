(() => {
  const events = Array.isArray(window.TRAJECTORY_DATA) ? window.TRAJECTORY_DATA : [];
  const conditionSelect = document.querySelector('#condition');
  const taskList = document.querySelector('#task-list');
  const timeline = document.querySelector('#timeline');
  const detail = document.querySelector('#event-detail');
  const taskTitle = document.querySelector('#task-title');
  const taskResult = document.querySelector('#task-result');
  const eventKind = document.querySelector('#event-kind');
  const status = document.querySelector('#run-status');
  let selectedTask = 'T01';

  const tasks = [...new Set(events.map((event) => event.task_id))].sort();
  status.textContent = `${tasks.length} tasks · ${events.length} events`;

  function conditionEvents() {
    return events.filter((event) => event.condition === conditionSelect.value);
  }

  function summarize(event) {
    if (event.kind === 'compile') {
      const obs = event.payload.observation;
      return obs.success ? 'Lean accepted' : obs.primary_category;
    }
    if (event.kind === 'generate') return event.payload.candidate_hash.slice(0, 16);
    if (event.kind === 'repair') return event.payload.reason;
    return event.payload.reason;
  }

  function renderTasks() {
    taskList.replaceChildren(...tasks.map((task) => {
      const button = document.createElement('button');
      button.className = `task-button${task === selectedTask ? ' active' : ''}`;
      button.textContent = task;
      button.addEventListener('click', () => { selectedTask = task; render(); });
      return button;
    }));
  }

  function selectEvent(event, element) {
    document.querySelectorAll('.event').forEach((node) => node.classList.remove('active'));
    element.classList.add('active');
    eventKind.textContent = `${event.kind} · round ${event.round}`;
    detail.textContent = JSON.stringify(event.payload, null, 2);
  }

  function renderTimeline() {
    const selected = conditionEvents().filter((event) => event.task_id === selectedTask);
    taskTitle.textContent = `${selectedTask} · ${conditionSelect.value}`;
    const stop = selected.findLast((event) => event.kind === 'stop');
    taskResult.textContent = stop?.payload?.result?.semantic_cell ?? '-';
    const nodes = selected.map((event) => {
      const item = document.createElement('li');
      const observation = event.payload.observation;
      const state = observation ? (observation.success ? ' success' : ' error') : '';
      item.className = `event${state}`;
      item.dataset.round = String(event.round);
      const title = document.createElement('strong');
      title.textContent = event.kind;
      const summary = document.createElement('small');
      summary.textContent = summarize(event);
      item.append(title, summary);
      item.addEventListener('click', () => selectEvent(event, item));
      return item;
    });
    timeline.replaceChildren(...nodes);
    if (nodes.length) nodes[0].click();
  }

  function render() { renderTasks(); renderTimeline(); }
  conditionSelect.addEventListener('change', render);
  render();
})();
