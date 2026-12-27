import sys,struct;sys.path.insert(0,'/tmp/hj')
from lib import *
from collections import Counter,defaultdict
a=Sc('/mnt/user-data/uploads/San12WPK/PK/Scenario/Scenario1.dat'); b=Sc(sys.argv[1])
print('dead-form upper bits (orig):',Counter(a.e(i)>>23 for i in range(1500) if a.hidden(i) and a.city(i)==63).most_common(4))
print('hidden-city upper bits (orig):',Counter(a.e(i)>>23 for i in range(1500) if a.hidden(i) and a.city(i)!=63).most_common(4))
own={}
for c in range(40):
    v=struct.unpack_from('<i',b.C,c*248+120)[0]; f=v&63; g=(v>>7)&0x1fff
    if f!=63: own[c]=(f,g)
facs={}
for k in range(40):
    dw=struct.unpack_from('<I',b.F,k*84)[0]; lord=(dw>>14)&0xfff
    if lord!=0xfff: facs[k]=(lord,(dw>>7)&127)
print('factions',{k:(b.nm(l),col) for k,(l,col) in facs.items()})
err=[]
g=defaultdict(list)
for i in range(1500):
    if b.hidden(i): continue
    f,c=b.fac(i),b.city(i)
    if c not in own or own[c][0]!=f: err.append(('city not own',i,b.nm(i),f,c))
    if f not in facs: err.append(('fac dead',i))
    g[(f,CITY[c])].append(b.nm(i))
for c,(f,gv) in own.items():
    if b.hidden(gv) or b.city(gv)!=c or b.fac(gv)!=f: err.append(('gov',c))
for k,(l,col) in facs.items():
    if b.hidden(l) or b.fac(l)!=k: err.append(('lord',k))
    slot=struct.unpack_from('<I',b.S[5],col*800)[0]
    if (slot>>7)&0xfff!=l: err.append(('slot',k,hex(slot)))
for c in range(40):
    col=struct.unpack_from('<i',b.H,len(b.H)-176+4*c)[0]
    exp=facs[own[c][0]][1] if c in own else -1
    if col!=exp: err.append(('color',c,col,exp))
print('errors',err)
for k in sorted(g): print(k,len(g[k]),' '.join(g[k]))
print('own',{CITY[c]:(f,b.nm(gv)) for c,(f,gv) in own.items()})
ron=[(b.nm(i),CITY[b.city(i)]) for i in range(1500) if b.hidden(i) and b.city(i)!=63 and b.appear(i)<=184 and not (a.hidden(i))]
print('new ronin',ron)
later=[(b.nm(i),CITY[b.city(i)],b.appear(i)) for i in range(1500) if b.hidden(i) and b.appear(i)>184 and not a.hidden(i)]
print('later',later)
print('gone',[b.nm(i) for i in range(1500) if b.hidden(i) and b.city(i)==63 and not a.hidden(i)])
h=struct.unpack_from('<I',b.H,0)[0]; print('hdr',h&255,(h>>12)&0x1ff,(h>>21)&15, bytes(b.H[4:25]))
# 다른 구간 바뀐 곳
for k,(x,y) in enumerate(zip(a.S,b.S)):
    if x!=y: print('sec',k,len(x),sum(1 for p,q in zip(x,y) if p!=q),'bytes changed')
