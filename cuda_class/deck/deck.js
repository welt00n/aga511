const PARTS = [
  'Introdução',
  'A estrela',
  'O código sequencial',
  'O código em CUDA',
  'As análises',
  'Conclusão',
];

// Minutes planned per part (the opening, then parts 1 to 6); the 30-minute aula.html sets its own plan
// (corte_30.txt, through build_deck.py), aula_completa.html uses this one.
const PART_MINUTES = window.PART_MINUTES_PLAN || [1, 2, 14, 10, 11, 12, 4];

const ERAS = ['1999', '2001–2006', '2006–2007', '2008–2010', '2012–2017', 'hoje'];

function agendaList(current) {
  const list = document.createElement('ol');
  list.className = 'agenda';
  PARTS.forEach((name, index) => {
    const item = document.createElement('li');
    item.innerHTML = `<b>${index + 1}</b>${name}`;
    if (index + 1 === current) item.className = 'current';
    list.appendChild(item);
  });
  return list;
}

function fillDivider(section) {
  const part = Number(section.dataset.part);
  const number = document.createElement('div');
  number.className = 'part-number';
  number.textContent = `Parte ${part} de ${PARTS.length}`;
  const title = document.createElement('h2');
  title.textContent = PARTS[part - 1];
  section.prepend(title);
  section.prepend(number);
  section.appendChild(agendaList(part));
}

function fillEraStrip(strip) {
  const current = Number(strip.dataset.era);
  ERAS.forEach((name, index) => {
    const era = document.createElement('span');
    era.textContent = name;
    if (index + 1 === current) era.className = 'current';
    strip.appendChild(era);
  });
}

const SVG = 'http://www.w3.org/2000/svg';
const SLOT = { x: 250, width: 11, step: 13, height: 36, quarterGap: 16 };
const QUARTERS = 4;
const SLOT_COLORS = { resident: '#2a78d6', none: '#e4e3df' };

const OCCUPANCY_ROWS = [
  { id: 'occupancy-fp64', y: 20, maximum: 48, resident: 24, text: '16 384 ÷ 2 560 = 6 por quarto → 4 × 6 = 24 de 48 → ocupação 0,50' },
  { id: 'occupancy-fp32', y: 120, maximum: 48, resident: 28, text: '16 384 ÷ 2 304 = 7 por quarto → 4 × 7 = 28 de 48 → 0,58' },
  { id: 'occupancy-a30', y: 220, maximum: 64, resident: 16, text: '16 384 ÷ 3 328 = 4 por quarto → 4 × 4 = 16 de 64 → 0,25' },
];

function svgElement(name, attributes) {
  const element = document.createElementNS(SVG, name);
  Object.entries(attributes).forEach(([key, value]) => element.setAttribute(key, value));
  return element;
}

function drawWarpSlots(row) {
  const group = document.getElementById(row.id);
  if (!group) return;
  const perQuarter = row.maximum / QUARTERS;
  for (let index = 0; index < row.maximum; index++) {
    const quarter = Math.floor(index / perQuarter);
    const resident = index % perQuarter < row.resident / QUARTERS;
    group.appendChild(svgElement('rect', {
      x: SLOT.x + index * SLOT.step + quarter * SLOT.quarterGap, y: row.y, width: SLOT.width, height: SLOT.height,
      fill: SLOT_COLORS[resident ? 'resident' : 'none'],
    }));
  }
  const label = svgElement('text', { x: SLOT.x, y: row.y + 58, class: 'small' });
  label.textContent = row.text;
  group.appendChild(label);
}

const SM_GRID = { id: 'sm-grid', sms: 36, allowed: 12, threads: 1024, columns: 6, width: 112, height: 64, step_x: 122, step_y: 76 };

function smTile(group, sm) {
  const x = 10 + (sm % SM_GRID.columns) * SM_GRID.step_x;
  const y = 10 + Math.floor(sm / SM_GRID.columns) * SM_GRID.step_y;
  const works = sm < SM_GRID.allowed;
  group.appendChild(svgElement('rect', {
    x, y, width: SM_GRID.width, height: SM_GRID.height, rx: 4, class: works ? 'device' : 'gray',
  }));
  const name = svgElement('text', { x: x + 10, y: y + 26, class: 'small bold' });
  name.textContent = `SM ${sm}`;
  const what = svgElement('text', { x: x + 10, y: y + 50, class: works ? 'tiny' : 'tiny muted' });
  what.textContent = works ? `${SM_GRID.threads} threads` : 'volta na hora';
  group.appendChild(name);
  group.appendChild(what);
}

function drawSmGrid() {
  const svg = document.getElementById(SM_GRID.id);
  if (!svg) return;
  for (let sm = 0; sm < SM_GRID.sms; sm++) smTile(svg, sm);
  const legend = svgElement('text', { x: 10, y: 490, class: 'small muted' });
  legend.textContent = `azul: os ${SM_GRID.allowed} SMs de -m ${SM_GRID.allowed} · cinza: o bloco lê %smid e sai`;
  svg.appendChild(legend);
}

function partOfSlide(slides, index) {
  for (let i = index; i >= 0; i--) {
    if (slides[i].classList.contains('divider')) return Number(slides[i].dataset.part);
  }
  return 0;
}

function plannedEndMinute(part) {
  return PART_MINUTES.slice(0, part + 1).reduce((sum, minutes) => sum + minutes, 0);
}

function buildDeck() {
  document.querySelectorAll('section.divider').forEach(fillDivider);
  document.querySelectorAll('.era-strip').forEach(fillEraStrip);
  document.querySelectorAll('.agenda-here').forEach((place) => place.replaceWith(agendaList(0)));
  OCCUPANCY_ROWS.forEach(drawWarpSlots);
  drawSmGrid();
}

buildDeck();
