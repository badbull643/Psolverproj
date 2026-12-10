#include <bits/stdc++.h>
using namespace std;
int n,h,t=4,d=3; vector<pair<int,int>> E;vector<int> sets,cliques,parts;int S[4];long long total=0,hard=0,success=0;int eid[8][8];
int part[8];
void partitions(int i,int k){if(i==n){int z=0;for(int j=0;j<h;j++){auto[a,b]=E[j];if(part[a]==part[b])z|=1<<j;}parts.push_back(z);return;}for(int j=0;j<=k;j++){part[i]=j;partitions(i+1,max(k,j+1));}}
bool forest(int i,int chosen,int deg[]){if(i==4)return true;for(int j=0;j<h;j++)if(S[i]>>j&1 && !(chosen>>j&1)){auto[a,b]=E[j];deg[a]++;deg[b]++;bool ok=true;int g=chosen|(1<<j);for(int k=0;k<h;k++)if(g>>k&1){auto[u,v]=E[k];if(deg[u]>1&&deg[v]>1){ok=false;break;}}if(ok&&forest(i+1,g,deg)){deg[a]--;deg[b]--;return true;}deg[a]--;deg[b]--;}return false;}
// n<=5 implies clique types <=32 and partitions <=52
uint64_t pq[4][32],qp[4][64];
void check(){total++;int deg[8]={};if(forest(0,0,deg))return;hard++;memset(pq,0,sizeof(pq));memset(qp,0,sizeof(qp));for(int p=0;p<(int)cliques.size();p++)for(int q=0;q<(int)parts.size();q++){int z=cliques[p]&parts[q];if(!z)continue;for(int i=0;i<4;i++)if(!(z&~S[i])){pq[i][p]|=1ull<<q;qp[i][q]|=1ull<<p;}}
for(int word=0;word<8;word++){uint64_t P=(1ull<<cliques.size())-1,Q=(1ull<<parts.size())-1;for(int i=0;i<3;i++){if(word>>i&1){uint64_t x=P;while(x){int p=__builtin_ctzll(x);x&=x-1;if(!(pq[i][p]&Q))P^=1ull<<p;}}else{uint64_t x=Q;while(x){int q=__builtin_ctzll(x);x&=x-1;if(!(qp[i][q]&P))Q^=1ull<<q;}}}bool ok=true;while(P){int p=__builtin_ctzll(P);P&=P-1;if(pq[3][p]&Q){ok=false;break;}}if(ok){success++;if(success<=5){cout<<"success word="<<word<<" sets=";for(int i=0;i<4;i++){for(int j=0;j<h;j++)if(S[i]>>j&1)cout<<E[j].first<<E[j].second<<",";cout<<" ";}cout<<endl;}}}}
void rec(int i){if(i==4){check();return;}for(int s:sets){S[i]=s;rec(i+1);}}
int main(int argc,char**argv){n=atoi(argv[1]);if(argc>2)d=atoi(argv[2]);for(int a=0;a<n;a++)for(int b=a+1;b<n;b++){eid[a][b]=E.size();E.emplace_back(a,b);}h=E.size();for(int i=0;i<(1<<h);i++)if(__builtin_popcount((unsigned)i)==d)sets.push_back(i);for(int x=0;x<(1<<n);x++){int z=0;for(int j=0;j<h;j++){auto[a,b]=E[j];if((x>>a&1)&&(x>>b&1))z|=1<<j;}cliques.push_back(z);}sort(cliques.begin(),cliques.end());cliques.erase(unique(cliques.begin(),cliques.end()),cliques.end());partitions(0,0); // n<=5
// First-set orbit representatives under vertex relabelling.
for(int s:sets){vector<int> pi(n);iota(pi.begin(),pi.end(),0);bool canon=true;do{int z=0;for(int j=0;j<h;j++)if(s>>j&1){auto[a,b]=E[j];a=pi[a];b=pi[b];if(a>b)swap(a,b);z|=1<<eid[a][b];}if(z<s){canon=false;break;}}while(next_permutation(pi.begin(),pi.end()));if(canon){S[0]=s;rec(1);}}
cout<<"n="<<n<<" d="<<d<<" total="<<total<<" hard="<<hard<<" successful words="<<success<<endl;
}
