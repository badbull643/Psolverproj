from study import *
def main():
    start=now();q=load('main.json');L=[tuple(map(tuple,t)) for t in q['reps']]
    E=language(5);t=now()
    print('structures',len(E),flush=True)
    masks={}
    for g in E:
        z=truth(L,g)
        if z not in masks:masks[z]=g
    rows=list(masks.items());print('distinct signatures',len(rows))
    save('five.json',rows);save('five_ns.json',[t-start,now()-t])
if __name__=='__main__':main()
