# 2판 추가 검사: 신분·충성, 바뀐 칸, 새 무장, 글자
import sys,os,struct,collections
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
from lib import *; from han import hangul,hname
a=Sc(sys.argv[1]); b=Sc(sys.argv[2])
err=[]
def st(s,i): return (struct.unpack_from('<I',s.O,i*R+0x9c)[0]>>11)&15
def loy(s,i): return s.O[i*R+0xe4]
chg=[i for i in range(1500) if a.O[i*R:(i+1)*R]!=b.O[i*R:(i+1)*R]]
offs=collections.Counter()
for i in chg:
    if i in range(0): continue
    for o in range(0,R,4):
        if a.O[i*R+o:i*R+o+4]!=b.O[i*R+o:i*R+o+4]: offs[hex(o)]+=1
print('changed officers',len(chg),'offsets changed (old officers):',dict(offs))
if set(offs)-{'0x40','0x9c','0xe4','0xe8'}: err.append('unexpected offset')
for i in range(1500):
    e=b.e(i); s=st(b,i)
    if not any(b.O[i*R+4:i*R+14]): continue
    if i in chg:
        if e==0x3FFFFC00: w=5
        elif not b.hidden(i) and b.fac(i)!=63: w=3
        else: w=0 if b.appear(i)>184 else 1
        if s!=w: err.append(('status',i,s,w))
        if (s==3)!=(loy(b,i)>0): err.append(('loyal',i,loy(b,i)))
        if s==3 and (e&0x1ff)>184: err.append(('join year',i))
print('status of all named officers:',collections.Counter(st(b,i) for i in range(1500) if any(b.O[i*R+4:i*R+14])))
print('active count',sum(1 for i in range(1500) if not b.hidden(i) and b.fac(i)!=63))
for i in range(0):
    r=b.O[i*R:(i+1)*R]
    print(i,hname(b,i),bytes(r[0xe:0x16]).split(b'\0')[0],'face',(struct.unpack_from('<I',r,0x3c)[0]>>2)&0xfff,'sex',r[0x3c]&3,'b/a/d',b.born(i),b.appear(i),b.died(i),list(r[0x44:0x48]),'st',st(b,i),'loy',loy(b,i),'fac',b.fac(i),CITY[b.city(i)],'F8',hex(struct.unpack_from('<I',r,0xf8)[0]),'A0',struct.unpack_from('<I',r,0xa0)[0])
    if struct.unpack_from('<I',r,0)[0]!=i or not r[0xf8]&1: err.append(('new',i))
    if '?' in hname(b,i): err.append(('glyph',i))
print('title:',hangul(b.H[4:25])); print('desc:',hangul(b.H[25:492]))
print('after desc zero:',not any(b.H[25+len(bytes(b.H[25:]).split(b"\0")[0]):492]), 'tail same:',a.H[492:len(a.H)-176]==b.H[492:len(b.H)-176])
h=struct.unpack_from('<I',b.H,0)[0]; h0=struct.unpack_from('<I',a.H,0)[0]; print('number',h&255,'date bits same',h>>8==h0>>8,'year',(h>>12)&0x1ff,'month',((h>>22)&15)+1)
print('all active names:'); 
for i in range(1500):
    if not b.hidden(i) and b.fac(i)!=63 and '?' in hname(b,i): err.append(('glyph',i))
# 도시: 주인 없는 도시 값
for c in range(40):
    x=a.C[c*248:(c+1)*248]; y=b.C[c*248:(c+1)*248]
    d=[o for o in range(0,248,4) if x[o:o+4]!=y[o:o+4]]
    if set(d)-{120,124}: err.append(('city',c,d))
print('cities owned',sum(1 for c in range(40) if struct.unpack_from('<i',b.C,c*248+120)[0]&63!=63))
print('ERRORS',err)
