import copy
import hashlib
import json
from datetime import datetime, timezone
from .agent import deep_judge, local_judge


def now():
    return datetime.now(timezone.utc).isoformat()


class Engine:
    def __init__(self, project, mode='live'):
        self.project = copy.deepcopy(project)
        self.mode = mode
        self.history = {}
        self.seen = {}
        self.records = []
        self.outbox = []

    def process(self, event):
        event = {k: copy.deepcopy(v) for k,v in event.items() if k not in ('expected','profile')}
        thread = event['thread']
        prior = self.history.get(thread, {})
        calls = []
        project = copy.deepcopy(self.project)
        def read(key):
            value = {'message':event, 'project':project, 'history':prior}[key]
            calls.append({'tool': 'read_'+key, 'output': copy.deepcopy(value)})
            return copy.deepcopy(value)
        record = {'id': f'r{len(self.records)+1:03}', 'timestamp':now(), 'mode':self.mode,
                  'event':event, 'profile':project['user'], 'tools':calls, 'status':'hold', 'reason':'', 'evidence':[], 'draft':None}
        def finish(status, reason):
            record.update(status=status, reason=reason)
            self.records.append(record)
            return record
        digest = hashlib.sha256(json.dumps(event, sort_keys=True).encode()).hexdigest()
        if event['id'] in self.seen:
            return finish('silent' if self.seen[event['id']] == digest else 'hold', 'Previously seen event ID.' if self.seen[event['id']] == digest else 'Conflicting event ID; manual review required.')
        if event['revision'] <= prior.get('revision',0):
            self.seen[event['id']] = digest
            return finish('silent', 'Stale revision; current thread state is newer.')
        try:
            judgment = (deep_judge if self.mode == 'live' else local_judge)(event,read)
            record['judgment'] = judgment
            if {c['tool'] for c in calls} != {'read_message','read_project','read_history'}:
                raise ValueError('Missing required evidence reads')
            evidence = judgment['evidence']
            sources = [event['text']] + [s['text'] for s in project['scope']]
            if not evidence or not all(any(q and q in source for source in sources) for q in evidence):
                raise ValueError('Evidence verification failed')
            if not any(q in event['text'] for q in evidence):
                raise ValueError('Original message evidence missing')
            record['evidence'] = evidence
            catalog = {i['id']:i for i in project['catalog']}
            items = [catalog[k] for k in sorted(set(judgment['items']))]
            for item in items:
                clause = next(s['text'] for s in project['scope'] if s['id'] == item['scope'])
                if clause not in evidence:
                    raise ValueError('Missing exact scope citation')
        except Exception as exc:
            return finish('hold', f'Judgment unavailable: {type(exc).__name__}. Retry after checking configuration.')
        self.seen[event['id']] = digest
        intent = judgment['intent']
        signature = [i['id'] for i in items]
        if intent == 'irrelevant':
            self.history[thread] = {**prior,'revision':event['revision']}
            return finish('silent','No actionable request; existing state preserved.')
        if intent == 'cancel':
            self._supersede(prior)
            self.history[thread] = {'revision':event['revision'],'signature':[], 'status':'cancelled'}
            return finish('cancelled' if prior.get('signature') else 'silent','Client withdrew request; pending draft revoked.')
        if intent == 'uncertain' or judgment['unknown'] or not items:
            self._supersede(prior)
            self.history[thread] = {'revision':event['revision'],'signature':[], 'status':'hold'}
            return finish('hold','Unclear or unestimated work; review manually before quoting.')
        if signature == prior.get('signature'):
            self.history[thread] = {**prior,'revision':event['revision']}
            return finish('silent','Same requested features already handled in this thread.')
        self._supersede(prior)
        state = {'revision':event['revision'],'signature':signature,'record_id':record['id']}
        self.history[thread] = state
        extras = [i for i in items if not i['included']]
        hours = sum(i['hours'] for i in extras)
        user = project['user']
        fee = hours * user['rate_krw']
        overflow = max(0,hours-user['remaining_hours'])
        record['impact'] = {'hours':hours,'fee_krw':fee,'overflow_hours':overflow,'items':[i['label'] for i in extras]}
        if not extras or (hours <= user['courtesy_hours'] and not overflow):
            state['status'] = 'silent'
            return finish('silent','Included in agreed scope or within your courtesy allowance and capacity.')
        labels = ', '.join(i['label'] for i in extras)
        # Compose the estimate from the trusted catalog rather than model-generated numbers.
        record['draft'] = f"Hi {event['sender'].split(' / ')[0]},\n\nThanks for the update! {labels} would be additional to our agreed scope. My estimate is {hours} hours (KRW {fee:,}). " + (f"It exceeds the {user['remaining_hours']} hours available before launch by {overflow} hours. We can keep the current launch and schedule the addition afterward, or review the date together. " if overflow else 'We can discuss adding it within the available schedule. ') + 'Would you like to proceed with a separate change request?\n\nBest,\n'+user['name']
        record['agent_reply'] = judgment['reply']
        record['scope_refs'] = [s for s in project['scope'] if s['id'] in {i['scope'] for i in extras}]
        state['status'] = 'pending'
        return finish('draft','Additional effort exceeds your personal limits; approval required.')

    def _supersede(self, prior):
        if prior.get('status') == 'pending':
            for record in self.records:
                if record['id'] == prior['record_id']:
                    record['approval'] = 'superseded'

    def approve(self, record_id, approve):
        record = next((r for r in self.records if r['id']==record_id),None)
        if not record or record['status']!='draft':
            raise ValueError('No draft for this record')
        state=self.history[record['event']['thread']]
        if state.get('record_id')!=record_id or state['status']!='pending':
            raise ValueError('Draft is stale or already decided')
        decision='approved' if approve else 'rejected'
        state['status']=decision
        record['approval']=decision
        if approve:
            self.outbox.append({'record_id':record_id,'draft':record['draft'],'destination':'local simulated outbox'})
        entry={'id':f'r{len(self.records)+1:03}','timestamp':now(),'mode':self.mode,'status':decision,'reason':'Explicit user decision; '+('saved to local simulated outbox.' if approve else 'no outbox entry created.'),'record_id':record_id,'tools':[],'evidence':[],'draft':None}
        self.records.append(entry)
        return entry
