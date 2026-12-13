import sys, numpy as np, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0,"/home/claude/v103probe"); import probe_lib as P; import probe3 as Q
nd=P.top_node('feynman_test_10')[0]; ys=Q.ladder(nd,0,1)
for nm,fn in (("raw angle",lambda x:x),("cos",np.cos),("sin",np.sin),("tan(x/2)",lambda x:np.tan(x/2)),("x^2",lambda x:x**2)):
    print(Q.guess_recurrence(fn(ys),1,f"test_10 ladder, coordinate {nm}"))
