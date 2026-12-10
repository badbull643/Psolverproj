// Exhaustive singleton-only obstruction test for four nonterminal messages.
// Standard C++17. No external data or solver. 32 vertices cover d<=4.
#include <bits/stdc++.h>
using namespace std;
struct Edge { int a,b; };
struct Relation { int p,q,i; };
Edge S[4][4]; int len[4]={};
vector<Relation> trees[8];

uint64_t nodes[17]={},solutions=0; int maxvertices[17]={};
int d=4; bool symmetry=true;
// Words are in lexicographic order PPP,PPQ,PQP,PQQ,QPP,QPQ,QQP,QQQ.
void build_trees(){
 for(int w=0;w<8;w++){
  int np=1,nq=1; auto &T=trees[w]; T.push_back({0,0,3});
  for(int i=2;i>=0;i--){
   if((w>>(2-i))&1){ for(int p=0;p<np;p++) T.push_back({p,nq++,i}); }
   else { for(int q=0;q<nq;q++) T.push_back({np++,q,i}); }
  }
 }
}
// Independent deterministic singleton witness check: no search over tree-edge
// assignments, since each label has exactly one possible edge.
int feasible_words(int mask){
 for(int i=0;i<4;i++)if(len[i]!=1)throw runtime_error("singleton input required");
 for(int w=0;w<8;w++)if(mask>>w&1){
  uint32_t X[8]={}; int parent[8][8];
  for(int q=0;q<8;q++)for(int v=0;v<8;v++)parent[q][v]=v;
  auto root=[&](int q,int v){while(parent[q][v]!=v)v=parent[q][v];return v;};
  for(auto r:trees[w]){auto [a,b]=S[r.i][0];if(a>=8||b>=8)throw runtime_error("normalize singleton first");X[r.p]|=(1u<<a)|(1u<<b);parent[r.q][root(r.q,a)]=root(r.q,b);}
  bool ok=true;
  for(auto r:trees[w]){auto e=S[r.i][0];for(int a=0;a<8;a++)for(int b=a+1;b<8;b++)if((X[r.p]>>a&1)&&(X[r.p]>>b&1)&&root(r.q,a)==root(r.q,b)&&(a!=e.a||b!=e.b))ok=false;}
  if(ok)mask^=1<<w;
 }
 return mask;
}
// Precompute all normalized singleton patterns; the independent reference
// checker validates these and mixed-size patterns separately.
unordered_map<unsigned,int> singles;
unsigned key(const Edge* es){
 int mp[32]; fill(mp,mp+32,-1); int next=0; unsigned z=0;
 for(int i=0;i<4;i++){
  int a=es[i].a,b=es[i].b;
  if(mp[a]<0 && mp[b]>=0)swap(a,b);
  if(mp[a]>=0 && mp[b]>=0 && mp[a]>mp[b])swap(a,b);
  if(mp[a]<0)mp[a]=next++;
  if(mp[b]<0)mp[b]=next++;
  z=(z<<3)|mp[a];z=(z<<3)|mp[b];
 }
 return z;
}
void build_singletons(int i,int n){
 if(i==4){Edge e[4];for(int j=0;j<4;j++)e[j]=S[j][0];singles[key(e)]=feasible_words(255);return;}
 auto go=[&](int a,int b,int nn){S[i][0]={a,b};len[i]=1;build_singletons(i+1,nn);len[i]=0;};
 for(int a=0;a<n;a++)for(int b=a+1;b<n;b++)go(a,b,n);
 for(int a=0;a<n;a++)go(a,n,n+1);
 go(n,n+1,n+2);
}
int singleton_filter(int ix,int mask){
 for(int j=0;j<4;j++)if(!len[j])return mask;
 Edge e[4]; int f=len[ix]-1;
 for(int a=0;a<len[0];a++)for(int b=0;b<len[1];b++)for(int c=0;c<len[2];c++)for(int d=0;d<len[3];d++){
  int inds[]={a,b,c,d};if(inds[ix]!=f)continue;
  for(int j=0;j<4;j++)e[j]=S[j][inds[j]];
  mask&=singles.at(key(e)); if(!mask)return 0;
 }
 return mask;
}
// Safe partial symmetry test. Swapping two slots within one set and
// renaming vertices by first occurrence gives another encoding. If its
// prefix is smaller, the current prefix cannot be globally minimal.
bool canonical(int i){
 int ix=i%4,j=i/4;
 for(int k=0;k<j;k++){
  int mp[32]; fill(mp,mp+32,-1); int nxt=0;
  for(int z=0;z<=i;z++){
   int u=z%4,v=z/4,vv=v;
   if(u==ix){if(v==j)vv=k;else if(v==k)vv=j;}
   auto [a,b]=S[u][vv];
   if(mp[a]<0 && mp[b]>=0) swap(a,b);
   if(mp[a]>=0 && mp[b]>=0 && mp[a]>mp[b]) swap(a,b);
   if(mp[a]<0)mp[a]=nxt++;
   if(mp[b]<0)mp[b]=nxt++;
   auto e=S[u][v];
   if(mp[a]<e.a || (mp[a]==e.a && mp[b]<e.b))return false;
   if(mp[a]>e.a || (mp[a]==e.a && mp[b]>e.b))break;
  }
 }
 return true;
}
// Round-robin edge slots: set 0,1,2,3,0,1,... . Every next edge
// has 0, 1, or 2 new endpoints. All incidence patterns are covered.
void rec(int i,int n,int mask){
 nodes[i]++;maxvertices[i]=max(maxvertices[i],n);
 if(i==4*d){
  solutions++;
  if(solutions<=10){
   cout<<"success mask="<<mask<<" vertices="<<n<<" ";
   for(int j=0;j<4;j++){for(int k=0;k<d;k++)cout<<S[j][k].a<<","<<S[j][k].b<<" ";cout<<";";}cout<<"\n";
  }
  return;
 }
 int ix=i%4;
 auto go=[&](int a,int b,int nn){
  if(nn>32)return;
  for(int k=0;k<len[ix];k++)if(S[ix][k].a==a&&S[ix][k].b==b)return;
  S[ix][len[ix]++]={a,b};
  if(!symmetry||canonical(i)){
   // Adding omissions only weakens possible messages. Once a word has a
   // surviving-pair witness, all supersets have one too. Prune that word.
   int m=singleton_filter(ix,mask);
   // singleton-only
   if(m)rec(i+1,nn,m);
  }
  len[ix]--;
 };
 for(int a=0;a<n;a++)for(int b=a+1;b<n;b++)go(a,b,n);
 for(int a=0;a<n;a++)go(a,n,n+1);
 go(n,n+1,n+2);
}
int main(int argc,char**argv){
 build_trees();
 if(argc>1 && string(argv[1])=="check"){
  // stdin lines: four singleton sets with normalized vertex indices 0..7.
  while(cin>>len[0]){
   for(int i=0;i<4;i++){
    if(i)cin>>len[i];
    for(int j=0;j<len[i];j++)cin>>S[i][j].a>>S[i][j].b;
   }
   cout<<feasible_words(255)<<"\n";
  }
  return 0;
 }
 if(argc>1)d=atoi(argv[1]);
 if(d<1||d>4)return 2;
 build_singletons(0,0);
 cout<<"singleton patterns="<<singles.size()<<"\n";
 if(argc>2 && string(argv[2])=="nosym")symmetry=false;
 rec(0,0,255);
 cout<<"d="<<d<<" symmetry="<<symmetry<<"\n";
 cout<<"depth retained_prefixes max_vertices\n";
 for(int i=0;i<=4*d;i++)cout<<i<<" "<<nodes[i]<<" "<<maxvertices[i]<<"\n";
 cout<<"successful full encodings="<<solutions<<"\n";
}
