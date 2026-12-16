#!/usr/bin/env python3
"""REST bridge for Flutter/mobile clients. MCP remains the AI-client interface."""
import json,os,sys
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from network_lab import validate,analyze,report_markdown,ping_matrix,subnet_plan,security_audit,failure_simulation,bill_of_materials,render_svg,render_drawio
TOKEN=os.environ.get("NETWORK_LAB_TOKEN","")
class Handler(BaseHTTPRequestHandler):
    def _send(self,obj,status=200):
        body=json.dumps(obj).encode();self.send_response(status);self.send_header("Content-Type","application/json");self.send_header("Content-Length",str(len(body)));self.end_headers();self.wfile.write(body)
    def do_GET(self):
        if self.path=="/health": return self._send({"ok":True,"service":"muse-network-lab","version":"3.1.0"})
        return self._send({"error":"not found"},404)
    def do_POST(self):
        if TOKEN and self.headers.get("Authorization")!=f"Bearer {TOKEN}": return self._send({"error":"unauthorized"},401)
        try:
            data=json.loads(self.rfile.read(int(self.headers.get("Content-Length",0))) or b"{}");spec=data.get("spec",data)
            routes={"/api/validate":lambda:validate(spec),"/api/analyze":lambda:analyze(spec),"/api/report":lambda:{"markdown":report_markdown(spec)},"/api/ping-matrix":lambda:ping_matrix(spec),"/api/security-audit":lambda:security_audit(spec),"/api/bill-of-materials":lambda:bill_of_materials(spec),"/api/svg":lambda:{"svg":render_svg(spec)},"/api/drawio":lambda:{"drawio":render_drawio(spec)},"/api/subnet-plan":lambda:subnet_plan(data["base_network"],data["requirements"]),"/api/simulate-failure":lambda:failure_simulation(spec,data["failed_device"])}
            if self.path not in routes: return self._send({"error":"not found"},404)
            return self._send(routes[self.path]())
        except Exception as e: return self._send({"error":str(e)},400)
    def log_message(self,*args): pass
if __name__=="__main__":
    host=os.environ.get("HOST","127.0.0.1");port=int(os.environ.get("PORT","8765"));print(f"Muse Network Lab REST on http://{host}:{port}");ThreadingHTTPServer((host,port),Handler).serve_forever()
