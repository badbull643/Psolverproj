"""Write raw statement inputs. No formal encodings or reference answers."""
from pathlib import Path
root=Path(__file__).resolve().parents[1]/'cases'
C={
'N1':'How many integers x from -20 to 70 satisfy x mod 7 = 2?',
'N2':'Count integers x from 1 through 2,000,003 for which x cubed has remainder 4 modulo 17.',
'N3':'Count q in tuples of (integers from 1 to 20000, integers from 1 to 20000) such that (q[0]+q[1]) mod 11 = 0 and q[0]*q[1] mod 7 = 0.',
'N4':'How many integers x from 1 to 10000000 satisfy x^2 mod 91 = 9?',
'A1':'Calculate 13^3 - 9*14 + 81.',
'A2':'Find the maximum of -x^2 + 9*x - 6 over x in integers from -15 to 15.',
'A3':'Find the minimum of x^4 - 18*x^2 + 26 over x in reals from -12 to 12.',
'A4':'How many real numbers x from -10 to 10 satisfy x^5 - 13*x^3 + 36*x = 0?',
'C1':'Count s in subsets of integers from 0 to 14 of size 5 such that for every x in s: for every y in s: x = y or abs(x-y) >= 2.',
'C2':'Count q in sequences of length 30 over integers from 0 to 1 such that for every i in integers from 0 to 28: q[i]+q[i+1] <= 1 and (i >= 27 or q[i]+q[i+3] <= 1).',
'C3':'Count q in permutations of integers from 1 to 12 such that for every i in integers from 0 to 10: abs(q[i]-q[i+1]) >= 3.',
'C4':'Count s in subsets of integers from 1 to 42 such that sum of (x mod 6 + 1) over x in s <= 25.',
'G1':'Find the maximum of card(s) over s in subsets of tuples of (integers from 0 to 3, integers from 0 to 3) such that for every x in s: for every y in s: x = y or (x[0]-y[0])^2+(x[1]-y[1])^2 >= 4.',
'G2':'Find the maximum of card(s) over s in subsets of tuples of (integers from 0 to 6, integers from 0 to 6) such that for every x in s: for every y in s: x = y or (x[0]-y[0])^2+(x[1]-y[1])^2 >= 5.',
'G3':'Find the maximum of 3*q[0]+4*q[1] over q in tuples of (reals from -8 to 8, reals from -8 to 8) such that q[0]^2+q[1]^2 <= 64.',
'G4':'Does there exist q in tuples of (reals from -3 to 3, reals from -3 to 3) such that q[0]^2+q[1]^2 <= 4 and q[0]+q[1] > 2?',
'H1':'Find the maximum of card(s) over s in subsets of integers from 0 to 38 such that for every x in s: for every y in s: x = y or abs(x-y) >= 3.',
'H2':'Find the maximum of card(s) over s in subsets of integers from 0 to 83 such that for every x in s: for every y in s: x = y or ((x-y) mod 7 != 0 and abs(x-y) != 13).',
'H3':'Find the maximum of card(s) over s in subsets of integers from 0 to 84 such that for every x in s: for every y in s: x = y or (abs(x-y) != 2 and abs(x-y) != 5 and abs(x-y) != 9).',
'H4':'Find the maximum of card(s) over s in subsets of integers from 0 to 109 such that for every x in s: for every y in s: x = y or (abs(x-y) != 7 and abs(x-y) != 12 and abs(x-y) != 19).',
'L1':'Does there exist q in tuples of (integers from 0 to 9, integers from 0 to 9) such that q[0]*q[1] = 42 and q[0]+q[1] = 13?',
'L2':'Is it true that for every x in integers from -50 to 50: x^2 >= 0?',
'L3':'Count q in sequences of length 55 over integers from 0 to 1 such that (for every i in integers from 0 to 52: q[i]+q[i+2] <= 1) and (for every j in integers from 0 to 49: q[j]+q[j+5] <= 1).',
'L4':'Is it true that for every q in tuples of (reals from -4 to 4, reals from -4 to 4): q[0]^2+q[1]^2 > 9 or q[0]+q[1] <= 5?',
'S1':'Find the minimum of m over m in integers from 1 to 13 such that there exists q in functions from integers from 1 to 13 into integers from 1 to m: for every v in integers from 1 to m: count of i in integers from 1 to 13 satisfying (q[i] = v) <= 5.',
'S2':'Count q in functions from integers from 1 to 9 into integers from 1 to 4 such that for every v in integers from 1 to 4: count of i in integers from 1 to 9 satisfying (q[i] = v) <= 3.',
'S3':'Count q in functions from integers from 1 to 16 into integers from 1 to 4 such that for every v in integers from 1 to 4: count of i in integers from 1 to 16 satisfying (q[i] = v) <= 5.',
'S4':'Find the minimum of m over m in integers from 1 to 18 such that there exists q in functions from integers from 1 to 18 into integers from 1 to m: for every v in integers from 1 to m: count of i in integers from 1 to 18 satisfying (q[i] = v) <= 7.',
'D1':'Find the maximum of card(s) over s in subsets of integers from 1 to 25 such that sum of (x) over x in s <= 23.',
'D2':'Find the maximum of sum of (x^2 mod 11 + 1) over x in s over s in subsets of integers from 1 to 65 such that sum of (x mod 7 + 1) over x in s <= 50.',
'D3':'Count s in subsets of integers from 1 to 35 such that sum of (x) over x in s = 50.',
'D4':'Find the maximum of card(s) over s in subsets of integers from 1 to 48 such that for every x in s: for every y in s: for every z in s: x = y or x = z or y = z or x+y != z.',
}
# Independent wording, not normalised to the parser's grammar. Some are
# mathematical shorthand, others ordinary prose. Inputs remain unchanged.
P={
'N1':'How many integers x from 1 through 350 satisfy x mod 7 = 0?',
'N2':'How many positive integers under one million leave remainder 3 when squared and divided by 13?',
'A1':'What is the exact minimum of x to the fourth minus 12 times x squared plus 5, for real x?',
'A2':'Calculate 7*19 + 6^2.',
'C1':'How many bit strings of length 32 do not contain two adjacent ones?',
'C2':'In how many permutations of the integers 1 to 9 do consecutive entries differ by at least 2?',
'G1':'What is the greatest number of grid points in a five by five square array that can be selected so that every pair is at least two units apart?',
'G2':'Does there exist q in tuples of (reals from -2 to 2, reals from -2 to 2) such that q[0]^2+q[1]^2 <= 2 and q[0]+q[1] > 1?',
'H1':'A graph has vertices 0 to 60, with an edge between vertices whose difference is divisible by 6. Find the largest independent set.',
'H2':'Find the maximum of card(s) over s in subsets of integers from 0 to 28 such that for every x in s: for every y in s: x = y or abs(x-y) >= 4.',
'L1':'Can two integers from 1 through 9 have a product of 40 and a sum of 13?',
'L2':'Is it true that for every x in integers from -100 to 100: x*x >= x?',
'S1':'There are 17 identical-duration labelled jobs and each machine can take at most 5 jobs. How many machines are needed at a minimum?',
'S2':'How many ways can 8 distinct jobs be assigned among three labelled workers if each worker handles no more than three jobs?',
'D1':'Choose a subset of the integers 1 to 50 whose sum is at most 31. What is the largest possible number of chosen integers?',
'D2':'Count s in subsets of integers from 1 to 20 such that sum of (x) over x in s = 20.'
}
for cohort,rows in [('controlled',C),('prose',P)]:
 for id,text in rows.items():(root/cohort/(id+'.txt')).write_text(text+'\n')
