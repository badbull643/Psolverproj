/* Shape of a Problem - Golomb ruler baseline: plain exhaustive depth-first search (13 December 2026)
 * Finds an m-mark Golomb ruler 0 = a_0 < a_1 < ... < a_{m-1} = L with all pairwise distances distinct,
 * or reports none found within the time cap. Pruning: a distance bitset, and the bound that s further gaps
 * with distinct lengths need total length at least s(s+1)/2. No knowledge of optimal sub-rulers or of
 * modular constructions is used.
 * Build: gcc -O3 -march=native -o golomb_dfs golomb_dfs.c     Usage: ./golomb_dfs m L seconds
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
static int m, L, a[64]; static unsigned char used[4096]; static long long nodes; static double t0, cap; static int timed_out;
static double now(void){ struct timespec t; clock_gettime(CLOCK_MONOTONIC,&t); return t.tv_sec+1e-9*t.tv_nsec; }
static int rec(int k){                         /* a[0..k-1] placed; a[m-1] = L placed */
    if ((++nodes & 0xFFFFF) == 0 && now()-t0 > cap) timed_out = 1;
    if (timed_out) return 0;
    if (k == m-1) return 1;
    int s = m-1-k;                              /* gaps from the new mark to L */
    for (int x = a[k-1]+1; x <= L - s*(s+1)/2; x++){
        int ok = !used[L-x], j;
        for (j = 0; ok && j < k; j++) if (used[x-a[j]] || x-a[j] == L-x) ok = 0;
        if (!ok) continue;
        for (j = 0; j < k; j++) used[x-a[j]] = 1;
        used[L-x] = 1; a[k] = x;
        if (rec(k+1)) return 1;
        for (j = 0; j < k; j++) used[x-a[j]] = 0;
        used[L-x] = 0;
    }
    return 0;
}
int main(int argc, char **argv){
    m = atoi(argv[1]); L = atoi(argv[2]); cap = atof(argv[3]); t0 = now();
    a[0] = 0; a[m-1] = L; used[L] = 1;
    int found = rec(1);
    printf("m=%d L=%d found=%d timed_out=%d nodes=%lld seconds=%.2f", m, L, found, timed_out, nodes, now()-t0);
    if (found){ printf(" ruler=0"); for (int k = 1; k < m; k++) printf(",%d", a[k]); }
    printf("\n"); return 0;
}
