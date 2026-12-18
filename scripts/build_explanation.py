"""Build the ten-page explanation as a dependency-free PDF."""
from pathlib import Path
import textwrap

PAGES = [
('ScopeSignal','Protect the launch. Protect the relationship.', [('The project','A personal scope agent for independent web developers. It notices new client requests, checks the agreed scope, estimates their impact, and prepares an approval-ready reply.'),('Team','ScopeSignal | 2026 LangChain Personal Agent Hackathon'),('Core scenario','A Friday launch is five hours away from Minji\'s remaining capacity. A client asks for checkout. The agent identifies eight extra hours and proposes a separate change request.')]),
('01 / The person','Minji has no account manager.', [('Before','The freelancer reads each message, finds the scope agreement, recognizes new work, estimates its time and fee, and drafts a diplomatic response. Repeated requests force her to revisit the same judgment.'),('Her preferences','Goal: preserve the Friday launch. Rate: KRW 90,000 per hour. Remaining capacity: five hours. Courtesy allowance: one hour. Client communication remains her decision.'),('After','The agent presents the request, the agreed scope clause, estimated effort, capacity conflict, and a reply in one place. She reviews the relevant change and decides whether to approve it.')]),
('02 / Event to result','A real workflow, replayable locally.', [('Input','An incoming client message with a thread ID and revision. Local event replay makes the workflow deterministic to reproduce and is expressly permitted by the contest.'),('Deep Agents','Three read tools expose original message, project scope and personal preferences, and prior thread state. The agent produces structured intent, feature IDs, exact evidence, uncertainty, and a proposed reply opening.'),('Application','The policy validates all evidence, checks revision history and personal limits, computes the estimate from known catalog values, then prepares a change request or records silence.')]),
('03 / Normal operation','The small request that costs eight hours.', [('Client message','Could we also add payment checkout before Friday? The launch date is still fixed.'),('Scope S4','Payment checkout, authentication and analytics are excluded; quote separately.'),('Result','Checkout adds 8 hours at KRW 90,000 per hour = KRW 720,000. It exceeds five available hours by three. The proposed reply offers a separate change request and preserves the launch date.'),('Control','One human approval is required before any simulated delivery. A quote draft is immediately usable as a reply.')]),
('04 / Judgment','Silence is an intentional outcome.', [('Duplicate','A follow-up asks whether customers can pay on the site before Friday. The agent identifies the same catalog feature and the server suppresses a repeated notification.'),('Correction','The client withdraws checkout and asks for analytics tracking. The earlier pending draft is superseded. The new proposal covers 2 hours, KRW 180,000, with no capacity overflow.'),('Cancellation and decline','A rejected draft stays rejected when the same request arrives again. A cancelled request revokes its pending draft. Stale revisions and stale approvals cannot change the outbox.')]),
('05 / Personalization','Same request, different person-level decision.', [('One-hour courtesy allowance','Analytics tracking is outside scope and estimated at two hours. The request triggers an approval-ready quote.'),('Three-hour courtesy allowance','The same two-hour analytics request fits the user\'s courtesy policy and remaining capacity. The application records silence.'),('Evidence','The counterfactual uses identical event content and project scope in two Engine instances. A regression test checks both outcomes.')]),
('06 / Deep Agents','The agent reasons over source material.', [('Read tools','read_message: original revision. read_project: agreement, catalog and preferences. read_history: prior decision and approval status.'),('Core work','Deep Agents invokes these tools and returns a typed judgment with intent, requested feature IDs, unknown flag, exact source excerpts, rationale, and proposed opening.'),('Grounding','The server checks source substrings and requires each requested feature\'s exact scope clause. Estimates come from catalog hours and the user\'s rate. Unknown requests and failures are held for review.')]),
('07 / Control and trace','Evidence travels with every decision.', [('Approval','Only the current pending draft can be approved or rejected. A superseded, declined, cancelled, or already approved draft cannot be sent again. Approval writes only to a simulated local outbox.'),('Audit record','Input, timestamp, preferences, each read tool output, structured result, quotes, estimated impact, final status and reason are stored in JSON. Human decisions create separate audit records.'),('LangSmith','Optional tracing can be enabled using environment variables during the live Deep Agents run. The local audit history is always available.')]),
('08 / Reproducibility','10 scenarios. Six regression checks.', [('Offline results','10/10 expected event outcomes matched in the offline reference run. Eleven audit records include a rejected approval. Six regression tests passed.'),('Live evaluation','Run python -m scopesignal --mode live --output submission/live-traces.json with LiteLLM and a Gemini model or compatible gateway. Replay the UI at localhost:8765. The current workspace cannot install network dependencies or reach a model.'),('Coverage','Action, duplicate, corrected estimate, included work, thank-you, rejection, cancellation, unknown scope and changed courtesy preference. Live model accuracy remains to be measured.')]),
('09 / Submission and limits','Built for this hackathon.', [('New implementation','Deep Agents integration, policy engine, synthetic dataset, local browser UI, offline reference classifier, evaluation suite and submission materials were created for this project. Deep Agents, LangChain and LiteLLM are existing libraries.'),('Known limitations','Single-user in-memory state, finite estimate catalog, local replay, simulated outbox, no attachment parsing or field study. Estimates are illustrative. Live Gemini execution needs verification.'),('Reproduction','README, requirements, source, examples, tests, offline records and demo materials are in the Git repository. Final submission deadline: December 21, 2026, 20:00 KST. Competition URL: aifactory.space/ko/competitions/9326.')])]


def pdf_escape(text):
    return text.replace('\\','\\\\').replace('(','\\(').replace(')','\\)')


def page_stream(n, section, heading, groups):
    commands=[]
    def rect(x,y,w,h,color):
        commands.append(f'{color} rg {x} {y} {w} {h} re f')
    def t(x,y,text,size=13,bold=False,color='0.11 0.16 0.14'):
        commands.append(f'{color} rg BT /{"F2" if bold else "F1"} {size} Tf 1 0 0 1 {x} {y} Tm ({pdf_escape(text)}) Tj ET')
    rect(0,0,595,842,'0.96 0.97 0.94')
    rect(0,715,595,127,'0.08 0.24 0.18')
    t(43,803,'SCOPESIGNAL',13,True,'0.77 0.89 0.63')
    t(43,763,section,29,True,'1 1 1')
    t(43,689,heading,19,True)
    y=645
    for label,body in groups:
        lines=textwrap.wrap(body,78)
        height=42+18*len(lines)
        rect(42,y-height+15,511,height,'1 1 1')
        rect(42,y-height+15,4,height,'0.38 0.58 0.36')
        t(57,y-4,label,14,True,'0.10 0.32 0.22')
        for i,line in enumerate(lines): t(57,y-27-18*i,line,11.7)
        y-=height+13
    t(43,31,'2026 LangChain Personal Agent Hackathon  |  Team ScopeSignal',9)
    t(521,31,f'{n:02} / 10',9,True)
    return '\n'.join(commands).encode('latin-1')


def build():
    objects=[b'<< /Type /Catalog /Pages 2 0 R >>',b'',b'<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>',b'<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold >>']
    kids=[]
    for n,(section,heading,groups) in enumerate(PAGES,1):
        stream=page_stream(n,section,heading,groups)
        page_id=len(objects)+1; content_id=page_id+1; kids.append(f'{page_id} 0 R')
        objects.append(f'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Resources << /Font << /F1 3 0 R /F2 4 0 R >> >> /Contents {content_id} 0 R >>'.encode())
        objects.append(f'<< /Length {len(stream)} >>\nstream\n'.encode()+stream+b'\nendstream')
    objects[1]=f'<< /Type /Pages /Count {len(kids)} /Kids [{" ".join(kids)}] >>'.encode()
    result=bytearray(b'%PDF-1.4\n%\xe2\xe3\xcf\xd3\n'); offsets=[0]
    for i,obj in enumerate(objects,1):
        offsets.append(len(result));result.extend(f'{i} 0 obj\n'.encode()+obj+b'\nendobj\n')
    xref=len(result);result.extend(f'xref\n0 {len(offsets)}\n0000000000 65535 f \n'.encode())
    for offset in offsets[1:]:result.extend(f'{offset:010} 00000 n \n'.encode())
    result.extend(f'trailer\n<< /Size {len(offsets)} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n'.encode())
    Path('submission/ScopeSignal-explanation.pdf').write_bytes(result)

if __name__=='__main__':build()
