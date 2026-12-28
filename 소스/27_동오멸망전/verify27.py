# 만든 파일을 따로 다시 읽어 검사. 쓰는 법: python3 verify27.py <Scenario13.dat> <Scenario27.dat>
import sys,struct,collections
from lib import *
from han import hname,hangul
a,b=Sc(sys.argv[1]),Sc(sys.argv[2]); err=[]
h=struct.unpack_from('<I',b.H,0)[0]; print('번호',h&255,'연',(h>>12)&0x1ff,'월',((h>>22)&15)+1,hangul(b.H[4:25])); print(hangul(b.H[25:600]))
st=lambda s,i:(struct.unpack_from('<I',s.O,i*R+0x9c)[0]>>11)&15
G=b.S[5]; fac={}
for k in range(40):
    w,g,f=struct.unpack_from('<III',b.F,k*84); l=(w>>14)&0xfff
    if l!=0xfff:
        fac[k]=(l,(w>>7)&127); q=struct.unpack_from('<I',G,fac[k][1]*800)[0]
        if (q>>7)&0xfff!=l: err.append(('군주칸',k))
        if b.fac(l)!=k or st(b,l)!=3: err.append(('군주',k))
        print('세력',k,hname(b,l),'금',g,'군량',f)
cnt=collections.defaultdict(list)
for i in range(1500):
    if st(b,i)==3 and not b.hidden(i):
        if b.fac(i) not in fac: err.append(('소속',i))
        cnt[b.city(i)].append(i)
        y=(b.born(i),b.appear(i),b.died(i))
        if not(y[0]<=265 and y[1]<=279 and y[2]==360): err.append(('생몰',i,hname(b,i),y))
tot=collections.Counter(); num=collections.Counter()
for c in range(40):
    v,t=struct.unpack_from('<II',b.C,c*248+120); k=v&63; g=(v>>7)&0xfff
    if k not in fac or g not in cnt[c] or any(b.fac(i)!=k for i in cnt[c]): err.append(('도시',CITY[c])); continue
    if struct.unpack_from('<i',b.H,len(b.H)-176+4*c)[0]!=fac[k][1]: err.append(('색',CITY[c]))
    tot[k]+=t; num[k]+=len(cnt[c]); print(CITY[c],k,t,'태수',hname(b,g),[hname(b,i) for i in cnt[c]])
print('병력',dict(tot),'무장',dict(num))
for i in (194,192,808): print(hname(b,i),b.born(i),b.appear(i),b.died(i),CITY[b.city(i)] if b.city(i)<40 else '-',st(b,i),b.fac(i))
print('재야·미등장',[hname(b,i) for i in range(1350) if any(b.O[i*R+4:i*R+14]) and st(b,i) in (0,1,2)])
ok={0x40,0x9c,0xe4,0xe8}
for i in range(1500):
    for o in range(0,R,4):
        if o not in ok and a.O[i*R+o:i*R+o+4]!=b.O[i*R+o:i*R+o+4]: err.append(('무장 다른 칸',i,hex(o)))
for k in range(len(a.S)):
    if a.S[k]!=b.S[k]: print('바뀐 구간',k,sum(x!=y for x,y in zip(a.S[k],b.S[k])))
for k in range(300):
    o=struct.unpack_from('<I',b.S[14],k*76+56)[0]&0xfff
    if o<1500 and st(b,o)==5: err.append(('보물',k))
print('오류',len(err),err[:20])
