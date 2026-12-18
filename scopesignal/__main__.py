import argparse
import json
import os
from pathlib import Path
from .engine import Engine

ROOT=Path(__file__).resolve().parent.parent

def load():
    return tuple(json.loads((ROOT/'examples'/name).read_text()) for name in ('project.json','events.json'))

def main():
    p=argparse.ArgumentParser(description='ScopeSignal event replay')
    p.add_argument('--mode',choices=['live','offline'],default='live')
    p.add_argument('--output',default='submission/traces.json')
    p.add_argument('--serve',action='store_true')
    p.add_argument('--project',type=Path,help='Path to project JSON')
    p.add_argument('--events',type=Path,help='Path to event stream JSON')
    p.add_argument('--port',type=int,default=8765)
    args=p.parse_args()
    project, events=load()
    if args.project:
        project=json.loads(args.project.read_text())
    if args.events:
        events=json.loads(args.events.read_text())
    if args.mode=='live':
        if not any(os.environ.get(k) for k in ('SCOPESIGNAL_API_KEY','GEMINI_API_KEY','OPENAI_API_KEY')):
            p.error('Configure SCOPESIGNAL_API_KEY, GEMINI_API_KEY or OPENAI_API_KEY for live mode.')
        try:
            import deepagents, langchain_openai
        except ImportError:
            p.error('Install dependencies with python -m pip install -r requirements.txt.')
    if args.serve:
        from .server import serve
        serve(args.mode,args.port,project,events)
        return
    engine=Engine(project,args.mode)
    mismatches=0
    for event in events:
        engine.project['user'].update(event.get('profile',{}))
        result=engine.process(event)
        passed='expected' not in event or result['status']==event['expected']
        mismatches+=not passed
        print(f"{event['id']} {result['status']:10} {'PASS' if passed else 'FAIL'} {result['reason']}")
        if event['id']=='e03' and result['status']=='draft':
            engine.approve(result['id'],False)
    path=Path(args.output)
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps({'mode':args.mode,'records':engine.records,'outbox':engine.outbox,'mismatches':mismatches},indent=2,ensure_ascii=False))
    print(f'{len(events)-mismatches}/{len(events)} scenario expectations matched; {len(engine.records)} records saved to {path}')
    raise SystemExit(bool(mismatches))

if __name__=='__main__': main()
