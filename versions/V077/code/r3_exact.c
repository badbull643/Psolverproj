/* Exact r_3(n): the largest subset of {1..n} with no 3-term arithmetic progression, for n = 1..N.
 * Used only to score the escalation engine. Classical method: r(n) is r(n-1) or r(n-1)+1, and a set
 * reaching r(n-1)+1 must contain 1 and n; depth-first search with the bound chosen + r(remaining) >= target.
 * Build: gcc -O3 -march=native -o r3_exact r3_exact.c     Usage: ./r3_exact N
 */
#include <stdio.h>
#include <stdlib.h>
static int r[256], n, target, in[256], chosen[256], nc;
static long long nodes;
static int ok(int x){                          /* would adding x create a 3-AP with two chosen elements? */
    for (int i = 0; i < nc; i++){
        int a = chosen[i];
        int t1 = 2*a - x, t2 = 2*x - a;            /* x end with a middle; x middle with a end */
        if (t1 >= 1 && t1 <= n && t1 != a && in[t1]) return 0;
        if (t2 >= 1 && t2 <= n && t2 != a && in[t2]) return 0;
        if ((a + x) % 2 == 0 && in[(a + x)/2] && (a + x)/2 != a && (a + x)/2 != x) return 0;
    }
    return 1;
}
static int rec(int x){                          /* decide x+1 .. n-1; 1 and n are forced */
    nodes++;
    if (nc >= target) return 1;
    if (x >= n) return 0;
    int remaining = n - 1 - x;                   /* numbers x+1 .. n-1 */
    if (nc + r[remaining] < target) return 0;
    int y = x + 1;
    if (y < n && ok(y)){ in[y] = 1; chosen[nc++] = y; if (rec(y)) return 1; nc--; in[y] = 0; }
    return rec(y);
}
int main(int argc, char **argv){
    int N = atoi(argv[1]); r[0] = 0; r[1] = 1; r[2] = 2; printf("1 1\n2 2\n");
    for (n = 3; n <= N; n++){
        target = r[n-1] + 1;
        for (int i = 0; i <= n; i++) in[i] = 0;
        nc = 0; in[1] = 1; chosen[nc++] = 1;
        int okn = ok(n); in[n] = 1; chosen[nc++] = n;
        /* 1, n always present: remaining count needs target-2 from 2..n-1 */
        int found = 0;
        if (okn){ found = rec(1); }
        r[n] = found ? target : r[n-1];
        printf("%d %d\n", n, r[n]); fflush(stdout);
    }
    return 0;
}
