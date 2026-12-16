"""Enterprise validation, analysis, reporting, and rendering for topology specs."""
from __future__ import annotations
import hashlib, html, ipaddress, json, re
from collections import Counter, defaultdict, deque
from pathlib import Path

SECRET_RE=re.compile(r'(?i)(password|secret|api[_-]?key|token)\s+\S+')
DANGEROUS_RE=re.compile(r'(?i)\b(erase startup-config|reload|format flash|delete flash|write erase)\b')

def _network(ip,mask):
    return ipaddress.ip_network(f"{ip}/{mask}",strict=False)

def validate(spec):
    errors=[];warnings=[];names=set();ips={};vlans={}
    if not isinstance(spec,dict): return {"valid":False,"errors":["Spec must be an object"],"warnings":[],"devices":0,"links":0}
    devices=spec.get("devices");links=spec.get("links",[])
    if not isinstance(devices,list) or not devices: errors.append("devices must be a non-empty array");devices=[]
    if not isinstance(links,list): errors.append("links must be an array");links=[]
    for d in devices:
        if not isinstance(d,dict): errors.append("Every device must be an object");continue
        name=d.get("name")
        if not name or not isinstance(name,str): errors.append("Device without a valid name");continue
        if name in names: errors.append(f"Duplicate device name: {name}")
        names.add(name)
        if not (d.get("model") or d.get("type")): errors.append(f"Device {name} has no model/type")
        vlan=d.get("vlan")
        if vlan is not None:
            if not isinstance(vlan,int) or not 1<=vlan<=4094: errors.append(f"Invalid VLAN on {name}: {vlan}")
            else: vlans.setdefault(vlan,[]).append(name)
        ip=d.get("ip");mask=d.get("subnet","255.255.255.0");gw=d.get("gateway")
        if ip:
            try:
                addr=ipaddress.ip_address(ip);net=_network(ip,mask)
                if addr not in net: errors.append(f"IP outside subnet for {name}: {ip}/{mask}")
                if ip in ips: errors.append(f"Duplicate IP {ip}: {ips[ip]} and {name}")
                ips[ip]=name
                if gw:
                    gw_addr=ipaddress.ip_address(gw)
                    if gw_addr not in net: errors.append(f"Gateway outside subnet for {name}: {gw} not in {net}")
                    if gw==ip: errors.append(f"Gateway equals device IP for {name}")
            except ValueError as e: errors.append(f"Invalid addressing for {name}: {e}")
        for line in d.get("config") or []:
            if SECRET_RE.search(str(line)): warnings.append(f"Possible secret in config for {name}; do not commit it")
            if DANGEROUS_RE.search(str(line)): warnings.append(f"Destructive command in config for {name}: {line}")
            m=re.search(r'(?i)switchport access vlan\s+(\d+)',str(line))
            if m and not 1<=int(m.group(1))<=4094: errors.append(f"Invalid access VLAN in config for {name}")
    used=set();adj=defaultdict(set)
    for link in links:
        if not isinstance(link,dict): errors.append("Every link must be an object");continue
        for side in ("a","b"):
            dev=link.get(side);port=link.get(side+"_port")
            if dev not in names: errors.append(f"Link references missing device: {dev}")
            if not port: errors.append(f"Link missing {side}_port for {dev}")
            key=(dev,port)
            if key in used: errors.append(f"Duplicate port use: {dev} {port}")
            used.add(key)
        if link.get("a") in names and link.get("b") in names:
            adj[link["a"]].add(link["b"]);adj[link["b"]].add(link["a"])
    isolated=sorted(n for n in names if n not in adj)
    if isolated: warnings.append("Isolated devices: "+", ".join(isolated))
    return {"valid":not errors,"errors":errors,"warnings":warnings,"devices":len(devices),"links":len(links),"vlans":sorted(vlans),"isolated_devices":isolated}

def analyze(spec):
    check=validate(spec);devices=spec.get("devices",[]);links=spec.get("links",[])
    models=Counter(d.get("model") or d.get("type") or "unknown" for d in devices)
    degree=Counter()
    adj=defaultdict(set)
    for l in links:
        if l.get("a") and l.get("b"):
            degree[l["a"]]+=1;degree[l["b"]]+=1;adj[l["a"]].add(l["b"]);adj[l["b"]].add(l["a"])
    # Articulation points (single points of failure) via DFS lowlink.
    disc={};low={};parent={};spof=set();time=0
    def dfs(u):
        nonlocal time;time+=1;disc[u]=low[u]=time;children=0
        for v in adj[u]:
            if v not in disc:
                parent[v]=u;children+=1;dfs(v);low[u]=min(low[u],low[v])
                if parent.get(u) is None and children>1: spof.add(u)
                if parent.get(u) is not None and low[v]>=disc[u]: spof.add(u)
            elif v!=parent.get(u): low[u]=min(low[u],disc[v])
    for n in adj:
        if n not in disc: parent[n]=None;dfs(n)
    subnets=Counter()
    for d in devices:
        if d.get("ip"):
            try:subnets[str(_network(d["ip"],d.get("subnet","255.255.255.0")))]+=1
            except ValueError:pass
    recommendations=[]
    if spof: recommendations.append("Add redundant paths/core devices for single points of failure: "+", ".join(sorted(spof)))
    if not any("3560" in str(d.get("model")) or "3650" in str(d.get("model")) for d in devices): recommendations.append("Consider a Layer-3 core for inter-VLAN routing at enterprise scale.")
    if check["warnings"]: recommendations.append("Review validation warnings before distribution.")
    recommendations.append("Verify runtime behavior in Packet Tracer: link state, ping matrix, routing table, DHCP/DNS, and failover.")
    return {"validation":check,"inventory":{"models":dict(models),"subnets":dict(subnets)},"degree":dict(degree),"single_points_of_failure":sorted(spof),"recommendations":recommendations}

def report_markdown(spec,title="Network Lab Report"):
    a=analyze(spec);v=a["validation"]
    lines=[f"# {title}","","## Summary",f"- Devices: {v['devices']}",f"- Links: {v['links']}",f"- Valid: {v['valid']}","", "## Errors"]+[f"- {e}" for e in v["errors"] or ["None"]]+["","## Warnings"]+[f"- {w}" for w in v["warnings"] or ["None"]]+["","## Single points of failure"]+[f"- {x}" for x in a["single_points_of_failure"] or ["None detected"]]+["","## Recommendations"]+[f"- {x}" for x in a["recommendations"]]+["","## Inventory","```json",json.dumps(a["inventory"],indent=2),"```",""]
    return "\n".join(lines)

def render_svg(spec,title="Network Topology"):
    devices=spec.get("devices",[]);links=spec.get("links",[])
    cols=max(1,min(8,int(len(devices)**0.5)+1));cellx,celly=230,170
    rows=(len(devices)+cols-1)//cols;W=max(900,cols*cellx+80);H=max(600,rows*celly+150)
    pos={}
    for i,d in enumerate(devices):
        x=d.get("x");y=d.get("y")
        if isinstance(x,(int,float)) and isinstance(y,(int,float)):
            pos[d["name"]]=(80+x*0.75,120+y*0.75)
        else: pos[d["name"]]=(90+(i%cols)*cellx,150+(i//cols)*celly)
    maxx=max([p[0] for p in pos.values()]+[W-80]);maxy=max([p[1] for p in pos.values()]+[H-80]);W=int(maxx+100);H=int(maxy+100)
    out=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">','<rect width="100%" height="100%" fill="#f8fafc"/>',f'<text x="{W//2}" y="55" text-anchor="middle" font-family="Arial" font-size="34" font-weight="700" fill="#0f172a">{html.escape(title)}</text>']
    for l in links:
        if l.get("a") in pos and l.get("b") in pos:
            x1,y1=pos[l["a"]];x2,y2=pos[l["b"]];out.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#64748b" stroke-width="3"/>')
    for d in devices:
        x,y=pos[d["name"]];name=html.escape(str(d["name"]));model=html.escape(str(d.get("model") or d.get("type") or ""))
        out += [f'<circle cx="{x}" cy="{y}" r="34" fill="#2563eb" stroke="white" stroke-width="5"/>',f'<text x="{x}" y="{y+58}" text-anchor="middle" font-family="Arial" font-size="17" font-weight="700" fill="#0f172a">{name}</text>',f'<text x="{x}" y="{y+80}" text-anchor="middle" font-family="Arial" font-size="14" fill="#475569">{model}</text>']
    out.append('</svg>');return "\n".join(out)

def audit_file(path):
    p=Path(path).expanduser();data=p.read_bytes()
    return {"path":str(p),"bytes":len(data),"sha256":hashlib.sha256(data).hexdigest(),"extension":p.suffix.lower()}

# --- v2.1 generators ---
def ping_matrix(spec):
    devices=[d for d in spec.get("devices",[]) if d.get("ip")]
    rows=[]
    for src in devices:
        for dst in devices:
            if src["name"]==dst["name"]: continue
            rows.append({"source":src["name"],"source_ip":src["ip"],"destination":dst["name"],"destination_ip":dst["ip"],"command":f"ping {dst['ip']}","expected":"success unless ACL/firewall policy blocks it"})
    return {"count":len(rows),"tests":rows}

def ping_matrix_markdown(spec):
    data=ping_matrix(spec)
    lines=["# Ping Matrix","","| Source | Destination | Command | Expected |","|---|---|---|---|"]
    for r in data["tests"]: lines.append(f"| {r['source']} ({r['source_ip']}) | {r['destination']} ({r['destination_ip']}) | `{r['command']}` | {r['expected']} |")
    return "\n".join(lines)+"\n"

def service_template(service,options=None):
    o=options or {};s=service.lower()
    if s=="dhcp":
        return {"service":"dhcp","config":[f"ip dhcp excluded-address {o.get('excluded_start','192.168.1.1')} {o.get('excluded_end','192.168.1.20')}",f"ip dhcp pool {o.get('pool','LAN')}",f"network {o.get('network','192.168.1.0')} {o.get('mask','255.255.255.0')}",f"default-router {o.get('gateway','192.168.1.1')}",f"dns-server {o.get('dns','8.8.8.8')}"]}
    if s in ("dns","web","ftp","mail","proxy","radius"):
        return {"service":s,"packet_tracer_steps":[f"Open the {s.upper()} server","Open Services tab",f"Enable {s.upper()} service","Save configuration"],"notes":"Packet Tracer server services are configured in the GUI Services tab; use the server IP from the topology spec."}
    raise ValueError(f"Unsupported service: {service}")

def routing_template(protocol,options=None):
    o=options or {};p=protocol.lower();nets=o.get("networks",[{"network":"192.168.1.0","wildcard":"0.0.0.255","area":0}])
    if p=="static":
        return {"protocol":p,"config":[f"ip route {r.get('destination','0.0.0.0')} {r.get('mask','0.0.0.0')} {r.get('next_hop','192.168.1.1')}" for r in o.get("routes",[{}])]}
    if p=="rip":
        return {"protocol":p,"config":["router rip","version 2","no auto-summary"]+[f"network {n['network']}" for n in nets]}
    if p=="ospf":
        return {"protocol":p,"config":[f"router ospf {o.get('process_id',1)}",f"router-id {o.get('router_id','1.1.1.1')}"]+[f"network {n['network']} {n.get('wildcard','0.0.0.255')} area {n.get('area',0)}" for n in nets]}
    if p=="eigrp":
        return {"protocol":p,"config":[f"router eigrp {o.get('as_number',100)}","no auto-summary"]+[f"network {n['network']} {n.get('wildcard','0.0.0.255')}" for n in nets]}
    if p=="bgp":
        cfg=[f"router bgp {o.get('local_as',65001)}"]
        for peer in o.get("peers",[]): cfg.append(f"neighbor {peer['ip']} remote-as {peer['remote_as']}")
        for n in nets: cfg.append(f"network {n['network']} mask {n.get('mask','255.255.255.0')}")
        return {"protocol":p,"config":cfg}
    raise ValueError(f"Unsupported routing protocol: {protocol}")

def acl_template(name="BLOCK-GUEST",rules=None):
    rules=rules or [{"action":"deny","protocol":"ip","source":"10.10.70.0 0.0.0.255","destination":"10.10.10.0 0.0.0.255"},{"action":"permit","protocol":"ip","source":"any","destination":"any"}]
    return {"name":name,"config":[f"ip access-list extended {name}"]+[f"{r.get('action','permit')} {r.get('protocol','ip')} {r.get('source','any')} {r.get('destination','any')}" for r in rules]}

def nat_template(options=None):
    o=options or {}
    return {"config":[f"ip nat inside source list {o.get('acl',1)} interface {o.get('outside_interface','GigabitEthernet0/1')} overload",f"access-list {o.get('acl',1)} permit {o.get('inside_network','192.168.1.0')} {o.get('wildcard','0.0.0.255')}"]}

def redundant_core_template(options=None):
    o=options or {};vlan=o.get("vlan",10);vip=o.get("virtual_ip","10.10.10.1")
    return {"design":"dual core with HSRP + EtherChannel","core1":[f"interface Vlan{vlan}",f"ip address {o.get('core1_ip','10.10.10.2')} 255.255.255.0",f"standby {vlan} ip {vip}",f"standby {vlan} priority 110",f"standby {vlan} preempt","spanning-tree vlan "+str(vlan)+" root primary"],"core2":[f"interface Vlan{vlan}",f"ip address {o.get('core2_ip','10.10.10.3')} 255.255.255.0",f"standby {vlan} ip {vip}",f"standby {vlan} priority 100","spanning-tree vlan "+str(vlan)+" root secondary"],"etherchannel":["interface range GigabitEthernet0/1-2","channel-group 1 mode active","interface Port-channel1","switchport mode trunk"]}

def export_configs(spec):
    return {d["name"]:"\n".join(d.get("config") or [f"! {d['name']} has no IOS config in spec"])+"\n" for d in spec.get("devices",[])}

def render_drawio(spec,title="Network Topology"):
    cells=['<mxCell id="0"/><mxCell id="1" parent="0"/>'];ids={}
    for i,d in enumerate(spec.get("devices",[]),start=2):
        ids[d["name"]]=i;x=d.get("x",100+(i%6)*180);y=d.get("y",100+(i//6)*140)
        cells.append(f'<mxCell id="{i}" value="{html.escape(str(d["name"]))}" style="rounded=1;whiteSpace=wrap;html=1;" vertex="1" parent="1"><mxGeometry x="{x}" y="{y}" width="140" height="60" as="geometry"/></mxCell>')
    next_id=len(ids)+2
    for l in spec.get("links",[]):
        if l.get("a") in ids and l.get("b") in ids:
            cells.append(f'<mxCell id="{next_id}" edge="1" parent="1" source="{ids[l["a"]]}" target="{ids[l["b"]]}"><mxGeometry relative="1" as="geometry"/></mxCell>');next_id+=1
    return f'<mxfile host="app.diagrams.net"><diagram name="{html.escape(title)}"><mxGraphModel><root>{"".join(cells)}</root></mxGraphModel></diagram></mxfile>\n'
