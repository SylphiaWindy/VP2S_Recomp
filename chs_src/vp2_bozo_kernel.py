"""USA-only guards for retiring SDK firmware syscall/alarm installation.

No instructions or load bytes are changed. These are port-owned native binding
declarations, deliberately separate from general SetSyscall support.
"""
import hashlib
import struct
from vp2_bozo_prepare import elf_parts
LEAFLESS_QUERY_SITES=(*range(0x1f6e94,0x1f6ea8,4),0x1f6f98,0x1f6f9c,0x1f6fa0,0x1f6fa8,0x1f6fac,0x1f6fb4,
    *range(0x1f6ff0,0x1f7078,4),0x1f707c,*range(0x1f7094,0x1f70a8,4),*range(0x1f71cc,0x1f71e0,4),*range(0x1f7234,0x1f7248,4))
FULL_SINE_SITES=(0x2142f0,0x2142f4,0x2142f8,0x214304,0x214308,0x21430c,0x214310,0x214314,0x214318,0x21433c,0x214360,
    0x214368,0x21436c,0x214370,0x21437c,0x214380,0x214384,0x214388,0x21438c,0x214390,0x214394,0x214398,0x21439c,0x2143a0,0x2143a4,0x2143a8,0x2143ac)
FULL_COSINE_SITES=(0x214120,0x214124,0x214128,0x21412c,0x214138,0x21413c,0x214140,0x214144,0x214148,0x21414c,0x214150,0x214174,
    0x214198,0x2141a0,0x2141a4,0x2141a8,0x2141b4,0x2141b8,0x2141bc,0x2141c0,0x2141c4,0x2141c8,0x2141cc,0x2141d0,0x2141d4,0x2141d8,0x2141dc,0x2141e0,0x2141e4)
EULER_QUATERNION_SITES=(0x216290,0x216298,0x21629c,0x2162a4,0x2162f4,0x2162fc,0x216300,0x216308,
    0x216358,0x216360,0x216364,0x21636c,0x2165d8,0x2165e0,0x2165e4,0x2165e8)
POSITIVE_EULER_SITES=(0x21598c,0x215994,0x215998,0x2159a0,0x2159f0,0x2159f8,0x2159fc,0x215a04,
    0x215a54,0x215a5c,0x215a60,0x215a68,0x215cd8,0x215ce0,0x215ce4,0x215cec)
DOF_MATRIX_SITES=(*range(0x2d7ac4,0x2d7b34,4),*range(0x2d7b40,0x2d7bb0,4),*range(0x2d7bbc,0x2d7c2c,4))
INVERSE_PIVOT_SITES=(0x216e54,0x216e58,0x216e5c,0x216e60,0x216e64,0x216e68,0x216e6c,0x216e70,0x216e74,0x216e78,
    0x216e80,0x216e8c,0x216e98,0x216ea4,0x216eb0,0x216eb4,0x216eb8,0x216ebc,0x216ec0,0x216ed0,0x216ed4,0x216ed8,
    0x216edc,0x216ee0,0x216ee8,0x216ef8,0x216efc,0x216f00,0x216f04,0x216f08,0x216f10,0x216f20,0x216f24,0x216f2c,0x216f30)
OBJECT_UPDATE_POINT_SITES=(*range(0x227c78,0x227ca0,4),*range(0x227ce8,0x227d10,4))
OBJECT_QUERY_POINT_SITES=(*range(0x227e08,0x227e30,4),)
OBJECT_LINEAR_SITES=(*range(0x229064,0x229084,4),*range(0x229128,0x229144,4),0x229148,*range(0x2291f8,0x229218,4))
OBJECT_CHANGE_SITES=(*range(0x2294d4,0x2294f4,4),*range(0x2294fc,0x229518,4),0x22951c,*range(0x229528,0x229548,4))
PARTICLE_CALLBACK_TRANSFORM_SITES=(*range(0x415e30,0x415e58,4),*range(0x415e80,0x415ea0,4),*range(0x415ec8,0x415ee8,4))
HERMITE_VECTOR_SITES=(*range(0x2a67d4,0x2a67f8,4),0x2a67fc)
SQUAD_SITES=(0x214b40,*range(0x214b98,0x214ba4,4),*range(0x214bbc,0x214bc8,4),
    *range(0x214bdc,0x214bec,4),*range(0x214cb8,0x214cd4,4),0x214cd8,
    *range(0x214cf0,0x214d04,4),*range(0x214d08,0x214d20,4))
# Scratchpad sprite batcher 152ac0: the fromSPR polls and register stores of the
# chunk kick (200e60 tail) and of the descriptor transfer (200840); the CHCR
# stores publish the writer's sections natively (bozo/native_spr_writer.cpp).
SPR_WRITER_SITES=(0x20138c,0x2013b8,0x2013c0,0x2013c8,0x2013d0,
    0x200854,0x20089c,0x2008a8,0x2008c4,0x2008cc,0x2008d4)
PARTICLE_PUBLICATION_SITES=(0x22e9e0,0x22eb9c,0x22eba0,0x22ed88,0x22ed94,0x22ed9c,0x22eda4,0x22edbc,0x22efa0,
    0x22eed8,0x22eedc,0x22eee0,0x22eee4,0x22eee8,0x22eeec,0x22eef0,0x22eef4,0x22eef8,0x22eefc,0x22ef04,0x22ef08,0x22ef10,0x22ef14,0x22ef18)

INSTALLER = (0x141348, 0x141444)
QUERY = (0x141310, 0x141344)
ALARM_INSTALLER = (0x141938, 0x141a0c)
ALARM_PAYLOAD = (0x149990, 0x14a0d0)
TIMER_INITIALIZER = (0x141ab0, 0x141c04)
TIMER_HANDLER = (0x142050, 0x1422f4)
TIMER_START = (0x141cf0, 0x141d80)
TIMER_QUERY = (0x1422f8, 0x142344)
TIMER_REARM = (0x141e00, 0x141f90)
MODULE_LOADER = (0x1400b8,0x1402dc)
MODULE_BUFFER_LOADER = (0x13faa8,0x13fcb0)
MODULE_BUFFER_FREE = (0x13f508,0x13f59c)
MODULE_TRANSFER = (0x137480,0x1374c0)
CACHE_SYNC = (0x137930,0x1379d4)
COMMAND_SEND = (0x13a2f0,0x13a424)
# libc memmove: native, so moved bytes keep their asset provenance as memcpy's do (bozo/native_kernel.cpp).
MEMMOVE = (0x132c28,0x132d30)
EVENT_RANGES=((0x140a70,0x140b34),(0x148b58,0x148e88),(0x141680,0x141798),(0x141810,0x141858),(0x141880,0x1418cc))
RETIRED_RANGES = (INSTALLER, QUERY, ALARM_INSTALLER, ALARM_PAYLOAD, TIMER_INITIALIZER, TIMER_HANDLER, TIMER_START, TIMER_QUERY, TIMER_REARM,MODULE_LOADER,MODULE_BUFFER_LOADER,MODULE_BUFFER_FREE,MODULE_TRANSFER,CACHE_SYNC,COMMAND_SEND,MEMMOVE)+EVENT_RANGES
GUARDS = {
    (0x15bc70,0x15bca8): '2ae323c7ada387cab045ab2d16b0829850ce1ce36c9eec372aa9efc264255a2b',
    (0x1068c0,0x106a0c): '9cadc6f1b2fdd7ca64917e2a87a1de6e8e9e158fe873dc37bfe8dc9d0cad5af7',
    (0x10da20,0x10dfe0): '558af63383007a95ceb54e18b159689a7ad2db045fe56134aa4e8ff0f7264bde',  # camera target VU0 blocks
    (0x15a0e0,0x15a100): '46ed10a0c7e63ad0d14875a879ceb233928b75311d64ff8f5977f7b46b13e16a',
    (0x151f60,0x151f80): '4fe6b9aaf222eb4027b6e066c8a8d806f667d93385aae477516172f90a6b1561',
    (0x15b900,0x15b9bc): 'bbcfcd912157623f86850a5d04b338ac655afdfca2c267138563e3ffe6181777',
    (0x15bba0,0x15bc6c): '593ac3a2c74683ff365be59268155a3d0df24478a6e4767e03bd580fa2c89c72',
    (0x15a350,0x15a390): '722f3fe7b54d7326ce4222a36abc296f004b0d010bca4accfea9440d9f0b5415',
    (0x15bb00,0x15bb9c): '3900f32735830f5024b86515cde587b1723e0839f7fa11a71d8af6ae5ab31237',
    (0x120970,0x120b30): '9743e8c6b679dd7c9391eaaba601ebe6a1d39b3ec2c3756b0a6100f07c65dc8b',
    (0x15a5f0,0x15a68c): '7553944322801a482862b267302463e38a62523a86d10c1e6256c5387ecc23b5',
    (0x159040,0x159050): '0ff204f14a733a20101ac63f75ef41d8896794251c7a5e293c38e1259b4acb35',
    (0x120e90,0x120ed0): '29204e947fbf9fa9b69420ae1cae478318746c39e977062cd82bd5943da726a5',
    (0x120da0,0x120e5c): '539ddd1a181a841f6ab8c7ff1511e97aa86b274584b2719b5943efc2d4b5ea42',
    (0x1181e0,0x1182d0): 'fd8d38b9afa48075325def7aa1b70178fbb141c758539d0220addeee4e804cce',
    (0x102650,0x1029c4): '7252b743232c72a90e34d07fccc2ce2e4e28f378f444c3ae723941e02d0732bf',
    (0x105a10,0x105b58): 'cecbb3d2ddc5fb57141929a0a1b7f11ffb82f7f02a8deb3c251d86e47aeb0736',
    (0x105b60,0x105f38): '2dc2630623796f4c3d817d2e25e619921390fa68b514e23048b6061b99accc20',
    (0x106080,0x10624c): '5992077845589abe003e010567f6da0e288eb378eedb3e7cc2c9a83fcb552415',
    (0x105920,0x105a04): '961817d22ceff00677ef66baf8578871ab7bb37adaae2adefa8e670b2ff7ff96',
    (0x113170,0x1132f4): '0c23fc36d7fc92b78ef5ebbd1efe66ef491ba92fd08fe30c15610a74cbb17abe',
    (0x153040,0x153060): 'c966ab141a27f548b78136392a6b51ca9d3c73b38ff66aae322de7726885b9b0',
    # Retained pure software SetCmdBuffer/Add/Remove records consumed by replies.
    (0x13a1f8,0x13a2ec): '79056582012e64ae58a12033e03e3f90764b9b3b8b907263f5775b7aa20468a1',
    COMMAND_SEND: '15bcc65c7e5889cfab2cc95944cd9bd446f33f07c60ba9045f037fedbcc7f4bf',
    CACHE_SYNC: 'c0f86abc89f08902f14f584e2bb86fffdab9d4db9bf98b74698d5036480df936',
    MODULE_TRANSFER: '1f3df3b2ba20801b1d79474f0a30f158f3bc5b4eb77957a38b0c5893b27e7d6e',
    MODULE_BUFFER_LOADER: '6c772798837cbb1c2a2adf314a92a1a5f0763e24980af42fbf737d28dc94c540',
    MODULE_BUFFER_FREE: 'b30325ac09f6796518b633a1c514ee6cecd6c7b21dbc4e63f0756cf27ec90988',
    MODULE_LOADER: '617b70702366801d1f6b1ec85c26549f7c35d588471c857f4bb57a6621e21b5f',
    (0x137280,0x1372a0): 'd5132c0340aa680a3282e7219fd9c74a0de8a7cc2c3bcf13e650b9f0f8c0dfae',
    (0x141278,0x141344): '51292b7b095b499945e2dbdf1a1441a72474aa1e37cad4ff38533c197681832f',
    INSTALLER: '11d8bb6520ff19c30488df3904542ce9eaee4d99d9f98476e45bc173f2b763c5',
    MEMMOVE: '5e1b7c51d606497164053dcdae5afe2013c2341ef21989fd533533f32f49d287',
    (0x141458,0x1414ac): '9ebb1f4cb586aa25ea24c4f4ae55e31bc98530f34023144f53685ba448ea7f95',
    (0x1491a8,0x1491c0): '9874f9a9d6d68e7e63a923c8bd88ca704b164611b341deeca73ffe0cd8c65952',
    ALARM_INSTALLER: '6a5f4dc71209c328e803905f1fd42b33cc1e55c4cc242db5efb40ee48dedf29d',
    (0x1418d0,0x141938): '22955879613d98919c265f48c4daeea1124abfc46f4cdc2a23557a0439134c9f',
    ALARM_PAYLOAD: '91fea21c5fbac87ffaa363b2810520e72a916b9dcd79f35033036a548e19c914',
    (0x14a0d0,0x14a0f8): '1c2f1fe1f282c987780e310df26346b33105c89f7d6fea87a537cd0907b60def',
    (0x14a0f8,0x14a138): '11bcb760fe360feb708d2517191945dd92cdb1adf11aa9605935b0671bfc6dfa',
    TIMER_INITIALIZER: '694529eacc5d6d644259c31eefe9698674a8049d18a04c31af961760e6b7f676',
    TIMER_HANDLER: '76976b4e678fb695d262fb7dece422fdfd8492f615ff588a3c618ab8ef2ba4d7',
    (0x141f90,0x142014): 'fb9a0c48b304aa7d655c0ea8ff992c034a32c9b38c1118057ada863b5d5ec850',
    (0x142018,0x142050): '4f9a95e07daf77f49ffe35ff8736fbbb83e823d555fd88452f3f685e0dc28303',
    (0x142d80,0x142dcc): '3352e68f8217eba30ef0e3ad1d88642ee49148dd0a1ab9253bca7ceb923405be',
    (0x1411a0,0x1411f0): '018be3a7aa3a1a8d9fd3e43aaead80a463f13bb8b7a47d0a4f5a0e9293a12cb5',
    (0x14a138,0x14a158): '30a8247e2fc28ad1a6bec0a7411b80aac0dbda1ceaa0d09570f71e33c5649d11',
    TIMER_START: 'b04368d5807eca135e1ab1f9158f8ed227185822b30f74f01bedf827fbe079bb',
    TIMER_QUERY: '8d64824cd9332177698136b84fce9fc14117a14e9fa091d5b998a485a3d4e3ff',
    TIMER_REARM: '6b28d26979290cc816589037cfa7ea2e7950865e3eea2c48953bca266b926a8b',
    (0x140a70,0x140b34): '2036078f47f4f071a4369de8671192b95af92a5a05a87400db3e667a6bd04498',
    (0x148b58,0x148e88): '3812e2924e67b94a294d790deee44b51e4ee7b6eb2bb9aa9899380ce006cd5a2',
    (0x148ed0,0x148f18): '170cc4488e24c4cde1c56688c1fbe6abe5daf3d5d08291687c016cb3231e1a29',
    (0x140a08,0x140a70): 'e5759de7a93e89145c691b41dfb6bef6c587e1fbbb582e126f261eb6b3c6a338',
    (0x141680,0x141798): 'bf1998c8c986497e521876aaa38a3995ae62dfe2784b47da6485f7459c430244',
    (0x141810,0x141858): '46a9b19ec114be14ffdb8511b19bb1916582361c75ab756eaa22d3f55c684de3',
    (0x141880,0x1418cc): 'bbf68bd5d9e81af4df6ea54e98a7454c1630122d5b746a8995bc4b5acad37167',
}


def reject_performance_counter_reads(data):
    # Static input admission only. The native runtime has no COP0 counter bank.
    # If a later image consumes this instrumentation, audit/port that consumer
    # before retaining the write-only reset retirement.
    _,_,sections=elf_parts(data)
    for section in sections:
        if section[2]&6!=6:continue
        for offset in range(0,section[5]-3,4):
            word=struct.unpack_from('<I',data,section[4]+offset)[0]
            if word>>26==16 and (word>>11)&31 in (24,25) and (word>>21)&31 in (0,1,2):
                raise ValueError(f'COP0 performance consumer requires a native owner: {section[3]+offset:x}')


def bindings(data):
    _, segments, sections = elf_parts(data)
    for (lo, hi), expected in GUARDS.items():
        matches = [s for s in segments if s[0] == 1 and s[2] <= lo < hi <= s[2]+s[4]]
        if len(matches) != 1:
            raise ValueError(f'native syscall-bootstrap guard not image-backed: {lo:x}')
        segment = matches[0]
        start = segment[1]+lo-segment[2]
        if hashlib.sha256(data[start:start+hi-lo]).hexdigest() != expected:
            raise ValueError(f'USA syscall-bootstrap signature mismatch: {lo:x}')
    sites = sorted({pc for lo,hi in RETIRED_RANGES for pc in range(lo,hi,4)})
    # The image's own function symbols. The emitter guards a native site only inside a function, and the CHS wrap
    # keeps small function-map gaps executable, so a site no function names stays a stub alone.
    funcs = []
    for s in sections:
        if s[1] == 2 and s[5]:
            for off in range(s[4], s[4]+s[5]-15, 16):
                _, val, size, info = struct.unpack_from('<IIIBBH', data, off)[:4]
                if val and size and info & 0xf == 2:
                    funcs.append((val, val+size))
    # Every possible interior entry is a rejecting out-call. Native-instruction
    # guards also protect generated resume paths that bypass the call table.
    declarations = []
    for pc in sites:
        declarations.append(f'stub 0x{pc:x}\n')
        segment = next(s for s in segments if s[0] == 1 and s[2] <= pc < s[2]+s[4])
        offset = segment[1]+pc-segment[2]
        word = int.from_bytes(data[offset:offset+4], 'little')
        opcode = word >> 26
        control = opcode in (1, 2, 3, 4, 5, 6, 7, 20, 21, 22, 23) or (opcode == 0 and word & 63 in (8, 9))
        code = any(s[2]&6 == 6 and s[3]<=pc and pc+4<=s[3]+s[5] for s in sections)
        named = any(lo <= pc < hi for lo, hi in funcs)
        if code and not control and named:
            declarations.append(f'native 0x{pc:x}\n')
    return ''.join(declarations)


def game_adaptations(data):
    # Native frame timing owns elapsed frames. Retire the main routine's two
    # HBLANK-counter stores only; retain its adjacent game magic/data store and
    # the call/checkpoint/delay-slot structure. Unported readers still fault.
    _,segments,_=elf_parts(data)
    lo,hi=0x1002c0,0x100304
    segment=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4])
    start=segment[1]+lo-segment[2]
    expected='2b6b0530d0caa5b9791daa375f5cc131d4bd07b817b937fa2a9fb9a767b0cd2e'
    if hashlib.sha256(data[start:start+hi-lo]).hexdigest()!=expected:
        raise ValueError('USA game timing initialization signature mismatch')
    result=[]
    for pc,word in [(0x1002f4,0xac220010),(0x100300,0xac200000)]:
        at=segment[1]+pc-segment[2]
        if int.from_bytes(data[at:at+4],'little')!=word:
            raise ValueError(f'game timing store mismatch: {pc:x}')
        result.append(f'{pc:08x} {word:08x} 00000000\n')
    return ''.join(result)


DISPLAY_STORES=(0x114270,0x114280,0x114290,0x11429c,0x1142d8,
                0x1142e4,0x114470,0x114480,0x1144d0,0x1144dc)


def display_adaptations(data):
    _,segments,_=elf_parts(data);lo,hi=0x1141f0,0x1144f4
    s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4]);at=s[1]+lo-s[2]
    if hashlib.sha256(data[at:at+hi-lo]).hexdigest()!='fb1193d9f6e2c78b76f50f6a42b29c1c3b4088d825d1333d40a362eb11a229c6':
        raise ValueError('USA display selection source mismatch')
    # Keep all software buffer selection, movie records and helper calls.
    # Physical DISPFB/DISPLAY writes have no native presentation consumer.
    return ''.join(f'{pc:08x} {int.from_bytes(data[s[1]+pc-s[2]:s[1]+pc-s[2]+4],"little"):08x} 00000000\n' for pc in DISPLAY_STORES)


def startup_clear_adaptations(data):
    _,segments,_=elf_parts(data);lo,hi=0x100694,0x100744
    s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4]);at=s[1]+lo-s[2]
    if hashlib.sha256(data[at:at+hi-lo]).hexdigest()!='e598389142ebc8f2ab1f29682cdc550294b149bc82113e037d4a254ca372c0e2':
        raise ValueError('USA startup graphics-memory clear source mismatch')
    # This boot-only loop zeroes all 4 MiB of physical graphics memory in
    # sixteen slices. Native rendering has no such memory. Retire only this
    # upload producer; preserve the zeroed EE buffer, descriptor construction,
    # all sixteen frame waits, and the buffer's free. Real image uploads reject
    # until the port has installed an asset owner.
    return '00100708 0c048aba 00000000\n'


def composition_adaptations(data):
    _,segments,_=elf_parts(data)
    for lo,hi,expected in (
        (0x114500,0x114d80,'94e138e2ad1c9071e58b39165d7235ba149df1aa99af0480a18c51bae239c8ee'),
        (0x116690,0x1170d0,'001130ae138cdc6c345b7c0ad4f43ed7afe1f322db05a0bc5d3e6d319deecc80'),
        (0x1178a0,0x117ab0,'94c470cab4d4a118b04c37d19d8aa92b92c642f75d2336e5078ae2a123b80ccd')):
        s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4]);at=s[1]+lo-s[2]
        if hashlib.sha256(data[at:at+hi-lo]).hexdigest()!=expected:raise ValueError('USA source-target composition signature mismatch')
    # Only the admitted ordinary path. Other branches retain their transports
    # and reject at the native entry until a separate native owner is added.
    out=[]
    for pc in (0x1145a4,0x1145e0,0x1146c0,0x114a24,0x114720,0x114758,0x114a64,0x114a70):
        s=next(s for s in segments if s[0]==1 and s[2]<=pc<pc+4<=s[2]+s[4]);at=s[1]+pc-s[2]
        out.append(f'{pc:08x} {int.from_bytes(data[at:at+4],"little"):08x} 00000000\n')
    return ''.join(out)


def composition_sites():
    return ''.join(f'native 0x{pc:x}\n' for pc in (0x114500,0x11456c,0x1145a8,0x1145e4,0x1146c4,0x114a28,0x114d50,0x114724,0x11475c))


def debug_font_adaptations(data):
    bindings(data)
    # The native instruction at the original enqueue's delay slot rejects
    # every writer except a specifically owned state-only font publication.
    return '00120e38 0c044c5c 00000000\n'


def game_entries(data):
    # The thread object's vtable dispatches here from 0x119670. Ghidra exported
    # only the tail labels 0x11d690..0x11d6e0, omitting the actual entry/prologue.
    # Its source extent ends at the next independent prologue, 0x11d6e0.
    _,segments,_=elf_parts(data)
    lo,hi=0x154e90,0x154f30
    s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4]);at=s[1]+lo-s[2]
    if hashlib.sha256(data[at:at+hi-lo]).hexdigest()!='d9cf68c7b27ed5c248ee137438374a9842345c19fb0a5794d6209056b86adbab':
        raise ValueError('USA camera method vtable signature mismatch')
    lo,hi=0x11d400,0x11d6e0
    segment=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4])
    at=segment[1]+lo-segment[2]
    if hashlib.sha256(data[at:at+hi-lo]).hexdigest()!='a89e997b2b04e4aad8bce00cc69efe41ad44fa3ba970fcd70bcd33a7c7ff8dba':
        raise ValueError('USA worker entry signature mismatch')
    entries=[dict(Name='worker_entry_0011d4e0',Start=hex(lo),End=hex(hi))]
    # The retail thread-object vtable at 0x151c70 points at two omitted C++
    # adjustor thunks. Each subtracts four from this and tail-calls a known body.
    lo,hi=0x107dc0,0x107de0
    segment=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4])
    at=segment[1]+lo-segment[2]
    if hashlib.sha256(data[at:at+hi-lo]).hexdigest()!='6c63c38be6183101412ae89e3ab8e9bd4f75b3c68ae3d36aaabb74ac8042b153':
        raise ValueError('USA thread adjustor thunk signature mismatch')
    entries += [dict(Name=f'thread_adjustor_{pc:08x}',Start=hex(pc),End=hex(pc+8))
                for pc in (0x107dc0,0x107dd0)]
    lo,hi=0x1013d0,0x1013f0
    segment=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4]);at=segment[1]+lo-segment[2]
    if hashlib.sha256(data[at:at+hi-lo]).hexdigest()!='2e276ea6f52f8ddbfa2abc690017d410f7145fc2e26ee08dc4e7ffc860f57704':
        raise ValueError('USA shared object constructor signature mismatch')
    entries.append(dict(Name='object_constructor_001013d0',Start=hex(lo),End=hex(0x1013ec)))
    lo,hi=0x1010a0,0x1010e0
    segment=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4]);at=segment[1]+lo-segment[2]
    if hashlib.sha256(data[at:at+hi-lo]).hexdigest()!='03419fe90b5dbac2fef72a059dea794235ed0a708b7ea3147d539588febdec3e':
        raise ValueError('USA object accessor signatures mismatch')
    entries += [dict(Name=f'object_accessor_{pc:08x}',Start=hex(pc),End=hex(pc+12)) for pc in (0x1010a0,0x1010b0)]
    lo,hi=0x134a50,0x134c08
    s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4]);at=s[1]+lo-s[2]
    if hashlib.sha256(data[at:at+hi-lo]).hexdigest()!='de60c4b86c3704fc5eeafe80a737afa57dd43ddce1439476fc7d6ba49aa4f72b':
        raise ValueError('USA bounded string comparison signature mismatch')
    entries.append(dict(Name='bounded_string_compare_00134b60',Start=hex(lo),End=hex(hi)))
    # libc strstr: main never calls it, so Ghidra left it out; battle module 28 (43c2a0) does.
    lo,hi=0x134dc8,0x134e38
    s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4]);at=s[1]+lo-s[2]
    if hashlib.sha256(data[at:at+hi-lo]).hexdigest()!='c245f7adf15564378fde8fedaadfaf898375805a3ef054a5747e35a55a5064f1':
        raise ValueError('USA strstr signature mismatch')
    entries.append(dict(Name='string_search_00134ed8',Start=hex(lo),End=hex(hi)))
    return entries


def native_game_sites(data):
    # This one value only feeds the boot RNG initializer's constant mix. Replace
    # its entropy producer, retaining the original mix, call and checkpoint.
    composition_adaptations(data)
    _,segments,_=elf_parts(data)
    lo,hi=0x1003bc,0x1003dc
    s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4])
    at=s[1]+lo-s[2]
    if hashlib.sha256(data[at:at+hi-lo]).hexdigest()!='faf3d7a8eb6327ad5bafd53f92ab31a81d74296b06c89777be04f03011c47cb3':
        raise ValueError('USA boot RNG input signature mismatch')
    frame_adaptations(data)
    lo,hi=0x11f4c0,0x11f558
    s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4])
    at=s[1]+lo-s[2]
    if hashlib.sha256(data[at:at+hi-lo]).hexdigest()!='074cdc162b2183a5d61967ef0e7c8cf09523291b52b2e6c08d16680282817bbc':
        raise ValueError('USA game frame-wait signature mismatch')
    # Depth blur 1152c0 and its two GIF writers: the native owner records the
    # writers' scalar arguments at their entries (the compiled builder still runs).
    lo,hi=0x115270,0x1164d8
    s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4])
    at=s[1]+lo-s[2]
    if hashlib.sha256(data[at:at+hi-lo]).hexdigest()!='e47d247af0151b62f17e656cecdcccf24e5a7773aa385cd57414b687ceb21205':
        raise ValueError('USA depth blur builder signature mismatch')
    return 'native 0x1003c4\nnative 0x11fa70\nnative 0x11f54c\nnative 0x113170\n'+asset_sites()+composition_sites()+'native 0x1205a0\nnative 0x120750\nnative 0x120b20\nnative 0x120948\nnative 0x120e3c\nnative 0x120e48\nnative 0x116020\nnative 0x1157e0\n'


def asset_sites():
    return ''.join(f'native 0x{pc:x}\n' for pc in (0x102650,0x102998,0x105a10,0x105b38,0x105920,0x1059f0,0x1181e0))


def frame_adaptations(data):
    # Retain the game's complete frame-event body and its logical consumers.
    # Native parity replaces the producer directly, so its CSR extraction retires.
    _,segments,_=elf_parts(data)
    lo,hi=0x11fa60,0x11fba8
    s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4])
    at=s[1]+lo-s[2]
    if hashlib.sha256(data[at:at+hi-lo]).hexdigest()!='9c05624777e0b7eae564ff4fd9cd2eaa43155107f6d378fa996182091d6d33df':
        raise ValueError('USA frame-event body signature mismatch')
    return '0011fa74 0002137a 00000000\n'


def bootstrap_tables(data):
    _,segments,_=elf_parts(data)
    lo,hi=0x145c98,0x145cf0
    s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4])
    at=s[1]+lo-s[2];code=data[at:at+hi-lo]
    if hashlib.sha256(code).hexdigest()!='16c9822fd10f6891df52e2a678e29a20f2905b41def6afba18327c3bfe7bedba':
        raise ValueError('USA startup arithmetic source mismatch')
    pairs=list(struct.iter_unpack('<II',code));constants=[lower for lower,_ in pairs[:8]]
    return b'VPBK'+struct.pack('<I8I',32,*constants[0::2],*constants[1::2])


def bootstrap_adaptations(data):
    _,segments,_=elf_parts(data)
    for lo,hi,expected in (
        (0x10087c,0x100908,'2a31037efcc8365ae0a5a610bac6015a87cbdde8e87e074bb2a607267bc42470'),
        (0x100908,0x100930,'8b1dc3b6811d697d0d36c0440bbe304445f03b33f639facae842298b4d9806f1')):
        s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4]);at=s[1]+lo-s[2]
        if hashlib.sha256(data[at:at+hi-lo]).hexdigest()!=expected:
            raise ValueError('USA startup bridge source mismatch')
    bootstrap_tables(data)
    result=[]
    for pc,replacement in ((0x10087c,0x08040235),(0x100880,0),
                           (0x1008b8,0x08040235),(0x1008bc,0),(0x1008e4,0),
                           (0x100908,0x0804024c),(0x10090c,0)):
        s=next(s for s in segments if s[0]==1 and s[2]<=pc<pc+4<=s[2]+s[4]);at=s[1]+pc-s[2]
        word=int.from_bytes(data[at:at+4],'little')
        result.append(f'{pc:08x} {word:08x} {replacement:08x}\n')
    return ''.join(result)


def overlay_adaptations(name,data):
    if name=='mod003':
        _,segments,_=elf_parts(data)
        for lo,hi,expected in ((0x37a1f0,0x37a204,'a452358fd505e54aa6c7b852ca05fe160eeddde37d458dd1f515ee4591659823'),
                               (0x3eb390,0x3eb504,'91249dbfeb8a6b82139f1ccc84edcbf38621ad5262ef54652ac17ae0969e8b31'),
                               (0x417e70,0x418038,'72cbb8002b1bafadfdbb5b574399fe4db29b12a52c75842f19230b6a7d3e1883'),
                               (0x44b720,0x44bd8c,'e6f6f21d9e6e2936fa3ecbb927b3025f88b8b849770a2dbdf510dde6d2f0bada'),
                               (0x40e660,0x40eda8,'ba01fd3a64cdb8b18d3806083c4ca3d11c05001f8cc956bbc4069038c7e3fe79'),
                               (0x410080,0x41084c,'2807715cb0344f40d57d90f536e24fad35bc2753d4e72aa380ac40b46619753f'),
                               (0x426460,0x426884,'64980789da269b824145eee460b28564754af38151f0bd9f166d76504a1a9067'),
                               (0x415e10,0x415f94,'2a313a3acd3f026568aeda8e010be27189e946182ae9b2bb0a769672a5f0ade9'),
                               (0x37d4f0,0x37d5f0,'fe402480176810cbed724cc621be7f66e1ddc91b4aaa12035d68c6346deeee4c'),
                               (0x3858c0,0x385948,'d7ea46be554612620d860116ca9b88b2818e90048bc03d53e32ce70b6d4b9ecd'),
                               (0x385dc0,0x385f08,'f99bce02f1bbb8aadad57eb274856e29eaec38cbbb9783432c141e6ce401b093'),
                               (0x385fa0,0x3860e8,'96443dbe9708b70866512175223295131ef04a96f7789cf2829b3b232f1faa68'),
                               (0x3a4ac0,0x3a4b6c,'dfe93a8bcda8d8afa061253a97f147439865f1bd543fdc7f989c1c8874124132'),
                               (0x39c3c0,0x39c500,'cff9a3dcdd2e8d3d9719bd7f059a9f645954fc655328f982aaec582da9c090f0'),
                               # Three program-0x720 rotation blocks of 3d15c0.
                               (0x3d6df0,0x3d73c4,'dbd0dbdb3e5579f81ab7fbc388c0f4aae4c69a4a7fa1ae008867711b1c7fb0d5'),
                               (0x4317d0,0x431974,'ed1267713c4ed137791b9ac430998abca3f56f1687a8136cf49addf4578e9e94'),
                               (0x3a4890,0x3a4ab4,'b6785b62b6484c8fbd4cf66fa48ca94a8e064e67e5c1ad2d0c73bdd63ea580d2'),
                               (0x43e380,0x43ef88,'eb7ae50f31f5c808315cd6a5664dab1f40872a37fa1a016a7ffa05d314745d0f'),
                               (0x3d3390,0x3d408c,'e71c8c9d216f7a55555a0e65e72aa8a01da6637fd18252ab21ada4965d6290a0'),
                               (0x3f47e0,0x3f4a00,'ba70af736204c5132e366352c1de6ae0ae582d850275190e1c4b3d5f68cd1084'),
                               (0x4324b0,0x4328a0,'cbe4c521ed9b746b95b35d19bc923d6b19e3afd30349a953e8677b173647c260'),
                               (0x3d5610,0x3d63b8,'52678522c5e7f68578204b72d7c3a54c068cf64a718dd306ba1399e611a697df'),
                               (0x3ed664,0x3ed8c0,'ef88f09acc81c239325820fe1bf66c7a767e4a04bc3955eff9a2cfd0a4c0a843'),
                               # Hit-point transform 3e7158 (VF1..VF4 = hit object rows) and its loop.
                               (0x3ec880,0x3ec9f0,'da4142f7cc0efb133fe69ea4c094d543671425a0db1b9563b2876322788058d2'),
                               # Object-list collision loop calling 1f6f40 directly (return 41f3f0).
                               (0x424b00,0x424c40,'94377ff70315520b719ebd3856405505d967b852f77807be3629fc08a0ba3ab2'),
                               # 4:3 letterbox 1655a0 (issue #13): draw 4427a0, builder 4427e0.
                               (0x4479a0,0x447be0,'2c23c8f0c80c899dc698bd313f53d341d1b18e8984f088d38ba82cc0373227ec'),
                               # Pause owner 167070 (issue #25): notify 4576a0, submit 4576c0, builder 457700 (the map's dark sheet).
                               (0x4576a0,0x4576f8,'4a9ba83d1e70d931958c0ec37a96e26b86a56e095ace8954f6b509c58e80be79'),
                               (0x457700,0x4578c0,'8267ba52a4379473ed18fa9ad5a434e573713134e81a7b492ae9bf598cfacd45'),
                               # Texture uploader 165630: register 443140, completion 443190, draw 4431c0, update 443270.
                               (0x448340,0x448390,'196edd6d91eb39c7a6bdc580284218825212f22af48a5cd7d17589364b4a3655'),
                               (0x448390,0x4483c0,'f5ccf29b84688e7480ce3f809f9db6857457dedc11627f39065bb9d3cb162f88'),
                               (0x4483c0,0x448470,'c5032399890d339718ca006cdfc2d3f5de0d4a2311202efb453131bef90aab30'),
                               (0x448470,0x448910,'b0a8b649223073e66f359f00e962dccbd05543566af1e9a37c3ded0cb823b2b2'),
                               # Event name plate 167820: build method 4650d0 and builder 465150,
                               # rectangle/register writers 475050..475280, UV helper 410c30.
                               (0x46a220,0x46b450,'6add1820e50a6132c7abb1a6e0a882bcd133d35711131f4e52e02f6e89a9d411'),
                               (0x47a1e0,0x47a410,'396930e273261e1ef7844dfbfdf5564dd414f0f3f56beebbd14015e694b685be'),
                               (0x416400,0x416570,'d744a9e5b51513944c7eae5e644b42f3dd642a611c190fb3af40195f76291b14'),
                               # Object yaw 396a80 (program-0x720 block, then 410df0 and atan2).
                               (0x39c240,0x39c2ec,'9e3066eb60c2e5f4954e11e1383c54ef15bb34a387c5ffb340bccbfd0eaf9089'),
                               # Effect 15e870 built by 417f50 (two program-0x720 blocks, rows to s2+30).
                               (0x41d710,0x41e198,'a0e4ef0e872130010e29a9db0c5f1b746677cf0bffaa2a5ab2585013c2471fe3'),
                               # The same rotation block elsewhere (allocator return .. third row store).
                               (0x418340,0x4183f4,'15240ff428762b387a09d4b945e3bc96ec415084531d4c91eef4dd9ac41d1821'),
                               (0x418550,0x418604,'e98bf86914aa7764a71de357f4b559e9c24bf9a5a124b76fbd1ea89cd50c0652'),
                               (0x41efe8,0x41f09c,'24c1675b03ab9b532a0862ab0cbf3c4a2703ef7b0032805048dcc4120cc7098c'),
                               (0x436430,0x4364e4,'1039333984d22ad7f163681f8eda47dc6c94f125c9c2f225cd9bd68c8152ff33'),
                               (0x436678,0x43672c,'1bc8cab2b0262879ce651f9fdabcb4f84e1c9cdfa3c3bafbb31ea7243ce9334d'),
                               (0x4387b8,0x43886c,'a0b71cbd6e6f935294b3e7457b357cbc354c4421fb82c01299c1570400aaf8fa'),
                               (0x438aa8,0x438b5c,'406a7aeccb554e7b95cee769f3d4ae651ecaed271ebe90f7c06bb7cd01270018'),
                               # Particle step copy 38d900 (3652d0's VU0 sites +0x28630, strides x4/x32).
                               (0x3930c0,0x393750,'cfd230b15be0385128473520ba525fd73f857e9e79e8b81bce26f0f685d05cc4'),
                               # Particle box 44aef0 (the forest emitter class; 3649f0's three box words).
                               (0x4500f0,0x450368,'541f664f20ceb9d4c3eb2d40ee0255da150c05d41fdaaf5efe11a496904d4ee2'),
                               # Particle step copy 44b8f0 (the forest emitter; 3652d0's words at +e6620).
                               (0x450af0,0x451168,'36695a5123f5ccd826d42a7a658f5b5b27b30aee367af43674b37fa49393a3fe'),
                               # Particle step 409700 (a third class; same VU0 words, own layout).
                               (0x40eed0,0x40f658,'a29e7e5822bb52c60ae7e9846c7e045cf015901606ddc126f58cca28ce85a8ab'),
                               # Particle step 409fb0 (a fourth class, records of 0x120; the same words).
                               (0x40f780,0x40fec8,'850115497118c5e7f5ca66951fa52a3f81865337af839555ea2a111e2adb9794'),
                               # Trail emitter 40b080 (every VU0 site native: nativeTrailEmitter).
                               (0x410850,0x411154,'65eaed2e728f63f15a9dd1ff569c996fe1101e2abeda86aa7e85cd390a4ca9ea'),
                               # Push-out loop 397780 (object-pair register spill/restore: nativeObjectPairSpill).
                               (0x39cf40,0x39ea04,'b1c1e0f522cc5cdec5e6059cdd090a246dac9e443d504c10cea3e783b62f21b1'),
                               # Orbit emitter 40b990 (the trail step on 0x120 records plus an orbit; nativeTrailEmitter).
                               (0x411160,0x411c04,'a7222612f9eff37fbf467b2a7ebc725d3259472064335187fc5e96598a63d524'),
                               # Emitter method 38cea0 (two v1 scaled sums, then the particle box words).
                               (0x392660,0x392860,'dc922d8e9c47757bd199eeec5a0178041a9487e843836f0e4da66fec7363d959'),
                               # Camp menu set-up 45dd30 (its graphics-memory clear's enqueue retires).
                               (0x462f30,0x463550,'41a8fbcb7a4c9af1cf46b603ef179ac52853083b6d2f457d5ffc7ac7b6495f49'),
                               # Camp menu image 167368: ready 45e7f0, load/upload 45e870.
                               (0x463a70,0x463d10,'8b31066a6e7fb20619090202dcf21c8631c23b3668ba80ab1cfc0d2036a5ea73'),
                               # Camp menu backdrop 1672d0: completion 45e550, submit 45e570, build 45e5b0.
                               (0x463750,0x463940,'a26b526b0c005a591dffec1701dfbdb41b1f6271fb4d0de7cadc6e65e90f4131'),
                               # Camp menu panel 167560: destructor 460050, build 460d20 (site 460f24).
                               (0x465250,0x4652c0,'2e11998a7cdaa894010745e4db2c4e6e9f4bb903801c068137114e46bb650b13'),
                               (0x465f20,0x466130,'264f755799e0161fb3b665b235c71f5fe4c6fefd39dd552791093ff006012c39'),
                               # Camp menu sprite elements: 168410 destructor 462a60 and build 479cc0 (base 2eaa90);
                               # 168440 destructor 47a1c0 and build 479e70 (base 2f0fa0).
                               (0x467c60,0x467cc8,'fb4404ab24713065cdaf00bf799b9e594b65478acf3abd1bb84fd2722a73ad63'),
                               (0x47ee50,0x47ee84,'6690b67572071ce7a380f0e151eec35becacdca29014a82ca22c96e63186121b'),
                               (0x47f350,0x47f3d8,'8a3f7c310f5f1914d08179a6f3c6a6ab8a2fb31592f5d20799d184f1f83d9dd6'),
                               (0x47f000,0x47f06c,'9a90cd8ab4f0c2f0d83a780ad54ba98ad939ea13888aa5f694e6496924f75478'),
                               # Two-sprite element subclass 15fff0 (base 15ac60, build 310480): destructor 3b6550
                               # sets its class, then inlines 3102f0's body.
                               (0x3bbd90,0x3bbe10,'a77ca20151b54537dae7d2f74b7abc41c12d6b96f671c06451087304e84bb479'),
                               # Event title ornament 165e00: build method 4494f0, builder 449580 (layer +c4 method).
                               (0x44e6f0,0x44e780,'a7afcab28fd8ffeb2908f7297c79e2b90bad5d16823eb7efe6ab4f61c9f523b4'),
                               (0x44e780,0x44eec0,'2ebb5ca26a3f208773d254d593d81515bda1e28c03f665e9b6d620178836b9a3'),
                               # Dialogue picture 167ef0: build 46ba60 and its writer 46bb60 (sites 46bacc..46c048).
                               (0x470c30,0x471260,'e741220380ce9ab011413dd04a36cba5669267df1dd23ce5f6d5729da43990be'),
                               # Shop sprites 167df0: build 46a600 (sites 46a728..46ae90).
                               (0x46f7d0,0x4700b0,'8b935884cb1550d595d83f1f972190f3ebca2a57bd37b8ffe2bd6825b5904ef1'),
                               # Shop sprites 167c00: build 469780 (its +3b store 4697f4 ends the plate).
                               (0x46e950,0x46e9e0,'cf8cca917851b1d483d47f133b0956d10d42cfaa0fbe1179ec0438f65aac8415'),
                               # Shop item picture 167cf0: build 469e20 (its +3b store 469e94 ends the plate).
                               (0x46eff0,0x46f080,'cf8cca917851b1d483d47f133b0956d10d42cfaa0fbe1179ec0438f65aac8415'),
                               # Its plate 469eb0 (three sprites, sites 469fc0..46a3fc), called by the owner's +bc method.
                               (0x46f080,0x46f618,'9f3b340c26b8394002da06a29c891971fcac923ab3870521fde62d4f1a8ef007'),
                               # 167c00's default layer method 469810: the bottom bar's three strips (sites 469a00..469c70).
                               (0x46e9e0,0x46ee50,'fe6aef18000094e0c46a5ce040120e5818d98a88e32441cb942e9d35da5a3234'),
                               # Save menu entry box 1683e0 (Coriander's save point): build 4799c0, site 479c58.
                               (0x47eb50,0x47ee00,'13f1295fdf3ee594dbf97b6798f5620e8b2e4a72afb174ee2519b2b652998e27'),
                               # Equip page list highlight 1688e0: build 481650, site 4819a8 (its +3b store).
                               (0x4866f0,0x486a60,'bd11b26191e22adb36f4eecfd1cb06e191ec723287c4648a22247133cc27e358'),
                               # Equip page gauge 168910: build 4819c0, site 481d20 (its +3b store).
                               (0x486a60,0x486de0,'0a5867102ffc95b46c0968377c2b64f08be1469dceabba14cabe3f3383f369ca'),
                               # Town prompt bar 165c30: build 4489b0.
                               (0x44dbb0,0x44e180,'d41de8356b9f180bdcb7514be403a3da62e62efb2c9acb479a9b0ec6067d098e'),
                               # Capture fade 1610f0: +9c 3d2400, submit 3d2520, builder 3d2630, update 3d2cd0.
                               (0x3d7c30,0x3d88f0,'9b28bbe52a081ef48862dac705a9888370bf18dfee8fd1d78916be4ca4c3b827'),
                               # Field pause frozen frame 1670d0 (fade subclass): +9c copies 452040, update 4523f0.
                               (0x457240,0x4575f0,'27ba8feca195a25d24a8f7d956f35ab7f9bb28a36b65e15aa8173134804f9c20'),
                               (0x4575f0,0x457698,'bf8ba2a36f6b983f3f4c236de065de2ee1234977eade458f174550d4c5b083b2'),
                               # Shadow frame 167b50 (build 468620), picture 167b80 (build 4689f0); the UV helper 410c30 is signed above.
                               (0x46d7f0,0x46db38,'4cb7e3ed89f49c4c23f230c3177c14e38057ad93e41383e89c6fd2e0f7ffa17c'),
                               (0x46dbc0,0x46e060,'a0a46ad87a582a78e384cba0da76b403a154f9dc9872d2c09b38ac3132fe4768'),
                               # Symbol sprite 167fe0 (build 46c3a0, its scale test 3d4fe0) and highlight bar 167b20 (build 4683a0).
                               (0x471570,0x471cb0,'7f9b92c1b29e4627747bbe2f77e71436f7de4ceac18f41197de03b682ab92ee5'),
                               (0x3da810,0x3dac70,'398e5d5b00d9e2a1642ea617d858c773cc6adf8a46467ff0b1405dd1d76952e6'),
                               (0x46d570,0x46d7f0,'15e22ceeb2fa52eb91fbef181de198d0522db6e3df4f1bbff8b4cf14701c873d'),
                               # Plate line 167bd0 (the Spring page's separators): build 469380, site 4696d0.
                               (0x46e550,0x46e8d0,'c21d2099b5451d3b5cccdf41105c1e4625eb73acaef4f36f2ad84280bde90e30'),
                               # Emitter step 3fbbe0: its 48 point loads folded into the driver's box (native_math.cpp nativeBoundsFold).
                               (0x4013b0,0x403f88,'08c5f2631ea47f0d88869bd638e4d7f8d04e0da203af7b50e208a5c46122ccac'),
                               # Family 168010's name-tab writer 46cb50 (both paths: B at 46d080 / 46d538, A's strip at 46cfdc).
                               (0x471d20,0x472750,'5c2e1c073decb5839a069bb121324baf3a7d3c70b642bcf5fc2e171b6ea63a13'),
                               # Field pause logo 166ef0 (build 451450 -> 4514f0) and bar 1670a0 (451960 -> 451a60).
                               (0x456650,0x4566f0,'1e5c9044360c0ed8713dcdfabecfc6d0ff11b594c22be54b6264e1f3fae49636'),
                               (0x4566f0,0x456b58,'c9dc212cb06610eb9bd352528e813db552db5d12fcbde10c3640b86b35039ed8'),
                               (0x456b60,0x456bf0,'161e5854fc651da6a462fd113750567b5571138e3b3edc216fd9f26605f262ad'),
                               (0x456c60,0x456fa0,'a9b2457f838a6a086bb51f907ebc28814a50904c7853f8896f69853155cf085d'),
                               (0x3dced8,0x3dcf9c,'c30c84ef9376955fa7ae2c7d1edc4bd549178f13be7d5400f1d017fda8be41c2'),
                               (0x3dae40,0x3dafbc,'7d3a42e312518c8ddaa1636546a2e9f697adae66f0e200350f83b8b43a9f09e7'),
                               (0x37e0d8,0x37e198,'706f1f59ffdfeaf8aaac8f4c408e57ad1dfa39166cbe3987f22d01c0b74687c1'),
                               (0x387788,0x38781c,'90b99ee0965ca566fb0e0a98e84ced53026a0170815095589932282d774eb388'),
                               (0x385200,0x385314,'295d39997772ec085aa90c9fa153dd4ca80ae48d6d4f4f4e71b04c4aa2948773'),
                               (0x38512c,0x3851a8,'b00b064ef0abadaff9d7316fa55bb263dcde9b312b2bed49de78769aac199804'),
                               (0x442480,0x44255c,'6ff02f3ae978b8f770bcfda44aac499fe4e35b45f3d035e5d7c45bc9daa71a17'),
                               (0x3cb548,0x3cb608,'000f0a47d3b89e66148c4d84eba1523b103743a3077c4984d2037d2b1264345c'),
                               (0x37e9f8,0x37ea5c,'633fb2f7985a6967967d045de01711e611a139f1dcbd627455c7f060aea9273d'),
                               (0x4165c0,0x416620,'01f0ab9d247a3789f43323e8ee961cf30f4372e3c0d152471e6b32e89dbc32ef'),
                               (0x380cd0,0x380d48,'7e6a36380abfc775a0388113d7bf0c9eca5fecc602e98a0ea43e0b071d0b47b4'),
                               (0x3debac,0x3debd0,'7aae73655e875f9e573eaf88b76a1fe2d2a200319079e225ab4266aa711f40b6'),
                               (0x3dea00,0x3dea2c,'48f118be21a402d4f3d99bb6f1af2c60304854100efad285d4d1b8aa66b6a383'),
                               (0x3ded7c,0x3ded88,'e53ce69864c095f0410aa0422eb78527d3c44442b5a5f02312e8353d3e0cc3f7'),
                               (0x3d8e50,0x3d8e90,'4454d251046ef12b7a8a0cadd5a69581834c4f4c4f19c2f586c2187eb1261675'),
                               (0x3d8e90,0x3d9d14,'1ad9e66b3937d6803ab08b76c08faf6158554466f43b67cf944c54ee703a032a'),
                               (0x3da1e0,0x3da320,'6d7287c4d4586a5afcc1f8c80c4bfe04aaf68d6e1ebd71dc32d8c1ba6fc2bd3a'),
                               (0x44cbe0,0x44d150,'7a2857ac3d575f665dc0da821b806cbe58bfd944713b3da1001e8fe81fe2de8f'),
                               (0x44d150,0x44d2a8,'c5caa12400b63cf9c152d55247670f0289fbcf202eb7501b4ffb34c35e4a5af0'),
                               # Field map panel 167200: kick 454120, completion 454170, enqueue 454190, builder 4541d0.
                               (0x459320,0x459920,'eba6ec0761a198442c237d40edcb8cfc6b19b2d9a28771d146fff8c74352d0a2')):
            s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4]);at=s[1]+lo-s[2]
            if hashlib.sha256(data[at:at+hi-lo]).hexdigest()!=expected:raise ValueError('USA native field initialization source mismatch')
        # Each initializer has returned before this delay. It polls only timer0,
        # not a job/status result. Keep all36 calls, one visibility flush per
        # record, and the original UI predicate/pump; retire only the time spin.
        # Native frame targets clear their own colour/depth/stencil. This
        # separate physical fill has no native graphics-memory destination.
        # Keep the original CPU allocation/fill/descriptors/cache reset/free.
        # Field pacing still uses the real ported frame-event API below and
        # in the update loop. Its old timer0 HBLANK setup/reset owns no native
        # counter; neither write produces a result or completion to replace.
        return ('003dea08 ac220010 00000000\n'
                # Animation precaching keeps its original 128-sample bound,
                # model callbacks and completion. Its raster-time yield has
                # no native clock or hardware value to substitute.
                '00426698 0c043428 00000000\n'
                '004266a0 3c010001 10000013\n'
                '004266a4 24060002 00000000\n'
                '003ded80 ac200000 00000000\n'
                '003dae64 0c04892a 00000000\n'
                '003daf64 0c048aba 00000000\n'
                '003daf70 0c04892a 00000000\n'
                '003dcee8 3c011000 00000000\n'
                '003dceec 8c360000 00000000\n'
                '003dcf10 3c011000 00000000\n'
                '003dcf14 8c220000 00000000\n'
                '003dcf18 00561023 00000000\n'
                '003dcf1c 2c41003f 00000000\n'
                '003dcf20 10200005 00000000\n'
                '003dcf30 1000fff7 00000000\n'
                '003d8e78 dfbf0000 0c0f6344\n'
                '003d8e7c 03e00008 00000000\n'
                '003d8e80 27bd0010 dfbf0000\n'
                '003d8e84 00000000 03e00008\n'
                '003d8e88 00000000 27bd0010\n'
                # 4:3 letterbox 1655a0's draw 4427a0: its return enters its notify 442780, as the fade's above.
                '004479cc 03e00008 08111e60\n'
                # Pause owner 167070's submit 4576c0: its return enters its notify 4576a0, as the letterbox's.
                '004576ec 03e00008 08115da8\n'
                '0044cf5c 0c044c5c 0c1132f8\n'
                '0044cc44 0c044c5c 0c1132f8\n'
                # Texture uploader 165630: the draw's type-3 enqueue enters its real
                # completion 443190; 443238 (delay slot) publishes the FIS entries.
                '00448434 0c044c5c 0c1120e4\n'
                # Camp menu set-up 45dd30: its N 256x256 PSMCT24 uploads of a zeroed
                # 256 KiB buffer only clear physical graphics memory, which native
                # rendering does not have. Retire only their type-1 enqueue (no owner,
                # no free flags); the allocations, fill, descriptors and frees stay.
                '00463510 0c044c5c 00000000\n'
                # Camp menu image 167368 (45e870): its palette and pixel type-1 enqueues
                # retire; 45ea18 publishes the loaded FIS file
                # under the menu's own (page, format) handle;
                # the ready check 45e7f0 then finds nothing queued.
                '00463bf0 0c044c5c 00000000\n'
                '00463c10 0c044c5c 00000000\n'
                # Camp menu backdrop 1672d0: its submit's UI-producer call enters the
                # scene completion 21c9a0; 45e594 (delay slot) draws the sprite natively.
                '00463790 0c0bbc90 0c087228\n'
                # Capture fade 1610f0. Capture (3d2d78) branches to the state-0 tail
                # 3d3020 (+a0 = +98, state 1): no readback nodes, no strip headers.
                # The builder keeps its own packet (register header, 3d3500 defaults,
                # terminator); only the strip uploads and sprites (3d27b8..3d2c40) go.
                # The submit's final type-2 enqueue of that packet becomes its real
                # completion 21c9a0(object), as the flat fade's (it clears the scene's
                # pending flag +40dc). Native sites copy and draw.
                '003d85a8 3c010036 100000a9\n'
                '003d7fe8 8e0509c4 10000121\n'
                '003d7e30 0c044c5c 0c087228\n'
                '003d7e34 0007393e 2664ff70\n'
                # Screen zoom 15d420 (draw 374be0): its flush 120eb0 (whose enqueue is retired) becomes the zoom's own
                # completion 3757c0(object + 90) -> 374bc0 -> 21c9a0, which clears the scene's pending flag; 374c04 (delay
                # slot, a0 = object + 90) draws natively and keeps the flush's CPU bookkeeping (native_screen_zoom.cpp).
                '0037a400 0c048368 0c0debf0\n'
                '0037a404 8c840094 24840090\n'
                # Field map panel 167200: its enqueue enters the completion 454170;
                # 4541b8 (delay slot) draws the gradient panel and border natively.
                '004593b4 0c080788 0c1164dc\n')
    if name=='mod002':
        _,segments,_=elf_parts(data);lo,hi=0x366ff0,0x367f64
        s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4]);at=s[1]+lo-s[2]
        if hashlib.sha256(data[at:at+hi-lo]).hexdigest()!='b17a8657f104d9785c74ee4862f1736994879084a2a80e40ce76caaefc2f28f8':
            raise ValueError('USA menu frame-loop source mismatch')
        lo,hi=0x3665d0,0x366744
        s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4]);at=s[1]+lo-s[2]
        if hashlib.sha256(data[at:at+hi-lo]).hexdigest()!='8ff69705d4874eaaf7b9feedd5511177914ddaa2744175357f9488ae19034c90':
            raise ValueError('USA menu graphics-memory clear source mismatch')
        for lo,hi,expected in (
            (0x379790,0x3797f0,'1866b637e9fb256e454dee5a364c16c7abbd09b9628b47ec7e4020b63088ebf8'),
            (0x377a80,0x377ab4,'5f726ceb1b0c5133e350504e97b826d4ef0b938ce899f4385cd8e3bfcf20504b'),
            (0x377960,0x377a80,'f408bdbcabebf0f0c546900baeb8099816637474a787f9f69912aa1065dfebb1'),
            (0x377ac0,0x37823c,'06a1dd54ccee1a98c45f70f01dc5498014390a93ce44e2bc6ad30971dd76e5aa'),
            (0x377940,0x37795c,'b52d28da2cf7de06b0fb5908f916ac487167102fccec41121d08b2fc7552f448')):
            s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4]);at=s[1]+lo-s[2]
            if hashlib.sha256(data[at:at+hi-lo]).hexdigest()!=expected:raise ValueError('USA native screen rectangle owner mismatch')
        # The native frame clock already owns elapsed frames. Retire only the
        # old HBLANK mode and per-frame counter reset (both in delay slots).
        # Keep every game record, call, wait and loop/checkpoint unchanged.
        # The menu's fill initializes only physical graphics memory. Preserve
        # allocation/failure, byte fill, descriptor construction and free;
        # retire only its upload producer, never the generic upload consumer.
        return '00367a4c ac220010 00000000\n00367f60 ac200000 00000000\n003666f4 0c048aba 00000000\n00377aac 03e00008 08087228\n'
    if name=='mod027':
        # Battle image loader 36b4a0 (bozo/native_textures.cpp, nativeBattleImageInstruction):
        # its two type-1 upload enqueues are retired; the native sites publish and free.
        _,segments,_=elf_parts(data)
        for lo,hi,expected in ((0x370c30,0x370e78,'cb083bc13817f3b61384eada7be2beb2c2ce3ea42d6eff10a1df2d5141199d5e'),):
            s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4]);at=s[1]+lo-s[2]
            if hashlib.sha256(data[at:at+hi-lo]).hexdigest()!=expected:raise ValueError('USA battle image loader mismatch')
        return '00370d60 0c044c5c 00000000\n00370e40 0c044c5c 00000000\n'
    if name=='mod028':
        # Battle texture set 3cd0c0 (class 174e30, bozo/native_textures.cpp,
        # nativeBattleTextureSetInstruction): its two type-3 chain enqueues are retired.
        # The last image's enqueue (owner +c0, completion thunk 44d590 -> 3cc900)
        # enters the real completion 3cc900; the delay slots publish the images.
        _,segments,_=elf_parts(data)
        for lo,hi,expected in ((0x3d28f0,0x3d2a8c,'aac8e8fd8b0c86894452669445c4533181f6fa47e9f173b3a47fd20e76324767'),
                               (0x3d2130,0x3d214c,'66624ee484545243ef0e56f58761c23474da56007dc8e4c291db3d4d41e9beec')):
            s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4]);at=s[1]+lo-s[2]
            if hashlib.sha256(data[at:at+hi-lo]).hexdigest()!=expected:raise ValueError('USA battle texture set mismatch')
        # Battle column capture (vtable 175290, bozo/native_column_capture.cpp): 4dde60's upload
        # enqueue (386300, a type-3 job without owner) is retired; the columns draw from the
        # native capture image.
        for lo,hi,expected in ((0x4e31b0,0x4e3280,'dad98db028e6fa9e774e3fcbfe8c2eae2c491dccefe65bebfd283747d55e1e80'),
                               (0x38bac0,0x38baf4,'f27806bd920783e1d1d29768488f12c8919d2658d0e0f7f954c602bdc6c7db3b')):
            s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4]);at=s[1]+lo-s[2]
            if hashlib.sha256(data[at:at+hi-lo]).hexdigest()!=expected:raise ValueError('USA battle column capture mismatch')
        # The base UI flush 42d4c0 and the column flush 4dde60 end in their owners' completions
        # (42d4a0 / 4ddb70 -> 21c9a0): no native queue completes their jobs.
        for lo,hi,expected in ((0x4326d0,0x432730,'1257af6b25f9a7777ab4ab22f8d4b21069c21fde9a1fdcd8d19a881434a610d2'),(0x4e2ec0,0x4e2edc,'b52d28da2cf7de06b0fb5908f916ac487167102fccec41121d08b2fc7552f448')):
            s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4]);at=s[1]+lo-s[2]
            if hashlib.sha256(data[at:at+hi-lo]).hexdigest()!=expected:raise ValueError('USA battle flush completion mismatch')
        # VIF1-direct battle UI (class 174530): its enqueue 42d340 calls the job's completion
        # 42d320(object) instead of the VIF1 queue (whose start 42d2c0 kicks the +bc writer on VIF1);
        # native site 42d340 draws that writer's build (bozo/native_battle_sprites.cpp).
        for lo,hi,expected in ((0x4324f0,0x432670,'2885725f2269ed310df87d9468a21af5b9b1ab6c840ec37f134efc456ed53934'),):
            s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4]);at=s[1]+lo-s[2]
            if hashlib.sha256(data[at:at+hi-lo]).hexdigest()!=expected:raise ValueError('USA battle VIF1-direct UI mismatch')
        # With +e8 set, 3cd0c0 flushes its +bc writer itself (120eb0 at 3cd214, owner +c0): that
        # call becomes the base flush 42d4c0(object) (the same writer and owner, +64 = 1), whose
        # patched return enters the owner's completion (42d4a0, as 3cc900: 21c9a0).
        # Screen shockwave 1746d0 (battles 0x2c, 0x2d, 0x2f, 0x38): its draw 4c0e50 enqueues the +90[+bc] writer's GIF
        # chain as a type-3 job (120c50, owner +c0). The call becomes its completion 42d4a0(object) (the owner's +10,
        # as the base flush's), its delay slot (the writer load into a0) a nop; native site 4c0e80 draws the chain.
        for lo,hi,expected in ((0x4c61a0,0x4c61e0,'56f2453a858c9eefac615a195af3d90609274b52796c9949be4246db61864986'),):
            s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4]);at=s[1]+lo-s[2]
            if hashlib.sha256(data[at:at+hi-lo]).hexdigest()!=expected:raise ValueError('USA battle screen shockwave draw mismatch')
        return '003d2920 0c044c5c 0c0f482c\n003d295c 0c044c5c 00000000\n003d29c4 0c048368 0c10ca6c\n003d29c8 8c440090 02a0202d\n004e31f0 0c0e2ed8 00000000\n004329e8 03e00008 0810ca64\n004e3270 03e00008 08138bb0\n0043284c 0c080788 0c10ca04\n00432850 8c2435e0 00000000\n004c61cc 0c0482d0 0c10ca64\n004c61d0 8c440090 00000000\n'
    if name!='mod001':return ''
    _,segments,_=elf_parts(data)
    for lo,hi,expected in ((0x12b4a8+0x1f0,0x12b4a8+0x250,'b79cf2382262fa4251a0e08c8d0b7eb05f051c8a77915bf5863c78d7d6acd784'),
                           (0x12bbc8,0x12bc98,'5082777297b0b5b697227fc4ac15634e039e8a9c264cab5c4d0dc36da6b7096c'),
                           (0x12be08,0x12be48,'8bb8d21ec22cf7d97121ba65944b1a398b87bb09879e3b1cfb74f46550d28342'),
                           (0x12b4a8+0xd0,0x12b4a8+0x188,'de5d48299b40b3a851768c7895cbdb4449ecc08c3a585ca79a9d03d973a1c7e7'),
                           (0x12b4a8+0x7f0,0x12b4a8+0x838,'a07e1286b441ee14cfe8b3358b59ee04fed7789bb456988abf6ae5cd936dfa97'),
                           (0x12b4a8+0x8a0,0x12b4a8+0x960,'af7ecfd91505685a1f79a0870924e24d3b79f4c60d583d071090f16df8d183bd'),
                           (0x12b4a8+0x9f0,0x12b4a8+0xaa8,'1fe7818af2509cd6f7672bf368a5b2059d8f64e0c7b377ea8d9060ae3d790f2d'),
                           (0x12b4a8+0xc90,0x12b4a8+0xd60,'d3023b6ef8dceba14eedcde59ac05de06fccb110e6dbc8dff44b864eb221eb33')):
        if hashlib.sha256(data[lo:hi]).hexdigest()!=expected:raise ValueError('USA native math algorithm mismatch')
    for lo,hi,expected in (
        (0x252d30,0x253244,'6905c4549b4f9ed827856584df376b5066431eeae9710435cfbc61f8441417cc'),
        (0x1f6e40,0x1f729c,'2d2e947095950a237d8dcbdae96e3ace85f1433e0ac85f24dfb865b0c7e080e0'),
        (0x1f89a0,0x1f9028,'90f8f289c113c6d13c32d14ca1fff77679c05e41656d6329e65ff6dcd5fe65fc'),
        # Object pair set-up 1f9130 (called from mod003 398324; nativeObjectPairSetup).
        (0x1f9030,0x1f92fc,'11ee4f5e3ae1f5fe25e007568d07e583af81d936efec4290329e9125d18f849a'),
        # Box pair separating-axis test (stubbed; native nativeBoxPairLibrary).
        (0x1f81c0,0x1f8740,'cf218f2e44a527d27dc92bd7ec367edfe15f2570f62dc77072b7a299795e6cbd'),
        (0x2099a0,0x20a3bc,'b187a8a907e5f43607fc391a75eca401258f5e454baead2f2d368b2c2760ca4c'),
        (0x1fc3b0,0x1fc4a8,'e04e5f239a1d26013c8379e0e340f7c49fe4b0c111a5c26d130d3c9b7383cabc'),
        (0x1f9c40,0x1f9d94,'3bc735d6df7168a9ef3c92a7f7ebc8f70f7cca38dc8ac931dcd9474380ea4c14'),
        (0x2a43e0,0x2a4d20,'491f73ed25fa33c9d120a6a84d7ff2ecd104ced719a6edc2b22b91f15b5a1cf7'),
        (0x2a3fe0,0x2a43dc,'9c2ce552eb72741c3d7a207070008ce12e9ec005a8d406ec07b17ca4eb173c46'),
        # Collision-tree leaf tests (box SAT, sphere) called from 1f6f40.
        (0x1f6ae0,0x1f6d10,'7ce5532ba5ba3597a21e26234650d7a9918f4479a355d888728c815be9d2728c'),
        (0x1f6d10,0x1f6da8,'5da5a14092064e896a3dcf3ec7ab5488240a7f3bd634b284473d41a49834922d'),
        # Segment against the hit box and its scalar clip helper.
        (0x1f6640,0x1f6938,'ec32a18b5dbd8d9d60d6c1e563658daf8585b138c2e8869ddbbcc206274e438c'),
        (0x1f6570,0x1f6640,'92c9dc03014f3b4f3e397b26c1fbd1a159d01833f9ef6334666c662975fab1c8'),
        (0x246660,0x246dd8,'f81c7a572bb02a71188bbb8097e79a0ba87f7a9d56b8c30fd5d3f7e4e2294113'),
        # Chain constraint owner 1fd110: placement, split, rotations, blend,
        # bone aim (1fe400 half constant) and the closing product.
        (0x1fd010,0x1fe8bc,'34b636bf19856eada5ae339ad920fe7dfc9afd3ee3bdf54381a834360d21bfcb'),
        # Capsule pair 1fc300 (virtual +94, called from 1fdc24 only).
        (0x1fc200,0x1fc3b0,'64463ef7f528f7f0baa6937767fd7006d30523a851610144180ea2c156c9042a'),
        # Plane contact 1fbd60 (virtual +8c, called from 1fe208).
        (0x1fbc60,0x1fbd60,'10e4e985badcbb5ef1eb411c7d8e00be4218e387d2f5281d50f8c58faec8415b'),
        # Range test 1fbad0 (called from mod003 4466c0).
        (0x1fb9d0,0x1fbb80,'3dbd31a6edf681ce6f3fd22546eb04eaa1c9e944c21f1d69a969f6037f3875fe'),
        # Matrix build 2178b0 (composition with the 216e40 result).
        (0x2177b0,0x2178e0,'59109d835371d059a9276bba3bbbfd2b74ef50e2b82f81ace540558687c4b674'),
        # Cull transform 2202d0: object matrix composition and centre transform.
        (0x2201d0,0x2204c0,'7aa4f0b8ac301f6de170cc85934216817b041fc9f73ced2e20fdc2351935e8c9'),
        # Box/frustum separating-axis test 212950 (called from 2204fc only).
        (0x212850,0x2137a0,'de90aa3886e278ea7b5b38205aecc1f2bd25fe4fbeaa2330f93b3c90bebbf5b4'),
        # List box query 29f5e0 (called from 23e1a4).
        (0x29f4e0,0x29f660,'0597f30af21d2c63a6f61b2a02a8cdcb6f2e60c8d8439fb2cc6a1e9956da096f'),
        # Hit frame 23e0d0 (composition and row product after the 29f5e0 query).
        (0x23dfd0,0x23e398,'18f3bf40836d4110f670efd3a259b39a2c148dc28de9e1cd53fdac295db53505'),
        # Plane distance 214590 (called from 20d9d0 with the +7f0 sphere cache).
        (0x214490,0x2144c8,'22b9460cec064b34c979b925efe1cb77bf12fe1f6d1d830dcb63f1e64def09ee'),
        # Sphere sweep 20d9d0 (called from 23c0d0 with the +7f0 cache).
        (0x20d8d0,0x20e408,'380925c8b278ba85ab8fc16faacdf0281b9f0560dcddc91074fbdabaa2b9fbdb'),
        # World position 248e40 (mode-0 programs 728/ae8/830).
        (0x248d40,0x248ec0,'beb105776fa4eb87c255431a399b257c92f18bccaae51c4d9fa174660ea3e589'),
        # Visibility loop 220d20 (frustum program 0xb60, sticky-sign result).
        (0x220c20,0x220f30,'2675d8ee5958186b0efb044f622e1c81dbdec906f494d8be1d5fe0037ea0aa95'),
        # Quaternion normalize leaf 2156d0 (program 0x670).
        (0x2155d0,0x2155e8,'e317b2772c4ebd373baa795372187d9c541fe2d0ece4d2f69585fd8911266dbd'),
        # Bone palette 237320 (program 0x898 entering the 0x1f0 transpose at 0x1f8).
        (0x237220,0x2374c8,'feddc5dd903966662c3904135b0ce47992849fb4991913be9c68ce35b0de501d'),
        # Software skinning 218220 and its packed-vector variant 236bc0 (mode-1
        # programs 0x0/0x58/0x108/0x200 and 0x340/0x3b8/0x4b0/0x610).
        (0x218120,0x218500,'b7c2e9306827953f3c641ec543e233c1619840abe504424a4450d37f375cd9b1'),
        (0x236ac0,0x236fa0,'7efe1af04925d7bbec2bcb1cb3d243d03d9c9e27d53c4e7ca1a43ca128348700'),
        # Animated packet UVs: the 2188d0 streaming owner, loader 219620, the
        # UV-scroll callback 29cfe0/descriptor method 29d0d0 and mesh cursors.
        (0x2187d0,0x219508,'0e822345b960ad44e2ac7635fc91614cb442d95c2ff36adca53fc89aaf8d9e7b'),
        (0x219520,0x21a528,'61d74d137f2c90bca2cf6f1c6a2a2a549e9715b39b41d215bb12af53023e23c3'),
        (0x29cee0,0x29cfc4,'18871db0e58b2bc8e63d2c461b55cb6f3f38de40208a2c061325d6865d7e7823'),
        (0x29cfd0,0x29d030,'e7ed055bacffa988f4b68f098464d2b32b7f58560d021ea35fb149ec0712a534'),
        (0x25ca00,0x25ca28,'3be951a0f233c80eba60eb1fab6c26e2ec2b77f1641f26dadc695246e3265c42'),
        (0x25ca30,0x25ca58,'4e2e95c8fafa12529ef6ca4cd8bf45d14b2d8944295b644900ac88fd3278bd6f'),
        (0x25cb20,0x25cb80,'efcfa5bb374825bb407a92d0c84d371ab9cb10e65da0191371abfc0f9fa66080'),
        (0x25cb80,0x25cbf8,'a52053d7f6cadab9bf1ceccc9a5270538b8853ead415d8f4689a1583eee73b4e'),
        (0x313fe0,0x314020,'5b1ac88e48d62e6ae747d08f015c4b4e5a80c15e7ae4e198d6b8386eaf81ccd9'),
        (0x2e73b0,0x2e747c,'249a16a05dfd11f8b9ee28c571dfc511db7d2b6e9d5b35207a992be32ee2c767'),
        (0x2e7d50,0x2e8538,'9f4e78d9df328529523e3c7e7cd2a1ffe810b680468f69a40730c93f5f6ab9c7'),
        (0x2ec880,0x2ec8c0,'171f2c2b65a3957eab10d9558655dcbb1e46ae8f0f54161e2e1fbbdb89a20839'),
        (0x2ec120,0x2ec1e0,'d2465b170d6a2c3fdb2a348e72de00416abb591c0380e5e03a812448071306ed'),
        (0x2ec1e0,0x2ec250,'63a04bb5444ce69a065df6e7897489249ef5df38f873e9ed6efe301e5f55ff9d'),
        (0x2ec250,0x2ec4d0,'1fb6bc7a22ba76b71807b93a6ea14e900f742326b70f9698a3a73c23f80c3b13'),
        (0x2efcf0,0x2efec0,'79ff55a45e56455fec06993ecc38837c58bcdb21ec43d2d7de676f8f4526f7ff'),
        (0x2eb260,0x2ebaa0,'272ae3e50a0d43078c13ad55b4df0c7ca69eb8e0f89d043a56ac6eb93e94c7cc'),
        (0x2bbec0,0x2bc0dc,'5f4c0712b2197cda7b0468f0dd4f6cb85ca652955f580c46e0afe6b791907b0a'),
        (0x2bc0e0,0x2bc21c,'623ea2b47ecfc8f6c7436afc694e6715cc040c73923d4cd7b33a3990515ec7d1'),
        (0x2bc0e0,0x2bc230,'b73ae19e10b5b2f3a19169ef10cec030d9741ab762d76c3e916723a7c691469e'),
        (0x2bc230,0x2bc2f4,'f87e22c97064d95825ebf31bd0c5edeafca5d33842b62ec2d0e986ccc4de16de'),
        (0x2ba500,0x2ba5d0,'1c61f5be6319b05a068d1981e93eb9f7c08433e70ca3e49848750cbb413a9973'),
        (0x1f01a0,0x1f0250,'8c5f26cc3010d489bd1baaa841bb1da4c8fa0b542c1cf44f73129e44e3ffa0c1'),
        (0x2ee4e0,0x2ee820,'80028ea9f0e1cf20bd340a72c6ec6ab72b5969375c57a5f87d3aabefa6335da3'),
        (0x1ef5f8,0x1ef830,'29755189d638ff2f24917de0389ebd80d4289b04e4855f9fec8b6821bce457e1'),
        (0x1f05c8,0x1f061c,'39b01d58e7779a8c5a6ccd36aa27a905c4e7495d9b0168315d525fefb5a4d02e'),
        (0x1f07e8,0x1f080c,'1c9cc6c3c8bb8dc6eb023d0ca0929b18cc2b9ae616ecf086e0401c141cbf2863'),
        (0x1f0820,0x1f088c,'e20bc1f47ea2f14668253544210e94c721e357f1df3e7090ec45d2f376b7f6cf'),
        (0x2ba3a0,0x2ba4f8,'965f0b784ac61e6e9ea71b91d5440ccad6b0d027e8e00d8022639be0883a57c8'),
        (0x1f0410,0x1f0444,'ef4dd54fb7fa380f1adbfd8d8f16b0b68b29f0f05978fe6d09f38f2ea48a70db'),
        (0x1f4890,0x1f49c0,'21bacc65b202fae10b22dbac10fa561137b8584ff3239311c19716eb65bbc6fc'),
        (0x2ba2b0,0x2ba2d4,'ed9e2ea929925021831fec81897143e3675fed55e13afd6962ec868c5888b6c7'),
        (0x313e00,0x313ea0,'15d9967557c6d7982e4ab466794dfb20e0b3e7760095b1d287db08c94fad44e9'),
        (0x1f0338,0x1f03b4,'28a7fcfd9b85be1d567d673b862617f849ca2eb5a3842cf15ef05520a4a91984'),
        (0x1ef930,0x1ef9f8,'6acd29cea6bd1d65e2d1fbfcae49a271e4b9ccde3125f89ed3a6a8ea50b18f6c'),
        (0x2b9a80,0x2b9b08,'717134355327d440c1d2f87f52b511f804bdca543860904e1bbc511d6c639094'),
        (0x1f1e70,0x1f2040,'29544734d5090bbe09bfc710e0a21ee576878effdddfaadd91f8e5d48949d5b0'),
        (0x1f2040,0x1f26e8,'9f2fff39f6a846888bba51a0a3e000432197d1c797b37bc7add0a08b372677e7'),
        (0x1f26e8,0x1f4490,'8104717bbe19cf7bf7f759ad5946d67c6b4dc67db2272e6dd38bf1ccfc64adf8'),
        (0x1f4490,0x1f4870,'df654ed10922e6ae6f4435e57587ff3ad2f98de9546cfa8bd8af123c824c99b1'),
        (0x2bde28,0x2bde60,'a404574e984909b6e6bf542c07da0b84774997013aa2bafc5a7024b24e686247'),
        (0x35ba70,0x35ba80,'229a41bc6171d3d62f6e994da6cdfbf2c8c1bae0293fb1018a98b10f4ff91066'),
        (0x2b8fa0,0x2b91e0,'23e4e3102192a3c5b47e875d65874781fa17b963c250e2ddc302da922e2a81ed'),
        (0x2bd8b0,0x2bdb20,'04ef2a8db9bb8379022c365dee80a5d8883565f0cc126261d5ca6e2b9587a145'),
        (0x2b9e00,0x2b9f40,'b909c785e5909e3dd87b266e8e8698deb6adf9dab8813c313fd4bd7916578288'),
        (0x2b9460,0x2b9a80,'bf1d0963dc1f73c7be162af647764ff5ea2eca80149039f45dc983ede86690c9'),
        (0x2bdf00,0x2be4e0,'305a5f6fe2c7c02db335ab02335f537718ccf0c6b7157937f9c867034e305ffc'),
        (0x2bd300,0x2bd8b0,'7b13cefff72118e3d1fcc1b469d9efbb16935e1c7011588e4d2102e3436a424f'),
        (0x2be920,0x2be9a0,'c52578e1d2b55907b799230230ae3e2c224ac976a88b0e227a4370ff44f2dace'),
        (0x1f03b8,0x1f0410,'c45c191234f978918398f5c195f0ae70b36c0caec1cf815ea9d31d6c5d6ecc08'),
        (0x239be0,0x239d00,'f8f49eca439d8c53871dcf57a1b581cd3d7c1fd932b42d82c8dfc47cafccb5a3'),
        (0x312c50,0x312c98,'ba8d278c61a3f0210b69cf77912ae29e0122cea7addebaa98b15ab8d4d805d7c'),
        (0x312d10,0x312e38,'b8e931e093c5016b7ef512874a728c050b65b8eff7d00938147abf8993cb21ea'),
        (0x23c07c,0x23c08c,'3290340dd577659aedd5c3dae5aa65654209ed3d2eea6c083ea4d4e2561a7a3b'),
        (0x214200,0x2142d4,'739913e2b07255659c998371523d0e636242fac12d21b5e3d450426d4764e035'),
        (0x214110,0x2141f4,'39355ec98b7cb59b0ca0b4b4f03bfdea6aa28dc8dae320ffcff41516a48ed50e'),
        (0x2161c0,0x21662c,'1f4bd1336f9ae31b99282f164ef1836c61dd782b38a4f419b67d019300f03319'),
        (0x2158c0,0x215d40,'13b408c7f1861b491a50f6eedd33c9a3229019e2e31fcabd1f42855d54539114'),
        (0x2d78f0,0x2d8da8,'d59d61c939c6e2d0103e687cf74535665505a25ec7d106121874667783efb351'),
        (0x2a67a0,0x2a681c,'800c0628f859a4bd0644e0220240eace28a804c37329f7eeec42a24ed9d76aca'),
        (0x2a6880,0x2a68f0,'7a6b363fbe7aa8325cb5dbe2afe50020d05f1998a5f0b1ae3f59f026fb37ca39'),
        (0x2dbca0,0x2dc5b4,'99545cb1e2d8a97a3a66f3aaedff624f0092a26542fbf5d9c5ac720a958316a3'),
        (0x2dc710,0x2dc82c,'67f234da4e11675701532606f9457e7b4ff6d134c3521f213b9c0d9f735bc14a'),
        (0x2dc5c0,0x2dc708,'651c8a9980d1504637234f014ac5458d161a36e2e78cab00c031be565c09d832'),
        (0x2dc850,0x2dc868,'9d665867454e74e0f533a5063528fe6002be37d302adc11e378b264e53b871a6'),
        (0x2dbc50,0x2dbc6c,'b52d28da2cf7de06b0fb5908f916ac487167102fccec41121d08b2fc7552f448'),
        (0x2dbc70,0x2dbca0,'c3764a8363387390ac2d8efc9e8efda3a2285c85b428025748a636077e870008'),
        (0x2d91f0,0x2d9220,'c3764a8363387390ac2d8efc9e8efda3a2285c85b428025748a636077e870008'),
        # Lost Forest haze 15a020: ramp 2df060, area builder 2dfeb8, tile grid 2e1a7c,
        # completion 2e0b50 and the enqueue 2e0b70 whose call becomes that completion.
        (0x2def20,0x2df280,'e483782f2d92160f1b0484d5094f24765d1cd47691bd05812f94e63988ef2d95'),
        (0x2dfd78,0x2e09c4,'5736b23f3cdb732516b78a172e8cc64420efdcaf221a64bcbab33390942a02d2'),
        (0x2e193c,0x2e30bc,'ca9f00d69534398e7589915d1e86aa23421b5fbcc947acc2869ccab389066806'),
        (0x2e0a10,0x2e0a2c,'b52d28da2cf7de06b0fb5908f916ac487167102fccec41121d08b2fc7552f448'),
        (0x2e0a30,0x2e0a60,'c3764a8363387390ac2d8efc9e8efda3a2285c85b428025748a636077e870008'),
        (0x2084a0,0x2084d4,'7f6fad8275c62a1ddacb5ed5264e99df9bcd88b14d30785c27c3c6ef86a67ee1'),
        # Scene scissor 1597e0: completion 2b5b10, enqueue 2b5b30, builder 2b5b60.
        (0x2b5a10,0x2b5a2c,'b52d28da2cf7de06b0fb5908f916ac487167102fccec41121d08b2fc7552f448'),
        (0x2b5a30,0x2b5a60,'c3764a8363387390ac2d8efc9e8efda3a2285c85b428025748a636077e870008'),
        (0x2b5a60,0x2b5ba0,'d704b3aa5e8242fbf2e4b9ac3e481062f449d1f299bdf233bc5bcb22650b512c'),
        (0x2d9220,0x2da868,'8d4e10eede683479d923d3b0f5d63a981a4b6d42a6fc0c16b4d5500560adf8c3'),
        (0x2ccee0,0x2d1794,'18dae5852cfc48a2efe976730fa876978977f04dfe82952c337438d054409094'),
        (0x2d91d0,0x2d91ec,'b52d28da2cf7de06b0fb5908f916ac487167102fccec41121d08b2fc7552f448'),
        (0x2da870,0x2daa18,'2a933bf81ec985adf950473545dad02cf10d4c6549f93bf5e3a94078583a2615'),
        (0x205980,0x2059b0,'c3764a8363387390ac2d8efc9e8efda3a2285c85b428025748a636077e870008'),
        (0x2059b0,0x20672c,'2c919ea5f916ec3af41753f8babae577962d1c829df798a500ec9884bf07f9d9'),
        (0x205960,0x20597c,'b52d28da2cf7de06b0fb5908f916ac487167102fccec41121d08b2fc7552f448'),
        (0x206730,0x206860,'216384cb645831a3df90c8ae01d25b285bca204dd8a931e7f8f6fab8de83dabd'),
        (0x2c7590,0x2c8084,'8e35c67b4a3f83e1793832f99d7cf6d43aa4292882c3e182bf72bffd678aa541'),
        (0x2c8090,0x2c81e0,'9ef748fa9a945627a623d370b749712c0a0fedd8717d9382832f02a11528c852'),
        (0x2142e0,0x2143bc,'70c77102caaa25c59ee319c79c7ad89ca9459191014f3e73e1f3e40db3fe8fae'),
        (0x2143c0,0x21448c,'4258a306af73477a51e176ed15be5cc838f5aa39b8fe7db89c3bca769b5ebb73'),
        (0x2f2c20,0x2f2c90,'3191ed8ca7cc063b5f979464a14d807af2875739098c0045db51b9ec48004c49'),
        (0x2f2ca0,0x2f2e88,'e3d9c557ecdcf550511ec09ac633f08ad6f7f16babaabb7eaf3624fe94388bcb'),
        (0x2e9490,0x2e95e0,'cd015b441b8dfbec388b72feae82cc8c5f39082d20ece32e4f33208d5eb7dc77'),
        (0x2e9ba0,0x2ea208,'e85ba1c405363de4da8cf04168d77d35a1d6b31b79ec97ce43e397e0b097b67d'),
        (0x2eabd0,0x2eb260,'0c2062b23e29cbd31d40b0d26b3c8c8b6cff817255b0f2f2a1a9e69a7041017b'),
        (0x35d100,0x35d160,'462a6e78b8921044746093d1279f2e1fa139896c45bacee515d4504e946a0a24'),
        (0x30ec50,0x30ecc0,'998b8df0d8c1bd8ba4cee02cbe9f130e5bf93f79783cee82f64d6d28f1a0d57a'),
        # Camp menu image list 15aa20: destructor 30c530 (native release site), build 30c5a0.
        (0x30c3f0,0x30c530,'b3a8ff690a67c3d325a060647c6ec4d0c940678a62c8ec99b12a3ff2ebd890c8'),
        # Sprite element 15a200: destructor 2eaa20 and build 2eaa90 (return site 2eab28).
        (0x2ea8e0,0x2eaa28,'21083cfdf6b2de60af0560e3b110716403fcf7dd05ed4b58fbad6deffbfc77e4'),
        # Scissor element 15a420: destructor 2ef540, build 2ef5b0 (site 2ef780).
        (0x2ef3f0,0x2ef640,'1005db60b5b63bb00abf5861685cdb230a0742b910fd467c6b8f546a933efc56'),
        # FIS sprite element (base 15a4b0) build 2f0fa0, writer return 2f1050.
        (0x2f0e50,0x2f0f48,'5a109cf33290232c75e9e3ad0ad0abac4abdac58cd7e3ebf3906c6b9c7cc60b3'),
        # Battle-entry capture 15a850 (native_entry_capture.cpp): strip writer 3078d0, completion
        # 308c10 and enqueue 308c30, update 308c60, build 3094d0 (snapshot site 3096bc).
        (0x307790,0x308a84,'6bae43ed08d411af2d58aed591c4cb9774391d91a50d663b08405b5da72aa076'),
        (0x308ad0,0x308b20,'79c437cf0dbd87dacede49668ac4dacd7534820f1bb9088d813503c7bc49c7d3'),
        (0x308b20,0x309384,'f9978ffda0e4981a33e32a7bb0f320dcc431bf1944a49a3c422d711adc357e9f'),
        (0x309390,0x30a37c,'4844589352ead339c1df1e28287386433b2b0177e1393375a038dcf9273968ed'),
        # Readback group 15a7a0: completion 307130 and submit 307170.
        (0x306ff0,0x307064,'1b14a0803173597e315c15eb3321e8dca56fb697618aa165bd17cbd1de7f6ddd'),
        # Button sprite element 15a4e0: destructor 2f11c0, build 2f1230 (writer return 2f12cc).
        (0x2f1070,0x2f11c0,'39445c4497626d4112302688c96d04345c12ddae6b7ac2708caafcda19570ce2'),
        (0x30ecc0,0x30ef80,'e9b5f2921e0a363abda44a02084e71a40ed96461e4a616e968068046e3dae72b'),
        # Depth probe (lens-flare visibility): owner/consumer 253360, readback node
        # class 159010 (enqueue 29a4b0, request 29a520, promotion 29a5d0, notify 299c00).
        (0x253260,0x25345c,'d797aa9ea899a784083c3cd471287244677ae4ae7933f541b3a07e0690603f37'),
        (0x29a3b0,0x29a414,'8d34f5a1ce631c6c14387db80bf3c5aee7edcdb1a1c9be978b5a7409a7686b1c'),
        (0x29a420,0x29a4c4,'71c2f1d9eb025136a4996cd6b0ed9fbd5a450075a6fc66ff3e9cc0c9f2091512'),
        (0x29a4d0,0x29a504,'0db8c865a0850c85f96be19b8f89b4c3113903878207d83d04946f7d04ed1716'),
        (0x299b00,0x299b28,'4efcf8557c5e9374901233e7ed7a7088051d0e03ca883642850bf2fb964fb6e6'),
        # Scratchpad sprite batcher (class 152ac0): descriptor transfer 200840,
        # chunk finalize/kick 200e60, frame end 201600 / begin 201850.
        (0x200740,0x2008f0,'4dd3317036f6c990c430a86fe96f71dcdc90bfab2e86bb5e3e10ddb692cf6649'),
        (0x200d60,0x2013f0,'455f43f605f083e574fd1481abfb5180925dce9458c11dc957a8cf152ff2fb50'),
        (0x201500,0x201840,'9daee297d9e23a92fe4cebc9ef940f66bf7350fe5e2a47f1f177d7b9708e0ca6'),
        # Flare light projection block (rows SP+360, light SP+340, VCALLMS 0, SP+2c0).
        (0x255f38,0x25608c,'1f978cb8a0a29a4f38f4011446e9723f5f368479e53a4aa733052eeba4a71996'),
        # Lens flare 155b50 (bozo/native_flare.cpp): its element writers (rays 253770, rings 2549a0, disc 2550d0), its
        # completion / draw 255b10..255b60 and its build 255b60, each ported as it is here.
        (0x253670,0x253dac,'383f8e044c998c88d5e71126ce13aaaf6977aada8951aae15f3e1141de9d186b'),
        # Occlusion culling (bozo/native_occlusion.cpp): the scene's occluder test loop 2200d0..2202d0, the occluder
        # pass 222850 and its leaf 222b10.
        # The chain update 1fd110 (its push SP+4a0 zeroed at 1fd114, native_math.cpp).
        (0x1fd010,0x1fe8bc,'34b636bf19856eada5ae339ad920fe7dfc9afd3ee3bdf54381a834360d21bfcb'),
        (0x21ffd0,0x2201d0,'8cb6e3cd397312acc7b456fddcd94227714906d76315902ffb581293285ebfc0'),
        (0x222750,0x222998,'2bbe3aee8101509affcab3459847e215c18d6c346f70d806aa7557b3e960f86a'),
        (0x222a10,0x223018,'8b8518dee45bdf7faa706e791ae3ed23ec8d68baf39087dce69108ef58d15772'),
        (0x2548a0,0x254fc8,'18efa82d2e8067752adcc44451a815de37c6952a525e9b03973df16834d7b295'),
        (0x254fd0,0x255978,'7e3119cae91c7a5e7f91d7a282d656052f308f34dd7bc4e0818c48b08d0c1b80'),
        (0x255a10,0x255a60,'88c476390d6e6ae944636878923a1c67a71a195f1537ca5acc3adb4ba046f631'),
        (0x255a60,0x25672c,'d0036418a0624d252404797d1e9bc572f9aaf928fbc99d33e3942dcd125cca56'),
        (0x306800,0x306e34,'df0ca40577ebed993ae3376fb98a7aa057bd3bc66db97286018287264052e059'),
        (0x30cd30,0x30cd70,'920129d43072800a02d951df3bf6df4909bd05b6d97627b169dc167a3161c203'),
        (0x239e70,0x239ea8,'c3849227f4e9e451d7b72f6b758661de4ed53015868faa6d5fb18a88f95167f9'),
        (0x239ed0,0x239f00,'5583a674618eab4ee7fa04e59b014f37f84fb8a97318b14d2f8514b11f96c088'),
        (0x25a910,0x25a940,'c3764a8363387390ac2d8efc9e8efda3a2285c85b428025748a636077e870008'),
        (0x25a940,0x25bd00,'317a5d90160f989f38fd2182bbf1e6c16e225a5168d0899100474feb80aed43d'),
        (0x2f0c90,0x2f0d20,'8955214a3380376e1686f157fbe671c4ae35e26a732c7c65f39a5d906365f4d5'),
        # Text 15a350 (sibling of 15a450): destructor 2eeb80 (base 2e9490, not 2f0de0), one-time build +20 2eed90.
        (0x2eea20,0x2eea80,'ecc6f8eff21c4232f8ff0ab8865b7cb4365a1b1791d5cc307d3d027934306219'),
        (0x2eec30,0x2eedf8,'90b20d51cb1fce940a662acba57c96d53b8d2c584cfd1cc91da66953d546cc4e'),
        (0x29ae80,0x29b1c4,'26e365a6e7aee183d9cf3cc2455b8e21cd2d408d304cefd3811776237330e227'),
        (0x29c890,0x29ca18,'cb2ee538e3da03af82ff9bc2aaa278f18d466650f953442b65ec9bd270af0cc8'),
        (0x2bede0,0x2bef9c,'fc1b8ef3c66a9a529a4290dd34f5096dbe02b184eb207c624d8ff9ce62eeb1a2'),
        (0x248ec0,0x24916c,'c80605a259562aba190d4009dda4f3f913e461937e47c6e4dca959f8f81624cc'),
        (0x213ed0,0x213ff4,'eef61611d64c346e34588a2190382b240b4cce37ea85be00c01a7e84085962ce'),
        (0x214000,0x21410c,'ebfe031bc16ba9dc481c07c616e38afc8e7b36d8a3ccf266e459feede7f789e6'),
        (0x214d40,0x214ff0,'1a5c270f3071dfab7b99ce24922c4c2cf147386cda665294d11634a78cd2906f'),
        (0x214b40,0x214d40,'13daf23c0667f556275c17a07fd5bf1324918133ce938321d9d1ed0365722476'),
        (0x22e550,0x22efd4,'5dd43dcf601a6c3f612d3741b70fe957f0754f63014e7227f958ec17ae1a7cdd'),
        (0x2150d0,0x2152a0,'e3fdc78b61b4877e8b39c23450574c3de1e26e2bdfca6564275f3f53b8159f6c'),
        (0x214ff0,0x2150d0,'a963b19e1061c2400324b4440cef7d6da40124ddafaad3e84a10ab96b882944b'),
        (0x1fe7a8,0x1fe85c,'5fc3d4add9925c4b8b5607379880ef718cf0f6e5d45a0c9f180a9ae80ff3b6a8'),
        (0x35dc90,0x35de90,'8e49d6b07d0ddcad6780e7fd1506a48ae2ee319735692f308b4b34b5194871ff'),
        (0x216d40,0x216e4c,'422ab7a80ab28b304ccdcd915c85f68fd5077dece21a302982f240d80845ccc8'),
        (0x216e50,0x21720c,'af06d3a8eedadf39b9354c69400b970b8f4dccd52635e29d7bd0d7f36e412b3e'),
        (0x2261b0,0x22b780,'f5b8e7fe929f360cf1d2a91cca69138ea3f721e4e845d56403123689c84e0f58'),
        (0x22f8c0,0x22f950,'2cf24b9daf5f4adce5fd1b6ae8fe971ad6f84a96f45050c3779f9b6099f96030'),
        (0x22f070,0x22f7f8,'ec9f750ea3223b5262612217597f6c1c3026d2fbeee6d18f5cc9434b50831f2e'),
        (0x22f040,0x22f070,'39f0ea406e003ceca6ea7f891d64510eff57511b7f4fec9ef7f2252b106a9201'),
        (0x247e90,0x248184,'4ba071563edf9dd073aca65cb92a10520ad6825c9cfb40fafa2f0b8d2665d7b8'),
        (0x2475b0,0x2479e8,'2da1285df56dc3ec9fbda5f7b91c187e35ed5c9a1f372b82c8584bf5dc8fddbe'),
        (0x247550,0x2475b0,'c5b71c522b6d01226f6c578b85f7bba8f9841c4940b569569e39e6481536ffdc'),
        (0x23dd88,0x23ddc8,'6d9b198f4061a2ec3918dc9b4da1516ff956bc236bb8756946ccad150f929fe5'),
        (0x247dc0,0x247e88,'0ab62ec99b930e394e95be422b10e2630934c957c5af643c853a79d59375619a'),
        (0x248190,0x248224,'bfef5d5d6cdacb1b7602f2307178d03e47bd011efd79c9afb4f8208af13d56a5'),
        (0x2370dc,0x2371d0,'8dd9f9b8eebc36de6371dc3273828d44f6ac31eaaba90739ab75948ca85677fc'),
        (0x1fecc0,0x1fed10,'fdb88de8c0b4b42b3c9418d58b9b2337c1673c2a9e985d7f989d08178ef302ab'),
        (0x20f140,0x20f1bc,'49f956ae5d5022771849640497bdcaf22d18020f73003fce8799bd380fa53720'),
        (0x23c140,0x23c1d0,'d6dc553b8d93e236168880a6b9377c26b44cd7ca20d62db46752698eadb3748c'),
        (0x248460,0x248530,'bc990ab6da10ec827eda21f2c8e290d6ba0eeb75e0f8c1ada17fe442ab04096c'),
        (0x216bb0,0x216c60,'daa75aec7b1a3f27c1abbdb274643fce6f62c12fdf7fb89df10faaf79e9e8dcf'),
        (0x1fb5a0,0x1fb6b8,'f96d882aa5932820bbfa87dd754afdb0af1880d0103d6620f464121daebddbef'),
        (0x1fc8e0,0x1fca3c,'38e0ad27165c717ab70c35fdc05b38166092667c7604b355e3f1e5cf6e5f6f12'),
        (0x1fc760,0x1fc8e0,'9f3edcf75b36591158ad4503787d76d624703895d1c1e91f6cae80336ee9e694'),
        (0x1fc5d0,0x1fc760,'5188f268e63a6fc632bb955dbbe4c869049a20939f9efd87cea52ab70d129040'),
        (0x1fdd10,0x1fdd88,'450ccf730c26a56abdf87e8477109715187f8b4789c33f427db6e2e450b7a711'),
        (0x211fa0,0x212850,'1d0b09b9fcd53a5a9c33f52892d1b3567324a59e30c8c3b694561a1d4bfee4b0'),
        (0x211eb0,0x211fa0,'6b7507c0acedfc7e0b9f3c6c45748d8b362e8e2f060f6c245c92359d41d721e7'),
        (0x1fbeb0,0x1fbf30,'5e88b2604b471df076c27747f18e511a0ac356176fdaf7141265e3a73d37f563'),
        (0x1fe0e0,0x1fe158,'eba5026c9638d34728fca0b3a214b42260e0d1ddc2ad15898868421fdcda38cc'),
        (0x1fc144,0x1fc1f8,'7d4999bd72dd0fe0dfb842f4a9b5dbb7c5cf842e25e17c9f402c3efec0507a32'),
        (0x1fc3f0,0x1fc4b0,'ad66a86513e043a904f04f642285a822d4de2a507ec1bb6f583db136e0f909ad'),
        (0x1fc2dc,0x1fc388,'8c39e52c381ef962f8254aebfeea07d0bf18495f250d0cbb27daf467f4332bd4'),
        (0x1fc4b0,0x1fc5d0,'4ba1be247a48e05fec6a59c552b54fa091bb96b1bd6b6fcdf59f1c2bfe3cff08'),
        (0x1fbf30,0x1fc080,'69620fca6e2f087b5d3eef22869ccfbafd8c38078af6fb6704f3564903901d7f'),
        (0x1fdd88,0x1fdf24,'0c10deed5d18cf77af41de4ccbb4ddefddb73595dbc46dfb382026671c4e9b36'),
        (0x1fbccc,0x1fbcf4,'6612d3b4b406e0366f2c9856ea4a99203f3ed31136be8aae1e2f5d628a4501ae'),
        (0x1fbd60,0x1fbea8,'ee83e8648a1d0d5faf59d6aec5bd02be226bc8a6146f0a5e722a10025478fe70'),
        (0x1fca40,0x1fd010,'0592da82273fa26db9155eb794a0e461f7ae9f20c07be360a69e5c9b58e81bb4'),
        (0x216c60,0x216d40,'a83d8cda7834128332dc053209444b9653c52f2de21aa30da27df38498c1243e'),
        (0x1fb0e4,0x1fb104,'6d021a981a3d5b2de8da07172b9af49bf894ea3fb32a31bd238e794aadc18074'),
        (0x1fb1fc,0x1fb21c,'6d021a981a3d5b2de8da07172b9af49bf894ea3fb32a31bd238e794aadc18074'),
        (0x1fb32c,0x1fb34c,'6d021a981a3d5b2de8da07172b9af49bf894ea3fb32a31bd238e794aadc18074'),
        (0x1fb524,0x1fb544,'6d021a981a3d5b2de8da07172b9af49bf894ea3fb32a31bd238e794aadc18074'),
        (0x1fb2f4,0x1fb31c,'fb12a81f4e63c52e83b4c56253bb7a0e258afe3f5f036ee5f9e0ecb19cd1a0c6'),
        (0x1fb4ec,0x1fb514,'fb12a81f4e63c52e83b4c56253bb7a0e258afe3f5f036ee5f9e0ecb19cd1a0c6'),
        (0x1fb77c,0x1fb7a4,'fb12a81f4e63c52e83b4c56253bb7a0e258afe3f5f036ee5f9e0ecb19cd1a0c6'),
        (0x213a50,0x213d9c,'273fb4d7f98bcaf0f68e4570a8132c2e4909ee012d1d5b7e4931bdb8024c1982'),
        (0x216860,0x216960,'f99489f85e09c5b601078fd5e62ea26c8b70afe3f03c898886f55d74dd15a042'),
        (0x208bd0,0x2090d8,'690ee35e79b1bda124cf429325e3d1b1bdb46e5b7326c7c5a5bf62b0dd6da852'),
        (0x207c70,0x2080c8,'555bb9c0bac90acded56c0dbb87467673cdd6f05d9c7c3c76ee3a6beb09eccef'),
        (0x208260,0x208370,'542aa9ef067f08cc357979f96a24140ad129ce75736802c9d3da415caa4d2a32'),
        (0x20f340,0x20f838,'52266823aef2084ea599ea3453d6a42c49d19636088d1231fd7e430dfe5d0f54'),
        (0x207bc0,0x207c70,'1144a7e285dc63e4929e2b6b4dab7465e7307fcf43882e1ca4525de6670aa983'),
        (0x2204c0,0x220c14,'f8861571d8633e3dd23a91e6502d5f4d18cdb0346d85a63bb5b8dc6f62c17096'),
        (0x29e210,0x29e278,'e738c587c05372ccd425941547237f1c337356780241ce965d7c2c67e30d0d7c'),
        (0x29e320,0x29e3a4,'4ae0e36deffb56e7e8fc43b6dfa35a3ece9f19e47f0b0e1bbf0733b099ffb857'),
        (0x220f30,0x220fb8,'001be789bc13df36bb7c4ba82f73c495d245d6b51233fff5ec5c07fe4aa603b6'),
        (0x221160,0x22167c,'ed9410ae5fb9fc13c5d41549b181e93521a0dc09a4257d808129c84aad060f84'),
        (0x29d630,0x29d6ac,'72d4643d7014ecf5e39471a45a7a505ecc901931c1083f5b950485ae252a087a'),
        (0x29d5b0,0x29d62c,'409372a401f243d7e7b26de1400ba7e26453e6ff44c78c8544e5fce9e5657b57'),
        (0x29de60,0x29df6c,'8eb7ffe51371ed7a171bc5e40433ab64ea346c10099b4fbd12066d3496537fef'),
        (0x2087d0,0x208800,'26648176ae4231770a0b8913614e646ef5d9995f5cb4deffe54aba6d3f51b826'),
        (0x208770,0x2087c0,'27e7db415f60322bb63047144bc4395d3ef3bb2635472b8f3a347b6bea35bef4'),
        (0x21c8a0,0x21c950,'d7404fa3a6fd15bb777c1440636965f7a473e605b03a9ec8cbf19f027483ea43'),
        # Frame switch 1537e0: start 21d820, completion 21d860, enqueue 21d880 (patched, native site 21d8a0).
        # Frame switch 153880: start 21dab0, completion 21daf0, enqueue 21db10 (patched, native site 21db30).
        (0x21d9b0,0x21da40,'fad8ebea5869911bc84f6374e337bc1669486ec63a9373f7cbc1e61b73eab7f3'),
        (0x21d720,0x21d7b0,'fad8ebea5869911bc84f6374e337bc1669486ec63a9373f7cbc1e61b73eab7f3'),
        (0x2cb330,0x2cb360,'c3764a8363387390ac2d8efc9e8efda3a2285c85b428025748a636077e870008'),
        (0x2cb2c0,0x2cb310,'d341ecf8f64f6d3169dc52e88b7bf3db8a88261b22c6f5e486e97d7b42535800'),
        (0x2cb500,0x2cb790,'0c2cdca35f9521f2d658e97f07d589c9eeff0ed0b155379fe82334855d5f6445'),
        (0x2f35a0,0x2f35d4,'2b450b03985ae14114c956c9d85ab18a42cb357c533bc6090f2cd992de11a88d'),
        (0x2f3660,0x2f37a0,'bf56f9c48c16243355f65ca9559e0fe4f55744b7e48cdb88a5a93f6373cd150e'),
        (0x2ea860,0x2ea8d0,'06737926a2c3cacfc825ffebdd1de93ed1009561fd50d611225e5999014672f0'),
        (0x220fc0,0x221160,'2f3f51b04b8526a3d7f2b7884ffc3b4924bb78a06a685f7575665abedf65bd8f'),
        (0x29adb0,0x29ae78,'7e822b8520d71ee253400f4e8565e933bb9a9495330e461385d2fe04ef673f69'),
        (0x29b380,0x29b420,'e697a644993f634afd4e3fdfc84d911f07c02da3032fd66351c69907278ba2aa'),
        (0x249620,0x24a338,'2d9ae8c48c660f4759c16f36696ab0e53f8ec5d081891f40de4e776ea8ec44b0'),
        (0x202050,0x202100,'a465fde673e0e87be3cff857c0d2b8f1368b5c959117f2f4b7270941a8056117'),
        (0x29e130,0x29e210,'4401e6f55669dedcffc69fa3fcf9448b1324f9efa9bc7a11572fc036a118dc94'),
        (0x29cb30,0x29ce58,'25dcce58025d82628f2b1486c25a918d441696d0cb2a4b11079f1db2b1abb125'),
        (0x29ca20,0x29cb30,'784533d0a9b8e0f6850226f039df41043c0e9236a8cfdf1792cc1149ad0e85f5'),
        (0x2b8e90,0x2b8eb4,'55f5b668a75600df5a12014a05cdbac56a50ad9942125378a2c7fd7bacf96ac9'),
        (0x314100,0x314500,'1143517174b62b3091763659810036f9cece68582ce77724d655249c30487f79'),
        (0x29dfb0,0x29e0c4,'a9ff168ba79774af9be375f70cd324709679132a7c7aa43456e8f7782c3f9ca8'),
        (0x312180,0x313000,'83cc38ff2bf3a3747084119f157ec66fc97b6b2c586166471902dc58846ef4e1'),
        (0x314038,0x31403c,'d2aba7d810890e3da45dfd9150967aa68e936974c43918171b50f14737265709'),
        # Mode 1: a single REFE installing a second 410-pair VU0 program (no
        # UNPACK/MSCAL); table entry and the whole resource are fixed.
        (0x313000,0x313cf0,'5c2666ce94c3a30cbf8bc13bffb5fb4fa6ac82e283fefcadd720e0f86ddf2caa'),
        (0x314038,0x314040,'bd2f098237ae3bd49260335c816459fa62f5557b059527c06cd06a70c4dfedb2'),
        (0x217450,0x2174c0,'bf29f73fdf9756c87ee0b7b11aaccb586cb29e0fb0653934452e96586c48b694'),
        (0x215770,0x2158c0,'7deb9781e344c6eae870f1fa6a431a9cdf5d263a19156a36fd3ed7e0f2ae6d07'),
        (0x215540,0x2155c8,'1ab36f0ca95ec73f82fddfc3c94f1765fa11761ea377170aa8de0bf884b57786'),
        (0x2075a0,0x2076e0,'d392ee29af484ec1f41e6a48088611e15c3a31c4fd4f592436c76bed5b6207fe'),
        (0x2074a0,0x2074e0,'8a33d27e0d348f0f84706afafb19ca1839e0f61cbfe381e2c008b894fa8f9973'),
        (0x208800,0x2089ac,'ca616029f6e5165ec40ab2087bf91485170a38f45827022ac41cfa3c146bac40'),
        (0x2091f0,0x20965c,'928d37d818a4fdc97861aaf6d1b0fe53f4a670200f498ecf415d6b070dad4aec'),
        (0x2096c0,0x209718,'9f4c10579104d97283e3d347f73ac65d94cc7edda46531f96b8b8f635a50e9ca'),
        (0x2493c0,0x249620,'71efd41d9b667044f6f211f80c2d13553b39a5db79d9d23cd04c5113f2d439dc'),
        (0x249170,0x249290,'988692bf6421b0d4884e59f7b2ef305c42f0f462dfbe60bae037585978104402'),
        (0x211ca0,0x211cc0,'d7d4b93075083283a98e463e5ae9b850da09436519ccbb38b52e01deeae832ac'),
        (0x2c3ad0,0x2c4238,'54f894240642a79b0f7c9d10d7c50161c73dff20bb8827b0abc829c8355cafec'),
        (0x216630,0x216680,'d863942f37e0b5485e89ddbb09d7f46b7e9112e833fbbbf3b19295fb6ec915dd'),
        (0x338e40,0x338e50,'ab6b94595a999ee92aebac8bd4b8d4278f6dbf1e17e4bfeaf649d649f04aee05'),
        (0x338e50,0x339560,'1af5ec727cc7f94f98f183a70089d92938c5f386748cc07562e682558fede684'),
        (0x29e0d0,0x29e12c,'721ee25f17ef8801a174baa0492f45d920a563f7d7e92761bacfba07cb451857')):
        s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4]);at=s[1]+lo-s[2]
        if hashlib.sha256(data[at:at+hi-lo]).hexdigest()!=expected:
            raise ValueError('USA graphics setup body signature mismatch')
    # Native callbacks/jobs need no PS2 global enable or channel-nine routing
    # bit. Preserve every game allocation, record and callback registration.
    return (# 218220 skins natively at 21822c, then branches to its epilogue.
            '00218130 10600005 100000ef\n'
            # Battle-entry capture 15a850: its enqueue 308c30 calls the job's completion
            # 308c10(object) instead of the VIF1 queue; native site 308c48 draws it.
            '00308b0c 0c080788 0c0c22b4\n'
            '00308b10 8c2435e0 24a4ff70\n'
            # Spell-cast trail 1545f0 (its job's start 235000 kicks the built packet on VIF1): its enqueue
            # 235070 calls the job's completion 235050(object) instead of 201f20, the delay slot keeping
            # a0 = object (21c9a0 clears +64 as the start's 1 would be); native site 235088 draws it
            # (bozo/native_trail.cpp).
            '00234f8c 0c080788 0c08d3d4\n'
            '00234f90 8c2435e0 00000000\n'
            # Frame switch 1537e0 (re-selects the main frame; its start 21d820 kicks that chain on VIF1): its enqueue
            # 21d880 calls the job's completion 21d860(object) instead of 201f20, a0 = object kept in the delay slot;
            # native site 21d8a0 checks the chain selects the main frame (native_scene.cpp nativeFrameSwitchInstruction).
            '0021d79c 0c080788 0c0875d8\n'
            '0021d7a0 8c2435e0 0080202d\n'
            # Frame switch 153880 (an offscreen target: its start 21dab0 kicks the REF / REFE chain that sets FRAME, ZBUF,
            # XYOFFSET, SCISSOR and clears it): its enqueue 21db10 calls the completion 21daf0(object) the same way; native
            # site 21db30 selects the engine image for the draws until 1537e0 (native_scene.cpp nativeOffscreenTarget).
            '0021da2c 0c080788 0c08767c\n'
            '0021da30 8c2435e0 0080202d\n'
            # Lens flare 155b50: its draw's enqueue 255b4c calls the job's completion 255b10(object) instead of the VIF1
            # queue (whose start 255ad0 kicks the built packet), a0 = a1 - 210 in the delay slot; native site 255b4c draws
            # (its delay slot 255b50) the triangles its build recorded (bozo/native_flare.cpp).
            '00255a4c 0c080788 0c095684\n'
            '00255a50 8c2435e0 24a4fdf0\n'
            # Its readback group 15a7a0 (+a4): the frame copy and readbacks are the native
            # snapshot, so its submit 307170 runs the completion 307130(group) at once.
            '00307050 0c048368 0c0c1bfc\n'
            '00307054 8c840094 00000000\n'
            # Build state 2 -> 3 repaints the capture at once on the GS (3078d0 with a1 = 1:
            # path-3 slice uploads and flat sprites), points DISPFB2 at it and kicks its list
            # (120cc0). The native snapshot is already on screen: none of it runs.
            '00309f10 0c0c1de4 00000000\n'
            '00309f20 fc220090 00000000\n'
            '00309fb0 0c0482ec 00000000\n'
            '0030cd44 3c011000 00000000\n'
            '0030cd4c 8c230000 00000000\n'
            '0030cd50 00621021 00000000\n'
            '0030cd54 3042000f 00000000\n'
            '0030cd58 00021100 00000000\n'
            '0030cd5c 02021021 00000000\n'
            '003068d0 3c011000 00000000\n'
            '003068d4 00102402 00000000\n'
            '003068d8 8c230000 00000000\n'
            '003068dc 00823021 00000000\n'
            '003068e8 000310c0 00000000\n'
            '003068ec 00431023 00000000\n'
            '003068f0 00468821 00000000\n'
            '003068f8 02338821 00000000\n'
            '00306a44 3c011000 00000000\n'
            '00306a4c 8c340000 00000000\n'
            '00306a78 3c011000 00000000\n'
            '00306a7c 8c220000 00000000\n'
            '00306a80 00541023 00000000\n'
            '00306a84 2c41002b 00000000\n'
            '00306a8c 3c011000 00000000\n'
            '00306a94 8c340000 00000000\n'
            '00249730 ac22e000 00000000\n'
            # Preserve the empty child writer's original CPU flush, then run
            # its real scalar completion. Padding holds the relocated epilogue.
            '002074c8 dfbf0000 0c081d20\n'
            '002074cc 03e00008 00000000\n'
            '002074d0 27bd0010 dfbf0000\n'
            '002074d4 00000000 03e00008\n'
            '002074d8 00000000 27bd0010\n'
            # Keep the canonical game texture-manager record in EE memory.
            # No copy is made, no physical job is queued, and no completion
            # condition is served. Its guarded scene frame owns this lifetime.
            '00221200 0c0a758c 00000000\n'
            '00221454 4100fffa 00000000\n'
            '00221468 0c04df3e 00000000\n'
            '002215fc 0c0a756c 00000000\n'
            '0022162c 4100fffa 00000000\n'
            '00221640 0c04df3e 00000000\n'
            # Native camera selection snapshots game matrices before any
            # camera VIF job exists. Never acknowledge a generic DMA consumer.
            '002087ec 0c080788 00000000\n'
            # Native brightness submission owns its copied inputs before the
            # original software completion runs; no physical job is enqueued.
            '002cb34c 0c080788 0c087228\n'
            # Native model draws own copied geometry, transforms and textures
            # before the real scalar scene completion; no mesh DMA enqueue.
            '00239eec 0c080788 0c087228\n'
            # Publish in the outer producer before a transport job can exist;
            # enter the original scalar completion with the owning object.
            '002dbc8c 0c080788 0c0b6f14\n'
            # Readback node 29a4b0: the depth probe is filled from native depth at
            # 29a4dc, then the real notify 299c00 (slot flag, scene completion) runs.
            # No DMA job, no readback thread, no GS transfer.
            '0029a3d8 0c080788 0c0a66c0\n'
            '002d920c 0c080788 0c0b6474\n'
            '0020599c 0c080788 0c081658\n'
            '0022f05c 0c080788 0c08bc08\n'
            # Lost Forest haze: drawn natively at 2e0b90, then its real completion.
            '002e0a4c 0c080788 0c0b8284\n'
            # Scene scissor: set natively at 2b5b50, then its real completion.
            '002b5a4c 0c080788 0c0ad684\n'
            '00247598 0c080788 0c091d4c\n'
            # Explicit particle records are already published synchronously.
            # Remove both device polls, without fabricating completion bits.
            '0022ed50 1a600009 10000009\n'
            '0022ef48 1a600009 10000009\n'
            # Animated packet UVs are rewritten natively from their records at
            # 219210; the scratchpad streaming section (transfers/polls) is skipped.
            '00219114 184000d2 100000d2\n'
            '0025a92c 0c080788 0c087228\n'
            '002f35c0 0c0bbc90 0c087228\n'
            '002ec8a0 0c0bbc90 0c087228\n'
            # A native decoder owns the prepared media buffer. Preserve its
            # original CPU reset/tag construction; never create an IPU DMA job.
            '002bc118 afa2003c 080af074\n'
            '002bc020 3c011001 080af034\n'
            '002bc024 ac20b420 00000000\n'
            '001ef764 0c07bd4a 00000000\n'
            '001ef76c 0c07c0ce 00000000\n'
            '001ef940 0c050468 0807be78\n'
            '001ef9e8 ac430000 03e00008\n'
            '001ef9ec 0000282d 27bd0010\n'
            '001f038c 8ca30000 00000000\n'
            '001f039c 00641824 00000000\n'
            '001f03a4 00661825 00000000\n'
            '001f03a8 aca30000 00000000\n'
            '002020c4 3c011001 0808083a\n'
            '002020c8 2402fffd 00000000\n'
            '0029e110 4a00fc3e 00000000\n'
            '0029e114 4b1f043d 00000000\n'
            # Only this program-install enqueue retires. Its 220 instruction
            # pairs are code/default constants, with no execution or data draw;
            # its completion method is empty. Retain object initialization and
            # the delay slot. Do not submit/complete a fictitious native job.
            '0029e1fc 0c080788 00000000\n'
            '0029e0a0 a0820050 00000000\n'
            '0029e0ac 0c080788 00000000\n'
            '0029e060 a0820050 00000000\n'
            '0029e06c 0c080788 00000000\n'
            # Write-only profiling reset, never read by the generated images.
            # The original object-update owner and every callback remain.
            '002bedf4 4080c000 00000000\n'
            '002bedf8 4080c004 00000000\n'
            '002bedfc 4080c005 00000000\n'
            '002bee00 4080c006 00000000\n'
            '002bee04 4080c007 00000000\n'
            '00208990 0c080788 00000000\n'
            # Camera job resubmission 2085a0 (clear colour): the native camera is
            # published again at 2085c4; no job is queued.
            '002084c0 0c080788 00000000\n'
            # Publish the immutable offline asset at its CPU producer, then
            # free the unused descriptor through the original game heap call.
            # Do not submit a DMA job or fabricate its completion.
            '0029cc7c 00a0302d 0220202d\n'
            '0029cc80 0c044c5c 0c0402cc\n'
            '0029ce14 00a0302d 0260202d\n'
            '0029ce18 0c044c5c 0c0402cc\n'
            '0029cb00 00a0302d 0220202d\n'
            '0029cb04 0c044c5c 0c0402cc\n'
            '002c3b74 8c220000 00000000\n'
            '002c3b78 10000015 080b0ef8\n')


MOD008_TIMER_SITES=(0x4952a0,0x4952a8,0x4952d8,0x495324,0x495364,0x495368,0x4953bc,0x4953c8,0x49542c,0x495434,0x495484,0x4954b0,
                    0x495600,0x495604,0x49560c,0x495610,0x495618,0x49561c,0x495624,0x495628,0x495630,0x495634,0x4956c0,
                    0x495a64,0x495a68,0x495a94,0x495acc,0x495b0c,0x495b10,0x495b58)


MOD023_SHOP_SITES=(0x4ad5c4,0x4ad844,0x4ad850,0x4ad884,0x4ad8bc,0x4ad8e4,0x4ad910,
                   0x4ac550,0x4ac708,0x4ac70c,0x4ac7dc,0x4ac80c,0x4ac844,0x4ac860,0x4ac86c,0x4ac870,0x4ac8d8,0x4ac8f4,0x4ac930,0x4ac934,
                   0x4ae598,0x4ae814,0x4ae818,0x4ae85c,0x4ae878,0x4ae8a0,0x4ae8bc,0x4aeb14,
                   0x4aec40,0x4aec48,0x4aec9c,0x4aecd0,0x4aecd8,0x4aed04,0x4aed0c,0x4aed40,0x4aed48,0x4aed5c,0x4aed7c,0x4aed8c,0x4aedb4)
MOD024_SPRING_SITES=(0x4ad860,0x4adb10,0x4adb18,0x4adb68,0x4adbb8,0x4adbe0,0x4adc10,0x4adc40,
                     0x4acc38,0x4ace00,0x4ace04,0x4ace40,0x4ace44,0x4ace64,0x4ace68,0x4ad0c0,0x4ad0c8,0x4ad0f8,0x4ad118,0x4ad150,0x4ad170,0x4ad62c,
                     0x4ad308,0x4ad43c,0x4ad440,0x4ad448,0x4ad4cc,0x4ad4d8,0x4ad4f0,0x4ad73c,
                     0x4ab7c0,0x4ab988,0x4ab990,0x4ab9c8,0x4aba00,0x4aba30,0x4aba50,
                     0x4a9c8c,0x4a9c9c,0x4a9d14,0x4a9d48,0x4a9d54,0x4a9d70,0x4a9d84,0x4a9d88,0x4a9dcc,0x4a9ddc,0x4a9de4)
MOD021_SEALSTONE_SITES=(0x49f660,0x49f90c,0x49f914,0x49f960,0x49f9b4,0x49f9dc,0x49fa0c,0x49fa3c,
                        0x4a7bb4,0x4a7d68,0x4a7d6c,0x4a7d74,0x4a7dd0,0x4a7ddc,0x4a7e0c,0x4a7e3c,
                        0x4a2338,0x4a24fc,0x4a2500,0x4a253c,0x4a2540,0x4a2560,0x4a2564,0x4a27b4,0x4a27bc,0x4a27ec,0x4a280c,0x4a2844,0x4a2864,0x4a1dfc,
                        0x4a1fc8,0x4a20e8,0x4a20ec,0x4a20f8,0x4a216c,0x4a2178,0x4a2190,0x4a1d0c,
                        0x4a0b44,0x4a0c94,0x4a0c9c,0x4a0cbc,0x4a0d1c,0x4a0d48,0x4a0d74,0x4a0da4)
# The Settings page (mod017) sites and their instruction words (bozo/native_settings_tabs.cpp).
MOD017_SPEAKER_SHA='5724ac124a7c772715620b48940f39419d83dc10b3c5feaa9c7487f1d2224d09'
MOD017_SETTINGS_SITES=((0x49fb6c,0x24020003),(0x49fc04,0x8e250020),(0x49fc20,0xac832088),(0x49fc28,0xac822090),(0x49fc30,0x8e220068),
                       (0x49ffa8,0x8e23001c),(0x4a0158,0x24020003),(0x4a01e8,0x8e23001c),(0x4a10d4,0x8e022970),(0x4a10e0,0xae052970),
                       (0x4a1640,0x8c832930),(0x4a2854,0x8c842970),(0x4a2f24,0x8c852970),(0x4a3818,0xae402970))


# mod014 FIS sprite element subclasses: (destructor, class, sha256 of its 0x80 bytes); bozo/native_ui_sprites.cpp has the same.
MOD014_SPRITE_DESTRUCTORS=((0x4a4630,0x169ec0,'b67fa319f5246e06aab1e1a82a0157e0971d0a664a002b3744180bee002145f8'),
                        (0x4a46b0,0x169e90,'11b20641593c2333072825f96b9c94c34b3b70a97693a4f7bcb82aafd827eebf'),
                        (0x4a4730,0x169e60,'5d0cfe3368d2883aca98adfa2a1cb73b4d3ceabbabadfa4ef6b11fda3a28558a'),
                        (0x4a55a0,0x169e00,'bde6204ec6fbaf3141ed1b7a2c9be00316b9cd7e92c227e4a63864afa55445c2'),
                        (0x4a5630,0x169e30,'230f6a860a1cb323db4ff54ab74df0a79fd3db80207fce6045e28f833e2981e1'),
                        (0x4b1710,0x16a4e0,'deead6375ae6ece2da3315fd979586d9b5fcc241489fc879bb4dea21948dfac2'))


# Issue #6 cheat sites (bozo/native_cheats.cpp kCheatSites): each pnach instruction patch's site and its original word.
CHEAT_SITES={
    'mod028':((0x3ae460,0xa4a80022),(0x40b4e8,0xa4e30022),(0x41f4fc,0xa5030022),(0x41f858,0xdfbf0040),(0x41fa18,0x2442ff67),
              (0x377510,0x3063ffff),(0x473a2c,0x3063ffff),(0x3a57d8,0x00821024),(0x39e5d0,0x00031ffe),(0x3d90bc,0x2610d98a),
              # the cheat flag (issue #10): never set, cleared where read (native_code_check.cpp)
              (0x3b2e00,0xa0a20008),(0x4371a0,0xa0a20008),(0x3c5954,0x90630008),(0x3d7d44,0x90a20008),
              # the over-level stall (issue #22): its random draw never counts (native_code_check.cpp)
              (0x39d43c,0x3042ffff),
              # party copies: the battle's duplicate character check and its banter pick (native_cheats.cpp, party::)
              (0x3b49a8,0x00a31826),(0x3bf590,0x2a8b0002),
              # the same attack in two slots: the battle's duplicate attack check (issue #34)
              (0x3b4c38,0x28a60004)),
    'mod001':((0x306604,0x2442ffd9),(0x306664,0x2442ff93),(0x2b7b68,0x0283082a),(0x246b24,0x46010036),(0x2dbcdc,0x9023dfa4),
              (0x256058,0x4600a034),(0x220534,0x928305a4),(0x2e0aac,0x90238980),(0x23e0a4,0x0040802d)),
    'mod003':((0x4222dc,0x02a0202d),(0x4193d8,0x2a020003),(0x3bb698,0x2a620021),(0x3c0e08,0x0100282d),
              # the disc check's countdown, in its three loops (issue #30): never runs (native_code_check.cpp)
              (0x3897b8,0x8c620000),(0x3deb2c,0x8c620000),(0x42d070,0x8c830000),
              # the cutscene bit the field's step is picked by (native_frame.cpp unlockFieldRate)
              (0x3dc5e0,0x906300df),(0x3dc614,0x906300df),
              # cloth and hair: every chain on the same update, smooth in between (native_frame.cpp clothTurn, issue #32)
              (0x3f84ac,0x8c83009c),
              # a falling floor's debris launched without a colour (native_frame.cpp, issue #34)
              (0x366754,0xe4a00038)),
    'mod014':((0x4a76d8,0x30a500ff),(0x4a76e4,0x00000000)),
    'mod018':((0x4a3a70,0x28a30004),),
    'mod022':((0x4a0294,0x2861000d),(0x4a02a0,0x2403000c)),
    'mod024':((0x4a8014,0x92030002),(0x4aa0d8,0x92230002),(0x4aab48,0x8063135f),(0x4ab3a0,0x92440002),(0x4a462c,0x0002143f),(0x4a48b4,0x826205e8)),
}
# The game's reads of its 16:9 answer that shape a picture for a television to stretch (camera shapes, narrower plates,
# markers and pictures): bozo/native_widescreen.cpp kShapeSites answers 4:3 there in Widescreen (issue #25). Each site is
# the dsrl32 that leaves the answer's bit.
SCREEN_SITES={
    'mod001':((0x209fa0,0xc6460230),),   # the depth of field's lens
    'mod002':((0x366790,0x00031ffe),(0x366894,0x000427fe),(0x366998,0x00031ffe),(0x3745b8,0x000427fe),(0x379334,0x000217fe),
              (0x379bc8,0x000427fe),),
    'mod003':((0x3802e0,0x00031ffe),(0x3809e0,0x000217fe),(0x381400,0x000427fe),(0x433a58,0x000217fe),(0x44defc,0x000217fe),
              (0x461dd8,0x000217fe),(0x46a750,0x000217fe),(0x46aebc,0x000217fe),(0x46b21c,0x00031ffe),(0x46b800,0x000217fe),
              (0x47f028,0x000217fe),),
    'mod010':((0x496974,0x000217fe),(0x4974a8,0x00031ffe),(0x4976a0,0x3c0243a0)),   # the last: where a name is written
    'mod023':((0x4ad60c,0x000217fe),),
    # How far to the sides the battle draws its marker, arrow and damage numbers (kSideSites).
    'mod028':((0x38cbf0,0x3c03439e),(0x38cc04,0x3c03c39e),(0x38cc48,0x3c03438a),(0x38cc68,0x3c03c38a),(0x38a510,0x3c044390),
              (0x38a544,0x3c04c390),(0x506dcc,0x3c03c39e),(0x506de0,0x3c03439e),(0x507000,0x3c02c39e),(0x507014,0x3c02439e),
              (0x38e2fc,0x000217fe),(0x454154,0x000217fe),(0x4c2cac,0x000217fe)),   # the battle's portraits (its copy of the answer)
}
def cheat_native_sites(name,data):
    sites=CHEAT_SITES.get(name,())+SCREEN_SITES.get(name,())
    if not sites:return ''
    _,segments,_=elf_parts(data)
    for pc,want in sites:
        s=next((s for s in segments if s[0]==1 and s[2]<=pc<pc+4<=s[2]+s[4]),None)
        if s is None or struct.unpack_from('<I',data,s[1]+pc-s[2])[0]!=want:raise ValueError(f'USA {name} cheat site mismatch at {pc:x}')
    return ''.join(f'native 0x{pc:x}\n' for pc,_ in sites)
def overlay_native_sites(name,data):
    return _overlay_native_sites(name,data)+cheat_native_sites(name,data)

# Battle core instructions a fan translation built on the USA disc changes for its labels (bozo/native_language.cpp
# fanInstruction runs its word where its list names one): the target label's x (lui t0) and length (addiu a2); the label
# renderer 4c8fb0's glyph texture (one texture per glyph: TBP from the glyph's cell, UV 8,8: 4c93f8..4c9428, its three
# TEX0 words 4c9ab8/4c9c00/4c9d94); the letter class mask (andi v0); two label places (lui 4db070.., 4dc37c..).
COOP_MOVE_SITES=((0x3a0bc0,0x27bdff80),(0x423834,0x00a0802d),(0x48e7dc,0xc4a1000c),(0x48e820,0x0080882d))
# Co-op cull keep (bozo/native_coop_move.cpp nativeKeepInstruction): the cull pass's "box outside the view" path (mod001 220508..
# 220568) keeps the object listed in a co-op session, since the guests' views look elsewhere than the host's camera.
COOP_KEEP_SITES=((0x220408,0x32c3ffff),(0x220420,0x8ea34368),(0x220464,0x2673ffff),(0x220468,0x34630010))
FAN_LABEL_SITES=((0x38c294,0x3c084210),(0x38d120,0x24060006),
    (0x4ce748,0x000c5100),(0x4ce74c,0x254a0008),(0x4ce750,0x000b6900),(0x4ce754,0x25ad0008),(0x4ce758,0x000a503c),
    (0x4ce75c,0x000a503f),(0x4ce760,0x000d683c),(0x4ce764,0x000d683f),(0x4ce768,0x000a5438),(0x4ce76c,0x01aa5025),
    (0x4ce770,0x01684021),(0x4ce778,0x01894821),(0x4cee08,0x3406aa44),(0x4cee0c,0x00063c38),(0x4cef50,0x3404aa44),
    (0x4cef54,0x00043438),(0x4cf0e4,0x340caa44),(0x4cf0ec,0x000c7c38),(0x4cf92c,0x30420003),
    (0x4e03c0,0x3c0242b4),(0x4e03ec,0x3c0342b4),(0x4e042c,0x3c0342b4),(0x4e16cc,0x3c024361),(0x4e1704,0x3c024361))

def _overlay_native_sites(name,data):
    if name=='mod014':
        # Equip page: FIS sprite elements of the 168440 layout built by the base 2f0fa0 (classes 169fc0 169f90 169f00 169f30
        # 16a5e0) and the 15a200 sprite element 169f60 (build 2eaa90): their destructors release the native records as
        # 47a1c0 and 2eaa20 do (bozo/native_ui_sprites.cpp).
        _,segments,_=elf_parts(data)
        for lo,_cls,want in MOD014_SPRITE_DESTRUCTORS:
            s=next(s for s in segments if s[0]==1 and s[2]<=lo<lo+0x80<=s[2]+s[4]);at=s[1]+lo-s[2]
            if hashlib.sha256(data[at:at+0x80]).hexdigest()!=want:raise ValueError(f'USA equip sprite element source mismatch at {lo:x}')
        return ''.join(f'native 0x{lo:x}\n' for lo,_,_ in MOD014_SPRITE_DESTRUCTORS)
    if name=='mod023':
        # Shop item picture (element class 167cf0, build 469e20 -> layer method 4a3500; Coriander, chapter 3): its uploader
        # query and its REGLIST sprite stores are observed (bozo/native_ui_text.cpp nativeShopPictureInstruction).
        _,segments,_=elf_parts(data);lo,hi=0x4ad480,0x4ad960
        s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4]);at=s[1]+lo-s[2]
        if hashlib.sha256(data[at:at+hi-lo]).hexdigest()!='10666846471459b4447979507265cd6a43a6b5d543ef3bb5bb0206faa7ed3b4c':raise ValueError('USA shop picture source mismatch')
        # 16d040's build 4a4b20 and layer method 4a4520 (one sprite), 16d010's build 4a4bb0 (an 8-point strip).
        for lo,hi,want in ((0x4ae4a0,0x4ae910,'e7b64ff03887fe0aa54cc90b688fc275cd91c7ba9b43054d8684cd6373a97311'),
                           (0x4aeaa0,0x4aeb30,'0880dbcc168f6a77d5a8cd3f27ae2d2344ddd04409811e1a3458a68d6aae038d'),
                           (0x4aeb30,0x4aee00,'019387996656e55f28fa454103c99c1673558feb0be7d48cc8766569626e5112')):
            at=s[1]+lo-s[2]
            if hashlib.sha256(data[at:at+hi-lo]).hexdigest()!=want:raise ValueError(f'USA shop element source mismatch at {lo:x}')
        # 167c00's layer method 4a24c0: two sprites of the shop manager's uploader entry.
        lo,hi=0x4ac440,0x4ac970;at=s[1]+lo-s[2]
        if hashlib.sha256(data[at:at+hi-lo]).hexdigest()!='cd90cbaf479b763870f078740a91d33db6fba1d5d029e0743f4a20a5d0d4f032':raise ValueError('USA shop sprites source mismatch')
        return ''.join(f'native 0x{pc:x}\n' for pc in MOD023_SHOP_SITES)
    if name=='mod024':
        # The Spring page's sealstone picture (element class 16d780, build 4a3840; Serdberg map 109): its uploader query, its
        # REGLIST sprite stores and its +3b store are observed (bozo/native_ui_text.cpp nativeUploaderSpriteInstruction).
        _,segments,_=elf_parts(data);lo,hi=0x4ad7c0,0x4adc78
        s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4]);at=s[1]+lo-s[2]
        if hashlib.sha256(data[at:at+hi-lo]).hexdigest()!='76086b45e3ffdf59ef69b6815672a1e12d19b9d203d4948b6f85bba69d4094da':raise ValueError('USA spring picture source mismatch')
        # The held stone's pictures 16d7e0 / 16d7b0 (builds 4a3640 / 4a3750, page methods 4a2b50 / 4a3240), observed the same way.
        lo,hi=0x4acad0,0x4ad750;s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4]);at=s[1]+lo-s[2]
        if hashlib.sha256(data[at:at+hi-lo]).hexdigest()!='af10dce99f608969f7ee4843573cfd2e5f60bb8131700fde418d2cceb4f4de95':raise ValueError('USA spring held stone picture source mismatch')
        # The stone plate: shop picture class 167cf0's owner method +bc at the Spring, 4a17a0 (nativeShopPictureInstruction).
        lo,hi=0x4ab720,0x4aba98;s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4]);at=s[1]+lo-s[2]
        if hashlib.sha256(data[at:at+hi-lo]).hexdigest()!='670e74e928694f946b7846e3c1b4075fba1f7847e7d9946b2dc46ab752a21230':raise ValueError('USA spring stone plate source mismatch')
        # The page's name tab writer 49fac0 (layer 16db40 +c4): its underline strip stores (nativeSpringTabInstruction).
        lo,hi=0x4a9a40,0x4a9e00;s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4]);at=s[1]+lo-s[2]
        if hashlib.sha256(data[at:at+hi-lo]).hexdigest()!='d1889f1fb453232a6960f3b6587f4c8e57b900866fa1ea9018a517d7073d6ad0':raise ValueError('USA spring name tab source mismatch')
        # The dungeon picture pair (element class 16d5b0, build 497cd0; R1 in a dungeon, map 96): its +3b store is observed
        # (bozo/native_ui_text.cpp, pc 498364).
        lo,hi=0x4a1c50,0x4a2328;s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4]);at=s[1]+lo-s[2]
        if hashlib.sha256(data[at:at+hi-lo]).hexdigest()!='9a7e8cecc0b36c8cba69d84e149dc7eabe233eabcbbf0b670cb7d6547245caad':raise ValueError('USA dungeon picture source mismatch')
        return ''.join(f'native 0x{pc:x}\n' for pc in (*MOD024_SPRING_SITES,0x4a22e4))
    if name=='mod021':
        # The Sealstones page's list picture (element class 16be30, build 495640; camp menu > Sealstones > List): its uploader
        # query, its REGLIST sprite stores and its +3b store are observed (bozo/native_ui_text.cpp nativeUploaderSpriteInstruction).
        _,segments,_=elf_parts(data);lo,hi=0x49f5c0,0x49fa70
        s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4]);at=s[1]+lo-s[2]
        if hashlib.sha256(data[at:at+hi-lo]).hexdigest()!='3090f987c7b50de018d5806521b8581b28cc4a13e298424a02c6d0283aaa24cd':raise ValueError('USA sealstone list picture source mismatch')
        # The guide's picture (element class 16c4a0, build 49daf0; Sealstones > Guide > a topic), observed the same way.
        lo,hi=0x4a7a50,0x4a7e60;s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4]);at=s[1]+lo-s[2]
        if hashlib.sha256(data[at:at+hi-lo]).hexdigest()!='2317cd10d4d6bb9d6f91c14161e1816bef2d355e5a104c8cd1feec7725b94241':raise ValueError('USA sealstone guide picture source mismatch')
        # The held stone's info pictures (element classes 16c2e0 / 16c2b0, builds 497e30 / 497d40 -> page methods 498270 /
        # 497f20; Sealstones > Holding > Info): uploader sprites of the page's entries, observed the same way.
        for lo,hi,sha in ((0x4a1d90,0x4a1e10,'24a07534b7f61c21af8440fe58e83207ead5a5e3492d065b1bc900da2b02f2ab'),
                          (0x4a21d0,0x4a28b8,'b543d845d1070c1c872997164ad2cd5ee4b2d335cda2b2eb9aef647d8b58c10e'),
                          (0x4a1ca0,0x4a1d20,'f0b5c4232c97d1ec8afb7fd31b2bc20dad640c0b0ab09a1b0f13d70c3c03cced'),
                          (0x4a1e80,0x4a21c0,'3986fe7c33167d8c0bb55046014f7f90200a9afd159815b1bb97bd3a02a44b10'),
                          # The list's picture 16c190 (build 496a50), observed the same way.
                          (0x4a09d0,0x4a0dd8,'3d90b5b115a9237024fc61dce7b8bfae39675f593965e9018710b4ef66f33cc2')):
            s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4]);at=s[1]+lo-s[2]
            if hashlib.sha256(data[at:at+hi-lo]).hexdigest()!=sha:raise ValueError('USA sealstone info picture source mismatch')
        return ''.join(f'native 0x{pc:x}\n' for pc in MOD021_SEALSTONE_SITES)
    if name=='mod008':
        # Countdown timer HUD (element class 168e10, build 48fea0; maps 289-321): its GS stores and its uploader query are
        # observed (bozo/native_ui_text.cpp nativeTimerInstruction); the builder's code is checked whole.
        _,segments,_=elf_parts(data);lo,hi=0x494f20,0x495ba4
        s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4]);at=s[1]+lo-s[2]
        if hashlib.sha256(data[at:at+hi-lo]).hexdigest()!='9abc0a748b38430ba13bf662459852d78d0fdf74ff374c18f30e0c2ccaefce3a':raise ValueError('USA timer HUD source mismatch')
        return ''.join(f'native 0x{pc:x}\n' for pc in MOD008_TIMER_SITES)
    if name=='mod003':
        overlay_adaptations(name,data)
        # Screen zoom overlay (class 15d420): draw method 374be0 and its packet
        # builder 374c20; the native owner observes the draw call and return.
        _,segments,_=elf_parts(data);lo,hi=0x37a3e0,0x37aa40
        s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4]);at=s[1]+lo-s[2]
        if hashlib.sha256(data[at:at+hi-lo]).hexdigest()!='b0e03d7602d2c56b66bfbe6d663d5b569d5b015006903c08c263d2c00d111478':raise ValueError('USA screen zoom overlay source mismatch')
        # Debug teleport (bozo/native_warp.cpp): event-script step 3ee150's instruction fetch.
        lo,hi=0x3f3a34,0x3f3a78;s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4]);at=s[1]+lo-s[2]
        if hashlib.sha256(data[at:at+hi-lo]).hexdigest()!='fe7053b3768a1d49c96d6284f46751c562a8cc1647deb2cea1a97d91065b891e':raise ValueError('USA event-script fetch mismatch')
        # Game rate 120 (bozo/native_frame.cpp): the loads of the field manager's +A0 the per-update frame count
        # [35e170]+8e8 is set from, halved there.
        for pc,expected in ((0x3dba2c,0xc48000a0),(0x3dc6dc,0xc62000a0),(0x3dc8d4,0xc62000a0),(0x3dc974,0xc62000a0),(0x3decc0,0xc68000a0)):
            s=next(s for s in segments if s[0]==1 and s[2]<=pc<pc+4<=s[2]+s[4])
            if int.from_bytes(data[s[1]+pc-s[2]:s[1]+pc-s[2]+4],'little')!=expected:raise ValueError('USA field frame count site mismatch')
        return 'native 0x3dba2c\nnative 0x3dc6dc\nnative 0x3dc8d4\nnative 0x3dc974\nnative 0x3decc0\n'+'native 0x37f004\nnative 0x3f3a58\nnative 0x468618\nnative 0x466ad8\nnative 0x468cf0\nnative 0x469094\nnative 0x4662d4\nnative 0x468620\nnative 0x466740\nnative 0x37a404\nnative 0x37a410\nnative 0x410810\nnative 0x3debc4\nnative 0x3d9104\nnative 0x3d8e6c\nnative 0x3d8e7c\nnative 0x3da1e0\nnative 0x4479c4\nnative 0x4479d0\nnative 0x4576e4\nnative 0x4576f0\nnative 0x44ccf0\nnative 0x44cd84\nnative 0x44cf60\nnative 0x44cc48\nnative 0x44d150\nnative 0x448438\nnative 0x463a70\nnative 0x463c18\nnative 0x463794\nnative 0x465250\nnative 0x466124\nnative 0x467c60\nnative 0x47f350\nnative 0x3bbd90\nnative 0x46a538\nnative 0x46ac88\nnative 0x46b058\nnative 0x44e990\nnative 0x44df70\nnative 0x47ede8\nnative 0x486a48\nnative 0x486dc0\nnative 0x46f064\nnative 0x46e9c4\nnative 0x46f8f8\nnative 0x470060\nnative 0x46fb00\nnative 0x46fb08\nnative 0x46fb38\nnative 0x46fb84\nnative 0x46fbd0\nnative 0x46fbd4\nnative 0x46fc40\nnative 0x46fc4c\nnative 0x46fca4\nnative 0x46fcc0\nnative 0x46fd00\nnative 0x46fd04\nnative 0x46fdec\nnative 0x46fdf8\nnative 0x46fe38\nnative 0x46fe64\nnative 0x46fea8\nnative 0x46feac\nnative 0x46ffd0\nnative 0x46ffd4\nnative 0x46fff8\nnative 0x46fffc\nnative 0x470024\nnative 0x470028\nnative 0x470c9c\nnative 0x470e98\nnative 0x470ff4\nnative 0x470ff8\nnative 0x47105c\nnative 0x4710a8\nnative 0x4710d0\nnative 0x471104\nnative 0x4711f0\nnative 0x4711f4\nnative 0x471200\nnative 0x471204\nnative 0x47120c\nnative 0x471210\nnative 0x471218\nnative 0x4568f0\nnative 0x456d64\nnative 0x46db20\nnative 0x46e028\nnative 0x472250\nnative 0x472708\nnative 0x4721ac\nnative 0x471c74\nnative 0x471628\nnative 0x471b7c\nnative 0x471b84\nnative 0x471bc8\nnative 0x471be8\nnative 0x471c24\nnative 0x471c44\nnative 0x46d7e4\nnative 0x46e8a0\nnative 0x3d85ac\nnative 0x3d7e60\nnative 0x3d7ec8\nnative 0x3d7d50\nnative 0x4593b8\n'+''.join(f'native 0x{pc:x}\n' for pc in (0x3eb474,0x3eb478,0x3eb47c,0x3eb484,0x3eb488,0x3eb490,*range(0x3ed6ac,0x3ed708,4),*range(0x3ed770,0x3ed7cc,4),0x46f190,0x46f374,0x46f37c,0x46f3a4,0x46f3e0,0x46f420,0x46f43c,0x46f478,0x46f480,0x46f4a4,0x46f4a8,0x46f4e4,0x46f4e8,0x46f550,0x46f558,0x46f588,0x46f58c,0x46f5c4,0x46f5cc,0x46ebd0,0x46ebd4,0x46ec20,0x46ec48,0x46ec54,0x46ec74,0x46ec80,0x46ec88,0x46ece8,0x46ed30,0x46ed34,0x46ed8c,0x46edac,0x46edb8,0x46edc0,0x46edc4,0x46edcc,0x46edd0,0x46ee30,0x46ee34,0x46ee3c,0x46ee40))
    if name=='mod028':
        # Scratchpad writer subclass 174f90's kick (4d75f0, +d0 set): mod001 20148c..2014d0's
        # poll and fromSPR start, 2d6a20 higher (bozo/native_spr_writer.cpp).
        _,segments,_=elf_parts(data);lo,hi=0x4dd1f8,0x4dd244
        s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4]);at=s[1]+lo-s[2]
        if hashlib.sha256(data[at:at+hi-lo]).hexdigest()!='6ece2a94abf1b7ee954752b092e51a8b03a303f482db0acf9ff8768a53dcce1e':raise ValueError('USA battle writer kick mismatch')
        overlay_adaptations(name,data)
        # Battle 2D sprites (bozo/native_battle_sprites.cpp): class 174e30's build 4d4770, its
        # texture selection 3cd330, the shared sprite writer 42db50 and the flush in 3cd0c0.
        for lo,hi,expected in ((0x433040,0x433470,'04fb35f2802cf936634c1bf33f37844493fdce443a20775fa8b37f9f16837543'),
                               (0x3d2ae0,0x3d2cc0,'1ed3792b45bb69419b4e8028999ff7989d4769eed59da7f34acd0a5ad6fdbe73'),
                               (0x4f61e0,0x4f6358,'bfce640dddf5ae8cb8dc15a5e1150f8a8a025f4d3cf3bf13483233084d888f46'),
                               (0x4329b0,0x4329f0,'07498fb6f402495dc0152344ea8b61ff95150120b737aa9c2b04de77d34157b7'),
                               (0x433470,0x434110,'7d1bc74a3218f099ace58f4594d1b611c53cb0499eb8f4b56e36a5d0280548cf'),   # polygon writer
                               (0x434110,0x434240,'2cd05ee0e05e1ac00331131f3c29bdb9f2fec2bdf65c2c8d3b4c0b00fc7d243a'),   # + its header 42ec70
                               (0x434240,0x4353b0,'deb1c3445962330030966a2630b58cbc0955bcb7846097fcaddc6037776e1a90'),   # rectangle writer
                               (0x4e33d0,0x4e3480,'20be67a6ee08f62549f9afbb182d673b2ddd74e642a288731171f8a1c1ff514f'),   # column capture state 2
                               (0x4e3c60,0x4e3ef0,'3f52fd576eba830284c286f637c32180407afdd72d295bdf310bc866da0f75f7'),   # column capture 4de910
                               (0x4e3480,0x4e3c60,'2f9a693eea4148388e3cca198068208d8d7b45a9fe1b0604e6cd348aa5d53eaf'),   # column build
                               (0x4e31b0,0x4e3280,'dad98db028e6fa9e774e3fcbfe8c2eae2c491dccefe65bebfd283747d55e1e80')):  # column flush
            s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4]);at=s[1]+lo-s[2]
            if hashlib.sha256(data[at:at+hi-lo]).hexdigest()!=expected:raise ValueError('USA battle sprite source mismatch')
        # Selection pairs outside 3cd330: a palette load (`lui rX,0x130`, `jal 120740`, delay slot `or a1,..`), then the
        # next `jal 120740` whose delay slot ORs the image's TEX0 into a1 (the native side reads the OR's registers).
        sheets=[]
        for seg in (s for s in segments if s[0]==1):
            word=lambda a:int.from_bytes(data[seg[1]+a-seg[2]:seg[1]+a-seg[2]+4],'little')
            for a in range(seg[2]+0x80,seg[2]+seg[4]-0x100,4):
                if word(a)&0xffe0ffff!=0x3c000130 or 0x3d2ae0<=a<0x3d2cc0:continue
                f=next((b for b in range(a,a+0x40,4) if word(b)==0xc04818c),None)
                if f is None or word(f+4)&0xfc00ffff!=0x00002825:continue
                b=next((b for b in range(f+8,f+0x80,4) if word(b)==0xc04818c),None)
                if b is not None and word(b+4)&0xfc00ffff==0x00002825:sheets.append(b+4)
        if len(sheets)!=13 or 0x4f6270 not in sheets or 0x4f7bc4 not in sheets:raise ValueError('USA battle selection pairs mismatch')
        # The copier worker 47f5a0's timer-0 reads (bozo/native_seed.cpp, kind 'c').
        for pc,expected in ((0x484a9c,0x8c220000),(0x484cb4,0x8c230000),(0x484d24,0x8c230000),(0x484fdc,0x8c220000),(0x48529c,0x8c230000),(0x485a94,0x8c220000),(0x485cc8,0x8c220000),(0x485e3c,0x8c230000),(0x486504,0x8c220000)):
            s=next(s for s in segments if s[0]==1 and s[2]<=pc<pc+4<=s[2]+s[4])
            if int.from_bytes(data[s[1]+pc-s[2]:s[1]+pc-s[2]+4],'little')!=expected:raise ValueError('USA battle copier timer site mismatch')
        # Battle window 16ee00's destructor 383660 (its class, then 2e95d0's body inlined).
        s=next(s for s in segments if s[0]==1 and s[2]<=0x388ec0<0x388f08<=s[2]+s[4])
        if [int.from_bytes(data[s[1]+pc-s[2]:s[1]+pc-s[2]+4],'little') for pc in (0x388ec0,0x388efc)]!=[0x27bdffd0,0xc0bbce0]:raise ValueError('USA battle window destructor mismatch')
        # Battle button element 16edd0's destructor 3835e0 (its class, then 2f11c0's body inlined).
        if [int.from_bytes(data[s[1]+pc-s[2]:s[1]+pc-s[2]+4],'little') for pc in (0x388e40,0x388e7c)]!=[0x27bdffd0,0xc0bbce0]:raise ValueError('USA battle button destructor mismatch')
        # Battle text 1748d0's item callback 4c8fb0 commits its sprite cursor at 4c9f78 (sw s1, 0x60(s5)).
        s=next(s for s in segments if s[0]==1 and s[2]<=0x4cf2c8<0x4cf2cc<=s[2]+s[4])
        if int.from_bytes(data[s[1]+0x4cf2c8-s[2]:s[1]+0x4cf2cc-s[2]],'little')!=0xaeb10060:raise ValueError('USA battle text commit mismatch')
        # Battle body 16f5e0's vtable store in its constructor 38cd00 (bozo/native_math.cpp nativeBodyAccelerationDefault).
        s=next(s for s in segments if s[0]==1 and s[2]<=0x3925fc<0x392600<=s[2]+s[4])
        if int.from_bytes(data[s[1]+0x3925fc-s[2]:s[1]+0x392600-s[2]],'little')!=0xae030000:raise ValueError('USA battle body constructor mismatch')
        # Battle panel 171ab0 (bozo/native_ui_windows.cpp): draw 4661a0 (camp panel 460d20's code, its +3b store 4663a4
        # observed) and destructor 460400; battle sprite element 1713b0's destructor 45edb0 (bozo/native_ui_sprites.cpp).
        for lo,hi,expected in ((0x46b630,0x46b840,'264f755799e0161fb3b665b235c71f5fe4c6fefd39dd552791093ff006012c39'),
                               (0x465890,0x465900,'bf5d1a9dad25cebead6c276e2b107d6597a27a7aa4b885476ff4a9f153bf56a4'),
                               (0x464240,0x4642c0,'efeb58795b622277f1df3c9d2386d94770a3eb9389b676d4788acf8567d28a67')):
            s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4]);at=s[1]+lo-s[2]
            if hashlib.sha256(data[at:at+hi-lo]).hexdigest()!=expected:raise ValueError('USA battle panel source mismatch')
        # Battle results: the battle's total EXP, clamped, then `xor v0, a0, a2` encodes it into +42c (3d4138) before its
        # checksum; the results screen shows it and 3d0030 splits it between the party before the level-up check 2f6180
        # (bozo/native_cheats.cpp nativeExpTotalInstruction: the EXP multiplier).
        for pc,word in ((0x3d9804,0x00861026),(0x3d9808,0xae42042c)):
            s=next(s for s in segments if s[0]==1 and s[2]<=pc<pc+4<=s[2]+s[4])
            if int.from_bytes(data[s[1]+pc-s[2]:s[1]+pc-s[2]+4],'little')!=word:raise ValueError('USA battle EXP total mismatch')
        # Drops (bozo/native_cheats.cpp nativeDropInstruction, issue #9): an enemy's drop roll `sltu at, v0, s0` 410cc0 before
        # its `beqz at` 410cc4, and the bonus item's grade test 3e2ec4 `addiu v1, zero, 0x459` before `bne a0, v1` 3e2ec8.
        for pc,word in ((0x4161a8,0x0050082b),(0x4161ac,0x1020001c),(0x3e8594,0x24030459),(0x3e8598,0x1483001f)):
            s=next(s for s in segments if s[0]==1 and s[2]<=pc<pc+4<=s[2]+s[4])
            if int.from_bytes(data[s[1]+pc-s[2]:s[1]+pc-s[2]+4],'little')!=word:raise ValueError('USA battle drop mismatch')
        # Code checks after a victory: bitwise CRC-32 loops' heads (bozo/native_code_check.cpp: a table, up to the next yield).
        for lo,hi,expected in ((0x436e90,0x436f40,'14d679c11d2261fdcb27534cc03ecaadb67ea9a789e922a88a200788e33fae65'),
                               (0x437048,0x4370f8,'316d2229e9f69e9680b9f8856b8cc98bea8be45c49d6602c3edbea510727dfa1'),
                               (0x3b2d20,0x3b2dc0,'1ad07fa1eb2648286f868cfd138178ab301119a2c0fddac21212eb775cf615f7')):
            s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4]);at=s[1]+lo-s[2]
            if hashlib.sha256(data[at:at+hi-lo]).hexdigest()!=expected:raise ValueError('USA code check loop mismatch')
        # A fan translation's battle label instructions (bozo/native_language.cpp fanInstruction, FAN_LABEL_SITES).
        for pc,expected in FAN_LABEL_SITES:
            s=next(s for s in segments if s[0]==1 and s[2]<=pc<pc+4<=s[2]+s[4])
            if int.from_bytes(data[s[1]+pc-s[2]:s[1]+pc-s[2]+4],'little')!=expected:raise ValueError('USA battle label site mismatch')
        # Co-op battle movement (bozo/native_coop.cpp nativeMoveInstruction): the leader's stick step 39b400 (called at 3a7448
        # for the leader only) also runs for each guest's characters, with that guest's stick.
        for pc,expected in COOP_MOVE_SITES:
            s=next(s for s in segments if s[0]==1 and s[2]<=pc<pc+4<=s[2]+s[4])
            if int.from_bytes(data[s[1]+pc-s[2]:s[1]+pc-s[2]+4],'little')!=expected:raise ValueError('USA co-op move site mismatch')
        # A shared battle line's request (bozo/native_language.cpp sharedVoiceInstruction): `sw v1, 0x34(s5)`, its start sector.
        s=next(s for s in segments if s[0]==1 and s[2]<=0x374210<0x374230<=s[2]+s[4])
        if [int.from_bytes(data[s[1]+pc-s[2]:s[1]+pc-s[2]+4],'little') for pc in (0x374210,0x37422c)]!=[0xaea30030,0xaea30034]:raise ValueError('CHS battle voice request mismatch')
        return 'native 0x37422c\n'+''.join(f'native 0x{pc:x}\n' for pc,_ in COOP_MOVE_SITES)+''.join(f'native 0x{pc:x}\n' for pc,_ in FAN_LABEL_SITES)+''.join(f'native 0x{pc:x}\n' for pc in (0x436e90,0x437048,0x3b2d20,0x3d9804,0x4161a8,0x3e8594,0x3925fc,0x4cf2c8,0x388e40,0x388ec0,0x4dd1fc,0x4dd228,0x4dd230,0x4dd238,0x4dd240,0x3d2924,0x3d2960,*sheets,0x3d2c18,0x3d2b78,0x3d2c50,0x4332c8,0x433634,0x4340c8,0x4344d0,0x435360,0x4358a4,0x4d1494,0x389c00,0x4329e0,0x4329e4,0x4328d0,0x432830,0x37c7c8,0x37bcf0,0x37b5e8,0x4c61d0,0x4fcd90,0x4fc620,0x4fcd50,0x4e3c60,0x4e3a68,0x4e3bd8,0x4e3220,0x4e3244,0x4e3248,0x4e3274,0x483248,0x483254,0x3dcadc,0x3dcae0,0x401a8c,0x401a90,0x40219c,0x4021a0,0x40276c,0x402770,0x429e8c,0x429e90,0x42a39c,0x42a3a0,0x484a9c,0x484cb4,0x484d24,0x484fdc,0x48529c,0x485a94,0x485cc8,0x485e3c,0x486504,0x46b834,0x465890,0x464240))
    if name=='mod027':
        # The battle core's timer reads/writes (bozo/native_seed.cpp): seeded entropy, no timer.
        _,segments,_=elf_parts(data)
        for pc,expected in ((0x368c40,0x8c240000),(0x36ce80,0x8c250000),(0x36ceb4,0x8c240000),(0x36d010,0x8c230000),(0x36d0c4,0x8c220000),(0x36d20c,0x8c220000),(0x36d35c,0x8c220000),(0x36d504,0x8c240000),(0x36d774,0x8c230000),(0x36dc6c,0x8c220000),(0x36de1c,0x8c230000),(0x36eb04,0x8c220000),(0x372190,0x468008a0),(0x3721c8,0x3c010037),(0x372170,0xac200000),(0x37234c,0x8c270000),(0x372360,0x8c231800),(0x372390,0x8c260800),(0x3723b8,0x8c241000),(0x372b64,0xac230010),(0x372b6c,0xac200000)):
            s=next(s for s in segments if s[0]==1 and s[2]<=pc<pc+4<=s[2]+s[4])
            if int.from_bytes(data[s[1]+pc-s[2]:s[1]+pc-s[2]+4],'little')!=expected:raise ValueError('USA battle timer site mismatch')
        overlay_adaptations(name,data)
        return ''.join(f'native 0x{pc:x}\n' for pc in (0x370d64,0x370d68,0x370e44,0x368c40,0x36ce80,0x36ceb4,0x36d010,0x36d0c4,0x36d20c,0x36d35c,0x36d504,0x36d774,0x36dc6c,0x36de1c,0x36eb04,0x372170,0x372190,0x3721c8,0x37234c,0x372360,0x372390,0x3723b8,0x372b64,0x372b6c))
    if name=='mod002':
        _,segments,_=elf_parts(data);lo,hi=0x367ae8,0x367b38
        s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4]);at=s[1]+lo-s[2]
        if hashlib.sha256(data[at:at+hi-lo]).hexdigest()!='c0e1dfb8e348ab31d17d32d2ee88269cd6e4b89fd89a9a8c6839804e26823e72':raise ValueError('USA debug-font publication caller mismatch')
        # The title menu feather's x stores (bozo/native_language.cpp featherInstruction: the text disc's place).
        feather=((0x375ba0,0xe4550564),(0x376080,0xe4750564),(0x37648c,0xe595056c))
        for pc,word in feather:
            s=next(s for s in segments if s[0]==1 and s[2]<=pc<pc+4<=s[2]+s[4])
            if int.from_bytes(data[s[1]+pc-s[2]:s[1]+pc-s[2]+4],'little')!=word:raise ValueError('USA title feather store mismatch')
        overlay_adaptations(name,data)
        return 'native 0x367b28\nnative 0x377aa4\nnative 0x377ab0\n'+''.join(f'native 0x{pc:x}\n' for pc,_ in feather)
    if name=='mod164':
        # Battles 0xba / 0xbb (slot 0x532200): 5342e0 calls 533970 on the scratchpad work stack (bozo/native_kernel.cpp
        # nativeWorkStack): `move sp, t0` in the call's delay slot 5342fc, `move sp, s0` back at 534300.
        _,segments,_=elf_parts(data)
        for pc,expected in ((0x5395f0,0x3c087000),(0x5395f4,0x35083ff0),(0x5395f8,0x0c14e31c),(0x5395fc,0x0100e821),(0x539600,0x0200e821)):
            s=next(s for s in segments if s[0]==1 and s[2]<=pc<pc+4<=s[2]+s[4])
            if int.from_bytes(data[s[1]+pc-s[2]:s[1]+pc-s[2]+4],'little')!=expected:raise ValueError('USA mod164 work-stack site mismatch')
        return 'native 0x5395fc\nnative 0x539600\n'
    if name=='mod017':
        # The Settings page's Video and Quit tabs (bozo/native_settings_tabs.cpp): its state machine 495760 (tab list,
        # sub-list, questions), the panel's tab switch 497140, the Game page's build 497670, the values' write 4988b0 and
        # read 498fa0, the panel's set-up 4995b0.
        _,segments,_=elf_parts(data)
        for pc,expected in MOD017_SETTINGS_SITES:
            s=next(s for s in segments if s[0]==1 and s[2]<=pc<pc+4<=s[2]+s[4])
            if int.from_bytes(data[s[1]+pc-s[2]:s[1]+pc-s[2]+4],'little')!=expected:raise ValueError('USA settings page site mismatch')
        # The speaker diagram (element class 16b100, build 49ba80; Environment > Speaker Position): its +3b store is observed
        # (bozo/native_ui_text.cpp, pc 49beb8); the builder is checked whole.
        lo,hi=0x4a5a00,0x4a5e80;s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4]);at=s[1]+lo-s[2]
        if hashlib.sha256(data[at:at+hi-lo]).hexdigest()!=MOD017_SPEAKER_SHA:raise ValueError('USA speaker diagram source mismatch')
        return ''.join(f'native 0x{pc:x}\n' for pc,_ in MOD017_SETTINGS_SITES)+'native 0x4a5e38\n'
    if name!='mod001':return ''
    overlay_adaptations(name,data)
    # Depth blur publication: draw method 1ffe70 at its enqueue call 1ffe84 (delay slot 1ffe88)
    # (with builder method 1ffe00 that selects the published buffer).
    _,segments,_=elf_parts(data);lo,hi=0x1ffd00,0x1ffda4
    s=next(s for s in segments if s[0]==1 and s[2]<=lo<hi<=s[2]+s[4]);at=s[1]+lo-s[2]
    if hashlib.sha256(data[at:at+hi-lo]).hexdigest()!='4a1a098c3eead54aa2f5a0f0949f8299e87fd51633b39d517b121ebe30773160':raise ValueError('USA depth blur publication signature mismatch')
    for pc,expected in COOP_KEEP_SITES:
        s=next(s for s in segments if s[0]==1 and s[2]<=pc<pc+4<=s[2]+s[4])
        if int.from_bytes(data[s[1]+pc-s[2]:s[1]+pc-s[2]+4],'little')!=expected:raise ValueError('USA co-op cull keep site mismatch')
    return ''.join(f'native 0x{pc:x}\n' for pc in (
        *(pc for pc,_ in COOP_KEEP_SITES),
        *LEAFLESS_QUERY_SITES,
        *FULL_SINE_SITES,
        *FULL_COSINE_SITES,
        *EULER_QUATERNION_SITES,
        *POSITIVE_EULER_SITES,
        *DOF_MATRIX_SITES,
        *INVERSE_PIVOT_SITES,
        *OBJECT_UPDATE_POINT_SITES,
        *OBJECT_QUERY_POINT_SITES,
        *OBJECT_LINEAR_SITES,
        *OBJECT_CHANGE_SITES,
        *HERMITE_VECTOR_SITES,
        *SQUAD_SITES,
        *PARTICLE_PUBLICATION_SITES,
        0x219110,
        0x22f060,
        0x247dc0,
        0x247600,0x247990,0x2479c0,0x24759c,0x247a40,0x247d60,0x247d90,
        0x2dbca0,0x2dbd74,0x2dc588,0x2dbc90,0x2dc5c0,
        0x2d9220,0x2ccee0,0x2d1760,0x2da840,0x2d9210,0x2da870,
        # Lens flare build / elements / flash / draw (bozo/native_flare.cpp).
        0x255a60,0x254fd0,0x2548a0,0x253670,0x256308,0x255a50,
        # Occlusion pass close (bozo/native_occlusion.cpp): 220294, reached after the occluder test loop or its skip.
        0x220194,
        0x21d7a0,0x21da30,
        0x23d610,0x29d8b0,   # texture lookups: slots kept for a dropped offscreen target (native_scene.cpp)
        # Chain push initialisation (native_math.cpp nativeChainPushInstruction): 1fd114, after 1fd110's frame allocation.
        0x1fd014,
        # Lost Forest haze enqueue 2e0b90, scene scissor 2b5b50, camera job resubmission 2085c4.
        0x2e0a50,0x2b5a50,0x2084c4,
        0x2059b0,0x206708,0x2059a0,0x206730,
        *range(0x252dc8,0x252e24,4),0x252edc,0x252ee0,0x252ee4,0x252eec,0x252ef0,0x252ef8,
        0x2bef00,0x2bef18,
        0x1ffd88,
        0x29a3dc,
        *SPR_WRITER_SITES,
        0x2370e8,0x2370ec,0x2370f0,0x2370f4,0x2370fc,0x237100,0x237104,0x237108,
        0x23710c,0x237110,0x237114,0x237118,0x237124,0x237160,0x237164,0x237168,0x23716c,
        0x237170,0x237174,0x237178,0x23717c,0x237180,0x237184,0x237188,0x23718c,0x237190,
        0x23719c,0x2371b8,0x2371bc,0x2371c0,0x2371c4,0x2371c8,
        0x21812c,0x237468,0x23746c,0x237474,0x23747c,0x2374a4,
        0x2074bc,0x2074cc,0x30cd44,0x3068d0,0x306a44,0x306a84,0x306b18,
        0x30ecc0,0x30ede0,0x30edec,0x30ee04,0x30ee38,0x30ee78,0x30eeb4,0x30eee8,0x30ef30,0x30ec50,0x30c3f0,
        0x214440,0x2e9500,0x2e95cc,0x2e9a50,0x2e97e0,0x2e9490,0x2e9d50,0x2ea014,0x2ea1f8,0x2eabd0,0x2ead50,0x2eaf3c,0x2eb144,0x2eb1ac,0x2eb1c0,0x2eb1e0,0x2eb200,0x2eb238,
        0x29e0a0,0x2c3b74,0x29cb30,0x29cc7c,0x29ce14,0x29ce30,0x29cb00,0x29e060,
        0x208994,0x29ae80,0x29b1a8,0x29c9f8,0x2204c0,0x220be0,0x29e33c,0x29e344,
        0x220f6c,0x221194,0x221208,0x221440,0x221604,0x221618,0x221648,0x2087f0,
        0x221598,0x22159c,0x21c8dc,0x21c8e0,0x21c8e8,0x21c8ec,0x21c91c,0x21c920,0x21c924,0x21c928,0x2cb350,0x2f35c4,0x2ea860,
        0x2e8f80,0x2e8f98,0x2e73b0,0x2e73e0,0x2e7410,0x2e743c,0x2e7460,0x2f0c90,0x2eea20,0x2e82a4,0x2ec8a4,0x2ec1c8,0x2ec1e0,
        0x2efcf0,0x2efe98,0x2eb260,0x2ea9e8,0x2ea8e0,0x2f2ad0,0x311f50,0x2f0f00,0x2f117c,0x2f1070,0x30957c,0x308b08,0x307048,0x234f88,0x2f0680,0x2f068c,0x2ef630,0x2ef3f0,0x2eb484,0x2eb984,0x2eb9cc,0x2eba18,0x2eba5c,0x2eba68,0x2bbec0,0x2bc0d0,0x2bc0e0,0x2ba570,0x1ef5f8,0x1ef814,0x1f0338,0x1f03a0,0x1ef930,
        0x1f4490,0x1f4840,0x2bd9c0,0x2bd8b0,0x2bd4d8,0x2be2b0,0x2be920,0x239e70,0x239ef0,0x25a930,0x25a940,0x25b9d0,0x25bccc,0x25acbc,0x214288,0x2f2ca0,0x2f2e68,0x2f2c20,0x310340,0x310444,0x3101b0))+'stub 0x2b8fa0\nstub 0x2b9460\nstub 0x1f03c8\nstub 0x1f81c0\n'
