"""Experimental, deterministic receptor primitives; no execution or authorization."""
from dataclasses import dataclass
from datetime import datetime, timezone
from enum import Enum
import hashlib
import json
from typing import Any, Iterable

__version__ = "0.1.0.dev0"

def _json(value):
    def check(v):
        if v is None or type(v) in (bool,int,float,str): return
        if isinstance(v,list):
            for x in v: check(x)
            return
        if isinstance(v,dict) and all(type(k) is str for k in v):
            for x in v.values(): check(x)
            return
        raise TypeError("Only JSON values with string object keys are supported")
    check(value)
    return json.dumps(value,sort_keys=True,separators=(",",":"),ensure_ascii=True,allow_nan=False)

def _text(v):
    if not isinstance(v,str) or not v.strip(): raise ValueError("Nonempty string required")
    return v

def _utc(v):
    if not isinstance(v,datetime) or v.utcoffset() is None: raise ValueError("Timezone-aware datetime required")
    return v.astimezone(timezone.utc)

class Status(str,Enum):
    SATISFIED="SATISFIED"
    UNSATISFIED="UNSATISFIED"
    UNKNOWN="UNKNOWN"

@dataclass(frozen=True)
class EventRef:
    source: str
    id: str
    sha256: str

@dataclass(frozen=True,init=False)
class Event:
    source: str
    id: str
    type: str
    subject: str
    version: str
    observed_at: datetime
    valid_until: datetime
    _data: str
    reference: EventRef
    def __init__(self, *, source, id, type, subject, version, observed_at, valid_until, data):
        for k,v in (("source",source),("id",id),("type",type),("subject",subject),("version",version)):
            object.__setattr__(self,k,_text(v))
        observed_at,valid_until=_utc(observed_at),_utc(valid_until)
        if valid_until<=observed_at: raise ValueError("Expiry must follow observation")
        if not isinstance(data,dict): raise ValueError("Event data must be a JSON object")
        object.__setattr__(self,"observed_at",observed_at)
        object.__setattr__(self,"valid_until",valid_until)
        object.__setattr__(self,"_data",_json(data))
        payload=dict(source=source,id=id,type=type,subject=subject,version=version,observed_at=observed_at.isoformat(),valid_until=valid_until.isoformat(),data=json.loads(self._data))
        object.__setattr__(self,"reference",EventRef(source,id,hashlib.sha256(_json(payload).encode("ascii")).hexdigest()))
    @property
    def data(self):return json.loads(self._data)

@dataclass(frozen=True,init=False)
class Condition:
    field: str
    _expected: str
    def __init__(self,field,expected):
        object.__setattr__(self,"field",_text(field))
        object.__setattr__(self,"_expected",_json(expected))
    @property
    def expected(self):return json.loads(self._expected)

@dataclass(frozen=True)
class Receptor:
    id: str
    event_type: str
    subject: str
    sources: tuple[str,...]
    version: str
    max_age_seconds: int
    conditions: tuple[Condition,...]
    def __post_init__(self):
        for v in (self.id,self.event_type,self.subject,self.version):_text(v)
        if not isinstance(self.sources,tuple) or not self.sources:raise ValueError("Explicit source tuple required")
        for s in self.sources:_text(s)
        if type(self.max_age_seconds) is not int or self.max_age_seconds<=0:raise ValueError("Positive integer max_age_seconds required")
        if not isinstance(self.conditions,tuple) or not self.conditions or not all(isinstance(c,Condition) for c in self.conditions):raise ValueError("Nonempty condition tuple required")
        if len({c.field for c in self.conditions})!=len(self.conditions):raise ValueError("Duplicate condition field")
    @property
    def fingerprint(self):
        return hashlib.sha256(_json(dict(id=self.id,event_type=self.event_type,subject=self.subject,sources=sorted(set(self.sources)),version=self.version,max_age_seconds=self.max_age_seconds,conditions=[{"field":c.field,"expected":c.expected} for c in sorted(self.conditions,key=lambda c:c.field)])).encode("ascii")).hexdigest()

@dataclass(frozen=True)
class Observation:
    receptor_id: str
    receptor_sha256: str
    status: Status
    reasons: tuple[str,...]

@dataclass(frozen=True)
class Perception:
    event: EventRef
    evaluated_at: datetime
    observations: tuple[Observation,...]
    @property
    def activated(self):return tuple(o.receptor_id for o in self.observations if o.status is Status.SATISFIED)
    def to_dict(self):
        return {"schema":"sensory.development-receipt/0.1","event":{"source":self.event.source,"id":self.event.id,"sha256":self.event.sha256},"evaluated_at":self.evaluated_at.isoformat(),"authorization":"NOT_EVALUATED","activated":list(self.activated),"observations":[{"receptor_id":o.receptor_id,"receptor_sha256":o.receptor_sha256,"status":o.status.value,"reasons":list(o.reasons)} for o in self.observations]}

def _observe(event:Event,r:Receptor,now:datetime)->Observation:
    def obs(status,*reasons):return Observation(r.id,r.fingerprint,status,tuple(reasons))
    if event.type!=r.event_type:return obs(Status.UNSATISFIED,"EVENT_TYPE_MISMATCH")
    if event.subject!=r.subject:return obs(Status.UNSATISFIED,"SUBJECT_MISMATCH")
    if event.source not in r.sources:return obs(Status.UNKNOWN,"SOURCE_NOT_ACCEPTED")
    if event.observed_at>now:return obs(Status.UNKNOWN,"FUTURE_OBSERVATION")
    if event.valid_until<=now or (now-event.observed_at).total_seconds()>r.max_age_seconds:return obs(Status.UNKNOWN,"STALE_OBSERVATION")
    if event.version!=r.version:return obs(Status.UNSATISFIED,"VERSION_MISMATCH")
    data=event.data
    mismatch=[c.field for c in r.conditions if c.field in data and _json(data[c.field])!=c._expected]
    missing=[c.field for c in r.conditions if c.field not in data]
    if mismatch:return obs(Status.UNSATISFIED,*( "VALUE_MISMATCH:"+k for k in mismatch))
    if missing:return obs(Status.UNKNOWN,*( "MISSING_FIELD:"+k for k in missing))
    return obs(Status.SATISFIED,"EXPLICIT_CONDITIONS_MATCH")

def perceive(event:Event,receptors:Iterable[Receptor],*,now:datetime)->Perception:
    """Observe only. A match is never permission, a signature, or a tool call."""
    now=_utc(now)
    if not isinstance(event,Event):raise TypeError("Event required")
    receptors=tuple(receptors)
    if not all(isinstance(r,Receptor) for r in receptors):raise TypeError("Receptor required")
    if len({r.id for r in receptors})!=len(receptors):raise ValueError("Duplicate receptor id")
    return Perception(event.reference,now,tuple(_observe(event,r,now) for r in receptors))
