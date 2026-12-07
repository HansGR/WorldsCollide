import sys
sys.path.insert(0,'.')
from data.spell_names import id_name
L={0xf0:4,0xf1:2,0xf2:4,0xf3:3,0xf4:4,0xf5:4,0xf6:4,0xf7:2,0xf8:3,0xf9:4,0xfa:4,0xfb:3,0xfc:4}
EL=["fire","ice","bolt","poison","wind","pearl","earth","water"]
def els(b): return ",".join(e for i,e in enumerate(EL) if b>>i&1) or "-"
def enemy(d,e):
    a=0xf0000+e*32; r=d[a:a+32]
    return dict(speed=r[0],bpow=r[1],hit=r[2],evade=r[3],mblock=r[4],df=r[5],mdf=r[6],magic=r[7],hp=r[8]|r[9]<<8,mp=r[10]|r[11]<<8,level=r[0x10],flags=r[0x12:0x14].hex(),immune=r[0x14:0x17].hex(),absorb=els(r[0x17]),null=els(r[0x18]),weak=els(r[0x19]),auto=r[0x1b:0x1e].hex(),special='%02x'%r[0x1f])
def attack(d,n):
    a=0x46ac0+n*14; r=d[a:a+14]
    return "%3d %-11s tg%02x el[%s] f1=%02x f2=%02x f3=%02x mp%d pow%d f4=%02x hit%d eff%02x st=%s"%(n,id_name[n],r[0],els(r[1]),r[2],r[3],r[4],r[5],r[6],r[7],r[8],r[9],r[10:14].hex())
def script(d,e):
    p=int.from_bytes(d[0xf8400+e*2:0xf8400+e*2+2],'little'); i=0xf8700+p; out=[]; ff=0; used=set()
    line=[]
    while ff<2:
        b=d[i]; k=L.get(b,1); s=d[i:i+k]; i+=k
        if b==0xf0: line.append('RAND('+'/'.join(id_name[x] for x in s[1:])+')'); used|=set(s[1:])
        elif b<0xf0: line.append(id_name[b]); used.add(b)
        elif b==0xfd: line.append('|WAIT|')
        elif b in (0xfe,0xff):
            out.append(' ; '.join(line)+(' ||' if b==0xfe else ' ####')); line=[]
            if b==0xff: ff+=1
        elif b==0xf1: line.append('T%02x'%s[1])
        else: line.append(s.hex(' '))
    return out,used
name=sys.argv[1]; e=298
d=open('../fact/%s.smc'%name,'rb').read()
print(name, enemy(d,e))
o,u=script(d,e)
if '-s' in sys.argv:
    for l in o: print('  ',l)
if '-a' in sys.argv:
    for n in sorted(u): print('  ',attack(d,n))
