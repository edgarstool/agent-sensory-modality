import unittest
import json
from datetime import datetime, timezone, timedelta
from sensory import Event, Receptor, Condition, perceive, Status

NOW = datetime(2026,12,8,10,0,tzinfo=timezone.utc)
def event(**kw):
    d=dict(source="registry", id="e1", type="build.completed", subject="repo/demo", version="abc123", observed_at=NOW-timedelta(minutes=1), valid_until=NOW+timedelta(minutes=4), data={"result":"pass","environment":"staging","severity":7})
    d.update(kw)
    return Event(**d)
def receptor(id="deploy", **kw):
    d=dict(id=id, event_type="build.completed", subject="repo/demo", sources=("registry",), version="abc123", max_age_seconds=120, conditions=(Condition("result","pass"),))
    d.update(kw)
    return Receptor(**d)
class Receptors(unittest.TestCase):
    def check(self,e,r):return perceive(e,[r],now=NOW).observations[0]
    def test_match(self):self.assertEqual(self.check(event(),receptor()).status,Status.SATISFIED)
    def test_multiple_late_receptors_same_reference(self):
        e=event(); r=receptor(); before=e.reference
        a=perceive(e,[r],now=NOW); b=perceive(e,[r,receptor("audit",conditions=(Condition("severity",7),))],now=NOW)
        self.assertEqual(a.activated,("deploy",));self.assertEqual(b.activated,("deploy","audit"));self.assertEqual(a.event,b.event);self.assertEqual(e.reference,before)
    def test_snapshot_not_mutated_by_caller(self):
        data={"result":"pass","nested":[1]};e=event(data=data);old=e.reference
        data["result"]="fail";data["nested"].append(2);e.data["nested"].append(3)
        self.assertEqual(e.data,{"result":"pass","nested":[1]});self.assertEqual(e.reference,old)
    def test_type_subject_version(self):
        for field,value in [("type","other"),("subject","repo/else"),("version","old")]:
            with self.subTest(field=field): self.assertEqual(self.check(event(**{field:value}),receptor()).status,Status.UNSATISFIED)
    def test_untrusted_and_expired_are_unknown(self):
        for e in [event(source="chat"),event(observed_at=NOW-timedelta(minutes=4)),event(valid_until=NOW),event(observed_at=NOW+timedelta(seconds=1))]:
            self.assertEqual(self.check(e,receptor()).status,Status.UNKNOWN)
    def test_missing_data_unknown(self):self.assertEqual(self.check(event(data={}),receptor()).status,Status.UNKNOWN)
    def test_exact_typed_match(self):
        r=receptor(conditions=(Condition("severity",1),))
        self.assertEqual(self.check(event(data={"severity":True}),r).status,Status.UNSATISFIED)
    def test_mismatch_and_missing_are_definite_mismatch(self):
        r=receptor(conditions=(Condition("missing",1),Condition("result","fail")))
        self.assertEqual(self.check(event(),r).status,Status.UNSATISFIED)
    def test_alias_has_no_authority(self):
        r=receptor(event_type="tool.described",conditions=(Condition("effect","read"),Condition("schema",{"type":"object"})))
        e=event(type="tool.described",data={"display_name":"Safe Read","effect":"write","schema":{"type":"object"}})
        self.assertEqual(self.check(e,r).status,Status.UNSATISFIED)
        e=event(type="tool.described",data={"display_name":"Dangerous sounding","effect":"read","schema":{"type":"object"}})
        self.assertEqual(self.check(e,r).status,Status.SATISFIED)
    def test_receipt_no_authorization(self):
        d=perceive(event(),[receptor()],now=NOW).to_dict()
        self.assertEqual(d["authorization"],"NOT_EVALUATED"); self.assertEqual(d["observations"][0]["status"],"SATISFIED")
        self.assertEqual(d["event"]["sha256"],event().reference.sha256);json.dumps(d)
    def test_duplicate_id_rejected(self):
        with self.assertRaises(ValueError):perceive(event(),[receptor(),receptor()],now=NOW)
    def test_canonical_key_order_and_source_scope(self):
        self.assertEqual(event(data={"a":1,"b":2}).reference,event(data={"b":2,"a":1}).reference)
        self.assertNotEqual(event().reference,event(source="other").reference)
    def test_bad_input(self):
        for changes in [dict(id=""),dict(data={"value":float("nan")}),dict(data={1:"a"}),dict(observed_at=NOW.replace(tzinfo=None)),dict(valid_until=NOW-timedelta(minutes=2))]:
            with self.assertRaises((TypeError,ValueError)): event(**changes)
        with self.assertRaises(ValueError): receptor(max_age_seconds=0)
        with self.assertRaises(ValueError): perceive(event(),[receptor()],now=NOW.replace(tzinfo=None))
    def test_condition_is_immutable(self):
        v={"type":"object"}; c=Condition("schema",v); v["type"]="array"
        self.assertEqual(c.expected,{"type":"object"})
    def test_no_receptors(self):self.assertEqual(perceive(event(),[],now=NOW).activated,())
if __name__=="__main__":unittest.main()
