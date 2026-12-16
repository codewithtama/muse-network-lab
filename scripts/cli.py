#!/usr/bin/env python3
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from network_lab import validate,analyze,report_markdown,render_svg,render_drawio,ping_matrix_markdown,export_configs
p=argparse.ArgumentParser(prog="muse-network-lab");sub=p.add_subparsers(dest="cmd",required=True)
for name in ["validate","analyze","report","svg","drawio","ping-matrix","export-configs"]:
    q=sub.add_parser(name);q.add_argument("spec");q.add_argument("-o","--output")
a=p.parse_args();spec=json.load(open(a.spec))
if a.cmd=="validate": out=json.dumps(validate(spec),indent=2)
elif a.cmd=="analyze": out=json.dumps(analyze(spec),indent=2)
elif a.cmd=="report": out=report_markdown(spec)
elif a.cmd=="svg": out=render_svg(spec)
elif a.cmd=="drawio": out=render_drawio(spec)
elif a.cmd=="ping-matrix": out=ping_matrix_markdown(spec)
elif a.cmd=="export-configs":
    target=Path(a.output or "configs");target.mkdir(parents=True,exist_ok=True)
    for name,text in export_configs(spec).items(): (target/f"{name}.txt").write_text(text)
    print(f"Wrote {len(export_configs(spec))} configs to {target}");raise SystemExit
if a.output: Path(a.output).write_text(out);print(a.output)
else: print(out)
