"""Inject analysis/figdata.json into the results-page template -> experiments/sticky/page/index.html."""
import json, pathlib
H = pathlib.Path(__file__).resolve().parent
d = json.loads((H.parent / "analysis" / "figdata.json").read_text())
t = (H / "template.html").read_text()
(H / "index.html").write_text(t.replace("/*FIGDATA*/null", json.dumps(d, separators=(",", ":")).replace("</", "<\\/")))
print("wrote", H / "index.html")
