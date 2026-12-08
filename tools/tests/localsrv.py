# Python-Nachbau des Kotlin-Servers (gleiche Endpunkte) nur zum Testen
import sys,json,threading,time
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from urllib.parse import urlparse,parse_qs
R={};L=threading.Condition()
class H(SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
    def js(self,o):
        b=json.dumps(o).encode();self.send_response(200);self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b)
    def do_GET(self):
        u=urlparse(self.path);q=parse_qs(u.query)
        if u.path=='/ip':
            b=b'192.168.1.50';self.send_response(200);self.send_header('Content-Length','11');self.end_headers();self.wfile.write(b);return
        if u.path=='/code':
            b=b'QWERTY';self.send_response(200);self.send_header('Content-Length','6');self.end_headers();self.wfile.write(b);return
        if u.path=='/poll':
            t=q.get('t',['x'])[0];since=int(q.get('since',['-1'])[0])
            with L:
                r=R.setdefault(t,{'seq':0,'m':[]})
                if since<0:return self.js({'seq':r['seq'],'m':[]})
                end=time.time()+20
                while r['seq']<=since and time.time()<end:L.wait(1)
                return self.js({'seq':r['seq'],'m':[x for s,x in r['m'] if s>since]})
        return super().do_GET()
    def do_POST(self):
        u=urlparse(self.path);q=parse_qs(u.query);n=int(self.headers.get('Content-Length',0));body=self.rfile.read(n).decode()
        if u.path=='/send':
            with L:
                r=R.setdefault(q.get('t',['x'])[0],{'seq':0,'m':[]});r['seq']+=1;r['m'].append((r['seq'],body));r['m']=r['m'][-200:];L.notify_all()
            self.send_response(200);self.send_header('Content-Length','0');self.end_headers()
ThreadingHTTPServer(('127.0.0.1',8765),H).serve_forever()
