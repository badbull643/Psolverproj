function parseTask(kind,text,prices){
 const w=prices.trim().split(/[\s,]+/).map(Number),n=w.length;
 if(!prices.trim()||n>8||w.some(x=>!Number.isInteger(x)||x<1||x>99))throw Error("Enter 1–8 integer prices from 1 to 99.");
 if(text.length>1000)throw Error("Maximum 1,000 characters.");
 const N=1<<n;
 if(kind==="table")return {w,f:text.replace(/\s/g,"")};
 const letters="abcdefgh".slice(0,n);
 function index(c){let i=letters.indexOf(c);if(i<0||!c)throw Error("Use variables "+letters.split("").join(", ")+" for these prices.");return i;}
 if(kind==="xor"){
  const rows=text.trim().split(/\n/).filter(x=>x.trim()).map(line=>{
   let [s,b,...extra]=line.replace(/\s/g,"").split("=");
   if(!s||extra.length||!["0","1"].includes(b))throw Error("Use one equation per line, such as a ^ b = 1.");
   let I=s.split("^").map(x=>{if(x.length!==1)throw Error("Separate variables with ^.");return index(x);});
   return x=>I.reduce((a,i)=>a^(x>>i&1),Number(b));
  });
  if(!rows.length||rows.length>16)throw Error("Enter 1–16 equations.");
  let f=Array.from({length:N},(_,x)=>rows.reduce((a,r,i)=>a|(r(x)<<i),0));
  if(f.includes(0))throw Error("All equations can hold at once. No false equation is guaranteed.");
  return {w,f};
 }
 const s=text.replace(/\s/g,"");let j=0;
 function expr(k=0){
  if(k<3){
   const op="|^&"[k];let h=expr(k+1);
   while(s[j]===op){j++;let l=h,r=expr(k+1);h=x=>op==="|"?l(x)|r(x):op==="^"?l(x)^r(x):l(x)&r(x);}
   return h;
  }
  let c=s[j++];
  if(c==="("){let a=expr();if(s[j++]!==")")throw Error("Missing closing parenthesis.");return a;}
  if(c==="!"){let a=expr(3);return x=>1-a(x);}
  if(c==="1"||c==="0")return ()=>Number(c);
  let i=index(c);return x=>x>>i&1;
 }
 let h=expr();if(j!==s.length)throw Error("Unexpected character at position "+(j+1)+".");
 return {w,f:Array.from({length:N},(_,x)=>h(x)).join("")};
}
const examples=[
 ["expr","(!a & b) | (a & c)","1 2 4"],
 ["xor","c ^ d ^ e ^ f = 1\na ^ b ^ d ^ e = 0\nb ^ c ^ f = 0\nb ^ e = 0\nd ^ e = 0\nc ^ d = 0\na ^ b ^ c = 0","1 1 1 1 1 1"],
 ["table","11111111000001100000000100000111","1 1 1 1 1"]
];
if(typeof module!=="undefined")module.exports={parseTask,examples};
examples.push(["table", "00000000001100111010101000000000000011111011101110101010100010001100110000001111111111110000111100001111000000001010101000000000", "4 4 5 3 1 4 1"]);
