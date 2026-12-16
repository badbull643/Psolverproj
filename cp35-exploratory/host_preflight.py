"""Run only the frozen CP35 isolation probe on a disclosed trivial mission.

No formal campaign, no math solving, no independent custody attestation.
Run as an ordinary user inside the proposed Linux VM. Runtime inventory
stays private on that machine; print only the project-relevant digest/status.
"""
import argparse,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent/'v212_self_application'
sys.path.insert(0,str(ROOT/'engineering'))
import candidate_readiness as CR
import discovery_campaign as DC
import build_runtime_image as RI

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('directory',type=Path,help='fresh local diagnostic directory; do not publish its private inventory')
    args=p.parse_args();base=args.directory.resolve()
    f=DC.freeze()
    base.mkdir(parents=True,exist_ok=False)
    CR.save(base/'input.json',dict(schema='psolver-v185',kind='evaluate',parameters={},term='True'))
    CR.save(base/'config.json',f['cold_config'])
    stage=base/'stage';manifest=CR.prepare(stage,base/'input.json',base/'config.json')
    runtime=base/'image';inv=RI.build(runtime)
    CR.save(base/'runtime-inventory.json',inv)
    passed=CR.probe(stage,manifest,base/'probe',runtime,inv['sha256'])
    result=CR.read(base/'probe'/'probe.json')
    print(json.dumps(dict(schema='psolver-cp35-host-diagnostic-1',primary_launched=False,
        independent_custody=False,source_sha256=f['source_sha256'],
        runtime_sha256=inv['sha256'],status=result['status'],
        returncode=result['returncode'],
        reason=None if passed else 'Actual CP35 denial probe failed; examine the diagnostic probe.json locally.'),indent=2))
    return 0 if passed else 2
if __name__=='__main__':raise SystemExit(main())
