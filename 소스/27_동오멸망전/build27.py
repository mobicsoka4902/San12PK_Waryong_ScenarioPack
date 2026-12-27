# 동오멸망전(가상) 시나리오: 무장패치판 Scenario13.dat(223년) -> Scenario27.dat
# 쓰는 법: python3 build27.py <Scenario13.dat> <Scenario27.dat>
import sys,os,struct,hashlib,pickle
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
from crypt import xcrypt
from lib import CITY
SRC,DST=sys.argv[1],sys.argv[2]
YEAR,MONTH=279,11
R=292; CI={c:i for i,c in enumerate(CITY)}
d=open(SRC,'rb').read()
n=struct.unpack_from('<I',d,4)[0]; offs=struct.unpack_from('<%dI'%(n+1),d,8)
S=[bytearray(xcrypt(d[offs[k]:offs[k+1]])) if k else bytearray(d[offs[0]:offs[1]]) for k in range(n)]
H,C,F,G=S[1],S[2],S[3],S[5]; O=S[-1]; T=S[6]; TR=S[14]
assert (len(C),len(F),len(G),len(T),len(TR),len(O))==(9920,3360,32000,7680,22800,438000)
def rd(i,o): return struct.unpack_from('<I',O,i*R+o)[0]
def wr(i,o,v): struct.pack_into('<I',O,i*R+o,v&0xFFFFFFFF)
def setb(v,sh,w,x): m=((1<<w)-1)<<sh; return (v&~m)|((x<<sh)&m)
def named(i): return any(O[i*R+4:i*R+14])
def state(i): return (rd(i,0x9c)>>11)&15
def status(i,st,loyal=0):
    wr(i,0x9c,setb(rd(i,0x9c),11,4,st)); wr(i,0xe4,setb(rd(i,0xe4),0,8,loyal))
def life(i,born=None,appear=None,died=None):
    w=rd(i,0x40)
    if born is not None: w=setb(w,0,9,born)
    if appear is not None: w=setb(w,10,10,appear)
    if died is not None: w=setb(w,20,9,died)
    wr(i,0x40,w)
def years(i): w=rd(i,0x40); return w&0x1ff,(w>>10)&0x1ff,(w>>20)&0x1ff
JIN,WU,GUO=0,2,4                     # 원본 세력 칸: 조비, 손권, 맹획 자리를 다시 씀. GUO = 수윤 세력(곽마의 난). 실제 부하 하전·왕족·오술·은흥은 게임에 없음. 수칙 = 수윤의 아버지(삼14 자료)
FAC={JIN:(153,140000,800000),WU:(494,20000,150000),GUO:(712,8000,20000)}
# 도시: (세력, 병력, 진 건국(265년) 뒤 인물, 부활 도적). 279년 전에 죽은 사람은 죽은 나이로 돌아옴(가상). 첫 사람이 태수
P={ '낙양':(JIN,80000,[153,509,883,745,1036,156,412,462,1018,618,727,839,1085,510,1025,739,467,597,55],[]),'성도':(JIN,90000,[22,736],[]),'영안':(JIN,70000,[1011,518],[]),
 '양양':(JIN,100000,[323,161,63,1056,376,1058,1046],[]),'신야':(JIN,60000,[491],[]),'여남':(JIN,50000,[601,595,481],[]),
 '수춘':(JIN,100000,[502,740,847,854,732,511,857,979],[]),'하비':(JIN,70000,[705,449],[]),'무위':(JIN,20000,[1023,654,1054],[]),'장안':(JIN,20000,[352,645],[]),
 '업':(JIN,20000,[496,582],[]),'평원':(JIN,20000,[845],[]),'천수':(JIN,20000,[669,685,668,605],[]),'한중':(JIN,20000,[1082],[]),
 '자동':(JIN,20000,[737,490,184,493],[]),'강주':(JIN,20000,[986],[]),'여강':(JIN,30000,[621],[296,390]),
 '계':(JIN,20000,[899],[]),'진양':(JIN,20000,[5,1084],[]),'북해':(JIN,20000,[497],[]),'허창':(JIN,20000,[728],[]),
 '남피':(JIN,40000,[],[258,275,280,122,112]),'완':(JIN,35000,[],[276,264]),'상용':(JIN,25000,[],[80,240,1080]),
 '소패':(JIN,35000,[],[327,37,420,98,257,162,324,356]),'북평':(JIN,20000,[1000],[299,321]),'양평':(JIN,20000,[],[69,633]),
 '복양':(JIN,30000,[],[254,586,206,644]),'진류':(JIN,30000,[],[78,1067,387,603,477]),
 '운남':(JIN,50000,[],[369,50,371,365,248,246,319,0,105,357,388,374,135,172,41]),
 '건업':(WU,52000,[494,270,746,836,838,681,848,514,303,483,577,642,676,698,874,1024,1049,1108,627],[]),'강릉':(WU,42000,[670,880,675,394,478,725,1070],[]),'강하':(WU,35000,[1008,843,519],[]),
 '장사':(WU,22000,[1007,850],[]),'영릉':(WU,22000,[1004,508],[]),'시상':(WU,16000,[886,888],[]),'오':(WU,15000,[616,878],[]),
 '회계':(WU,12000,[1009,991,996,1095],[]),'무릉':(WU,14000,[691,528],[]),'계양':(GUO,15000,[712,610,718],[])}
# 여성 무장(축융 왕원희 관은병 신헌영 화만 양휘유 육울생)은 다른 이벤트용으로 뺌(사용자 결정). 황월영은 등용 이벤트
assert set(P)==set(CITY)
HIDE={194:53,192:49,808:48}          # 제갈량·제갈균·황월영: 돌아올 때 만 나이. 장사 미등장, 이벤트 실패 시 281년 재야
HIDE_YEAR=400
# 이민족: 우두머리는 직함 무장(원본에서 우두머리가 죽으면 나오는 대장), 이름 있는 16명은 원래 부족 소속 그대로
CHIEF={1:1379,2:1385,3:1391,4:1397,5:1403}   # 남만대왕 오환선우 흉노선우 산월대왕 저강대왕
DEATH=360                            # 게임은 350년에 끝남. 등장 인물 몰년을 모두 그 뒤로(가상, 사용자 결정)
cast=[i for v in P.values() for i in v[2]+v[3]]; assert len(cast)==len(set(cast))==163,len(cast)
assert all(named(i) for i in cast+list(HIDE))
foreign=[i for i in range(1500) if (rd(i,0xe8)>>16)&1 and state(i)==3 and i<900]   # 이민족(올돌골 등): 그대로, 수명만
assert not set(foreign)&set(cast)
for i in range(1500):                # 나머지는 모두 고인
    if not named(i) or i in cast or i in HIDE or i in foreign: continue
    if i<750 or 800<=i<900 or 965<=i<1150:
        wr(i,0xe8,0x3FFFFC00); status(i,5)
lords={v[0] for v in FAC.values()}
for c,(f,tr,real,back) in P.items():
    for i in real+back:
        b,a,x=years(i)
        if i in back or x<=278: life(i,YEAR-(x-b),YEAR,DEATH); join=YEAR
        else:
            life(i,died=DEATH)
            join=min(a,YEAR); assert a<=YEAR,i
        wr(i,0xe8,join|(f<<10)|(CI[c]<<17))
        status(i,3,100 if i in lords else (90 if i in back else 95))
for i,age in HIDE.items():
    life(i,YEAR-age,HIDE_YEAR,DEATH)
    wr(i,0xe8,(63<<10)|(1<<16)|(CI['장사']<<17)); status(i,0)
for i in foreign:
    b,a,x=years(i); life(i,YEAR-(x-b),YEAR,DEATH)
# 이벤트 깃발 처음 값(1016B 구간 앞 200칸×4B). 바탕 값이 대부분 1(끝남)이라 새 이벤트용 100~199를 0으로. 0~99는 원본 이벤트 몫이라 그대로
EV=[k for k in range(n) if len(S[k])==1016]; assert len(EV)==1; EV=S[EV[0]]
for j in range(100,200): assert struct.unpack_from('<I',EV,j*4)[0] in (0,1); struct.pack_into('<I',EV,j*4,0)
TB=[k for k in range(n) if len(S[k])==384]; assert len(TB)==1; TB=S[TB[0]]
for t,i in CHIEF.items():
    assert (rd(i,0xe8)>>17)&63==t and state(i)==5
    status(i,3)                      # 산적두령(1373)과 같은 꼴
    w=struct.unpack_from('<I',TB,t*64)[0]; assert w&63==t; struct.pack_into('<I',TB,t*64,setb(w,14,12,i))
# 세력
# 수윤 세력 색: 바탕의 맹획 칸(26, 오와 비슷한 붉은색) 대신 원소 칸(7)으로. 색은 색 칸 번호에 묶여 있음
OLD,NEW=26,7
w=struct.unpack_from('<I',F,GUO*84)[0]; assert (w>>7)&127==OLD
assert (struct.unpack_from('<I',G,NEW*800)[0]>>7)&0xfff==0xfff
struct.pack_into('<I',F,GUO*84,setb(w,7,7,NEW))
ra,rb=bytes(G[OLD*800:OLD*800+800]),bytes(G[NEW*800:NEW*800+800])
G[NEW*800:NEW*800+800]=ra; G[OLD*800:OLD*800+800]=rb
for sl in (OLD,NEW):
    g=struct.unpack_from('<I',G,sl*800)[0]; struct.pack_into('<I',G,sl*800,setb(setb(g,0,7,sl),20,7,sl))
for sl in range(40):
    for base in (0x13c,0x1dc,0x27c):
        x=struct.unpack_from('<I',G,sl*800+base+4*OLD)[0]; y=struct.unpack_from('<I',G,sl*800+base+4*NEW)[0]
        struct.pack_into('<I',G,sl*800+base+4*OLD,y); struct.pack_into('<I',G,sl*800+base+4*NEW,x)
color={}
for k in range(40):
    w=struct.unpack_from('<I',F,k*84)[0]; slot=(w>>7)&127
    if (w>>14)&0xfff==0xfff: continue
    g=struct.unpack_from('<I',G,slot*800)[0]
    if k in FAC:
        lord,gold,food=FAC[k]; color[k]=slot
        struct.pack_into('<III',F,k*84,setb(w,14,12,lord),gold,food)
        struct.pack_into('<I',G,slot*800,setb(g,7,12,lord))
    else:
        struct.pack_into('<III',F,k*84,0xFFFFFF80|k,1000,1000)
        struct.pack_into('<I',G,slot*800,slot|(0xfff<<7)|(slot<<20))
for j in range(8,192,4): struct.pack_into('<i',T,GUO*192+j,-1)
def rel(a,b,v):
    for x,y in ((a,b),(b,a)): struct.pack_into('<I',G,color[x]*800+0x13c+4*color[y],v)
rel(JIN,WU,0); rel(WU,GUO,0); rel(JIN,GUO,50)
# 정전 기간(달). 세력 기록 800B 안 0x13c 信用[40], 0x1dc 同盟期間[40], 0x27c 停戦期間[40] (exe 칸 이름 순서로 추정, 동맹은 원본 200년·208년 값으로 확인, 정전은 게임 확인 전)
def truce(a,b,m):
    for x,y in ((a,b),(b,a)):
        o=color[x]*800+0x27c+4*color[y]; assert struct.unpack_from('<I',G,o)[0]==0; struct.pack_into('<I',G,o,m)
truce(WU,GUO,6)
# 바탕(223년)의 위-오, 위-맹획 동맹 6개월이 진-오, 진-수윤에 그대로 남아 있었음 → 지움
for x,y in ((JIN,WU),(WU,JIN),(JIN,GUO),(GUO,JIN)): struct.pack_into('<I',G,color[x]*800+0x1dc+4*color[y],0)
# 황제: 무장 +0x9C 비트3~10 = 관직(0 황제, 1 왕, 2 공, 5 대장군, 69 주목·주자사 계열, 255 없음; 원본 군주들로 확인). 세력 기록 +4 낮은 바이트 = 국호 번호로 추정(223년 조비 0, 유선 2, 그 밖 0xff)
for f,kuk in ((JIN,3),(WU,1)):   # 국호 표(Scenario0 의 4300B 구간, 100B씩): 0 위, 1 오, 2 촉, 3 진, 36 황건
    i=FAC[f][0]; wr(i,0x9c,setb(rd(i,0x9c),3,8,0))
    o=color[f]*800+4; struct.pack_into('<I',G,o,setb(struct.unpack_from('<I',G,o)[0],0,8,kuk))
# 도시
for name,(f,tr,real,back) in P.items():
    c=CI[name]; v=struct.unpack_from('<I',C,c*248+120)[0]
    struct.pack_into('<II',C,c*248+120,(v&~0xFFFFF)|f|((real+back)[0]<<7),tr)
    struct.pack_into('<i',H,len(H)-176+4*c,color[f])
# 보물: 고인이 가진 것은 주인 없음
for k in range(300):
    w=struct.unpack_from('<I',TR,k*76+56)[0]; o=w&0xfff
    if o<1500 and o not in cast and o not in HIDE and o not in foreign: struct.pack_into('<I',TR,k*76+56,w|0xfff)
# 머리
pref,inv=pickle.load(open(os.path.join(HERE,'encmap.pkl'),'rb'))
def enc(s):
    out=b''
    for ch in s:
        if ord(ch)<128: out+=ch.encode(); continue
        k=max(pref[ch],key=pref[ch].get) if ch in pref else inv[ch][0]
        out+=bytes([k>>8,k&255])
    return out
h=struct.unpack_from('<I',H,0)[0]
assert h&0xff==13 and (h>>12)&0x1ff==223
h=setb(setb(setb(h,0,8,27),12,9,YEAR),22,4,MONTH-1)
h|=0x100   # 비트8 = 가상 표시(비트8~11: 사실 0·4, 가상 1 영웅집결·5 전국칠웅/패왕원소). 5 = 패왕원소와 같은 값
struct.pack_into('<I',H,0,h)
t=enc('동오멸망전'); assert len(t)<=20; H[4:25]=t.ljust(21,b'\0')
end=25+bytes(H[25:]).index(b'\0'); z=end
while any(H[z:z+12]): z+=1
de=enc(open(os.path.join(HERE,'desc.txt'),encoding='utf8').read().strip()); assert len(de)<=end-25,(len(de),end-25)
H[25:z]=de.ljust(z-25,b'\0')
out=bytearray(d[:offs[1]])
for k in range(1,n): out+=xcrypt(bytes(S[k]))
assert len(out)==len(d); open(DST,'wb').write(out)
print('설명',len(de),'/',end-25,'이민족',len(foreign),hashlib.sha256(out).hexdigest().upper())
