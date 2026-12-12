"""Optional exploratory supplement. All distinct development misses of fixed greedy."""
import qwen52 as q
import compare
from tasks import draw
def build():
 base=q.locked()
 records=[];seen=set()
 for i,x in enumerate(draw(520026)):
  A=x['answers'];code,D=compare.policy(A,'greedy',False)
  opt=len(q.exact(A)[0])
  if D!=None and len(code)==opt:continue
  if tuple(A) in seen:continue
  seen.add(tuple(A))
  records.append(dict(id=x['id'],index=i,group='greedy_misses',answers=A))
 jobs=[dict(id=x['id'],arm=a,prompt=q.sha(q.prompt(x['answers']).encode())) for x in records for a in ('syntax','obligation')]
 q.Random(520053).shuffle(jobs)
 base.update(version='52.stress',rows=records,jobs=jobs)
 base['sources']['stress.py']=q.sha((q.ROOT/'stress.py').read_text(encoding='utf8').encode())
 return base
def locked():
 p=build();q.require(p==q.load(q.ROOT/'STRESS_LOCK.json'),'stress lock mismatch');return p
def main():
 ap=q.argparse.ArgumentParser();ap.add_argument('command',choices=['run','review']);ap.add_argument('--input')
 ap.add_argument('--model');ap.add_argument('--gpu',type=int,default=-1)
 a=ap.parse_args();p=locked();d=q.ROOT/'private_stress_v52';target=d/'STRESS_RESULTS_V52.zip'
 if a.command=='review':
  from review import review
  return review(a.input or target,p,True)
 ret=q.run(a,p,d)
 if not ret:
  (d/'DISCOVERY_RESULTS_V52.zip').replace(target)
  print('For this separate stress test return the renamed file:',target)
 return ret
if __name__=='__main__':q.sys.exit(main())
