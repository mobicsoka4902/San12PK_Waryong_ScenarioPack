import sys,struct
sys.path.insert(0,'/root/w27')
from crypt import xcrypt
def load(p):
    d=open(p,'rb').read()
    n=struct.unpack_from('<I',d,4)[0]; offs=struct.unpack_from('<%dI'%(n+1),d,8)
    return [bytearray(xcrypt(d[offs[k]:offs[k+1]])) if k else bytearray(d[offs[0]:offs[1]]) for k in range(n)]
