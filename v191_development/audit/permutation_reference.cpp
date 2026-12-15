// Independent Held-Karp prefix DP; no inclusion-exclusion or forest contraction.
#include <iostream>
#include <vector>
#include <cstdint>
#include <cstdlib>
using namespace std;
uint64_t count(int n, int d1, int d2, bool cycle=false, bool endpoint=false){
 int N=1<<n;vector<uint64_t> dp((size_t)N*n);
 auto bad=[&](int a,int b){int x=abs(a-b);return x==d1||x==d2;};
 for(int s=0;s<n;s++){
   if(cycle&&s!=0)continue;
   if(endpoint&&s%2)continue;
   dp[(1<<s)*n+s]=1;
 }
 for(int m=1;m<N;m++)for(int a=0;a<n;a++){
   auto v=dp[(size_t)m*n+a];if(!v)continue;
   int rest=(N-1)^m;
   while(rest){int b=__builtin_ctz((unsigned)rest);rest&=rest-1;
     if(!bad(a,b))dp[(size_t)(m|1<<b)*n+b]+=v;}
 }
 uint64_t ans=0;for(int a=0;a<n;a++){
   if(cycle&&bad(a,0))continue;
   if(endpoint&&a<8)continue;
   ans+=dp[(size_t)(N-1)*n+a];
 }
 return cycle?ans*n:ans;
}
int main(){cout<<count(18,1,2)<<"\n"<<count(17,1,4)<<"\n"<<count(16,2,5)<<"\n"<<count(12,1,2,true)<<"\n"<<count(14,1,2,false,true)<<"\n";}
