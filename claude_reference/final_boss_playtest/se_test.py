"""a final boss's fight, logged (dark unicorn, star eater). usage: HOME ROM FRAMES
env: ATTACK=1 (the party attacks), HPAT=frame:pct[,frame:pct] (his hp set then), HOLD=pct (his hp held), HPSET=frame:hp,
HASTE=slot (hasted from the start), KILL=frame:slot[,..] (a character dies then), MUDDLE=frame (he is muddled from then),
NOCLEAR=1 (clear kept off him), REFLECT=1 (reflect kept on him), PREFLECT=1 (reflect kept on the party),
SHOT=frame,frame.. SHOTDIR
helpers (the formation's second to fifth monsters): MKILL=frame:n[,..] (helper n, 1 to 4, dies then), MHP=frame:n:hp[,..] (its hp set), TIMER=1 (his timer shown), BKILL=frame (he dies then)"""
import sys, os, tempfile
from common import IDLE
from uc_common import boot, start
home, rom_path, frames = sys.argv[1:4]
sys.path.insert(0, os.environ.get('WC', '.'))
rom = bytearray(open(rom_path, "rb").read())
a = 0xf5000 + (0x165 - 256) * 4
rom[a:a+4] = bytes([0x02, 0x02, 0x02, 0x02])
patched = os.path.join(tempfile.mkdtemp(), "t4.smc"); open(patched, "wb").write(rom)
h, nav = boot(home, patched, {"battle": [0x4d, 0x65, 0x40 | 0x36] + IDLE})
start(h, "battle"); h.run(int(os.environ.get('PRE', 300)))
w = h.core.wram
E = os.environ.get
pairs = lambda v: {int(p.split(':')[0]): int(p.split(':')[1]) for p in v.split(',')} if v else {}
hpat, kill = pairs(E('HPAT')), pairs(E('KILL'))
mkill = {}
for p in E('MKILL', '').split(','):
    if p: mkill.setdefault(int(p.split(':')[0]), []).append(int(p.split(':')[1]))
mhp = {}
for p in E('MHP', '').split(','):
    if p: mhp.setdefault(int(p.split(':')[0]), []).append((int(p.split(':')[1]), int(p.split(':')[2])))
mprev = {}
shots = [int(v) for v in E('SHOT', '').split(',') if v]
try:
    from data.spell_names import id_name
except Exception: id_name = {}
S1 = ['dark','zombie','poison','magitek','clear','imp','petrify','DEAD']; S2 = ['condemned','nearfatal','image','mute','berserk','muddle','seizure','sleep']
S3 = ['dance','regen','slow','haste','stop','shell','safe','reflect']; S4 = ['rage','frozen','life3','morph','chant','hide','interceptor','float']
def names(e):
    out = []
    for base, table in ((0x3ee4, S1), (0x3ee5, S2), (0x3ef8, S3), (0x3ef9, S4)):
        out += [table[b] for b in range(8) if w[base + e] & (1 << b)]
    return ' '.join(out) or '-'
last = None; pst = {}
for frame in range(0, int(frames), 2):
    if E('ATTACK') and frame % 40 == 0: h.press("A", hold = 2, wait = 0)
    if frame in hpat: h.core.write_u16(0x3bf4 + 8, h.core.read_u16(0x3c1c + 8) * hpat[frame] // 100); print(frame, 'his hp set to', hpat[frame], '%')
    if E('HPSET') and frame == int(E('HPSET').split(':')[0]): h.core.write_u16(0x3bf4 + 8, int(E('HPSET').split(':')[1])); print(frame, 'his hp set to', E('HPSET').split(':')[1])
    if E('HOLD'): h.core.write_u16(0x3bf4 + 8, h.core.read_u16(0x3c1c + 8) * int(E('HOLD')) // 100)
    if frame in kill: s = kill[frame]; w[0x3ee4 + 2 * s] |= 0x80; h.core.write_u16(0x3bf4 + 2 * s, 0); print(frame, 'slot', s, 'is killed')
    for n in mkill.get(frame, []): w[0x3ee4 + 8 + 2 * n] |= 0x80; h.core.write_u16(0x3bf4 + 8 + 2 * n, 0); print(frame, 'helper', n, 'is killed')
    for n, v in mhp.get(frame, []): h.core.write_u16(0x3bf4 + 8 + 2 * n, v); print(frame, 'helper', n, 'hp set to', v)
    if E('BKILL') and frame == int(E('BKILL')): w[0x3ee4 + 8] |= 0x80; h.core.write_u16(0x3bf4 + 8, 0); print(frame, 'he is killed')
    if E('MUDDLE') and frame >= int(E('MUDDLE')): w[0x3ee5 + 8] |= 0x20
    if E('FAKESPELL'): w[0x3d48 + 8] = 0x02; w[0x3d49 + 8] = int(E('FAKESPELL')); w[0x3291 + 8] = 0     # what he was last hit with: magic, this spell, by the first character
    if E('NOCLEAR'): w[0x3ee4 + 8] &= 0xef
    if E('REFLECT'): w[0x3ef8 + 8] |= 0x80
    if E('NOREFLECT'): w[0x3ef8 + 8] &= 0x7f
    hp0 = {}
    for s in range(4):
        if w[0x3ed8 + 2 * s] != 0xff:
            h.core.write_u16(0x3c1c + 2 * s, 9999); w[0x3bb9 + 2 * s] = 100
            if E('HASTE') and frame < 100 and s == int(E('HASTE')): w[0x3ef8 + 2 * s] |= 0x08
            if E('PREFLECT'): w[0x3ef8 + 2 * s] |= 0x80
            if not w[0x3ee4 + 2 * s] & 0xc2 and h.core.read_u16(0x3bf4 + 2 * s) < 6000 and not E('NOHEAL'): h.core.write_u16(0x3bf4 + 2 * s, 9999)
            hp0[s] = h.core.read_u16(0x3bf4 + 2 * s)
    boss0 = h.core.read_u16(0x3bf4 + 8)
    h.run(2)
    if E('DUMP') and frame == int(E('DUMP').split(':')[0]): open(E('DUMP').split(':')[1], 'wb').write(bytes(w[0:0x20000])); print(frame, 'ram dumped')
    if frame in shots: h.screenshot('%s/f%05d.png' % (E('SHOTDIR'), frame))
    b6 = w[0xb6]
    if b6 != last: print(frame, 'shown:', id_name.get(b6, b6), '(%d)' % b6)
    last = b6
    for e, who in ((8, 'HE'), (0, 'slot 0'), (2, 'slot 1'), (4, 'slot 2'), (6, 'slot 3')):
        st = names(e)
        if st != pst.get(e): print(frame, ' ', who, 'is:', st)
        pst[e] = st
    for n in range(1, 5):
        e = 8 + 2 * n
        cur = (h.core.read_u16(0x3bf4 + e), names(e), bool(w[0x3a75] & (1 << n)))
        if cur != mprev.get(n): print(frame, '   helper', n, 'hp', cur[0], 'is:', cur[1], '| in the battle' if cur[2] else '| not in the battle')
        mprev[n] = cur
    if E('TIMER') and frame % 300 == 0: print(frame, '   his timer', h.core.read_u16(0x3dc0 + 8), 'alive monsters', w[0x3a77])
    out = ["slot %d %+d" % (s, h.core.read_u16(0x3bf4 + 2 * s) - v) for s, v in hp0.items() if h.core.read_u16(0x3bf4 + 2 * s) != v]
    boss = h.core.read_u16(0x3bf4 + 8)
    if boss != boss0 and not E('HOLD'): out.append("HIM %+d (%d)" % (boss - boss0, boss))
    if out: print(frame, '   ', ', '.join(out))
    if w[0x3ee4 + 8] == 0xff and w[0x3ee5 + 8] == 0xff and not E('NOSTOP'): print(frame, 'the battle is over'); break
