import struct
def xcrypt(b):
    st=0xE0A; out=bytearray(b); i=0; n=len(b)
    def rnd():
        nonlocal st
        st=(st*0x6C078965+0x3039)&0xFFFFFFFF
        return st>>16
    while i<n:
        if n-i>=2 and rnd()&1:
            r=rnd()&0xFFFF; out[i]^=r&0xFF; out[i+1]^=r>>8; i+=2
        else:
            r=rnd(); out[i]^=(r^(r>>8))&0xFF; i+=1
    return bytes(out)
def sections(d):
    assert d[:4]==b'ILNK'
    n=struct.unpack_from('<I',d,4)[0]
    secs=[]
    for k in range(n):
        off,ln=struct.unpack_from('<II',d,8+k*8)
        secs.append((off,ln))
    return secs
