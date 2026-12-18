import copy
import unittest
from unittest.mock import patch
from scopesignal.__main__ import load
from scopesignal.engine import Engine


class EngineTests(unittest.TestCase):
    def setUp(self):
        self.project,self.events=load()
        self.engine=Engine(self.project,'offline')

    def process(self,i):
        return self.engine.process(self.events[i])

    def test_scenario_matrix(self):
        for event in self.events:
            self.engine.project['user'].update(event.get('profile',{}))
            result=self.engine.process(event)
            self.assertEqual(result['status'],event['expected'],event['id'])
            if event['id']=='e03':
                self.engine.approve(result['id'],False)
        self.assertEqual(self.engine.outbox,[])

    def test_correction_revokes_old_draft(self):
        first=self.process(0)
        self.process(1)
        second=self.process(2)
        self.assertEqual(first['approval'],'superseded')
        self.assertEqual(second['impact']['fee_krw'],180000)
        with self.assertRaises(ValueError): self.engine.approve(first['id'],True)
        self.engine.approve(second['id'],True)
        self.assertEqual(len(self.engine.outbox),1)
        with self.assertRaises(ValueError): self.engine.approve(second['id'],True)

    def test_exact_event_replay_and_conflict(self):
        initial=self.process(0)
        self.assertEqual(self.process(0)['status'],'silent')
        modified=copy.deepcopy(self.events[0]);modified['text']='Different content'
        self.assertEqual(self.engine.process(modified)['status'],'hold')
        self.assertIsNone(initial.get('approval'))

    def test_personalization_same_input(self):
        event=self.events[5]
        a=Engine(self.project,'offline'); b=Engine(self.project,'offline')
        b.project['user']['courtesy_hours']=3
        self.assertEqual(a.process(event)['status'],'draft')
        self.assertEqual(b.process(event)['status'],'silent')

    def test_evidence_required(self):
        def ungrounded(event,read):
            for key in ('message','project','history'): read(key)
            return {'intent':'request','items':['checkout'],'unknown':False,'evidence':['invented'], 'reply':'Sure','rationale':'bad'}
        with patch('scopesignal.engine.deep_judge',ungrounded):
            engine=Engine(self.project,'live')
            result=engine.process(self.events[0])
        self.assertEqual(result['status'],'hold')
        self.assertIsNone(result['draft'])
        self.assertEqual(engine.outbox,[])

    def test_cancel_and_stale_revision(self):
        draft=self.process(6)
        self.assertEqual(self.process(7)['status'],'cancelled')
        stale=copy.deepcopy(self.events[6]);stale['id']='late-delivery'
        self.assertEqual(self.engine.process(stale)['status'],'silent')
        with self.assertRaises(ValueError): self.engine.approve(draft['id'],True)

if __name__=='__main__': unittest.main()
