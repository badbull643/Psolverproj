"""Follow-up on the same transfer tasks after observing scheduling interference."""
from cp85_experiment import Research,SEEDS,CAP,dump,exam,wire,restore
from verify_cp85 import read
from psolve.b_revision import optimize


def main():
    result={}
    for seed in SEEDS:
        s=Research.load(read(seed))
        plan,records=optimize(s,CAP)
        print(seed,[(w,c) for w,c,_ in records],flush=True)
        adapted=('chain',*(job for job in s.plan[1:] if job[0]=='copy'),*plan[1:])
        result[seed]=dict(records=wire(records),chosen=wire(plan),
                          revised=exam(s,plan,CAP),copies=exam(s,adapted,CAP),
                          larger=exam(s,plan,4*CAP))
        print(flush=True)
    dump('revision',result)


if __name__=='__main__': main()
