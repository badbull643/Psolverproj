#define main sweep_unused
#include "test.cpp"
#undef main
#include <map>
#include <fstream>
#include <tuple>
#include <functional>
#include <sys/resource.h>
int main(){
 vector<Cube> cubes;for(int i=0;i<=7;i++)cubes.emplace_back(i);
 int id,m,n,w[8],D,T;string name,f;long long ns[7]={};ofstream proofs("graphs.txt");
 auto last=Clock::now();
 auto bill=[&](int j){auto t=Clock::now();ns[j]+=chrono::duration_cast<chrono::nanoseconds>(t-last).count();last=t;};
 while(cin>>name>>id>>m>>n){
  for(int i=0;i<n;i++)cin>>w[i];cin>>f>>D>>T;
  auto &C=cubes[n];int N=C.N,R=N-1;
  int U[2187],F[2187],A[2187],G[2187],mask[2187];
  bill(0);
  // No precomputed relevance test needed. Start from fully assigned leaves.
  for(int s=0;s<N;s++){
    if(C.edges[s].empty()){mask[s]=U[s]=F[s]=A[s]=0;continue;}
    mask[s]=0;
    for(auto [l,r,i]:C.edges[s]){
      mask[s]|=mask[l]|mask[r];if(f[C.pos[l]]!=f[C.pos[r]])mask[s]|=1<<i;
    }
    A[s]=mask[s]?INF:0;
    for(auto [l,r,i]:C.edges[s])if(i>=m)A[s]=min(A[s],w[i]+max(A[l],A[r]));
    F[s]=A[s];
    for(auto [l,r,i]:C.edges[s])if(i<m)F[s]=min(F[s],w[i]+max(F[l],F[r]));
    U[s]=F[s];
    for(auto [l,r,i]:C.edges[s])if(i>=m)U[s]=min(U[s],w[i]+max(U[l],U[r]));
  }
  assert(U[R]==T);bill(1);
  cout<<name<<' '<<id;
  for(int mode=0;mode<4;mode++){
    fill(G,G+N,-1);int transforms=0;
    auto deg=[&](int s){
      if(G[s]>=0)return G[s];
      ++transforms;int p[128],val=0,k=0;int free=0;
      for(auto e:C.edges[s])free|=1<<e.i;
      for(int i=free;;i=(i-1)&free){p[i]=f[C.pos[s]|i]-'0';if(!i)break;}
      for(auto e:C.edges[s]){
        int x=1<<e.i;
        for(int i=free;i;i=(i-1)&free)if(i&x)p[i]-=p[i^x];
      }
      for(int i=free;i;i=(i-1)&free)if(p[i]){
        k=0;for(int j=0;j<n;j++)if(i>>j&1)k+=w[j];val=max(val,k);
      }
      return G[s]=val;
    };
    map<pair<int,int>,int> memo;
    bool save=(name=="sweep5"&&(id==403||id==925||id==4))||name.substr(0,4)=="pair";
    function<bool(int,int)> prove=[&](int s,int b){
      if(b<=0)return true;
      auto key=make_pair(s,b);
      if(memo.count(key))return memo.at(key)>=0;
      int code=0;
      if(!mask[s] || (mode!=2 && U[s]<b))code=-1;
      else if(mode&&deg(s)>=b)code=256;
      else for(auto [l,r,i]:C.edges[s]){
        if(w[i]>=b)continue;
        if(mode==2 ? deg(r)>deg(l) : U[r]>U[l])swap(l,r);
        if(!prove(l,b-w[i])){
          if(mode!=3 || !prove(r,b-w[i])){code=-1;break;}
          swap(l,r);
        }
        if(l==s-C.p[i])code|=1<<i;
      }
      memo[key]=code;return code>=0;
    };
    bool ok=prove(R,T);
    assert(!ok||D==T);if(mode==3)assert(ok==(D==T));
    cout<<' '<<ok<<' '<<memo.size()<<' '<<transforms;
    if(save&&ok)for(auto [x,v]:memo)if(v>=0)proofs<<name<<' '<<id<<' '<<mode<<' '<<x.first<<' '<<x.second<<' '<<v<<'\n';
    bill(2+mode);
  }
  cout<<'\n';
 }
 for(auto v:ns)cerr<<v/1e9<<' ';
 struct rusage r;getrusage(RUSAGE_SELF,&r);cerr<<r.ru_maxrss<<endl;
}
