const COMMAND_POLL_MS = 150;

const COMMANDS = {
  next: () => Reveal.next(),
  prev: () => Reveal.prev(),
  first: () => Reveal.slide(0),
  black: () => Reveal.togglePause(),
};

function servedByPresenter() {
  return location.protocol.startsWith('http');
}

function titleOf(slide) {
  const heading = slide && slide.querySelector('h1, h2, .statement');
  if (!heading) return '';
  const visibleText = heading.cloneNode(true);
  visibleText.querySelectorAll('small, .katex-mathml').forEach((hidden) => hidden.remove());
  return visibleText.textContent.trim();
}

function talkLength(slides) {
  // the talk ends at "Obrigado"; after it come the extras and the slides kept for questions
  const end = slides.findIndex((slide) => titleOf(slide).startsWith('Obrigado'));
  return end < 0 ? slides.length : end + 1;
}

function stepsOf(slide) {
  // the click-steps of a slide: fragments sharing a data-fragment-index appear together
  const all = [...slide.querySelectorAll('.fragment')];
  const steps = new Set(all.map((fragment) => fragment.dataset.fragmentIndex));
  const shown = new Set(all.filter((fragment) => fragment.classList.contains('visible'))
    .map((fragment) => fragment.dataset.fragmentIndex));
  return { steps: steps.size, shown: shown.size };
}

function slideState() {
  const slides = Reveal.getSlides();
  const current = Reveal.getCurrentSlide();
  const index = slides.indexOf(current);
  const part = partOfSlide(slides, index);
  const indices = Reveal.getIndices();
  return {
    number: index + 1,
    total: slides.length,
    talkTotal: talkLength(slides),
    indexh: indices.h,
    indexv: indices.v || 0,
    indexf: indices.f === undefined ? -1 : indices.f,
    title: titleOf(current),
    next: titleOf(slides[index + 1]),
    stepsLeftHere: Reveal.availableFragments().next,
    ...stepsOf(current),
    notes: Reveal.getSlideNotes(current) || '',
    paused: Reveal.isPaused(),
    part,
    parts: PARTS.length,
    partName: part ? PARTS[part - 1] : 'Abertura',
    plannedStartMinute: part ? plannedEndMinute(part - 1) : 0,
    plannedEndMinute: plannedEndMinute(part),
    classMinutes: plannedEndMinute(PART_MINUTES.length - 1),
  };
}

function publishState() {
  fetch('/estado', { method: 'POST', body: JSON.stringify(slideState()) }).catch(() => {});
}

async function runWaitingCommands() {
  try {
    const waiting = await (await fetch('/comandos')).json();
    waiting.forEach((name) => COMMANDS[name] && COMMANDS[name]());
  } catch (error) {}
}

function followThePhone() {
  if (!servedByPresenter() || document.documentElement.classList.contains('mirror')) return;
  ['slidechanged', 'fragmentshown', 'fragmenthidden', 'paused', 'resumed'].forEach((event) => Reveal.on(event, publishState));
  publishState();
  // the math is drawn just after reveal is ready: send the titles again once it is
  setTimeout(publishState, 1500);
  setInterval(runWaitingCommands, COMMAND_POLL_MS);
}
