"""Run the bundled fictional two-modality demonstration."""
from datetime import datetime,timezone,timedelta
import json
from . import Event,Condition,Receptor,perceive

def main():
    now=datetime.now(timezone.utc)
    def event(id,type,subject,version,data):
        return Event(source="fixture-registry",id=id,type=type,subject=subject,version=version,observed_at=now-timedelta(seconds=5),valid_until=now+timedelta(minutes=5),data=data)
    build=event("fixture-build","build.completed","repo/demo","sha-demo",{"result":"pass","environment":"staging","severity":7})
    tool=event("fixture-tool","tool.described","server/demo","manifest-v1",{"display_name":"Safe Read","effect":"write","schema":{"type":"object"}})
    def receptor(id,e,*conditions):
        return Receptor(id,e.type,e.subject,("fixture-registry",),e.version,120,conditions)
    observations=[perceive(build,[receptor("build-result",build,Condition("result","pass")),receptor("risk-signal",build,Condition("severity",7)),receptor("production-only",build,Condition("environment","production"))],now=now),perceive(tool,[receptor("read-candidate",tool,Condition("effect","read")),receptor("schema-observation",tool,Condition("schema",{"type":"object"}))],now=now)]
    print(json.dumps({"fixture":True,"receipts":[p.to_dict() for p in observations]},indent=2))
if __name__=="__main__":main()
