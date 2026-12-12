"use strict";
function shape(task,mode="lazy"){
 const start=performance.now(),{w,f}=task,n=w.length,N=1<<n,all=N-1;
 if(n<1||n>8||w.some(x=>!Number.isInteger(x)||x<1||x>99))throw Error("Use 1–8 prices, each an integer from 1 to 99.");
 const binary=typeof f==="string";
 if(binary?!/^[01]+$/.test(f):!Array.isArray(f)||f.some(x=>!Number.isInteger(x)||x<=0||x>65535))throw Error("Enter bits or nonempty answer masks.");
 if(f.length!==N)throw Error("Expected "+N+" entries for "+n+" prices.");
 const a=binary?Array.from(f,x=>1<<Number(x)):f;
 let count={states:0,degree:0,plans:0,obligations:0,attempts:0};
 let cache=new Map(),memo=new Map(),nodes={},id=0;
 const bit=x=>31-Math.clz32(x);
 function state(M,X){
  const key=M*N+X;
  if(cache.has(key))return cache.get(key);
  let common=65535,active=0;
  for(let j=M;;j=(j-1)&M){
   common&=a[X+j];
   for(let h=j;h;h&=h-1)if(a[X+j]!==a[X+(j^(h&-h))])active|=h&-h;
   if(!j)break;
  }
  let I=[],cap=0;
  if(!common)for(let i=0;i<n;i++)if(M>>i&1){I.push(i);if(active>>i&1)cap+=w[i];}
  let s={M,X,key,I,cap,active,common,child:[]};cache.set(key,s);count.states++;return s;
 }
 function kids(s,i){return s.child[i]??=[state(s.M^(1<<i),s.X),state(s.M^(1<<i),s.X+(1<<i))];}
 function degree(s){
  if(s.g!==undefined)return s.g;
  if(s.common)return s.g=0;
  if(!binary)return s.g=Math.min(...s.I.map(i=>w[i]));
  count.degree++;
  let p=new Int16Array(N),d=0;
  for(let j=s.M;;j=(j-1)&s.M){p[j]=a[s.X+j]-1;if(!j)break;}
  for(let i of s.I)for(let j=s.M;j;j=(j-1)&s.M)if(j>>i&1)p[j]-=p[j^(1<<i)];
  for(let j=s.M;j;j=(j-1)&s.M)if(p[j]){
   let t=0;for(let h=j;h;h&=h-1)t+=w[bit(h&-h)];d=Math.max(d,t);
  }
  return s.g=d;
 }
 const leaf=s=>({cost:0,out:bit(s.common&-s.common)});
 const join=(i,l,r)=>({i,cost:w[i]+Math.max(l.cost,r.cost),children:[l,r]});
 function order(s){
  return s.order??=s.I.map(i=>{
   let [l,r]=kids(s,i);return [i,w[i]+Math.max(l.cap,r.cap),l.cap+r.cap];
  }).sort((a,b)=>a[1]-b[1]||a[2]-b[2]||a[0]-b[0]).map(t=>t[0]);
 }
 function feasible(s){
  if(s.plan)return s.plan;
  count.plans++;
  if(s.common)return s.plan=leaf(s);
  let i=order(s).find(j=>s.active>>j&1);
  return s.plan=join(i,...kids(s,i).map(feasible));
 }
 const root=state(all,0);
 let base=mode==="dp"?null:feasible(root),prep=performance.now();
 function dp(s){
  if(s.best)return s.best;
  if(s.common)return s.best=leaf(s);
  if(degree(s)===s.cap)return s.best=feasible(s);
  let best;
  for(let i of s.I)if(s.active>>i&1){
   let t=join(i,...kids(s,i).map(dp));
   if(!best||t.cost<best.cost)best=t;
   if(best.cost===degree(s))break;
  }
  return s.best=best;
 }
 let greedy=mode.startsWith("greedy"),useU=mode.endsWith("lazy");
 function prove(s,b){
  let key=s.key+"."+b;
  if(memo.has(key))return memo.get(key);
  count.obligations++;
  function save(x){memo.set(key,x);return x;}
  if(s.common)return save({plan:leaf(s)});
  if(degree(s)>=b)return save({proof:"degree"});
  if(useU&&s.cap<b)return save({plan:feasible(s)});
  let replies={};
  for(let i of order(s)){
   if(w[i]>=b)continue;
   const K=kids(s,i),score=t=>useU?feasible(t).cost:degree(t);
   let j=+(score(K[1])>score(K[0])),res=prove(K[j],b-w[i]);
   if(!res.proof){
    if(greedy)return save({});
    let other=prove(K[1-j],b-w[i]);
    if(!other.proof)return save({plan:join(i,...(j?[other.plan,res.plan]:[res.plan,other.plan]))});
    j=1-j;
   }
   replies[i]=j;
  }
  return save({proof:replies});
 }
 let plan=base,ok=true;
 if(mode==="dp")plan=dp(root);
 else while(plan.cost){
  count.attempts++;
  let res=prove(root,plan.cost);
  if(res.proof)break;
  if(greedy){ok=false;break;}
  if(!(res.plan.cost<plan.cost))throw Error("No descent");
  plan=res.plan;
 }
 const solved=performance.now(),before={...count};
 function extract(s,b){
  if(!b)return;
  let key=s.key+"."+b;
  if(nodes[key])return;
  let p;
  if(mode==="dp"){
   if(degree(s)>=b)p="degree";
   else{
    p={};
    for(let i of s.I)if(w[i]<b){
     let K=kids(s,i);
     p[i]=dp(K[0]).cost>=b-w[i]?0:1;
    }
   }
  }else p=memo.get(key).proof;
  nodes[key]=p;
  if(p!=="degree")for(let i in p)extract(kids(s,+i)[p[i]],b-w[i]);
 }
 if(ok)extract(root,plan.cost);
 let done=performance.now();
 return {task,mode,initial:base?.cost??null,plan,ok,nodes,count,before,ms:[prep-start,solved-prep,done-solved]};
}
if(typeof module!=="undefined")module.exports=shape;
