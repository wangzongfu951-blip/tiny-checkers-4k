import json,os,sys,urllib.request,urllib.error
U=os.environ.get("MAKEFUN_ENV_URL") or sys.exit(1)
F="abcdefgh";SQ=[];IX={}
for i in range(32):
 r=i//4;f=(i%4)*2+r%2;SQ.append((f,r));IX[(f,r)]=i
ST=[[IX.get((SQ[i][0]+df,SQ[i][1]+dr),-1) for df,dr in((-1,-1),(1,-1),(-1,1),(1,1))]for i in range(32)]
DR={1:(2,3),2:(0,1,2,3),3:(0,1),4:(0,1,2,3)}
def foe(p,q):return p and q and (p<3)!=(q<3)
def caps(b,i,p,path,out):
 for d in DR[p]:
  m=ST[i][d]
  if m<0 or not foe(p,b[m]):continue
  l=ST[m][d]
  if l<0 or b[l]:continue
  nb=b[:];nb[i]=0;nb[m]=0
  if p==1 and SQ[l][1]==7:nb[l]=2;out.append(path+(l,))
  elif p==3 and SQ[l][1]==0:nb[l]=4;out.append(path+(l,))
  else:
   nb[l]=p;k=len(out);caps(nb,l,p,path+(l,),out)
   if len(out)==k:out.append(path+(l,))
def gen(b,sd):
 out=[];q=[]
 for i in range(32):
  p=b[i]
  if not p or (p<3)!=(sd==1):continue
  caps(b,i,p,(i,),out)
  for d in DR[p]:
   j=ST[i][d]
   if j>=0 and not b[j]:q.append((i,j))
 return out if out else q
def apply(b,mv):
 b=b[:];p=b[mv[0]];b[mv[0]]=0
 for a,c in zip(mv,mv[1:]):
  fa,ra=SQ[a];fc,rc=SQ[c]
  if abs(rc-ra)==2:b[IX[((fa+fc)//2,(ra+rc)//2)]]=0
 l=mv[-1]
 if p==1 and SQ[l][1]==7:p=2
 if p==3 and SQ[l][1]==0:p=4
 b[l]=p;return b
def ev(b):
 s=0;n=0
 for i in range(32):
  p=b[i]
  if not p:continue
  n+=1;f,r=SQ[i];c=8 if 2<=f<=5 and 2<=r<=5 else 0
  if p==1:s+=100+r*8+c+(40 if r==6 else 0)
  elif p==2:s+=310+c*2
  elif p==3:s-=100+(7-r)*8+c+(40 if r==1 else 0)
  else:s-=310+c*2
 if n<=10:s+=s//6
 return s
TT={};KL={};ND=[0];BUD=[30000]
class Ab(Exception):pass
def iscap(m):return abs(SQ[m[1]][1]-SQ[m[0]][1])==2
def qs(b,sd,a,be,ply):
 ND[0]+=1
 if ND[0]>BUD[0]:raise Ab
 ms=gen(b,sd)
 if not ms:return -100000+ply
 if not iscap(ms[0]):return ev(b) if sd==1 else -ev(b)
 best=-10**9
 for m in ms:
  v=-qs(apply(b,m),3 if sd==1 else 1,-be,-a,ply+1)
  if v>best:best=v
  if v>a:a=v
  if a>=be:break
 return best
def sc(b,sd,dep,a,be,ply):
 ND[0]+=1
 if ND[0]>BUD[0]:raise Ab
 if dep<=0:return qs(b,sd,a,be,ply)
 key=(bytes(b),sd);t=TT.get(key)
 if t and t[0]>=dep:
  if t[2]==0:return t[1]
  if t[2]==1:a=max(a,t[1])
  else:be=min(be,t[1])
  if a>=be:return t[1]
 ms=gen(b,sd)
 if not ms:return -100000+ply
 kl=KL.get(ply,())
 ms.sort(key=lambda m:(0 if t and m==t[3] else 1 if m in kl else 2,-len(m) if iscap(m) else 0))
 best=-10**9;bm=ms[0];oa=a
 for m in ms:
  v=-sc(apply(b,m),3 if sd==1 else 1,dep-1,-be,-a,ply+1)
  if v>best:best,bm=v,m
  if v>a:a=v
  if a>=be:
   if not iscap(m):KL[ply]=(m,)+kl[:1]
   break
 TT[key]=(dep,best,0 if oa<best<be else 1 if best>=be else 2,bm)
 return best
def mname(m):return "".join(F[SQ[i][0]]+str(SQ[i][1]+1) for i in m)
def parse(s):return tuple(IX[(F.index(s[i]),int(s[i+1])-1)] for i in range(0,len(s),2))
def pick(pos,legal):
 pt=pos.split();mp={".":0,"b":1,"B":2,"w":3,"W":4}
 b=[mp[c] for c in pt[0]];sd=1 if pt[1]=="b" else 3
 if len(legal)==1:return legal[0],0
 ND[0]=0
 best=parse(legal[0]);bs=0
 try:
  for dep in range(1,41):
   a=-10**9;bm=best;bv=-10**9
   for m in gen(b,sd):
    v=-sc(apply(b,m),3 if sd==1 else 1,dep-1,-10**9,-a,1)
    if v>bv:bv,bm=v,m
    if v>a:a=v
   best,bs=bm,bv
 except Ab:pass
 nm=mname(best)
 if nm in legal:return nm,bs
 return max(legal,key=lambda s:(ev(apply(b,parse(s))) if sd==1 else -ev(apply(b,parse(s))))),bs
def post(p,body):
 q=urllib.request.Request(U+p,data=json.dumps(body).encode(),headers={"content-type":"application/json"})
 try:
  with urllib.request.urlopen(q) as r:return json.load(r)
 except urllib.error.HTTPError as e:sys.exit(f"{p} HTTP {e.code}")
def main():
 while 1:
  g=post("/game",{})
  if g["status"]=="done":break
  while g["status"]=="your_move":
   mv,bs=pick(g["position"],g["legal_moves"])
   if bs<-2000:g=post("/resign",{"game":g["game"]})
   else:g=post("/move",{"game":g["game"],"move":mv})
if __name__=="__main__":main()
