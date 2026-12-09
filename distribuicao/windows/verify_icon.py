"""Verify/repair resource data RVAs after Go's COFF resource link. No dependencies."""
import struct, sys
from pathlib import Path

def check(exe, icon, repair=False):
    b=bytearray(Path(exe).read_bytes()); ico=Path(icon).read_bytes()
    pe=struct.unpack_from('<I',b,0x3c)[0]; assert b[pe:pe+4]==b'PE\0\0'
    nsec=struct.unpack_from('<H',b,pe+6)[0]; opts=struct.unpack_from('<H',b,pe+20)[0]; opt=pe+24
    assert struct.unpack_from('<H',b,opt+68)[0]==2, 'not Windows GUI'
    section=opt+opts
    for j in range(nsec):
        s=section+j*40
        if b[s:s+8].rstrip(b'\0')==b'.rsrc':
            size,rva,rawsize,raw=struct.unpack_from('<IIII',b,s+8);break
    else:raise AssertionError('no resource section')
    n=struct.unpack_from('<H',ico,4)[0]; group=struct.pack('<HHH',0,1,n); expected={}
    for i in range(n):
        w,h,c,r,p,bit,l,o=struct.unpack_from('<BBBBHHII',ico,6+i*16)
        expected[(3,i+1)]=ico[o:o+l];group+=struct.pack('<BBBBHHIH',w,h,c,r,p,bit,l,i+1)
    expected[(14,1)]=group
    def entries(off):
        names,ids=struct.unpack_from('<HH',b,raw+off+12);assert not names
        return [struct.unpack_from('<II',b,raw+off+16+8*i) for i in range(ids)]
    seen=set()
    for typ,top in entries(0):
        for id_,sub in entries(top&0x7fffffff):
            for lang,leaf in entries(sub&0x7fffffff):
                data_rva,length=struct.unpack_from('<II',b,raw+leaf); payload=expected[(typ,id_)];assert len(payload)==length
                if repair:
                    pos=b.find(payload,raw,raw+rawsize);assert pos!=-1;data_rva=rva+pos-raw;struct.pack_into('<I',b,raw+leaf,data_rva)
                pos=raw+data_rva-rva;assert b[pos:pos+length]==payload,(typ,id_,data_rva)
                seen.add((typ,id_))
    assert seen==set(expected)
    if repair:Path(exe).write_bytes(b)
    return len(seen)-1
if __name__=='__main__':print('Ícones verificados:',check(sys.argv[1],sys.argv[2], '--repair' in sys.argv))
