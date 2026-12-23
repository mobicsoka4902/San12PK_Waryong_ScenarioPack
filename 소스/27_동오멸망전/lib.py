import sys,struct
sys.path.insert(0,'/root/w27')
from dec import load
R=292
CITY='양평 북평 계 남피 업 진양 평원 북해 하비 소패 복양 진류 허창 여남 낙양 장안 천수 무위 수춘 여강 건업 오 회계 시상 완 신야 양양 상용 강릉 강하 장사 무릉 계양 영릉 영안 한중 자동 강주 성도 운남'.split()
class Sc:
    def __init__(s,p):
        s.S=load(p); s.O=max(s.S,key=len); s.H=s.S[1]; s.C=s.S[2]; s.F=s.S[3]
    def nm(s,i):
        r=s.O[i*R:(i+1)*R]; f=lambda b: bytes(b).split(b'\0')[0].decode('cp932','replace')
        return f(r[9:14])+f(r[4:9])
    def e(s,i): return struct.unpack_from('<I',s.O,i*R+0xe8)[0]
    def d40(s,i): return struct.unpack_from('<I',s.O,i*R+0x40)[0]
    def born(s,i): return s.d40(i)&0x1ff
    def appear(s,i): return (s.d40(i)>>10)&0x1ff
    def died(s,i): return (s.d40(i)>>20)&0x1ff
    def fac(s,i): return (s.e(i)>>10)&63
    def city(s,i): return (s.e(i)>>17)&63
    def hidden(s,i): return (s.e(i)>>16)&1
    def find(s,name): return [i for i in range(1500) if s.nm(i)==name]
