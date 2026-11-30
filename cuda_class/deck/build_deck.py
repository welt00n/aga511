"""Builds the slides and the script, to study and print, from parts/ and notes/, in two versions:
  aula.html, roteiro.html: the 30-minute talk; the slides listed in corte_30.txt move after the extras;
  aula_completa.html, roteiro_completo.html: every slide in its place.

parts/_top.html, the parts in order (NN_name.html), parts/_bottom.html. Each part's notes come from notes/NN_name.md:
one block per slide, opened by "## <the start of the slide's title>" ("## divisor" for the part's divider). In a block:
  • a line starting with "•" is a cue: a few words to glance at (shown big on the tablet);
  • a line starting with "▶" is an action: click, ask, wait;
  • any other line is the script: what to say, in full.
**text** is bold. Edit the parts and the notes, then run: python3 build_deck.py"""
import glob
import html as html_text
import os
import re
import sys

DECK = os.path.dirname(os.path.abspath(__file__))
PARTS = os.path.join(DECK, "parts")
NOTES = os.path.join(DECK, "notes")
CUT = os.path.join(DECK, "corte_30.txt")
OUTSIDE = ('<section><p class="statement">Fora dos 30 minutos<small>os slides do roteiro completo, '
           'para as perguntas</small></p>\n  <aside class="notes"></aside>\n</section>')
OUTSIDE_NOTES = {"cues": ["os slides que ficaram fora dos 30 minutos"], "script": [],
                 "actions": ["Só se uma pergunta pedir: Esc mostra todos os slides; escolher e Enter."]}
SECTION = re.compile(r"<section.*?</section>", re.S)
ASIDE = re.compile(r'<aside class="notes">.*?</aside>', re.S)
CUE, ACTION = "•", "▶"
CHAPTERS = {
    "00_abertura": ("Abertura", ""), "10_introducao": ("1. Introdução", ""),
    "20_estrela": ("2. A estrela", "o modelo e o Monte Carlo"), "30_sequencial": ("3. O código sequencial", "sequencial"),
    "40_cuda": ("4. O código em CUDA", "CUDA"), "50_analises": ("5. As análises", "as análises"),
    "60_conclusao": ("6. Conclusão", ""),
}


def chapter_heading(name):
    act, chapter = CHAPTERS.get(name, (name, ""))
    return f"{act} · {chapter}" if chapter else act


def with_chapter(section, name):
    chapter = CHAPTERS.get(name, ("", ""))[1]
    if not chapter or 'class="divider"' in section:
        return section
    return section.replace("<section", f'<section data-chapter="{chapter}"', 1)


def read(path):
    with open(path, encoding="utf-8") as file:
        return file.read()


def plain(text):
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"\\\(|\\\)|\\[a-z]+|[{}^_]", "", text)
    return re.sub(r"\s+", " ", html_text.unescape(text)).strip().lower()


def slide_title(section):
    for pattern in (r"<h2>(.*?)</h2>", r"<h1>(.*?)</h1>", r'class="statement"[^>]*>(.*?)<small'):
        found = re.search(pattern, section, re.S)
        if found:
            text = re.sub(r"<br\s*/?>", " ", found.group(1))
            return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", text)).strip()
    return ""


def slide_key(section):
    return "divisor" if 'class="divider"' in section else plain(slide_title(section))


def inline(text):
    return re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)


def kinds_of(lines):
    kinds = {"cues": [], "script": [], "actions": []}
    for line in (line.strip() for line in lines):
        if not line:
            continue
        if line.startswith(CUE):
            kinds["cues"].append(inline(line[len(CUE):].strip()))
        elif line.startswith(ACTION):
            kinds["actions"].append(inline(line[len(ACTION):].strip()))
        else:
            kinds["script"].append(inline(line))
    return kinds


def aside_html(kinds):
    return "\n".join(f'<div class="{kind}">' + "".join(f"<p>{line}</p>" for line in kinds[kind]) + "</div>"
                     for kind in ("cues", "script", "actions") if kinds[kind])


def read_notes(name):
    path = os.path.join(NOTES, name + ".md")
    if not os.path.exists(path):
        return []
    blocks, title, lines = [], None, []
    for line in read(path).splitlines():
        if line.startswith("## "):
            if title is not None:
                blocks.append((plain(title), kinds_of(lines)))
            title, lines = line[3:], []
        elif title is not None:
            lines.append(line)
    if title is not None:
        blocks.append((plain(title), kinds_of(lines)))
    return blocks


def part_slides(part_html, blocks, name, missing):
    unused = list(blocks)
    slides = []
    for section in SECTION.findall(part_html):
        key = slide_key(section)
        found = next((block for block in unused if key.startswith(block[0])), None)
        if found:
            unused.remove(found)
        else:
            missing.append(f"{name}: {key[:50]}")
        slides.append((section, found[1] if found else {"cues": [], "script": [], "actions": []}))
    missing.extend(f"{name}: notes for '{title}' match no slide" for title, _ in unused)
    return slides


def with_notes(section, kinds):
    return ASIDE.sub(lambda _: f'<aside class="notes">\n{aside_html(kinds)}\n</aside>', section, count=1)


def script_section(number, section, kinds):
    title = "— divisor da parte —" if 'class="divider"' in section else slide_title(section)
    cues = "".join(f"<li>{cue}</li>" for cue in kinds["cues"])
    script = "".join(f"<p>{line}</p>" for line in kinds["script"])
    actions = "".join(f'<p class="action">▶ {line}</p>' for line in kinds["actions"])
    return (f'<article><h3><span class="number">{number}</span> {title}</h3>'
            + (f'<ul class="cues">{cues}</ul>' if cues else "") + script + actions + "</article>")


ROTEIRO_STYLE = """
body { margin: 0; font: 17px/1.55 "Segoe UI", Arial, sans-serif; color: #1b1b1b; background: white; }
main { max-width: 820px; margin: 0 auto; padding: 28px 16px 80px; }
h1 { font-size: 1.7em; margin: 0 0 0.2em; } h2 { font-size: 1.3em; margin: 2em 0 0.4em; border-top: 2px solid #d6d6d6; padding-top: 0.6em; }
h3 { font-size: 1.02em; margin: 1.4em 0 0.3em; } .number { display: inline-block; min-width: 2.2em; color: #2a78d6; }
ul.cues { margin: 0.2em 0 0.5em; padding: 6px 12px 6px 28px; background: #eef4fc; border-radius: 6px; }
p.action { color: #b25b00; margin: 0.3em 0; } p { margin: 0 0 0.6em; }
@media print { h2 { break-before: page; } article { break-inside: avoid; } }
"""


def write_roteiro(parts_with_slides, file_name, version):
    body, number = [], 0
    for heading, slides in parts_with_slides:
        body.append(f"<h2>{heading}</h2>")
        for section, kinds in slides:
            number += 1
            body.append(script_section(number, section, kinds))
    html = (f'<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width, initial-scale=1"><title>Roteiro da aula</title>'
            f"<style>{ROTEIRO_STYLE}</style></head><body><main><h1>Roteiro: a estrela na GPU</h1>"
            f"<p>{version} Para estudar antes: o roteiro de cada slide, com as pistas (em azul, o que aparece grande "
            f"no tablet) e as ações (▶). Gerado de notes/ por build_deck.py.</p>" + "\n".join(body)
            + "</main></body></html>")
    with open(os.path.join(DECK, file_name), "w", encoding="utf-8") as file:
        file.write(html)


def read_cut():
    """The slides of the 30-minute talk's cut, {part: [title keys]}, and its plan in minutes per part."""
    cut, minutes = {}, None
    for line in read(CUT).splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        name, _, value = (piece.strip() for piece in line.partition(":"))
        if name == "minutos":
            minutes = [int(number) for number in value.split(",")]
        else:
            cut.setdefault(name, []).append(plain(value))
    return cut, minutes


def split_cut(name, slides, keys):
    """The part's slides kept in the talk, and those moved after the extras; each key must match one slide."""
    kept, moved = [], []
    for slide in slides:
        matches = [key for key in keys if slide_key(slide[0]).startswith(key)]
        (moved if matches else kept).append(slide)
    for key in keys:
        count = sum(slide_key(section).startswith(key) for section, _ in slides)
        if count != 1:
            sys.exit(f"corte_30.txt: '{name}: {key}' matches {count} slides, not 1")
    return kept, moved


def deck_html(body, minutes=None):
    html = read(os.path.join(PARTS, "_top.html")) + "\n".join(body) + read(os.path.join(PARTS, "_bottom.html"))
    if minutes:
        html = html.replace('<script src="deck.js"></script>',
                            f"<script>window.PART_MINUTES_PLAN = {minutes};</script>\n"
                            '<script src="deck.js"></script>', 1)
    return with_versions(html)


def part_body(name, slides):
    return (f"<!-- ================================ {name} -->\n"
            + "\n\n".join(with_chapter(with_notes(section, kinds), name) for section, kinds in slides))


def write(file_name, html):
    with open(os.path.join(DECK, file_name), "w", encoding="utf-8") as file:
        file.write(html)
    return len(SECTION.findall(html))


VERSIONED = ("style.css", "deck.js", "remote.js", "figures/intro/trend.png")


def with_versions(html):
    for name in VERSIONED:
        version = int(os.path.getmtime(os.path.join(DECK, name)))
        html = html.replace(f'"{name}"', f'"{name}?v={version}"')
    return html


def build():
    parts = sorted(glob.glob(os.path.join(PARTS, "[0-9]*.html")))
    cut, minutes = read_cut()
    unknown = sorted(set(cut) - {os.path.splitext(os.path.basename(path))[0] for path in parts})
    if unknown:
        sys.exit(f"corte_30.txt: no part named {', '.join(unknown)}")
    missing, every = [], []
    for path in parts:
        name = os.path.splitext(os.path.basename(path))[0]
        every.append((name, part_slides(read(path), read_notes(name), name, missing)))

    total = write("aula_completa.html", deck_html([part_body(name, slides) for name, slides in every]))
    write_roteiro([(chapter_heading(name), slides) for name, slides in every], "roteiro_completo.html",
                  "A versão completa, com todos os slides no lugar.")

    talk, outside, script = [], [], []
    for name, slides in every:
        kept, moved = split_cut(name, slides, cut.get(name, []))
        talk.append(part_body(name, kept))
        outside.append(part_body(name, moved))
        script.append((chapter_heading(name), kept))
        moved and script.append((f"Fora dos 30 minutos · {chapter_heading(name)}", moved))
    script = [entry for entry in script if not entry[0].startswith("Fora")] + \
             [entry for entry in script if entry[0].startswith("Fora")]
    outside_slide = with_notes(OUTSIDE, OUTSIDE_NOTES)
    shown = write("aula.html", deck_html(talk + [outside_slide] + outside, minutes))
    write_roteiro(script, "roteiro.html",
                  "A aula de 30 minutos; no fim, os slides que ficaram de fora, para as perguntas.")
    moved_count = sum(len(keys) for keys in cut.values())
    print(f"aula_completa.html and roteiro_completo.html: {len(parts)} parts, {total} slides")
    print(f"aula.html and roteiro.html (30 min, plan {minutes} = {sum(minutes)} min): {total - moved_count} slides "
          f"in the talk, then {moved_count} after the extras ({shown} with the divider)")
    for line in missing:
        print("  without notes:", line)


if __name__ == "__main__":
    build()
