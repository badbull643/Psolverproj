# Facilitator solutions — keep out of participant materials

These are internally checked candidate proofs, not official marking schemes. Accept any rigorous alternative. Problems are researcher-selected elementary development tasks; some are classical and may be familiar. They have not been difficulty-calibrated or independently graded. The method shown is not claimed necessary.

## A1
Set a=1, b=x, c=xy. Since xyz=1 we have x=b/a, y=c/b, z=a/c. The three denominators are (a+b+c)/a, (a+b+c)/b and (a+b+c)/c. The fractions sum to (a+b+c)/(a+b+c)=1. Positive denominators justify all divisions. Alternative common-denominator proof is fine. Relevant partial: using xyz=1 to rewrite a cyclic term. Substantial partial: same denominator achieved for two terms with third gap. Full: establish identity.

## N1
Squares modulo 3 are 0 or 1. If x²+y² is divisible by 3, both x and y are divisible by 3. Then 9 divides 3z², so 3 divides z² and z. Dividing x,y,z by 3 gives a smaller positive integer solution; choose one with least z to contradict well-ordering. Relevant: correct residue set. Substantial: divisibility of all three but descent missing. Full: descent and positivity justified.

## G1
Write the points as position vectors a,b,c,d. Expand the difference AB²+CD²−BC²−DA² = 2(c−a)·(b−d). It vanishes; neither c−a nor b−d is zero, so AC and BD are perpendicular. Any equivalent synthetic proof valid. Relevant: vector or squared-distance expansion. Substantial: dot-product relation with sign or conclusion missing. Full: exact identity and perpendicularity.

## C1
Assign +1 to a cell (i,j) if i+j is even, and −1 otherwise. Consider the signed sum of the entries, initially 0. Every allowed move changes one +1 and one −1 cell by the same amount, so this sum is unchanged. The two indicated corners are both +1 cells; the desired sum is 2, impossible. Relevant: checkerboard or local parity fact. Substantial: invariant identified without full justification or target value. Full: proof that every move preserves signed sum and target violates it. Total sum parity is insufficient.

## A2
By Cauchy–Schwarz (denominators positive), sum x/(x+2y) = sum x²/(x²+2xy) ≥ (x+y+z)²/(x²+y²+z²+2xy+2yz+2zx) = 1, with cyclic sums. Equality iff 1/(x+2y)=1/(y+2z)=1/(z+2x); subtract the relations to get x=y=z (the linear system has only constant solutions). Indeed x+2y=y+2z gives x+y=2z; y+2z=z+2x gives y+z=2x; subtract implies x=z then y=x. Conversely equality at x=y=z. Relevant: Cauchy or common-denominator idea. Substantial: inequality proved but equality condition missing. Full: both.

## N2
Rearrange to (a−b)²=2(a+b)+1. The right side is odd, so a−b and a+b are both odd. Thus the right side is 3 mod 4 while the odd square on the left is 1 mod 4, contradiction. Negative integers cause no exception. Relevant: rearrangement/parity. Substantial: one modular obstruction not fully connected. Full: mod 4 contradiction.
