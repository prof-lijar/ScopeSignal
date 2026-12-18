import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Lock
from .engine import Engine

STATIC=Path(__file__).parent/'static'


def serve(mode,port,project,events):
    engine=Engine(project,mode)
    cursor=0
    lock=Lock()

    class Handler(BaseHTTPRequestHandler):
        def send_json(self, data, status=200):
            body=json.dumps(data,ensure_ascii=False).encode()
            self.send_response(status)
            self.send_header('Content-Type','application/json; charset=utf-8')
            self.send_header('Content-Length',str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def snapshot(self):
            return {'project':engine.project,'events':[{k:v for k,v in e.items() if k!='expected'} for e in events], 'cursor':cursor,'records':engine.records,'outbox':engine.outbox,'mode':mode}

        def do_GET(self):
            if self.path=='/api/state':
                with lock:
                    self.send_json(self.snapshot())
            elif self.path in ('/','/index.html'):
                body=(STATIC/'index.html').read_bytes()
                self.send_response(200)
                self.send_header('Content-Type','text/html; charset=utf-8')
                self.end_headers()
                self.wfile.write(body)
            else:
                self.send_error(404)

        def do_POST(self):
            nonlocal cursor,engine
            try:
                size=int(self.headers.get('Content-Length',0))
                if size>50000: raise ValueError('Request too large')
                data=json.loads(self.rfile.read(size) or b'{}')
                with lock:
                    if self.path=='/api/next':
                        if cursor>=len(events): raise ValueError('Replay complete')
                        event=events[cursor]
                        engine.project['user'].update(event.get('profile',{}))
                        engine.process(event)
                        cursor+=1
                    elif self.path=='/api/decision':
                        if type(data.get('approve')) is not bool: raise ValueError('Approval must be boolean')
                        engine.approve(data['id'],data['approve'])
                    elif self.path=='/api/profile':
                        value=data['courtesy_hours']
                        if type(value) is not int or not 0<=value<=24: raise ValueError('Courtesy hours must be 0–24')
                        engine.project['user']['courtesy_hours']=value
                    elif self.path=='/api/reset':
                        engine=Engine(project,mode)
                        cursor=0
                    else:
                        self.send_error(404)
                        return
                    self.send_json(self.snapshot())
            except (ValueError,KeyError,TypeError) as exc:
                self.send_json({'error':str(exc)},400)

    print(f'ScopeSignal {mode} mode: http://127.0.0.1:{port}',flush=True)
    ThreadingHTTPServer(('127.0.0.1',port),Handler).serve_forever()
