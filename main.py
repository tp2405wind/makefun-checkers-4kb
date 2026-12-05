import json,os,sys
from urllib.request import Request,urlopen
from urllib.error import URLError

N=[chr(97+2*(i%4)+i//4%2)+str(1+i//4) for i in range(32)]
S,J=[],[]
P,K=[],[]
for i in range(32):
 r,c=i//4,2*(i%4)+i//4%2
 s,j=[],[]
 for y,x in ((1,1),(1,-1),(-1,1),(-1,-1)):
  a,b=r+y,c+x
  if 0<=a<8 and 0<=b<8:
   m=4*a+b//2
   s.append((y,m))
   a,b=a+y,b+x
   if 0<=a<8 and 0<=b<8:j.append((y,m,4*a+b//2))
 S.append([[m for y,m in s if p==y or abs(p)==2] for p in (0,1,2,-2,-1)])
 J.append([[(m,k) for y,m,k in j if p==y or abs(p)==2] for p in (0,1,2,-2,-1)])
 P.append((0,0,2,4,7,11,16,0)[r]+3*(2<=r<=5 and 2<=c<=5)-(c in (0,7))+(r==0)*{2:8,4:4,6:8}.get(c,0))
 K.append(3*(min(r,7-r)+min(c,7-c))-6)
V=(0,100,130,130,100)
E=[[0,100+P[i],130+K[i],-130-K[31-i],-100-P[31-i]] for i in range(32)]

def crown(p,i):
 return p==1 and i>=28 or p==-1 and i<4

def gen(b,t,leaf=False):
 moves=[]
 own=[(i,p) for i,p in enumerate(b) if p*t>0]
 def jump(i,p,path,taken,value):
  more=False
  for m,k in J[i][p]:
   q=b[m]
   if b[k] or q*t>=0:continue
   more=True
   route=path+(k,)
   caps=taken+(m,)
   score=value+V[q]
   if crown(p,k):moves.append((route,caps,score,2*p))
   else:
    b[i]=b[m]=0
    b[k]=p
    jump(k,p,route,caps,score)
    b[k]=0
    b[i],b[m]=p,q
  if not more and taken:moves.append((path,taken,value,p))
 for i,p in own:jump(i,p,(i,),(),0)
 if moves:return moves
 steps=(((i,k),(),0,p*(1+crown(p,k))) for i,p in own for k in S[i][p] if not b[k])
 if leaf:
  for m in steps:return [m]
 return list(steps)

def child(b,m):
 path,caps,_,p=m
 c=b.copy()
 c[path[0]]=0
 for i in caps:c[i]=0
 c[path[-1]]=p
 return c

def name(m):
 return ''.join(N[i] for i in m[0])

def parse(s):
 s=''.join(s.split())
 return ['.bBWw'.index(c)-5*(c in 'Ww') for c in s[:32]],1 if s[32]=='b' else -1,int(s[33:])

TT,H={},{}
M=100000
budget=int(os.getenv('CK_NODES',4000))
limit=int(os.getenv('CK_MAXD',12))
nodes=0

def mate(v,n):
 return v+n*((v>90000)-(v<-90000))

def search(b,t,h,d,a,z,n,left):
 global nodes
 nodes+=1
 if nodes>budget:raise OverflowError
 if h>=40:return 0
 key=(tuple(b),t,h,min(left,40))
 dep,v,f,preferred=TT.get(key,(-1,0,0,None))
 if dep>=max(0,d):
  v=mate(v,-n)
  if f==0 or f==1 and v>=z or f==2 and v<=a:return v
 moves=gen(b,t,d<=0)
 if not moves:return n-M
 if left<=0:return 0
 if d<=0 and not moves[0][1]:
  mat=sum(V[p]*(1 if p>0 else -1) for p in b)
  return t*(sum(row[p] for row,p in zip(E,b))+mat*(b.count(0)-8)//96)
 def order(m):
  path,_,value,p=m
  return m==preferred,value+H.get((path[0],path[-1]),0)+30*(b[path[0]]!=p)
 moves.sort(key=order,reverse=True)
 old=a
 best=-M
 for m in moves:
  v=-search(child(b,m),-t,0 if m[1] else h+1,d-1,-z,-a,n+1,left-1)
  if v>best:best,chosen=v,m
  a=max(a,v)
  if a>=z:
   if not m[1]:
    k=m[0][0],m[0][-1]
    H[k]=H.get(k,0)+(d+1)**2
   break
 if len(TT)<200000:TT[key]=max(0,d),mate(best,n),1 if best>=z else 2 if best<=old else 0,chosen
 return best

def pick(b,t,h,legal,left):
 global nodes
 moves=gen(b,t)
 moves=[m for m in moves if name(m) in legal] or moves
 for d in range(1,limit+1) if len(moves)>1 else ():
  nodes=0
  ranks=[]
  a=-M
  try:
   for m in moves:
    v=-search(child(b,m),-t,0 if m[1] else h+1,d-1,-M,-a,1,left-1)
    ranks.append((v,m))
    a=max(a,v)
  except OverflowError:break
  ranks.sort(key=lambda x:x[0],reverse=True)
  moves=[m for v,m in ranks]
  if a>=M-100:break
 return name(moves[0])

def trial():
 url=os.environ['MAKEFUN_ENV_URL'].rstrip('/')
 def post(route,**data):
  with urlopen(Request(url+'/'+route,json.dumps(data).encode(),{'Content-Type':'application/json'})) as response:return json.load(response)
 g=post('game')
 while g['status']!='done':
  if g['status']=='over':
   print(g['game'],g['outcome'],g['reason'],g['clock_ms']-g['clock_left_ms'],file=sys.stderr)
   g=post('game')
  else:
   m=pick(*parse(g['position']),g['legal_moves'],g['max_plies']-g['plies'])
   g=post('move',game=g['game'],move=m)
 print(*(g[k] for k in ('wins','draws','losses')),file=sys.stderr)

if __name__=='__main__':
 try:trial()
 except URLError as e:sys.exit(str(e))
