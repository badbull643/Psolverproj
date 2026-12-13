/* Shape of a Problem - incumbent-keeping iterated local search (13 December 2026)
 *
 * Independent sets in the d-th strong power of the complement of C_q. Vertices are Z_q^d; two distinct
 * vertices conflict (are adjacent) unless they differ by +-n, n=(q-1)/2, in some coordinate.
 *
 * Method: Andrade-Resende-Werneck style iterated local search. (1,2)-swaps (remove one solution vertex,
 * insert two non-adjacent vertices whose only solution neighbour it was), random forced insertions as
 * perturbation, revert-on-loss with probability, periodic restart from the best set. The best set found is
 * never lost (the "keep the incumbent" rule): it starts from an optional seed file and only reports larger sets.
 *
 * Build: gcc -O3 -march=native -o mis_ils mis_ils.c
 * Usage: ./mis_ils q d seconds seed [seed_file] [out_file]
 * seed_file: one vertex per line as d digits (e.g. 23255), as written by orbit_escalation.py.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

static int q, d, n, N, M;            /* M = number of neighbour offsets */
static int *dig;                     /* N*d digits, most significant first */
static int *off;                     /* M*d offsets */
static int T[8][32];                 /* T[i][a] = (a mod q) * q^(d-1-i) */
static char *inS; static int *tight, *sol, *pos, ns;
static int *stack, sp; static char *onst;
static unsigned long long rng;
static inline unsigned rnd(void){ rng ^= rng<<13; rng ^= rng>>7; rng ^= rng<<17; return (unsigned)(rng>>11); }
static double now(void){ struct timespec t; clock_gettime(CLOCK_MONOTONIC,&t); return t.tv_sec+1e-9*t.tv_nsec; }

static inline int conflict(int a, int b){           /* adjacent in the strong power (a != b) */
    const int *x = dig + a*d, *y = dig + b*d;
    for (int i = 0; i < d; i++){ int t = (x[i]-y[i]+q)%q; if (t==n || t==q-n) return 0; }
    return 1;
}
#define FOR_NBR(v, u, BODY) { const int *xv = dig + (v)*d; for (int k_ = 0; k_ < M; k_++){ const int *o_ = off + k_*d; \
    int u = 0; for (int i_ = 0; i_ < d; i_++) u += T[i_][xv[i_] + o_[i_]]; BODY } }

static void add(int v){ inS[v]=1; pos[v]=ns; sol[ns++]=v; FOR_NBR(v,u,{ tight[u]++; }) }
static void rem(int v){ inS[v]=0; int p=pos[v]; sol[p]=sol[--ns]; pos[sol[p]]=p;
    FOR_NBR(v,u,{ if(--tight[u]==0 && !inS[u] && !onst[u]){ onst[u]=1; stack[sp++]=u; } }) if(!onst[v]){ onst[v]=1; stack[sp++]=v; } }
static void fill_free(void){                         /* add free vertices from the stack, random order */
    while (sp){ int j = rnd()%sp; int u = stack[j]; stack[j]=stack[--sp]; onst[u]=0;
        if (!inS[u] && tight[u]==0) add(u); }
}
static int *L;
static int two_improve(int x){                       /* (1,2)-swap around solution vertex x */
    int nl = 0;
    FOR_NBR(x,u,{ if (!inS[u] && tight[u]==1) L[nl++]=u; })
    if (nl < 2) return 0;
    int s = rnd()%nl;
    for (int a0 = 0; a0 < nl; a0++){ int a = L[(a0+s)%nl];
        for (int b0 = a0+1; b0 < nl; b0++){ int b = L[(b0+s)%nl];
            if (!conflict(a,b)){ rem(x); add(a); add(b); fill_free(); return 1; } } }
    return 0;
}
static void local_search(void){
    int improved = 1;
    while (improved){ improved = 0;
        int start = rnd()%(ns?ns:1);
        for (int k = 0; k < ns; k++){ int x = sol[(k+start)%ns]; if (two_improve(x)){ improved = 1; break; } } }
}
static int verify(int *s, int m){ for (int i=0;i<m;i++) for (int j=i+1;j<m;j++) if (s[i]==s[j]||conflict(s[i],s[j])) return 0; return 1; }

int main(int argc, char **argv){
    if (argc < 5){ fprintf(stderr,"usage: q d seconds seed [seed_file|-] [out_file]\n"); return 1; }
    q = atoi(argv[1]); d = atoi(argv[2]); double secs = atof(argv[3]); rng = 88172645463325252ULL ^ (unsigned long long)atoll(argv[4])*2654435761ULL;
    for (int i = 0; i < 20; i++) rnd();
    n = (q-1)/2; N = 1; for (int i=0;i<d;i++) N *= q;
    dig = malloc(sizeof(int)*N*d);
    for (int v = 0; v < N; v++){ int t = v; for (int i = d-1; i >= 0; i--){ dig[v*d+i] = t%q; t /= q; } }
    int pw = 1; for (int i = d-1; i >= 0; i--){ for (int a = 0; a < 2*q+2; a++) T[i][a] = (a%q)*pw; pw *= q; }
    /* offsets: every coordinate in Z_q minus {+-n}; exclude the zero vector */
    int vals[32], nv = 0; for (int a = 0; a < q; a++) if (a!=n && a!=q-n) vals[nv++] = a;
    M = 1; for (int i=0;i<d;i++) M *= nv; M -= 1; off = malloc(sizeof(int)*M*d);
    { int k = 0; for (int c = 1; c <= M; c++){ int t = c; for (int i = d-1; i >= 0; i--){ off[k*d+i] = vals[t%nv]; t /= nv; } k++; } }
    inS = calloc(N,1); tight = calloc(N,sizeof(int)); sol = malloc(sizeof(int)*N); pos = malloc(sizeof(int)*N);
    stack = malloc(sizeof(int)*(N+16)); onst = calloc(N,1); L = malloc(sizeof(int)*(M+1));
    int *best = malloc(sizeof(int)*N), nb = 0, *cur = malloc(sizeof(int)*N), nc;
    /* seed */
    if (argc > 5 && strcmp(argv[5],"-")){
        FILE *f = fopen(argv[5],"r"); char line[64];
        while (f && fgets(line,sizeof line,f)){ int v = 0, ok = 0; for (char *c = line; *c>='0'&&*c<='9'; c++){ v = v*q + (*c-'0'); ok++; }
            if (ok==d && !inS[v] && tight[v]==0) add(v); }
        if (f) fclose(f);
        printf("seeded with %d vertices\n", ns);
    }
    { int *perm = malloc(sizeof(int)*N); for (int i=0;i<N;i++) perm[i]=i;
      for (int i=N-1;i>0;i--){ int j=rnd()%(i+1); int t=perm[i]; perm[i]=perm[j]; perm[j]=t; }
      for (int i=0;i<N;i++){ int v=perm[i]; if(!inS[v] && tight[v]==0) add(v); } free(perm); }
    while (sp) onst[stack[--sp]] = 0; local_search();
    memcpy(best,sol,sizeof(int)*ns); nb = ns; memcpy(cur,sol,sizeof(int)*ns); nc = ns;
    double t0 = now(), tbest = 0; long it = 0, since = 0;
    printf("start %d\n", nb); fflush(stdout);
    while (now()-t0 < secs){
        it++; since++;
        /* perturb: force in 1 (usually) or more random non-solution vertices of low tightness */
        int k = (rnd()%8==0) ? 2 + rnd()%3 : 1;
        for (int r = 0; r < k; r++){
            int v, tries = 0; do { v = rnd()%N; tries++; } while ((inS[v] || tight[v] > 1 + (tries>50)) && tries < 400);
            if (inS[v]) continue;
            int rm[64], nr = 0; FOR_NBR(v,u,{ if (inS[u] && nr<64) rm[nr++]=u; })
            for (int j = 0; j < nr; j++) rem(rm[j]);
            add(v);
        }
        fill_free(); local_search();
        if (ns > nb){ memcpy(best,sol,sizeof(int)*ns); nb = ns; since = 0; tbest = now()-t0;
            printf("improved %d at %.2fs iter %ld\n", nb, tbest, it); fflush(stdout); }
        if (ns >= nc || rnd()%4 == 0){ memcpy(cur,sol,sizeof(int)*ns); nc = ns; }
        else { /* revert to cur */
            for (int j = ns-1; j >= 0; j--) inS[sol[j]] = 2;           /* mark */
            for (int j = 0; j < nc; j++) if (inS[cur[j]]==2) inS[cur[j]] = 3;
            int tmp[4096], nt = 0; for (int j = 0; j < ns; j++) if (inS[sol[j]]==2) tmp[nt++] = sol[j];
            for (int j = 0; j < ns; j++) inS[sol[j]] = 1;
            for (int j = 0; j < nt; j++) rem(tmp[j]);
            for (int j = 0; j < nc; j++) if (!inS[cur[j]]) add(cur[j]);
            while (sp) onst[stack[--sp]] = 0;
        }
        if (since > 20000){ /* restart from the incumbent */
            while (ns) rem(sol[ns-1]); while (sp) onst[stack[--sp]] = 0;
            for (int j = 0; j < nb; j++) add(best[j]);
            memcpy(cur,best,sizeof(int)*nb); nc = nb; since = 0;
        }
    }
    int ok = verify(best, nb);
    printf("RESULT q=%d d=%d best=%d verified=%d iterations=%ld seconds_to_best=%.2f\n", q, d, nb, ok, it, tbest);
    if (argc > 6){ FILE *f = fopen(argv[6],"w");
        for (int j = 0; j < nb; j++){ for (int i = 0; i < d; i++) fputc('0'+dig[best[j]*d+i], f); fputc('\n', f); } fclose(f); }
    return 0;
}
