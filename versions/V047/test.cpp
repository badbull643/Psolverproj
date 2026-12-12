#include <algorithm>
#include <fstream>
#include <cassert>
#include <chrono>
#include <iostream>
#include <vector>
#include <string>
using namespace std;
using Clock=chrono::steady_clock;
constexpr int INF=10000;
struct Edge{int l,r,i;};
struct Cube{
 int n,p[10],N;
 vector<vector<Edge>> edges;
 vector<int> pos;
 Cube(int n):n(n){
  p[0]=1;for(int j=0;j<n;j++)p[j+1]=3*p[j];N=p[n];
  edges.resize(N);pos.resize(N);
  for(int s=0;s<N;s++)for(int j=0;j<n;j++){
    int a=(s/p[j])%3;
    if(a==2)edges[s].push_back({s-2*p[j],s-p[j],j});
    if(a==1)pos[s]|=1<<j;
  }
 }
};
int main(){
 vector<Cube> cubes;for(int i=0;i<=7;i++)cubes.emplace_back(i);
 int id,m,n,dc,zc,w[8];string name,f;long long ns[7]={};ofstream ref("refine.txt");
 auto last=Clock::now();
 auto bill=[&](int j){auto t=Clock::now();ns[j]+=chrono::duration_cast<chrono::nanoseconds>(t-last).count();last=t;};
 while(cin>>name>>id>>m>>n){
  assert(n<=7);
  for(int i=0;i<n;i++)cin>>w[i];cin>>f>>dc>>zc;
  auto &C=cubes[n];int N=C.N,R=N-1;
  int rel[2187],D[2187],A[2187],F[2187],U[2187],B[2187],V[2187];
  bill(0);
  // relevant mask via internal edges on which the function changes
  for(int s=0;s<N;s++){
    rel[s]=0;
    for(auto [l,r,i]:C.edges[s]){
      rel[s]|=rel[l]|rel[r];
      if(f[C.pos[l]]!=f[C.pos[r]])rel[s]|=1<<i;
    }
  }
  bill(1);
  for(int s=0;s<N;s++){
    D[s]=rel[s]?INF:0;
    for(auto [l,r,i]:C.edges[s])D[s]=min(D[s],w[i]+max(D[l],D[r]));
  }
  assert(D[R]==dc);bill(2);
  int X=(1<<m)-1;
  // A=only Y permitted, F=inside X until finished, U=fresh one visit,
  // B=inside first of two, V=fresh two visits
  for(int s=0;s<N;s++){
    A[s]=rel[s]?INF:0;
    if(!(rel[s]&X))for(auto [l,r,i]:C.edges[s])if(i>=m)A[s]=min(A[s],w[i]+max(A[l],A[r]));
    F[s]=A[s];
    for(auto [l,r,i]:C.edges[s])if(i<m)F[s]=min(F[s],w[i]+max(F[l],F[r]));
    U[s]=F[s];
    for(auto [l,r,i]:C.edges[s])if(i>=m)U[s]=min(U[s],w[i]+max(U[l],U[r]));
    B[s]=U[s];
    for(auto [l,r,i]:C.edges[s])if(i<m)B[s]=min(B[s],w[i]+max(B[l],B[r]));
    V[s]=B[s];
    for(auto [l,r,i]:C.edges[s])if(i>=m)V[s]=min(V[s],w[i]+max(V[l],V[r]));
    assert(D[s]<=V[s] && V[s]<=U[s]);
  }
  assert(U[R]==zc);bill(3);
  int T=U[R],num=1,den=1,viol=0,root=0,peak=0,sub=0;
  int e[50][50],L[50]={};assert(T<50);
  for(auto &row:e)fill(row,row+50,INF);
  for(int s=0;s<N;s++){
    int a=U[s];assert(a<=T);sub+=a>V[s];
    for(auto [l,r,i]:C.edges[s]){
      int b=max(U[l],U[r]),c=w[i];
      assert(b<=a);
      e[a][b]=min(e[a][b],c);
      if(a-b>c){viol++;root+=s==R;peak=max(peak,a-b-c);assert(i<m);}
      if((a-b)*den>num*c)num=a-b,den=c;
    }
  }
  for(int j=1;j<=T;j++){
    L[j]=INF;
    for(int a=j;a<=T;a++)for(int b=0;b<j;b++)L[j]=min(L[j],L[b]+e[a][b]);
    assert(L[j]>=L[j-1] && L[j]<INF);
  }
  int rate=(T*den+num-1)/num;
  for(int s=0;s<N;s++)assert(L[U[s]]<=D[s]);
  assert(rate<=L[T]);assert((sub==0)==(viol==0));bill(4);
  vector<int>P(1<<n);int deg=0;
  for(int a=0;a<(1<<n);a++)P[a]=f[a]-'0';
  for(int i=0;i<n;i++)for(int a=0;a<(1<<n);a++)if(a>>i&1)P[a]-=P[a^(1<<i)];
  for(int a=0;a<(1<<n);a++)if(P[a]){
    int q=0;for(int j=0;j<n;j++)if(a>>j&1)q+=w[j];deg=max(deg,q);
  }
  assert(deg<=dc);bill(5);
  int H[2187];
  auto step=[&](int s,bool second){
    int x=rel[s]?INF:0;
    for(auto [l,r,i]:C.edges[s])x=min(x,w[i]+(second?max(H[l],H[r]):max(L[U[l]],L[U[r]])));
    return x;
  };
  for(int s=0;s<N;s++){H[s]=step(s,false);assert(L[U[s]]<=H[s]&&H[s]<=D[s]);}
  int J=step(R,true);assert(H[R]<=J&&J<=dc);
  ref<<name<<' '<<id<<' '<<H[R]<<' '<<J<<'\n';bill(6);
  cout<<name<<' '<<id<<' '<<T<<' '<<V[R]<<' '<<dc<<' '<<rate<<' '<<L[T]<<' '<<deg<<' '<<viol<<' '<<root<<' '<<peak<<' '<<sub<<' '<<N<<'\n';
 }
 for(auto v:ns)cerr<<v/1e9<<" ";cerr<<endl;
 return 0;
}
