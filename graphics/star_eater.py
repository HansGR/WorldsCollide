# star eater and its spirits (final_boss/star_eater.py): sprites drawn for them by the boss's designer,
# from the pictures (46x50 and 32x32 pixels of art, 15 colors each)
#
# rows of palette indices, a hex digit each ("." is transparent)

STAR_EATER = [
    ".......................4......................",
    ".......................4......................",
    "................444....9....43................",
    ".............8888844.2292.....................",
    "...........688841112222a5.......1.............",
    "..........6688441112347c53111111231...........",
    "..........6644111122457c542222212c2...........",
    "........441111111244455e588322222214444.......",
    ".......341171117228cc95e533444b422246886......",
    ".......4611c11118883355f9434bdddb42222484.....",
    ".....33327cfcc33833359afa748bddddb6222244.....",
    ".....344222922364447aefffc744448ddbb64414.....",
    ".....333222722464457acfffc744448ddbb88614.....",
    "....311222222266857ecaafa7754448fdb6bbb1122...",
    "..3..2226bb64488cc7779afaacc77bfd6424468122...",
    "....224bdd33457c77acacefcaa7ccfd42293226842...",
    "....228bd43499c79aeaeeffeea9cc77727ff72244....",
    "..3311bdd46acc77aceefffffeeaaa77c529522222....",
    ".31911bdfb7c777aecfffffffffaeca77c2322242..4..",
    "325e318bdfc777cffeffffeeefffffea799333bb41....",
    "31151124bdfeaaafffffeaa7aefffffea7c346bbb84...",
    "2112112486799acfffecaa537acffffec7c55633bdb1..",
    "..111246857799ceffeaa33339affffef9c754226dbb4.",
    "..26888657c9aaeffec7333a33aacefffa7a97322bddb4",
    ".66622237faaccfffca3357f533accffeaafea95444dd4",
    "4639accffffffffffc53acfffa35effffffffffeca7dd4",
    "44222557afaaaaeffaa3355f533aaaffcaafeca5434db4",
    "411222245a7aceeffea73339339aeefffa7a974233ddb.",
    "4112c22244c7acefffca533335acffffca7a74224ddb2.",
    ".212c22244c7aacfffea973339aeffffc97944334dd82.",
    ".2.1222244c799aefffecc97aceffffea7c4444bbb614.",
    "...11124bb5c77aaefffeeccceffeeaa77c32792222...",
    "...1116dd34c777aaeffffffffffeea97c339ff922....",
    "..433ddd4245cca79aeeefffeeeeaaac573227922122..",
    "...3bddd822444977aaeeeefeefaaac7c54222224222..",
    "....bbbddb42334c777accafaea7555cb6b4222662....",
    "....6bbddddd6444cc777aafa775559644db444b62....",
    "....46bbbbbb64447c779aefa775579646dbbbbb42....",
    "....146bbbb44c2445ccaefffa9c77444ddbbbb63.....",
    "......432225cfa2444479afa7543333ddbb8883......",
    ".........2223c222424879f944333dddbb88864......",
    "........3.222722224b864e53248bdbb62.444.......",
    "...........2222222d8443c424b662222............",
    "...........32223bb84222a2282222c32............",
    "...........1446bbb84222a228222222.............",
    ".............34443222227242222.22.............",
    "..................222227222444................",
    ".................212222224882.................",
    "....................3348884...................",
    ".....................1444.....................",
]

STAR_EATER_PALETTE = [
    ( 0,  0,  0),        # (transparent)
    ( 4,  2,  6),        # 1
    ( 7,  4, 10),        # 2
    (10,  7, 12),        # 3
    (12,  8, 16),        # 4
    (17, 12, 14),        # 5
    (15, 11, 20),        # 6
    (22, 16, 14),        # 7
    (19, 14, 23),        # 8
    (26, 19, 13),        # 9
    (30, 23, 11),        # a
    (22, 18, 26),        # b
    (31, 27, 17),        # c
    (26, 24, 27),        # d
    (31, 29, 22),        # e
    (31, 30, 28),        # f
]

SPIRIT = [
    "...........8....................",
    "..........ac8......3......b7....",
    "..85.......7..2....c.....cfc7...",
    ".8ea5....1....5b.......1.8c85...",
    "7efca3....2b...2a..2..2...75....",
    "5aca71....1ab.81c8.b.7b.........",
    ".2a71..18..1ea2a2e5a.b2.........",
    "..21....1c72be82e8f82e7...1.e...",
    ".....c...1e78ec85cf7ef7ba2..8...",
    "......2ac72faaea7beafaae2.......",
    "...c...2bfeaeafc8ae8b7e82.......",
    ".......28bfeaccfbaab87bb82......",
    "......2aeace88eeeabfaa8eea3.....",
    ".....28ea8ea8bbcebfffba8eb3.....",
    ".....2ac88b8bebaeffeeeca8e82....",
    "2...27a88abbefb8efeeefccaae7....",
    "7a..2bb88bbffffbbeeefffcc8a8....",
    "2e872afaafbbffffbefeeeffca78....",
    ".2f737aeafeaeefffbffecfecab72...",
    "2e7cfaafafe7befffeeefeccbaeb2..2",
    ".27a83afbee83afeffeaeaeaaeee1.c2",
    "..2c38afaafa24aeefebaebabfba3b5.",
    "..2a28cfcafb2928beeeaeacea528e2.",
    "...5.28cfbce2df27bebaf8c561be2..",
    "...2.27beabf82cfa23abe82f2528c2.",
    "......2ac7bebc5228beba2f2a5.222.",
    "......27aa7eaffebbffeb82c82.....",
    ".......1ab8b8ecaefacaeac82......",
    "........18b78ea7ea7c5c7a2.......",
    ".........1385a77a5ab5827........",
    "...........2738b5aa571.1........",
    "..............1111111...........",
]

SPIRIT_PALETTE = [
    ( 0,  0,  0),        # (transparent)
    ( 9,  7,  6),        # 1
    (10,  8,  7),        # 2
    (15, 12, 11),        # 3
    (16, 14, 18),        # 4
    (18, 16, 14),        # 5
    (18, 16, 21),        # 6
    (21, 18, 17),        # 7
    (24, 21, 19),        # 8
    (21, 19, 26),        # 9
    (26, 23, 21),        # a
    (28, 25, 23),        # b
    (30, 28, 22),        # c
    (26, 24, 30),        # d
    (30, 29, 26),        # e
    (31, 30, 29),        # f
]

def _pixels(rows):
    return [[0 if pixel == "." else int(pixel, 16) for pixel in row] for row in rows]

def star_eater():
    return _pixels(STAR_EATER)

def spirit():
    return _pixels(SPIRIT)

def white(color):
    # a color (15 bit) of an attack's animation in white: as bright as it was, with a little of its own color
    red, green, blue = color & 0x1f, (color >> 5) & 0x1f, (color >> 10) & 0x1f
    bright = max(red, green, blue)
    mix = lambda part: (bright * 5 + part) // 6
    return mix(red) | (mix(green) << 5) | (mix(blue) << 10)

def cream(color):
    # the same in a pale cream white: its dark colors too are light (demi's spheres are black)
    red, green, blue = color & 0x1f, (color >> 5) & 0x1f, (color >> 10) & 0x1f
    if not color:
        return 0
    bright = 16 + max(red, green, blue) // 2
    return min(bright, 31) | ((bright * 15 // 16) << 5) | ((bright * 12 // 16) << 10)

def nova(color):
    # the same in white, yellow and purple: the brightest colors white, then yellow, the darkest purple
    red, green, blue = color & 0x1f, (color >> 5) & 0x1f, (color >> 10) & 0x1f
    bright = max(red, green, blue)
    if bright >= 26:
        return bright | (bright << 5) | ((bright - 2) << 10)
    if bright >= 16:
        return bright | ((bright * 13 // 16) << 5) | ((bright * 5 // 16) << 10)
    return (bright * 12 // 16) | ((bright * 7 // 16) << 5) | (min(31, bright * 20 // 16) << 10)
