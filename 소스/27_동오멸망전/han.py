import sys,pickle,struct
sys.path.insert(0,'/root/w27')
from lib import *
g=pickle.load(open('/mnt/project-files/무장추가/특기초안/생성기/glyphmap.pkl','rb'))
def hangul(raw):
    out='';i=0
    raw=bytes(raw).split(b'\0')[0]
    while i<len(raw):
        if raw[i]>=0x81 and i+1<len(raw): code=raw[i]<<8|raw[i+1]; out+=g.get(code,'?'); i+=2
        else: out+=chr(raw[i]); i+=1
    return out
def hname(s,i):
    r=s.O[i*R:(i+1)*R]; return hangul(r[9:14])+hangul(r[4:9])
