// Exact fixed-vertex support universe DP. No tree certificates or symmetry pruning.
#include <bits/stdc++.h>
using namespace std;using U=uint64_t;
struct State{U p,q;bool operator==(const State&o)const{return p==o.p&&q==o.q;}};
struct Hash{size_t operator()(State s)const{return hash<U>{}(s.p)^(hash<U>{}(s.q)*0x9e3779b97f4a7c15ULL);}};
struct Rel{vector<U> pq,qp;int mask;};
int main(){const int n=5,d=7;vector<pair<int,int>> E;for(int i=0;i<n;i++)for(int j=i+1;j<n;j++)E.push_back({i,j});vector<int>X,Q;for(int a=0;a<(1<<n);a++){int m=0;for(int i=0;i<(int)E.size();i++){auto [u,v]=E[i];if((a>>u&1)&&(a>>v&1))m|=1<<i;}X.push_back(m);}vector<int>p;function<void(int)>part=[&](int c){if((int)p.size()==n){int m=0;for(int i=0;i<(int)E.size();i++)if(p[E[i].first]==p[E[i].second])m|=1<<i;Q.push_back(m);return;}for(int j=0;j<=c;j++){p.push_back(j);part(max(c,j+1));p.pop_back();}};part(0);
vector<Rel>rels;for(int s=0;s<(1<<(int)E.size());s++)if(__builtin_popcount(s)==d){Rel r{vector<U>(X.size()),vector<U>(Q.size()),s};for(int i=0;i<(int)X.size();i++)for(int j=0;j<(int)Q.size();j++){int z=X[i]&Q[j];if(z&&!(z&~s)){r.pq[i]|=U(1)<<j;r.qp[j]|=U(1)<<i;}}rels.push_back(r);}auto join=[](U x,const vector<U>&v){U y=0;while(x){int i=__builtin_ctzll(x);x&=x-1;y|=v[i];}return y;};
unordered_set<State,Hash>cur,nxt;cur.insert({(U(1)<<X.size())-1,(U(1)<<Q.size())-1});cout<<"n="<<n<<" d="<<d<<" relations="<<rels.size()<<" P="<<X.size()<<" Q="<<Q.size()<<endl;
for(int k=0;k<4;k++){nxt.clear();for(auto a:cur)for(auto &r:rels){nxt.insert({a.p,a.q&join(a.p,r.pq)});nxt.insert({a.p&join(a.q,r.qp),a.q});}cur.swap(nxt);cout<<"depth="<<k+1<<" states="<<cur.size()<<endl;}
uint64_t tests=0;for(auto a:cur)for(auto&r:rels){tests++;if(!(a.q&join(a.p,r.pq))){cout<<"FEASIBLE final relation "<<r.mask<<" states "<<a.p<<" "<<a.q<<endl;return 1;}}cout<<"final relation checks="<<tests<<" feasible=0 completed=1"<<endl;}
