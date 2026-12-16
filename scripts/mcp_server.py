#!/usr/bin/env python3
"""Muse Network Lab MCP server for Google Antigravity (stdio, JSON-RPC)."""
import json, os, subprocess, sys, urllib.request, urllib.error
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from network_lab import validate as enterprise_validate, analyze, report_markdown, render_svg, audit_file

ALIASES={"router":"2911","switch":"2960-24TT","pc":"PC-PT","server":"Server-PT","laptop":"Laptop-PT","hub":"Hub-PT"}
TOOLS=[
 {"name":"muse_status","description":"Check whether the optional Meta Model API key is configured.","inputSchema":{"type":"object","properties":{}}},
 {"name":"ask_muse","description":"Ask a Muse model through Meta Model API. Requires MODEL_API_KEY.","inputSchema":{"type":"object","properties":{"prompt":{"type":"string"},"model":{"type":"string","enum":["muse-spark-1.3","muse-wonder-1.0"],"default":"muse-spark-1.3"}},"required":["prompt"]}},
 {"name":"packet_tracer_example_spec","description":"Return an example JSON topology spec for build_packet_tracer.","inputSchema":{"type":"object","properties":{}}},
 {"name":"validate_topology","description":"Validate a topology spec for duplicate names/IPs, missing link devices, duplicate ports, and gateway subnet mismatches.","inputSchema":{"type":"object","properties":{"spec":{"type":"object"}},"required":["spec"]}},
 {"name":"analyze_topology","description":"Enterprise analysis: inventory, subnets, single points of failure, and recommendations.","inputSchema":{"type":"object","properties":{"spec":{"type":"object"}},"required":["spec"]}},
 {"name":"generate_topology_report","description":"Generate a Markdown enterprise network report and optionally save it.","inputSchema":{"type":"object","properties":{"spec":{"type":"object"},"title":{"type":"string"},"output_path":{"type":"string"}},"required":["spec"]}},
 {"name":"render_topology_svg","description":"Render a topology diagram as SVG and optionally save it.","inputSchema":{"type":"object","properties":{"spec":{"type":"object"},"title":{"type":"string"},"output_path":{"type":"string"}},"required":["spec"]}},
 {"name":"audit_packet_tracer","description":"Audit a generated Packet Tracer file: size, extension, and SHA-256.","inputSchema":{"type":"object","properties":{"path":{"type":"string"}},"required":["path"]}},
 {"name":"build_packet_tracer","description":"Build a Cisco Packet Tracer .pkt file from a JSON topology spec with devices and links.","inputSchema":{"type":"object","properties":{"spec":{"type":"object"},"output_path":{"type":"string"}},"required":["spec","output_path"]}},
]

def ensure_pkt_core():
    try:
        from pkt_core import Lab
        return Lab
    except ImportError:
        data=Path(os.environ.get("PLUGIN_DATA") or Path.home()/".muse-network-lab")
        target=data/"python"; target.mkdir(parents=True,exist_ok=True)
        if str(target) not in sys.path: sys.path.insert(0,str(target))
        try:
            from pkt_core import Lab
            return Lab
        except ImportError:
            subprocess.check_call([sys.executable,"-m","pip","install","--quiet","--target",str(target),"pkt-core"])
            from pkt_core import Lab
            return Lab

def build(spec,output_path):
    Lab=ensure_pkt_core(); lab=Lab()
    if hasattr(lab,"prune_seed_devices"): lab.prune_seed_devices()
    for i,d in enumerate(spec["devices"]):
        model=ALIASES.get(str(d.get("type","")).lower(),d.get("model") or d.get("type"))
        pc_ip=(d["ip"],d.get("subnet","255.255.255.0"),d.get("gateway","")) if d.get("ip") else None
        lab.add_device(model=model,name=d["name"],x=int(d.get("x",150+(i%5)*180)),y=int(d.get("y",150+(i//5)*180)),ios_config=d.get("config") or None,pc_ip=pc_ip,install=d.get("module"),bay=d.get("bay",0),slot=d.get("slot"))
    for link in spec.get("links",[]):
        lab.connect(link["a"],link["a_port"],link["b"],link["b_port"],kind=link.get("cable","copper"))
    out=Path(output_path).expanduser(); out.parent.mkdir(parents=True,exist_ok=True); lab.export(str(out))
    return {"output_path":str(out),"devices":len(spec["devices"]),"links":len(spec.get("links",[])),"bytes":out.stat().st_size}

def ask_muse(prompt,model="muse-spark-1.3"):
    key=os.environ.get("MODEL_API_KEY","").strip()
    if not key or key=="${MODEL_API_KEY}":
        raise RuntimeError("MODEL_API_KEY is not configured. Create a Meta Model API key and set it in the environment before starting Antigravity.")
    body=json.dumps({"model":model,"messages":[{"role":"user","content":prompt}]}).encode()
    req=urllib.request.Request("https://api.meta.ai/v1/chat/completions",data=body,headers={"Content-Type":"application/json","Authorization":f"Bearer {key}"})
    try:
        with urllib.request.urlopen(req,timeout=120) as r: data=json.loads(r.read())
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"Meta Model API HTTP {e.code}: {e.read().decode(errors='replace')[:500]}")
    return data["choices"][0]["message"]["content"]

def call_tool(name,args):
    if name=="muse_status":
        key=os.environ.get("MODEL_API_KEY","").strip()
        return {"model_api_configured":bool(key and key!="${MODEL_API_KEY}"),"packet_tracer_builder":True}
    if name=="ask_muse": return {"answer":ask_muse(args["prompt"],args.get("model","muse-spark-1.3"))}
    if name=="packet_tracer_example_spec":
        p=Path(__file__).resolve().parent.parent/"examples"/"example-topology.json"
        return json.loads(p.read_text())
    if name=="validate_topology": return enterprise_validate(args["spec"])
    if name=="analyze_topology": return analyze(args["spec"])
    if name=="generate_topology_report":
        text=report_markdown(args["spec"],args.get("title","Network Lab Report"))
        if args.get("output_path"):
            out=Path(args["output_path"]).expanduser();out.parent.mkdir(parents=True,exist_ok=True);out.write_text(text)
            return {"output_path":str(out),"bytes":len(text.encode())}
        return {"markdown":text}
    if name=="render_topology_svg":
        text=render_svg(args["spec"],args.get("title","Network Topology"))
        if args.get("output_path"):
            out=Path(args["output_path"]).expanduser();out.parent.mkdir(parents=True,exist_ok=True);out.write_text(text)
            return {"output_path":str(out),"bytes":len(text.encode())}
        return {"svg":text}
    if name=="audit_packet_tracer": return audit_file(args["path"])
    if name=="build_packet_tracer":
        check=enterprise_validate(args["spec"])
        if not check["valid"]: raise ValueError("Invalid topology: "+"; ".join(check["errors"]))
        return {**build(args["spec"],args["output_path"]),"validation":check}
    raise ValueError(f"Unknown tool: {name}")

def send(obj):
    sys.stdout.write(json.dumps(obj,separators=(",",":"))+"\n"); sys.stdout.flush()

def main():
    for line in sys.stdin:
        if not line.strip(): continue
        msg=json.loads(line); method=msg.get("method"); mid=msg.get("id")
        if mid is None: continue
        try:
            if method=="initialize":
                result={"protocolVersion":msg.get("params",{}).get("protocolVersion","2025-03-26"),"capabilities":{"tools":{}},"serverInfo":{"name":"muse-network-lab","version":"2.0.0"}}
            elif method=="ping": result={}
            elif method=="tools/list": result={"tools":TOOLS}
            elif method=="tools/call":
                params=msg.get("params",{}); value=call_tool(params["name"],params.get("arguments") or {})
                result={"content":[{"type":"text","text":json.dumps(value,ensure_ascii=False,indent=2)}],"structuredContent":value}
            else: raise ValueError(f"Unsupported method: {method}")
            send({"jsonrpc":"2.0","id":mid,"result":result})
        except Exception as e:
            send({"jsonrpc":"2.0","id":mid,"error":{"code":-32000,"message":str(e)}})

if __name__=="__main__": main()
