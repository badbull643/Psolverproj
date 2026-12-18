from distinguish_growth import *
def main():
    a=Arena()
    c1=load_c1(a)
    evidence=json.loads(Path(__file__).with_name('collision.json').read_text())
    f,s=next(row['case'] for row in evidence if row['case'])
    insist(judge((f,s)) and not evaluate(c1,(f,s)))
    forward,reverse=getrows()
    surviving=[r for r in reverse if not interpret(make(a,r[2]),f)]
    print(len(reverse),len(surviving))
    winners=[]
    for i,row in enumerate([forward[0],surviving[0]],2):
        print(row[:3])
        winners.append(a.call('definition',a.atom('C'+str(i)),make(a,row[2])))
    # An explicit B representation of the two guarded uses. No automatic axioms.
    new=a.call('candidate-rules',
        a.call('implies',a.call('and',winners[0],c1),a.atom('verdict')),
        a.call('implies',a.call('and',winners[1],a.atom('verdict')),c1))
    save('candidate_rules.json',a.pack(new))
if __name__=='__main__':
    main()
