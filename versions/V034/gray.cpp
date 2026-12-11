#include <iostream>
#include <cstdint>
#include <chrono>
int main(){
 uint64_t a[31],z; if(!(std::cin>>z))return 1;
 for(auto &u:a)if(!(std::cin>>u))return 1;
 auto t=std::chrono::steady_clock::now();
 auto best=z;int m=__builtin_popcountll(z);
 for(uint32_t i=1;i<(1u<<31);++i){
    z^=a[__builtin_ctz(i)];int w=__builtin_popcountll(z);
    if(w<m){best=z;m=w;}
 }
 std::cout<<best<<" "<<m<<" "<<std::chrono::duration<double>(std::chrono::steady_clock::now()-t).count()<<"\n";
}
