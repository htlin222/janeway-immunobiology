"""Generate a lightweight offline playlist for downloaded Shorts."""
import argparse
import html
import json
from pathlib import Path

PAGE = """<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Immunobiology · Opening reels</title>
<style>
:root{color-scheme:light;--paper:#f8f5e9;--ink:#192838;--muted:#486070;--line:#b8c9c1;--accent:#d7eddf}
*{box-sizing:border-box}
body{margin:0;background:var(--paper);color:var(--ink);font:1rem/1.5 system-ui,sans-serif}
header,main{width:min(66rem,100% - 2rem);margin-inline:auto}
header{padding:1.8rem 0 1rem;border-bottom:1px solid var(--line)}
header p{margin:0;color:var(--muted);font-size:.9rem}
h1{margin:.15rem 0 0;font-size:clamp(1.8rem,5vw,2.7rem);line-height:1.1;letter-spacing:-.04em}
main{display:grid;grid-template-columns:minmax(16rem,24rem) minmax(0,1fr);gap:clamp(1rem,4vw,2.7rem);padding-block:1.2rem 2.3rem}
.player{width:min(100%,42vh);aspect-ratio:9/16;display:block;background:var(--ink);border-radius:.7rem;margin-inline:auto}
h2{font-size:1.13rem;margin:.2rem 0 .5rem}
.controls,.files{display:flex;flex-wrap:wrap;justify-content:center;gap:.5rem;margin-block:.65rem}
button,a{color:inherit;font:inherit}
button{border:1px solid var(--line);background:#fffaf0;border-radius:.42rem;padding:.3rem .6rem;cursor:pointer}
button:disabled{opacity:.45;cursor:default}
:focus-visible{outline:2px solid #26725b;outline-offset:3px}
ol{margin:.3rem 0;padding:0;list-style:none;display:grid;gap:.35rem}
ol button{display:grid;grid-template-columns:2.7rem 1fr;gap:.25rem;width:100%;text-align:left;padding:.46rem .55rem}
ol button[aria-current=true]{background:var(--accent);border-color:#39866c;font-weight:650}
.num{color:var(--muted);font-variant-numeric:tabular-nums}
.files{font-size:.88rem;color:var(--muted)}
p.status{min-height:1.5em;margin:.5rem 0;font-size:.93rem;color:var(--muted)}
@media(max-width:45rem){main{grid-template-columns:1fr;gap:1rem}.player{width:min(100%,43vh)}}
</style>
<header><p>Janeway’s Immunobiology · 10th edition</p><h1>Chapter 1 opening reels</h1></header>
<main>
<section aria-label="Video player">
<video id="video" class="player" controls playsinline preload="metadata"></video>
<div class="controls"><button id="prev" type="button">Previous</button><button id="next" type="button">Next</button></div>
<div class="files"><a id="download">MP4</a><a id="captions">English captions</a><a id="sources">References</a></div>
</section>
<nav aria-labelledby="sequence">
<h2 id="sequence">Watch in order</h2>
<ol id="reels">__BUTTONS__</ol>
<p id="status" class="status" aria-live="polite"></p>
</nav>
</main>
<script>
const buttons = [...document.querySelectorAll('#reels button')];
const video = document.querySelector('#video');
const prev = document.querySelector('#prev');
const next = document.querySelector('#next');
const status = document.querySelector('#status');
let current = 0;
function select(index, autoplay) {
  current = index;
  const button = buttons[index];
  const id = button.dataset.reel;
  const base = 'janeway-' + id;
  buttons.forEach((item, position) => item.setAttribute('aria-current', String(index === position)));
  video.poster = base + '.jpg';
  video.src = base + '.mp4';
  video.setAttribute('aria-label', button.dataset.title);
  document.querySelector('#download').href = base + '.mp4';
  document.querySelector('#captions').href = base + '.srt';
  document.querySelector('#sources').href = base + '.txt';
  history.replaceState(null, '', '#' + id);
  prev.disabled = index === 0;
  next.disabled = index === buttons.length - 1;
  status.textContent = 'Reel ' + (index + 1) + ' of ' + buttons.length;
  if (autoplay) video.play().catch(() => {});
}
buttons.forEach((button, index) => button.addEventListener('click', () => select(index, true)));
prev.addEventListener('click', () => select(current - 1, true));
next.addEventListener('click', () => select(current + 1, true));
video.addEventListener('ended', () => {
  if (current < buttons.length - 1) select(current + 1, true);
  else status.textContent = 'Opening batch complete.';
});
const initial = buttons.findIndex(button => '#' + button.dataset.reel === location.hash);
select(Math.max(initial, 0), false);
</script>
</html>
"""

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    buttons = []
    for path in sorted(Path("jobs/janeway-opening/reels").glob("*.json")):
        reel = json.loads(path.read_text(encoding="utf-8"))
        id = reel["id"]
        if not all((args.directory/f"janeway-{id}.{ext}").is_file() for ext in ("mp4","jpg","srt","txt")):
            raise SystemExit(f"Missing release media for {id}")
        title = html.escape(reel["title"])
        buttons.append(
            f'<li><button type="button" data-reel="{id}" data-title="{title}">'
            f'<span class="num">{id}</span><span>{title}</span></button></li>'
        )
    (args.directory/"index.html").write_text(PAGE.replace("__BUTTONS__", "\n".join(buttons)),encoding="utf-8")

if __name__ == "__main__":
    main()
