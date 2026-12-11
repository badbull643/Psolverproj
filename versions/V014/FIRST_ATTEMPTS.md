# Initial statement-based attempts, before solution comparison
All six selected; not blind. N154 already used Day 1. Search snippets had statements and solution links; official shortlist opening exposed first problem-list page, not a solution proof. Model prior exposure unknown. These are qualitative routes, not independent arms.

## P1
Write S_n=n b_n, b_n integer. Direct floor expansion leaves unknown fractional errors; simply replacing by approximate alpha n(n+1)/2 does not establish exact divisibility. Difference of normalized sums is integer and tends to alpha/2: b_n-b_{n-1}=(floor(n alpha)-b_{n-1})/n, while b_{n-1}=alpha n/2+O(1). Thus alpha/2 integer; converse immediate. This is a complete conventional proof; structural reading: discrete output separated from limit by positive lattice spacing.

## P2
Direct eventual gcd divisibility produces conditions g|a^n(a-1), g|b^n(b-1), but does not give a useful lower bound on g. Choose modulus M=ab+1, coprime to both a,b. For n congruent -1 modulo common multiplicative order, both expressions vanish mod M, hence M|g. For n congruent 0, M|a+1 and M|b+1, forcing a=b=1. Conversely gcd=2. Complete. Structural repair is to pick a modulus making both exponential residuals compatible; phase -1 forces a lower bound and phase 0 contradicts it.

## P3
Transition x -> k where k is occurrence index; each directed pair x->k at most once in tail. If finitely many values occurred, some value would repeat infinitely and its successors unbounded, contradiction. Infinitely many new values force infinitely many 1 outputs, so 1 occurs infinitely. More generally the recurrent set is an initial segment: k is recurrent iff infinitely many values reach k occurrences (finite prefix exception). Missing: showing boundedness of recurrent set and periodicity of one parity. No complete proof at this stage. Exact state is full histogram; recurrence counts alone not enough to show eventual periodicity.

## P4
Use B=(0,0), C=(a,0), A=(u,v), I=(p,r). Parallel tangent intercepts reflect original intercept across the line through I parallel to side, so X=2p-2r(u-a)/v-a, Y=2p-2ru/v. P is midpoint of arc BC not containing A: P=(a/2,-a tan(A/2)/2). Introduce p=s-b, q=s-c, w=s-a, a=p+q, s=p+q+w, r²=pqw/s, v=2sr/a, u=(c²+a²-b²)/(2a), tan(A/2)=r/w. K,L horizontal separation a/2; Y-X=a w/s. Need prove exact supplementary angle via dot/cross identity, with nonzero cross products and signs; algebra not yet checked. The tangent intercept representation removes circle equations, but proof still pending.

## P5
Conjectural answer 3 (possible prior exposure, not evidence). Straight-column attempts guarantee at most 2023, but waste information: known monster columns are safe at all other interior rows. Need strategy exploiting local bypass and lower bound adversary. No complete proof yet. Exact information state is set of compatible monster placements plus currently known reachable safe region; cannot model just current row and column. Consider exact small-board information game as diagnostic, not proof of 2024 case.

## P6
The condition is symmetric under exchanging x,y (the two alternatives exchange). Taking y=x forces f(x+f(x))=x+f(x), hence x+f(x) is fixed by f. Taking y=-f(x) makes one alternative f(0)=x+f(-f(x)); other imposes f(x+f(-f(x)))=f(x)-f(x)=0. This supplies constraints but no sharp bound. Need an argument on fibers or translations; no complete proof or extremal construction yet.
