"""Tiny stdio JSON-RPC client for auris-mcp.
Usage: python mcp.py <calls.json>   where calls.json = [[tool, args], ...]
or imported: Client().call(name, args)"""
import json, subprocess, sys, os
EXE = os.environ.get("AURIS_MCP", "auris-mcp")
class Client:
    def __init__(self):
        self.p = subprocess.Popen([EXE], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=open(os.devnull,'w'), encoding='utf-8', bufsize=1)
        self.i = 0
        self.req("initialize", {"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"cli","version":"0"}})
        self.send({"jsonrpc":"2.0","method":"notifications/initialized"})
    def send(self, m):
        self.p.stdin.write(json.dumps(m)+"\n"); self.p.stdin.flush()
    def req(self, method, params):
        self.i += 1
        self.send({"jsonrpc":"2.0","id":self.i,"method":method,"params":params})
        while True:
            line = self.p.stdout.readline()
            if not line: raise RuntimeError("closed")
            m = json.loads(line)
            if m.get("id") == self.i: return m
    def call(self, name, args):
        r = self.req("tools/call", {"name":name,"arguments":args})
        if "error" in r: return {"rpc_error": r["error"]}
        res = r["result"]
        out = []
        for c in res.get("content", []):
            t = c.get("text")
            try: out.append(json.loads(t))
            except Exception: out.append(t)
        v = out[0] if len(out)==1 else out
        if res.get("isError"): return {"isError": True, "content": v}
        return v
if __name__ == "__main__":
    c = Client()
    if sys.argv[1] == "list":
        r = c.req("tools/list", {})
        for t in r["result"]["tools"]:
            print(t["name"], "-", (t.get("description") or "")[:150].replace("\n"," "))
        sys.exit()
    calls = json.load(open(sys.argv[1], encoding='utf-8'))
    for name, args in calls:
        print("=== ", name)
        print(json.dumps(c.call(name, args), ensure_ascii=False, indent=1))
