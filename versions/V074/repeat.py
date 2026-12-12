from run import *
def test():
    I=load('tasks');R=load('trial');Z={}
    for j in range(20):
        for i,k in enumerate(list(I)[::(-1 if j%4>=2 else 1)]):
            D=I[k];M=compile_rows(D);P,U=catalogue(D)
            for arm in (['screen','hybrid'] if (i+j)%2 else ['hybrid','screen']):
                r,t=once(D,arm)
                assert r==R[k+':'+arm]
                a=ns();z=branch(D,M,P,U,arm);b=ns()
                assert z['plan']==r['plan'] and z['cost']==r['cost']
                Z.setdefault(k+':'+arm,[]).append([sum(t),b-a])
    save('repeat_times',Z)
if __name__=='__main__':test()
