# 동오멸망전 무이벤트(29번): 27번에서 이벤트로만 나오는 사람을 빼고, 이벤트용으로 빼 두었던 여성 무장 7명을 시작 배치로 되돌림
# 쓰는 법: python3 build29.py <무장패치판 Scenario13.dat> <Scenario27.dat> <Scenario29.dat>
import sys,os,struct,hashlib,pickle
HERE=os.path.dirname(os.path.abspath(__file__)); L=os.path.join(HERE,'..','27_동오멸망전'); sys.path.insert(0,L)
from crypt import xcrypt
from lib import CITY
R=292; NUMBER=29; YEAR=279; DEATH=360
TITLE='동오멸망전 무이벤트'
# 도시, 세력 칸(0 진, 2 오), 부활 여부. 27번 5판에서 있던 자리와 같음
WOMEN={801:('낙양',0,0),813:('낙양',0,0),1053:('낙양',0,0),1071:('오',2,0),806:('운남',0,0),168:('운남',0,1),830:('운남',0,1)}
def load(p):
    d=open(p,'rb').read(); n=struct.unpack_from('<I',d,4)[0]; o=struct.unpack_from('<%dI'%(n+1),d,8)
    return d,o,[bytearray(xcrypt(d[o[k]:o[k+1]])) if k else bytearray(d[o[0]:o[1]]) for k in range(n)]
_,_,A=load(sys.argv[1]); d,offs,S=load(sys.argv[2]); O,B,H,TR=S[-1],A[-1],S[1],S[14]
def rd(i,o): return struct.unpack_from('<I',O,i*R+o)[0]
def wr(i,o,v): struct.pack_into('<I',O,i*R+o,v&0xFFFFFFFF)
def setb(v,sh,w,x): m=((1<<w)-1)<<sh; return (v&~m)|((x<<sh)&m)
def status(i,st,loyal=0): wr(i,0x9c,setb(rd(i,0x9c),11,4,st)); wr(i,0xe4,setb(rd(i,0xe4),0,8,loyal))
state=lambda i:(rd(i,0x9c)>>11)&15
hidden=[i for i in range(1500) if any(O[i*R+4:i*R+14]) and state(i)==0]; assert len(hidden)==173,len(hidden)
for i in set(hidden)|set(WOMEN):          # 이벤트로만 나오던 사람: 바탕 기록으로 돌린 뒤 고인으로
    O[i*R:(i+1)*R]=B[i*R:(i+1)*R]
    wr(i,0xe8,0x3FFFFC00); status(i,5)
for i,(c,f,back) in WOMEN.items():        # build27.py 의 배치 규칙과 같음
    w=rd(i,0x40); b,a,x=w&0x1ff,(w>>10)&0x1ff,(w>>20)&0x1ff; assert back or 265<=x<=278,(i,x)
    wr(i,0x40,(YEAR-(x-b))|(w&0x200)|(YEAR<<10)|(DEATH<<20)|(w&0xE0000000))
    wr(i,0xe8,YEAR|(f<<10)|(CITY.index(c)<<17)); status(i,3,90 if back else 95)
gone=[i for i in hidden if i not in WOMEN]; free=back_=0
for k in range(300):                      # 고인이 가진 보물은 주인 없음
    w=struct.unpack_from('<I',TR,k*76+56)[0]
    if w&0xfff in gone: struct.pack_into('<I',TR,k*76+56,w|0xfff); free+=1
    o=struct.unpack_from('<I',A[14],k*76+56)[0]&0xfff
    if o in WOMEN: assert w&0xfff==0xfff; struct.pack_into('<I',TR,k*76+56,(w&~0xfff)|o); back_+=1   # 되돌린 여성의 원래 보물
EV=[s for s in S if len(s)==1016]; EA=[s for s in A if len(s)==1016]; assert len(EV)==len(EA)==1
for j in range(100,200): struct.pack_into('<I',EV[0],j*4,1)   # 새 이벤트 깃발은 모두 끝난 것으로
pref,inv=pickle.load(open(os.path.join(L,'encmap.pkl'),'rb'))
def enc(s):
    out=b''
    for ch in s:
        if ord(ch)<128: out+=ch.encode(); continue
        k=max(pref[ch],key=pref[ch].get) if ch in pref else inv[ch][0]
        out+=bytes([k>>8,k&255])
    return out
h=struct.unpack_from('<I',H,0)[0]; assert h&0xff==27
struct.pack_into('<I',H,0,setb(h,0,8,NUMBER))
t=enc(TITLE); assert len(t)<=20,len(t); H[4:25]=t.ljust(21,b'\0')
end=25+bytes(H[25:]).index(b'\0'); de=enc(open(os.path.join(HERE,'desc.txt'),encoding='utf8').read().strip()); assert len(de)<=end-25
H[25:end]=de.ljust(end-25,b'\0')
out=bytearray(d[:offs[1]])
for k in range(1,len(S)): out+=xcrypt(bytes(S[k]))
assert len(out)==len(d); open(sys.argv[3],'wb').write(out)
print('뺀 사람',len(gone),'넣은 여성',len(WOMEN),'주인 없앤 보물',free,'돌려준 보물',back_,'제목',len(t),'설명',len(de),hashlib.sha256(out).hexdigest().upper())
