import sys,zlib,struct,olefile
f=olefile.OleFileIO(sys.argv[1])
hdr=f.openstream('FileHeader').read(); comp=hdr[36]&1
secs=sorted([e for e in f.listdir() if e[0]=='BodyText'],key=lambda e:int(e[1][7:]))
out=[]
for e in secs:
    d=f.openstream(e).read()
    if comp: d=zlib.decompress(d,-15)
    i=0
    while i<len(d):
        h=struct.unpack('<I',d[i:i+4])[0]; tag=h&0x3ff; size=(h>>20)&0xfff; i+=4
        if size==0xfff: size=struct.unpack('<I',d[i:i+4])[0]; i+=4
        if tag==67:
            b=d[i:i+size]; s='';j=0
            while j<len(b)-1:
                c=struct.unpack('<H',b[j:j+2])[0]
                if c in (1,2,3,11,12,14,15,16,17,18,21,22,23,4,5,6,7,8,9,19,20): j+=16 if c!=9 or True else 2; s+=' ' if c==9 else ''; continue
                if c in (10,13): s+='\n'
                elif c>=32: s+=chr(c)
                j+=2
            out.append(s)
        i+=size
sys.stdout.buffer.write("\n".join(out).encode("utf-8","replace"))
print('STREAMS',[ '/'.join(x) for x in f.listdir()],file=sys.stderr)
