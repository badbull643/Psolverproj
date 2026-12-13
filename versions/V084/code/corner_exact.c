/* Exact maximum corner-free subsets of the n x n grid, by branch and bound (13 December 2026).
 * A corner is (x,y), (x+d,y), (x,y+d). MODE 0: d > 0 only. MODE 1: any d != 0 (the usual definition in the
 * literature, e.g. Ajtai-Szemeredi with d != 0, Green 2021, Linial-Shraibman 2021).
 * Search: cells in row-major order, include/exclude, a count of cells that every chosen corner leaves free,
 * and the bound  chosen + (free cells still ahead) <= best  ->  prune. Proves optimality when it finishes.
 * Usage: ./corner_exact n mode lower_bound seconds      prints  n mode best proved nodes seconds and the set.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#define MAXN 16
static int n, mode, N, best, chosen[MAXN*MAXN], nc, bestset[MAXN*MAXN], nb;
static int blocked[MAXN*MAXN]; static long long nodes; static double t0, cap; static int timed_out;
static double now(void){ struct timespec t; clock_gettime(CLOCK_MONOTONIC,&t); return t.tv_sec+1e-9*t.tv_nsec; }
static int touched[MAXN*MAXN*MAXN*MAXN*2]; static int ntouched;
static inline int inside(int x, int y){ return x >= 0 && y >= 0 && x < n && y < n; }
static inline void block(int x, int y){ if (inside(x,y)){ blocked[x*n+y]++; touched[ntouched++] = x*n+y; } }
/* when p joins, every corner with p and an earlier point q fixes the third point: block it */
static void add_thirds(int p){
    int px = p / n, py = p % n;
    for (int k = 0; k < nc; k++){
        int q = chosen[k], qx = q / n, qy = q % n;
        for (int s = 0; s < 2; s++){
            int ax = s ? qx : px, ay = s ? qy : py, bx = s ? px : qx, by = s ? py : qy;   /* (a,b) = (p,q) or (q,p) */
            int d;
            if (ay == by && bx != ax){ d = bx - ax; if (mode == 1 || d > 0) block(ax, ay + d); }          /* a apex, b right -> top */
            if (ax == bx && by != ay){ d = by - ay; if (mode == 1 || d > 0) block(ax + d, ay); }          /* a apex, b top -> right */
            if (ax - bx == by - ay && ax != bx){ d = ax - bx; if (mode == 1 || d > 0) block(bx, ay); }   /* a right, b top -> apex */
        }
    }
}
static void rec(int i, int free_ahead){
    nodes++;
    if ((nodes & 0xFFFFF) == 0 && now() - t0 > cap) timed_out = 1;
    if (timed_out) return;
    if (nc > best){ best = nc; nb = nc; memcpy(bestset, chosen, sizeof(int) * nc); }
    if (i >= N) return;
    if (nc + free_ahead <= best) return;
    if (blocked[i]){ rec(i + 1, free_ahead); return; }
    /* include i */
    int mark = ntouched; add_thirds(i);
    int lost = 0; for (int t = mark; t < ntouched; t++){ int c = touched[t]; if (c > i && blocked[c] == 1) lost++; }
    chosen[nc++] = i;
    rec(i + 1, free_ahead - 1 - lost);
    nc--;
    for (int t = ntouched - 1; t >= mark; t--) blocked[touched[t]]--;
    ntouched = mark;
    /* exclude i */
    rec(i + 1, free_ahead - 1);
}
int main(int argc, char **argv){
    n = atoi(argv[1]); mode = atoi(argv[2]); best = atoi(argv[3]) - 1; cap = atof(argv[4]); N = n * n; t0 = now();
    memset(blocked, 0, sizeof blocked); nb = 0;
    rec(0, N);
    printf("%d %d %d %d %lld %.2f", n, mode, best + (nb == 0 ? 0 : 0), !timed_out, nodes, now() - t0);
    printf(" set="); for (int k = 0; k < nb; k++) printf("%s%d", k ? "," : "", bestset[k]); printf("\n");
    return 0;
}
