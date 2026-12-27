#!/usr/bin/env python3
"""A page for a human reader of a letter sheet (scripts/letter_check.py build): the labelled examples, every item
enlarged with one button a sign, and a button that saves `answers.tsv` in the form the scorer reads.

    python scripts/letter_form.py FOLDER          FOLDER: a judge's folder with TASK.md, exemplars.png, items/NN.png
                                                  -> FOLDER/sheet.html (open it in a browser; nothing leaves the machine)

The page holds no key and no place: only what the folder already shows.  The signs are read from the brief (the
bold signs of its first paragraph).  Answers are kept in the browser while the page is open and reloaded after a
restart; "Save answers.tsv" writes the file, which goes into FOLDER.
"""
import html, json, os, re, sys


def classes_of(task):
    """The signs a brief offers: the bold items of its first paragraph."""
    para = task.split("\n\n")[1] if "\n\n" in task else task
    return re.findall(r"\*\*(.+?)\*\*", para)


def page(classes, items, title):
    opts = classes + ["cannot tell"]
    rows = []
    for it in items:
        n = os.path.splitext(it)[0]
        rows.append(f'<section class="item" id="i{n}"><h2>{n}</h2><img src="items/{html.escape(it)}" alt="item {n}"><div class="pick">'
                    + "".join(f'<label><input type="radio" name="a{n}" value="{html.escape(c)}"><span>{html.escape(c)}</span></label>' for c in opts)
                    + f'</div><div class="more"><label>certainty <input type="number" min="0" max="100" name="c{n}" placeholder="0 to 100"></label>'
                      f'<label class="note">what you saw <input type="text" name="n{n}"></label></div></section>')
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>{html.escape(title)}</title>
<style>
body {{ font: 16px/1.45 system-ui, sans-serif; margin: 0 auto; max-width: 980px; padding: 0 16px 120px; color: #111; background: #fafafa; }}
h1 {{ font-size: 22px; }} h2 {{ font-size: 15px; margin: 0 0 6px; color: #555; }}
details {{ position: sticky; top: 0; background: #fafafa; border-bottom: 1px solid #ccc; padding: 6px 0; z-index: 2; }}
details img {{ max-width: 100%; max-height: 46vh; display: block; }}
.item {{ border: 1px solid #ccc; background: #fff; margin: 14px 0; padding: 10px 12px; }}
.item.done {{ border-color: #2a7; }}
.item img {{ max-width: 100%; display: block; margin-bottom: 8px; }}
.pick label {{ display: inline-block; margin: 0 6px 6px 0; }}
.pick input {{ position: absolute; opacity: 0; }}
.pick span {{ display: inline-block; min-width: 2.2em; text-align: center; padding: 5px 9px; border: 1px solid #888; border-radius: 4px; background: #f3f3f3; cursor: pointer; font-size: 17px; }}
.pick input:checked + span {{ background: #124; color: #fff; border-color: #124; }}
.pick input:focus-visible + span {{ outline: 2px solid #f80; }}
.more label {{ margin-right: 14px; font-size: 14px; color: #444; }} .more input[type=number] {{ width: 6em; }} .note input {{ width: 26em; max-width: 60vw; }}
#bar {{ position: fixed; left: 0; right: 0; bottom: 0; background: #fff; border-top: 1px solid #999; padding: 10px 16px; display: flex; gap: 16px; align-items: center; justify-content: center; }}
button {{ font: inherit; padding: 6px 14px; cursor: pointer; }}
</style></head><body>
<h1>{html.escape(title)}</h1>
<p>Each picture shows one sign cut out of a handwritten formula; the sign in question is the one in the middle.  It is one of:
{", ".join("<b>" + html.escape(c) + "</b>" for c in classes)}.  Compare with the labelled examples, then choose.
<b>cannot tell</b> is a full answer and better than a guess.  No formula, row or page is shown, and none is needed.
Some items are known to us and some are not; the sheet does not say which.</p>
<details open><summary>The labelled examples (click to fold)</summary><img src="exemplars.png" alt="labelled examples"></details>
{"".join(rows)}
<div id="bar"><span id="count"></span><button id="save">Save answers.tsv</button><span>then put the file into this folder</span></div>
<script>
const ITEMS = {json.dumps([os.path.splitext(i)[0] for i in items])}, KEY = "letter-sheet:" + location.pathname;
const f = n => document.querySelector(`[name="${{n}}"]`);
function state() {{
  const s = {{}};
  for (const n of ITEMS) {{
    const a = document.querySelector(`[name="a${{n}}"]:checked`);
    s[n] = [a ? a.value : "", f("c" + n).value, f("n" + n).value];
  }}
  return s;
}}
function show() {{
  const s = state(); let k = 0;
  for (const n of ITEMS) {{ const d = s[n][0] !== ""; k += d; document.getElementById("i" + n).classList.toggle("done", d); }}
  document.getElementById("count").textContent = k + " of " + ITEMS.length + " answered";
  try {{ localStorage.setItem(KEY, JSON.stringify(s)); }} catch (e) {{}}
}}
try {{
  const s = JSON.parse(localStorage.getItem(KEY) || "{{}}");
  for (const n of ITEMS) if (s[n]) {{
    const r = [...document.querySelectorAll(`[name="a${{n}}"]`)].find(x => x.value === s[n][0]); if (r) r.checked = true;
    f("c" + n).value = s[n][1] || ""; f("n" + n).value = s[n][2] || "";
  }}
}} catch (e) {{}}
document.addEventListener("input", show); show();
document.getElementById("save").onclick = () => {{
  const s = state(), open = ITEMS.filter(n => s[n][0] === "");
  if (open.length && !confirm(open.length + " items have no answer yet (" + open.slice(0, 8).join(", ") + (open.length > 8 ? ", …" : "") + ").  Save anyway?")) return;
  const clean = t => String(t).replace(/[\\t\\n\\r]+/g, " ").trim();
  const text = ITEMS.filter(n => s[n][0] !== "").map(n => [n, s[n][0], clean(s[n][1]), clean(s[n][2])].join("\\t")).join("\\n") + "\\n";
  const a = document.createElement("a"); a.href = URL.createObjectURL(new Blob([text], {{type: "text/tab-separated-values"}})); a.download = "answers.tsv"; a.click();
}};
</script></body></html>
"""


def main():
    folder = os.path.abspath(sys.argv[1])
    classes = classes_of(open(f"{folder}/TASK.md", encoding="utf-8").read())
    items = sorted(f for f in os.listdir(f"{folder}/items") if f.lower().endswith(".png"))
    if not classes or not items:
        sys.exit("no signs in TASK.md or no pictures in items/")
    open(f"{folder}/sheet.html", "w", encoding="utf-8").write(page(classes, items, f"A sheet of {len(items)} single signs"))
    print(f"{len(items)} items, {len(classes)} signs ({', '.join(classes)}) -> {folder}/sheet.html")


if __name__ == "__main__":
    main()
