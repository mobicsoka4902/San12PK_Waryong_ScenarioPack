# 황건 초창기(184년 2월) 시나리오 2판: 무장패치판 Scenario1.dat -> Scenario26.dat
# 쓰는 법: python3 build26.py <Scenario1.dat> <Scenario26.dat>
import sys,os,struct,hashlib,pickle,statistics
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
from crypt import xcrypt
from lib import CITY
SRC,DST=sys.argv[1],sys.argv[2]
YEAR=184
d=open(SRC,'rb').read()
n=struct.unpack_from('<I',d,4)[0]; offs=struct.unpack_from('<%dI'%(n+1),d,8)
S=[bytearray(xcrypt(d[offs[k]:offs[k+1]])) if k else bytearray(d[offs[0]:offs[1]]) for k in range(n)]
chk=bytearray(d[:offs[1]])
for k in range(1,n): chk+=xcrypt(bytes(S[k]))
assert bytes(chk)==d
H,C,F,G=S[1],S[2],S[3],S[5]
O=max(S,key=len); assert len(O)==1500*292
O0=bytes(O)
R=292
CI={c:i for i,c in enumerate(CITY)}
HAN,HJ=7,5
def rd(i,o): return struct.unpack_from('<I',O,i*R+o)[0]
def wr(i,o,v): struct.pack_into('<I',O,i*R+o,v&0xFFFFFFFF)
def setbits(v,sh,w,x): m=((1<<w)-1)<<sh; return (v&~m)|((x<<sh)&m)
def name_of(i):
    f=lambda b: bytes(b).split(b'\0')[0]
    return f(O[i*R+9:i*R+14])+f(O[i*R+4:i*R+9])
touched=set()
def status(i,st,loyal=None):
    wr(i,0x9C,setbits(rd(i,0x9C),11,4,st))
    w=rd(i,0xE4)
    if st==3:
        if not (1<=(w&0xff)<=0x78): w=setbits(w,0,8,100 if loyal is None else loyal)
    else: w=setbits(w,0,8,0)
    wr(i,0xE4,w)
def active(i,fac,city):
    assert name_of(i), i
    e=rd(i,0xe8)
    if (e>>16)&1 or (e>>10)&63==63:   # 재야·미등장 칸에서 올 때: 임관년 184, 위 비트 0
        e=YEAR
    e=setbits(e,10,6,fac); e=setbits(e,16,1,0); e=setbits(e,17,6,CI[city]); wr(i,0xe8,e)
    status(i,3); touched.add(i)
def hidden(i,city,appear):
    assert name_of(i), i
    wr(i,0xe8,(63<<10)|(1<<16)|(CI[city]<<17))
    wr(i,0x40,setbits(rd(i,0x40),10,10,appear))
    status(i,1 if appear<=YEAR else 0); touched.add(i)
def gone(i):
    assert name_of(i), i
    wr(i,0xe8,0x3FFFFC00); status(i,5); touched.add(i)

# ---- 새 장관 7명 (신무장 칸 1110~1116, 보호 비트) ----
# 칸, 성, 이름, 통무지정(해석), 몰년, 얼굴(일반 얼굴)
NEW=[]   # 4판(12-22): 코에이 삼국지 어느 작품에도 없는(초상·능력 자료 없는) 10명은 넣지 않음. 3판 목록은 build26_v3.py
BIRTH=144
hist=list(range(549))+list(range(800,832))
rulers=set()
for k in range(40):
    l=(struct.unpack_from('<I',F,k*84)[0]>>14)&0xfff
    if l!=0xfff: rulers.add(l)
cands=[];costrows=[]
for i in hist:
    b=O0[i*R:(i+1)*R]; e8=struct.unpack_from('<I',b,0xE8)[0]
    c=b[0x0E:0x16].split(b'\0')[0]
    if c.startswith(b'cost '): costrows.append((sum(b[0x44:0x48]),int(c[5:])))
    if (e8>>23)&1 or i in rulers or not any(b[4:14]): continue
    if struct.unpack_from('<I',b,0x3C)[0]&3: continue
    cands.append((i,list(b[0x44:0x48])))
def cost_of(s):
    w=10
    while True:
        v=[c for t,c in costrows if abs(t-s)<=w]
        if len(v)>=5: return int(statistics.median(v))
        w+=5
newinfo=[]
for slot,fam,giv,st4,death,face,*bb in NEW:
    BIRTH=bb[0] if bb else 144
    cur=O0[slot*R:(slot+1)*R]
    assert not any(cur[4:14]) and struct.unpack_from('<I',cur,0xE8)[0]==0x3FFFFC00 and struct.unpack_from('<I',cur,0)[0]==slot, slot
    t=min(cands,key=lambda x:sum((p-q)**2 for p,q in zip(x[1],st4)))[0]
    b=bytearray(O0[t*R:(t+1)*R]); struct.pack_into('<I',b,0,slot)
    fb=fam.encode('cp932'); gb=giv.encode('cp932')
    b[4:9]=gb+b'\0'*(5-len(gb)); b[9:14]=fb+b'\0'*(5-len(fb))
    co=cost_of(sum(st4)); b[0x0E:0x16]=(b'cost %d'%co).ljust(8,b'\0')
    w=struct.unpack_from('<I',b,0x3C)[0]; w=setbits(w,2,12,face); w=setbits(w,0,2,0); struct.pack_into('<I',b,0x3C,w)
    w=struct.unpack_from('<I',b,0x40)[0]; w=setbits(w,0,9,BIRTH); w=setbits(w,9,1,0); w=setbits(w,10,10,YEAR); w=setbits(w,20,9,death); struct.pack_into('<I',b,0x40,w)
    b[0x44:0x48]=bytes(st4)
    struct.pack_into('<I',b,0xA0,slot)                       # 가문 머리 = 자기
    for o in range(0xA4,0xDC,4):                              # 부모·배우자·의형제·친애·혐오 없음
        struct.pack_into('<I',b,o,struct.unpack_from('<I',cur,o)[0])
    struct.pack_into('<I',b,0xE8,(63<<10)|(1<<16))            # 뒤에서 자리 정함
    struct.pack_into('<I',b,0xF8,struct.unpack_from('<I',cur,0xF8)[0]|1)   # 신무장 파일이 덮지 않게
    O[slot*R:(slot+1)*R]=b
    newinfo.append((slot,t,co))
print('new officers (slot, template, cost):',newinfo)

# ---- 한 조정 (군주 하진) : 184년 2월 실제 자리 ----
PLACE={'낙양':[64,443,169,224,17,138,318,42,94,265,266,320,338,393,398,399,606,815,893,1059,1083,
              10,175,271,549,550,552,553,554,572,596,622,672,731,805,827,829,995,1012,1022,84,297,316,600,602,1093],
       '장안':[137,106,684,703],
       '하비':[233,81,116,140,171,231,239,302,563,564,876,895,30],
       '계':[130,77,110,126,133,207,211,305,663,1027,842],
       '무릉':[748],'천수':[75,8,208],'북해':[658]}
GOV={'낙양':64,'장안':137,'하비':233,'계':130,'무릉':748,'천수':75,'북해':658}   # 하비 손견(하비승)·계 공손찬(탁령)·천수 한수(양주 종사) = 실제 장관 밑의 관리
HJP={'업':[258,276,327,264,80,240],'평원':[280],'남피':[275]}
HJG={'업':258,'평원':280,'남피':275}
TROOPS={'낙양':52000,'장안':44000,'하비':22000,'계':22000,'여남':15000,'완':15000,'무릉':15000,'천수':26000,'북해':10000,'강하':10000,
        '업':47000,'평원':28000,'남피':23000}
# 7판(12-22 사용자 카드: 장관별로 나누기): 한 조정 관리 7명이 각각 세력. 세력 칸은 원본 184 시나리오 것을 다시 씀
#  0 손견(그대로) 하비 / 4 공손찬(그대로) 계 / 1 마등->한수 천수 / 3 동탁->황보숭 장안 / 2 유언->서구 무릉 / 9 정원->황완 북해 / 7 하진 낙양
CITYFAC={'낙양':7,'하비':0,'계':4,'천수':1,'장안':3,'무릉':2,'북해':9}
NEWLORD={1:75,3:137,2:748,9:658}
for c,l in PLACE.items():
    for i in l: active(i,CITYFAC[c],c)
for c,g in GOV.items(): wr(g,0xE4,setbits(rd(g,0xE4),0,8,100))
for c,l in HJP.items():
    for i in l: active(i,HJ,c)
# ---- 재야 ----
RONIN={12:'낙양',177:'허창',406:'하비',1087:'하비',418:'복양',417:'계',67:'계',273:'계',86:'계',
       403:'강하',410:'강하',1097:'강하',334:'천수',362:'천수',
       301:'진양',437:'진양',277:'진양',91:'진양',123:'진양',215:'진양',655:'진양',312:'건업',226:'하비',263:'남피'}
# 8판(12-22 사용자 카드: 부하 복귀): 5판·6판에서 재야로 돌렸던 부하·낙양 관료를 주군 곁으로 되돌림(build26_v7.py 참고)
for i,c in RONIN.items(): hidden(i,c,YEAR)
# ---- 184년 2월 기록에 없는 황건 계열: 기록에 나오는 해에 등장 ----
LATER={254:('남피',185),78:('진양',188),1067:('진양',188),586:('업',191),206:('업',191),69:('북해',193),257:('소패',193),
       37:('여남',196),420:('여남',196),98:('여남',201),633:('북해',206),
       162:('여남',200),324:('여남',200),356:('낙양',200),425:('양양',200)}   # 끝 줄 = 연의 인물
for i,(c,y) in LATER.items(): hidden(i,c,y)
# ---- 9판(12-22 사용자: 빈 땅은 지역 인물로, 생성무장보다 낫다): 그 지역 출신·훗날 그 땅을 다스린 게임 무장을 군주로. 184년 기록은 아님(고증 양보) ----
LOCAL=[('양평',[132,573],15000),          # 공손도(요동), 유의
       ('북평',[539,540],15000),          # 장거·장순(어양)
       ('진양',[301,437,277,91,123,215,655],20000),   # 정원, 여포·장양·위속·후성·송헌·엄씨
       ('소패',[289],15000),              # 진규(패국 상 역임)
       ('복양',[418],15000),              # 유표(산양)
       ('진류',[271,553],15000),          # 장막(훗날 진류태수)·장초
       ('허창',[187],15000),              # 종요(영천군 공조)
       ('여남',[10,6],15000),             # 원술(여남 원씨)·원윤
       ('무위',[334,362],15000),          # 마등·방덕
       ('건업',[312],15000),              # 도겸(단양)
       ('오',[113,114],15000),            # 엄백호·엄여(오군)
       ('회계',[159,160],15000),          # 주흔·주앙(회계)
       ('완',[622],15000),                # 하묘(남양 하씨)
       ('양양',[150,810],20000),          # 채모·채씨 (괴량·괴월은 10판에서 강릉으로)
       ('강하',[403,410,1097],15000),     # 유언(강하 경릉)·유장·유모
       ('장사',[68],15000),               # 환계(장사 임상)
       ('계양',[701,693,700,706,697,694],15000),   # 사섭 일가(교주 대신)
       ('한중',[282],15000),              # 장로(오두미도)
       ('자동',[359],15000),              # 방희
       ('강주',[109],15000),              # 엄안(파군)
       # 10판(12-22 사용자: 최대한 채우자). 연고: 강=그 군 출신, 보통=같은 지역/훗날 근거지, 약=훗날 부임뿐, 없음=게임 기본 자리뿐
       ('강릉',[33,34],15000),            # 괴월·괴량(남군 중려) 강
       ('영릉',[1092],15000),             # 유선 劉先(영릉) 강
       ('여강',[296,390],15000),          # 진란·뇌박(훗날 여강 첨산) 보통
       ('성도',[1012,566],15000),         # 동부(광한)·장숙(성도) 보통
       ('신야',[134,1066,649],15000),     # 황충·허자(남양)·내민(신야) 보통
       ('시상',[38,285],15000),           # 화흠(훗날 예장태수)·진기 약
       ('수춘',[423],15000),              # 유요(훗날 양주자사) 약
       ('상용',[125],15000),              # 황조(게임 기본 자리, 실제 연고는 강하) 없음
       ('영안',[989],15000)]              # 정기(파서 낭중, 158생; 게임 등장년 187을 184로 당김) 약
       # 운남(앞 판 메모의 "건녕"은 틀린 이름): 이회·옹개·고정·맹획 모두 184년에 어린아이거나 태어나기 전 -> 비움
F0=bytes(F); T=[x for x in S if len(x)==7680][0]; T0=bytes(T)
usedfac={k for k in range(40) if (struct.unpack_from('<I',F,k*84)[0]>>14)&0xfff!=0xfff}
usedcol={(struct.unpack_from('<I',F,k*84)[0]>>7)&127 for k in usedfac}
freefac=[k for k in range(40) if k not in usedfac]
freecol=[c for c in range(40) if c not in usedcol and (struct.unpack_from('<I',G,c*800)[0]>>7)&0xfff==0xfff]
assert len(freefac)>=len(LOCAL) and len(freecol)>=len(LOCAL),(len(freefac),len(freecol))
TEMPL=9
for (city,people,troops),k,col in zip(LOCAL,freefac,freecol):
    lord=people[0]
    rec=bytearray(F0[TEMPL*84:TEMPL*84+84])
    struct.pack_into('<I',rec,0,k|(col<<7)|(lord<<14)|(struct.unpack_from('<I',rec,0)[0]&0xFC000000))
    F[k*84:k*84+84]=rec
    trec=bytearray(T0[TEMPL*192:TEMPL*192+192])
    for j in range(8,192,4): struct.pack_into('<i',trec,j,-1)      # 제후 키트(교모·공주 세력)와 같은 방식
    T[k*192:k*192+192]=trec
    w=struct.unpack_from('<I',G,col*800)[0]
    struct.pack_into('<I',G,col*800,col|(lord<<7)|(col<<20)|(w&0xFC000000))
    CITYFAC[city]=k; PLACE[city]=people; GOV[city]=lord; TROOPS[city]=troops
    for i in people:
        if (rd(i,0x40)>>10)&0x3ff>YEAR: wr(i,0x40,setbits(rd(i,0x40),10,10,YEAR))
        active(i,k,city)
    wr(lord,0xE4,setbits(rd(lord,0xE4),0,8,100))
for i in [299,321,122,112]: gone(i)      # 연의 가공 황건 장수
# 남은 소속 무장이 없는지
OWNF={}; OWNF.update({c:CITYFAC[c] for c in PLACE}); OWNF.update({c:HJ for c in HJP})
for i in range(1500):
    e=rd(i,0xe8)
    if (e>>16)&1 or (e>>10)&63==63: continue
    f=(e>>10)&63; c=CITY[(e>>17)&63]
    assert OWNF.get(c)==f and i in touched,(i,name_of(i),f,c)
# ---- 세력 정리 ----
COLOR={}
for k in range(40):
    dw0=struct.unpack_from('<I',F,k*84)[0]; slot=(dw0>>7)&127; lord=(dw0>>14)&0xfff
    if lord==0xfff: continue
    if k in NEWLORD:
        lord=NEWLORD[k]; struct.pack_into('<I',F,k*84,(dw0&~(0xfff<<14))|(lord<<14))
        w=struct.unpack_from('<I',G,slot*800)[0]; struct.pack_into('<I',G,slot*800,slot|(lord<<7)|(slot<<20)|(w&0xFC000000))
    if k in OWNF.values():
        COLOR[k]=slot
        # 목표 구간(7680B)은 뜻이 확실치 않아 원본 그대로 둠
        continue
    struct.pack_into('<III',F,k*84,0xFFFFFF80|k,1000,1000)
    struct.pack_into('<I',G,slot*800,slot|(0xfff<<7)|(slot<<20))
# ---- 도시 ----
for c in range(40):
    name=CITY[c]; v=struct.unpack_from('<i',C,c*248+120)[0]
    if name in OWNF:
        f=OWNF[name]; g=(HJG if f==HJ else GOV)[name]
        v=(v&~0xFFFFF)|f|(g<<7); struct.pack_into('<ii',C,c*248+120,v,TROOPS[name])
        struct.pack_into('<i',H,len(H)-176+4*c,COLOR[f])
    else:
        v=(v&~0xFFFFF)|0x7FFFF; struct.pack_into('<ii',C,c*248+120,v,0)
        struct.pack_into('<i',H,len(H)-176+4*c,-1)
# ---- 머리: 번호 26, 제목, 설명 (날짜 = 원본 그대로 184년 2월) ----
pref,inv=pickle.load(open(os.path.join(HERE,'encmap.pkl'),'rb'))
def enc(s):
    out=b''
    for ch in s:
        if ord(ch)<128: out+=ch.encode()
        elif ch in pref: k=max(pref[ch],key=pref[ch].get); out+=bytes([k>>8,k&255])
        else: k=inv[ch][0]; out+=bytes([k>>8,k&255])
    return out
h=struct.unpack_from('<I',H,0)[0]
assert h&0xff==1 and (h>>12)&0x1ff==184 and (h>>22)&15==1      # 1월=0 -> 2월
struct.pack_into('<I',H,0,(h&~0xFF)|26)
TITLE='황건초창기'
DESC=open(os.path.join(HERE,'desc.txt'),encoding='utf8').read().strip().replace('\n','')
t=enc(TITLE); assert len(t)<=20
H[4:25]=t.ljust(21,b'\0')
oldend=25+bytes(H[25:]).index(b'\0')
z=oldend
while H[z:z+4]!=b'\0\0\0\0' or any(H[z:z+8]): z+=1          # 원본 뒤 찌꺼기(…bd2e)까지 지움
de=enc(DESC); assert len(de)<=oldend-25,(len(de),oldend-25)
H[25:z]=de.ljust(z-25,b'\0')
out=bytearray(d[:offs[1]])
for k in range(1,n): out+=xcrypt(bytes(S[k]))
assert len(out)==len(d)
open(DST,'wb').write(out)
print('desc bytes',len(de),'of',oldend-25)
print(hashlib.sha256(out).hexdigest().upper())
