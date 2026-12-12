from batch import exits,extra
import csv
with open('tradeoffs.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow(['N','D','exact_exits','one_percent_extra_reads','one_percent_exits','five_percent_extra_reads','five_percent_exits','zero_exit_additional_cost'])
 for n in range(2,10001):
    d=5*n+4;s=d//100;t=d//20;k=exits(n,s);j=exits(n,t)
    assert k<=17 and (n<160 or k<=9) and (n<201 or k==9)
    assert j<=1 and (n<9 or j==1)
    for x,a in [(s,k),(t,j)]:assert extra(n,a)<=x and (a==0 or extra(n,a-1)>x)
    w.writerow([n,d,n-2,s,k,t,j,extra(n,0)])
    if n in [4,19,20,39,100,159,160,200,201,1000]:print(n,d,n-2,s,k,t,j,extra(n,0))
