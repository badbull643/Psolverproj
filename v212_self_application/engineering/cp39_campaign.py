"""CP39 independent campaign adapter, preserving CP35's immutable tooling.

This module never executes an unisolated mission. A new freeze pins the CP38
source; the formal protocol uses the original isolation controller, with a
new verifier that checks construction startup and catalogue cardinality.
"""
import json,subprocess,sys
import candidate_readiness as CR
import discovery_campaign as DC
import campaign_score as CS
DC.FREEZE=DC.ROOT/'protocol'/'CP39_CANDIDATE.json'
DC.FREEZE_SHA='cf0f80b744b8435cd918eed50a35d2ec583cb74e06ac037268be0e1a2500b638'
DC.TOOLING=('engineering/candidate_readiness.py','engineering/discovery_campaign.py',
            'engineering/campaign_score.py','engineering/build_runtime_image.py',
            'engineering/cp39_campaign.py','engineering/cp39_campaign_replay.py',
            'docs/CP39_DISCOVERY_PROTOCOL.md','protocol/CP39_CANDIDATE.json',
            'protocol/CP39_INPUT_TEMPLATE.json')

def freeze():
    raw=DC.FREEZE.read_bytes();f=json.loads(raw)
    DC.require(CR.sha(raw)==DC.FREEZE_SHA and f['schema']=='psolver-discovery-freeze-1','unfrozen CP39 protocol')
    DC.require(CR.source_inventory(CR.SOURCE)==f['source_files'] and CR.sha(CR.canonical(f['source_files']))==f['source_sha256'],'source differs from published CP38')
    return f

def replay_case(stage,expected,out,limits):
    CR.check(stage,expected)
    script=DC.ROOT/'engineering'/'cp39_campaign_replay.py'
    r=subprocess.run([sys.executable,'-I','-B','-S',str(script),str(stage.resolve()),str(out.resolve()),json.dumps(limits)],
                     capture_output=True,text=True,stdin=subprocess.DEVNULL,env={'PATH':'/usr/bin:/bin'},timeout=limits['wall_seconds']+20)
    if r.returncode!=0:raise ValueError('external replay failed: '+r.stderr[-2000:])
    return json.loads(r.stdout)

DC.freeze=freeze
DC.replay_case=replay_case

if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1] in ('template','score'):CS.main()
    else:DC.main()
