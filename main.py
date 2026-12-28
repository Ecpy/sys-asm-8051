# encoding: utf-8
"""
#Designer: "guangsong.M.liya"
#Email: yllmf165@qq.com
#Copyright (c) 2027 guangsong.M.liya All rights reserved.
#MIT
"""
import sys

# ---------- 静态数据表 ----------
# 

MN = {'nop': 0, 'ajmp': 1, 'ljmp': 2, 'rr': 3, 'inc': 4, 'jbc': 5, 'acall': 6, 'lcall': 7, 'rrc': 8, 'dec': 9, 'jb': 10, 'ret': 11, 'rl': 12, 'add': 13, 'jnb': 14, 'reti': 15, 'rlc': 16, 'addc': 17, 'jc': 18, 'orl': 19, 'jnc': 20, 'anl': 21, 'jz': 22, 'xrl': 23, 'jnz': 24, 'jmp': 25, 'mov': 26, 'sjmp': 27, 'movc': 28, 'div': 29, 'subb': 30, 'mul': 31, 'cpl': 32, 'cjne': 33, 'push': 34, 'clr': 35, 'swap': 36, 'xch': 37, 'pop': 38, 'setb': 39, 'da': 40, 'djnz': 41, 'xchd': 42, 'movx': 43, '': 44, 'org': 45, 'db': 46}
# 操作数编号 0=a 1=@r0 2=@r1 3..10=r0..r7 11=c 12=@a+dptr 13=ab 14=@a+pc 15=dptr 16=@dptr 17=none 18=addr11 19=addr16 20=offset 21=bit 22=direct 23=immed 24=label 25=invalid
OPN = "a @r0 @r1 r0 r1 r2 r3 r4 r5 r6 r7 c @a+dptr ab @a+pc dptr @dptr".split() + [""]
N, A11, A16, OFS, BIT, DIR, IMM, LBL, BAD = 17, 18, 19, 20, 21, 22, 23, 24, 25 # 无操作数, 11位地址, 16位地址, 8位偏移, 位移, 直接寻址, 立即数, 标签, 非法
DP = 15

def get_mn(key): 
    "助记符编号 0..43=8051指令, 44=空, 45=org, 46=db, 47=非法"
    return MN.get(key, 47)

# 指令表: (助记符, op1, op2, op3),下标即 opcode
T = (
        (0,17,17,17),
        (1,18,17,17),
        (2,19,17,17),
        (3,0,17,17),  # 00-03
        (4,0,17,17),
        (4,22,17,17),
        (4,1,17,17),
        (4,2,17,17),    # 04-07
        (4,3,17,17),
        (4,4,17,17),
        (4,5,17,17),
        (4,6,17,17),     # 08-0B
        (4,7,17,17),
        (4,8,17,17),
        (4,9,17,17),
        (4,10,17,17),    # 0C-0F
        (5,21,20,17),
        (6,18,17,17),
        (7,19,17,17),
        (8,0,17,17),  # 10-13
        (9,0,17,17),
        (9,22,17,17),
        (9,1,17,17),
        (9,2,17,17),    # 14-17
        (9,3,17,17),
        (9,4,17,17),
        (9,5,17,17),
        (9,6,17,17),     # 18-1B
        (9,7,17,17),
        (9,8,17,17),
        (9,9,17,17),
        (9,10,17,17),    # 1C-1F
        (10,21,20,17),
        (1,18,17,17),
        (11,17,17,17),
        (12,0,17,17),# 20-23
        (13,0,23,17),
        (13,0,22,17),
        (13,0,1,17),
        (13,0,2,17),   # 24-27
        (13,0,3,17),
        (13,0,4,17),
        (13,0,5,17),
        (13,0,6,17),     # 28-2B
        (13,0,7,17),
        (13,0,8,17),
        (13,0,9,17),
        (13,0,10,17),    # 2C-2F
        (14,21,20,17),
        (6,18,17,17),
        (15,17,17,17),
        (16,0,17,17),# 30-33
        (17,0,23,17),
        (17,0,22,17),
        (17,0,1,17),
        (17,0,2,17),   # 34-37
        (17,0,3,17),
        (17,0,4,17),
        (17,0,5,17),
        (17,0,6,17),     # 38-3B
        (17,0,7,17),
        (17,0,8,17),
        (17,0,9,17),
        (17,0,10,17),    # 3C-3F
        (18,20,17,17),
        (1,18,17,17),
        (19,22,0,17),
        (19,22,23,17),# 40-43
        (19,0,23,17),
        (19,0,22,17),
        (19,0,1,17),
        (19,0,2,17),   # 44-47
        (19,0,3,17),
        (19,0,4,17),
        (19,0,5,17),
        (19,0,6,17),     # 48-4B
        (19,0,7,17),
        (19,0,8,17),
        (19,0,9,17),
        (19,0,10,17),    # 4C-4F
        (20,20,17,17),
        (6,18,17,17),
        (21,22,0,17),
        (21,22,23,17),# 50-53
        (21,0,23,17),
        (21,0,22,17),
        (21,0,1,17),
        (21,0,2,17),   # 54-57
        (21,0,3,17),
        (21,0,4,17),
        (21,0,5,17),
        (21,0,6,17),     # 58-5B
        (21,0,7,17),
        (21,0,8,17),
        (21,0,9,17),
        (21,0,10,17),    # 5C-5F
        (22,20,17,17),
        (1,18,17,17),
        (23,22,0,17),
        (23,22,23,17),# 60-63
        (23,0,23,17),
        (23,0,22,17),
        (23,0,1,17),
        (23,0,2,17),   # 64-67
        (23,0,3,17),
        (23,0,4,17),
        (23,0,5,17),
        (23,0,6,17),     # 68-6B
        (23,0,7,17),
        (23,0,8,17),
        (23,0,9,17),
        (23,0,10,17),    # 6C-6F
        (24,20,17,17),
        (6,18,17,17),
        (19,11,21,17),
        (25,12,17,17),#70-73
        (26,0,23,17),
        (26,22,23,17),
        (26,1,23,17),
        (26,2,23,17),# 74-77
        (26,3,23,17),
        (26,4,23,17),
        (26,5,23,17),
        (26,6,23,17), # 78-7B
        (26,7,23,17),
        (26,8,23,17),
        (26,9,23,17),
        (26,10,23,17),# 7C-7F
        (27,20,17,17),
        (1,18,17,17),
        (21,11,21,17),
        (28,0,14,17),# 80-83
        (29,13,17,17),
        (26,22,22,17),
        (26,22,1,17),
        (26,22,2,17),# 84-87
        (26,22,3,17),
        (26,22,4,17),
        (26,22,5,17),
        (26,22,6,17), # 88-8B
        (26,22,7,17),
        (26,22,8,17),
        (26,22,9,17),
        (26,22,10,17),# 8C-8F
        (26,15,23,17),
        (6,18,17,17),
        (26,21,11,17),
        (28,0,12,17),# 90-93
        (30,0,23,17),
        (30,0,22,17),
        (30,0,1,17),
        (30,0,2,17),   # 94-97
        (30,0,3,17),
        (30,0,4,17),
        (30,0,5,17),
        (30,0,6,17),     # 98-9B
        (30,0,7,17),
        (30,0,8,17),
        (30,0,9,17),
        (30,0,10,17),    # 9C-9F
        (19,11,21,17),
        (1,18,17,17),
        (26,11,21,17),
        (4,15,17,17),# A0-A3
        (31,13,17,17),
        (44,17,17,17),
        (26,1,22,17),
        (26,2,22,17),# A4-A7
        (26,3,22,17),
        (26,4,22,17),
        (26,5,22,17),
        (26,6,22,17), # A8-AB
        (26,7,22,17),
        (26,8,22,17),
        (26,9,22,17),
        (26,10,22,17),# AC-AF
        (21,11,21,17),
        (6,18,17,17),
        (32,21,17,17),
        (32,11,17,17),# B0-B3
        (33,0,23,20),
        (33,0,22,20),
        (33,1,23,20),
        (33,2,23,20), # B4-B7
        (33,3,23,20),
        (33,4,23,20),
        (33,5,23,20),
        (33,6,23,20), # B8-BB
        (33,7,23,20),
        (33,8,23,20),
        (33,9,23,20),
        (33,10,23,20),# BC-BF
        (34,22,17,17),
        (1,18,17,17),
        (35,21,17,17),
        (35,11,17,17),# C0-C3
        (36,0,17,17),
        (37,0,22,17),
        (37,0,1,17),
        (37,0,2,17),   # C4-C7
        (37,0,3,17),
        (37,0,4,17),
        (37,0,5,17),
        (37,0,6,17),     # C8-CB
        (37,0,7,17),
        (37,0,8,17),
        (37,0,9,17),
        (37,0,10,17),    # CC-CF
        (38,22,17,17),
        (6,18,17,17),
        (39,21,17,17),
        (39,11,17,17),# D0-D3
        (40,0,17,17),
        (41,22,20,17),
        (42,0,1,17),
        (42,0,2,17),  # D4-D7
        (41,3,20,17),
        (41,4,20,17),
        (41,5,20,17),
        (41,6,20,17), # D8-DB
        (41,7,20,17),
        (41,8,20,17),
        (41,9,20,17),
        (41,10,20,17),# DC-DF
        (43,0,16,17),
        (1,18,17,17),
        (43,0,1,17),
        (43,0,2,17),   # E0-E3
        (35,0,17,17),
        (26,0,22,17),
        (26,0,1,17),
        (26,0,2,17),   # E4-E7
        (26,0,3,17),
        (26,0,4,17),
        (26,0,5,17),
        (26,0,6,17),     # E8-EB
        (26,0,7,17),
        (26,0,8,17),
        (26,0,9,17),
        (26,0,10,17),    # EC-EF
        (43,16,0,17),
        (6,18,17,17),
        (43,1,0,17),
        (43,2,0,17),   # F0-F3
        (32,0,17,17),
        (26,22,0,17),
        (26,1,0,17),
        (26,2,0,17),   # F4-F7
        (26,3,0,17),
        (26,4,0,17),
        (26,5,0,17),
        (26,6,0,17),     # F8-FB
        (26,7,0,17),
        (26,8,0,17),
        (26,9,0,17),
        (26,10,0,17),    # FC-FF
)
assert len(T) == 256

# BA = Bit Addressable：可位寻址的 SFR(字节地址能被 8 整除)
# 既可按字节访问(mov a, p1),也支持 sfr.bit 写法(setb p1.1)
BA = [
    ("acc",  0xe0),   # 累加器 A
    ("psw",  0xd0),   # 程序状态字(含 cy/ac/ov/p 等标志位)
    ("p0",   0x80),   # P0 口
    ("p1",   0x90),   # P1 口
    ("p2",   0xa0),   # P2 口
    ("p3",   0xb0),   # P3 口
    ("ie",   0xa8),   # 中断允许寄存器
    ("ip",   0xb8),   # 中断优先级寄存器
    ("tcon", 0x88),   # 定时器/计数器控制寄存器
    ("scon", 0x98),   # 串行口控制寄存器
    ("sbuf", 0x99),   # 串行口数据缓冲寄存器
]

# NB = Non-Bit addressable：不可位寻址的 SFR,只能按字节整体访问
NB = [
    ("sp",   0x81),   # 堆栈指针
    ("dpl",  0x82),   # 数据指针 DPTR 低字节
    ("dph",  0x83),   # 数据指针 DPTR 高字节
    ("tl0",  0x8a),   # 定时器 0 计数初值低字节
    ("tl1",  0x8b),   # 定时器 1 计数初值低字节
    ("th0",  0x8c),   # 定时器 0 计数初值高字节
    ("th1",  0x8d),   # 定时器 1 计数初值高字节
    ("pcon", 0x87),   # 电源控制寄存器(含波特率加倍位 SMOD)
    ("tmod", 0x89),   # 定时器/计数器工作方式寄存器
    ("b",    0xf0),   # B 寄存器(乘除法用,也可作通用寄存器)
]

# sfr_bit
SB = [
    # ---- PSW 程序状态字(字节地址 0xD0)中的 7 个位 ----
    ("p",   0xd0),   # 奇偶标志：A 中 1 的个数为奇数时置 1
    ("ov",  0xd2),   # 溢出标志：有符号数运算溢出时置 1
    ("rs0", 0xd3),   # 寄存器组选择位 0
    ("rs1", 0xd4),   # 寄存器组选择位 1(RS1/RS0 组合选择 4 组 R0~R7)
    ("f0",  0xd5),   # 用户自定义标志 0
    ("ac",  0xd6),   # 辅助进位标志：低 4 位向高 4 位进位时置 1
    ("cy",  0xd7),   # 进位标志：最高位进位/借位,也是位操作的累加器

    # ---- TCON 定时器控制寄存器(字节地址 0x88)中的 8 个位 ----
    ("it0", 0x88),   # 外部中断 0 触发方式：0=电平触发, 1=下降沿触发
    ("ie0", 0x89),   # 外部中断 0 请求标志
    ("it1", 0x8a),   # 外部中断 1 触发方式
    ("ie1", 0x8b),   # 外部中断 1 请求标志
    ("tr0", 0x8c),   # 定时器 0 运行控制位(1=启动)
    ("tf0", 0x8d),   # 定时器 0 溢出标志
    ("tr1", 0x8e),   # 定时器 1 运行控制位
    ("tf1", 0x8f),   # 定时器 1 溢出标志

    # ---- SCON 串行口控制寄存器(字节地址 0x98)中的 8 个位 ----
    ("ri",  0x98),   # 串行接收中断标志
    ("ti",  0x99),   # 串行发送中断标志
    ("rb8", 0x9a),   # 接收数据的第 9 位(方式 2/3)
    ("tb8", 0x9b),   # 发送数据的第 9 位(方式 2/3)
    ("ren", 0x9c),   # 接收允许位(1=允许接收)
    ("sm2", 0x9d),   # 多机通信控制位
    ("sm1", 0x9e),   # 串行口工作方式选择位 1
    ("sm0", 0x9f),   # 串行口工作方式选择位 0(SM0/SM1 组合选择 4 种方式)

    # ---- IE 中断允许寄存器(字节地址 0xA8)中的 6 个位 ----
    ("ex0", 0xa8),   # 外部中断 0 允许位
    ("et0", 0xa9),   # 定时器 0 中断允许位
    ("ex1", 0xaa),   # 外部中断 1 允许位
    ("et1", 0xab),   # 定时器 1 中断允许位
    ("es",  0xac),   # 串行口中断允许位
    ("ea",  0xaf),   # 总中断允许位(1=开中断)

    # ---- IP 中断优先级寄存器(字节地址 0xB8)中的 5 个位 ----
    ("px0", 0xb8),   # 外部中断 0 优先级
    ("pt0", 0xb9),   # 定时器 0 中断优先级
    ("px1", 0xba),   # 外部中断 1 优先级
    ("pt1", 0xbb),   # 定时器 1 中断优先级
    ("ps",  0xbc),   # 串行口中断优先级
]

FIXED = {name: i for i, name in enumerate(OPN)}
SFR = {}
for name, val in BA + NB:              # 用 val 避免覆盖全局 addr(地址计数器)
    SFR[name] = (DIR, val)
for name, val in SB:
    SFR[name] = (BIT, val)
for name, val in BA:                   # 展开 p1.0 ~ sbuf.7 等
    for b in range(8):
        SFR[f"{name}.{b}"] = (BIT, val + b)

# ---------- 无状态工具函数 ----------
def check_label(s):
    "规则: 字母开头,后接字母、数字或下划线"
    return bool(s) and (s[0].isalpha() or s[0] == "_") and all(c.isalnum() or c == "_" for c in s[1:])

def str_cmp(wl, ws, end):
    i = 0
    while i < len(wl) and wl[i] != end:
        if i >= len(ws) or wl[i] != ws[i]: return False
        i += 1
    return True

def to_int(s):
    """十进制 / 0x,h 十六进制 / b 二进制 / 'a' ASCII / 负数."""
    e = len(s) - 1
    if e < 0: return None
    if e == 2 and s[0] == s[2] == "'": return ord(s[1])
    base = 10; st = 0
    if s[e] == "h": base = 16; e -= 1
    elif s[0] == "0" and len(s) > 1 and s[1] == "x": base = 16; st = 2
    elif s[e] == "b": base = 2; e -= 1
    val = 0; j = 1
    for i in range(e, st - 1, -1):
        c = s[i]
        if c == "-": return 256 - val if i == st and val < 256 else None
        if c == "+": return val if i == st else None
        d = ord(c) - 48
        if base == 16 and "a" <= c <= "f": d = ord(c) - 87
        elif d < 0 or d > 9 or (base == 2 and d > 1): return None
        val += d * j; j *= base
    return val

def operand(s):
    """返回 (类型, 数值).识别顺序: 固定操作数 -> #立即数 -> SFR -> 标签 -> 数值."""
    if s in FIXED: return (FIXED[s], -1)
    imm = s.startswith("#")
    key = s[1:] if imm else s
    if key in SFR:
        t, v = SFR[key]
        return (IMM if imm else t, v)
    if check_label(s): return (LBL, 0)   # 注意用原始 s,避免 #abc 被误判成标签
    v = to_int(key)
    if v is not None: return (IMM if imm else DIR, v)
    return (BAD, 0)

def getop(mn, ops):
    """查 256 项表,返回 opcode；未匹配返回 0xA5."""
    for i in range(256):
        m, o0, o1, o2 = T[i]
        if m != mn: continue
        ok = True
        for j, want in enumerate((o0, o1, o2)):
            q = ops[j][0]
            if q == LBL and A11 <= want <= OFS: continue   # 标签可代替地址类槽位
            if q == DIR and want in (A11, A16, OFS): continue
            if q != want: ok = False; break
        if ok: return i
    return 0xa5

def set11(opcode, lo, val, ca):
    """11 位地址: 同页返回 (opcode,低字节),否则 None."""
    if ca >> 11 != val >> 11: return None
    return (((val >> 8) << 5) + opcode) & 0xff, val % 256

# ---------- 汇编器类 ----------
class Assembler:
    """封装一次汇编过程的全部状态和行为."""

    def __init__(self):
        self.hexbuf = bytearray(128)
        self.addr = 0
        self.labels = []
        self.subs = []
        self.orgs = [[0, 0, 0]]
        self.errors = 0

    def err(self, msg, item=""):
        print("error:", msg, ("'" + item + "'") if item else "")
        self.errors += 1

    def ensure(self, n):
        """按需倍增字节缓冲."""
        if n >= len(self.hexbuf):
            size = len(self.hexbuf) * 2
            while size <= n:
                size *= 2
            self.hexbuf.extend(bytearray(size - len(self.hexbuf)))

    def push_label(self, name, a):
        if not check_label(name):
            self.err("Invalid label name", name)
            return
        for item in self.labels:
            if item[0] == name:
                if item[1] != 0xffff:
                    self.err("Label redeclared", name)
                item[1] = a
                return
        self.labels.append([name, a])

    def search_label(self, name):
        for i, item in enumerate(self.labels):
            if item[0] == name:
                return i
        self.labels.append([name, 0xffff])
        return len(self.labels) - 1

    def parse_line(self, line, a):
        """拆成 (助记符, [3个操作数])；操作数过多返回 None."""
        mn = ""
        ops = ["", "", ""]
        oc = 0
        part = 0
        space = False
        quote = False
        i = 0
        n = len(line)
        while True:
            c = line[i] if i < n else "\n"
            i += 1
            if c == ";":                       # 注释跳到行尾
                while i < n and line[i] != "\n":
                    i += 1
                c = line[i] if i < n else "\n"
                i += 1
            if c == "\n":
                break
            if c in " \t":
                space = True
                continue
            if part < 2:
                if c == ":" and part == 0:
                    self.push_label(mn, a)
                    mn = ""
                    part = 1
                    continue
                if space and mn:
                    part = 2
                else:
                    mn += c.lower()
            if part == 2:
                if c == ",":
                    if oc > 1:
                        self.err("Too many operands")
                        return None
                    oc += 1
                    continue
                if c == "'":
                    quote = not quote
                ops[oc] += c if quote else c.lower()
            space = False
        return mn, ops

    def cur_addr(self):
        return self.orgs[-1][0] + (self.addr - self.orgs[-1][1])

    def assemble(self, mn_s, ops_s):
        self.ensure(self.addr + 8)
        er = 0
        j = 0
        k = -1
        data = [-1, -1]
        mn = get_mn(mn_s)
        parsed = []
        for i in range(3):
            o = operand(ops_s[i])
            parsed.append(o)
            if o[0] == BAD:
                er += 1
                self.err("Invalid operand", ops_s[i])
            if o[1] > -1:
                if o[0] == LBL:
                    k = i
                data[j] = o[1]
                j += 1
        if er or mn == 44 or mn == 47:
            return

        if mn == 45:                          # ORG
            if parsed[0][0] == DIR and parsed[1][0] == N and parsed[2][0] == N:
                self.orgs[-1][2] = self.addr - 1 if self.addr > 0 else 0
                self.orgs.append([parsed[0][1], self.addr, 0])
            else:
                self.err("org requires a valid address")
            return
        if mn == 46:                          # DB
            if parsed[0][0] == DIR and parsed[1][0] == N and parsed[2][0] == N:
                self.hexbuf[self.addr] = parsed[0][1] & 0xff
                self.addr += 1
            else:
                self.err("db requires valid data")
            return

        op = getop(mn, parsed)
        if op == 0xa5:
            self.err("Invalid instruction")
            return
        self.hexbuf[self.addr] = op
        self.addr += 1
        if op == 0x85:
            data[0], data[1] = data[1], data[0]   # mov direct,direct

        if data[0] > -1:
            if parsed[0][0] == DP:            # DPTR 占 2 字节
                self.hexbuf[self.addr] = (data[0] >> 8) & 0xff
                self.addr += 1
                self.hexbuf[self.addr] = data[0] & 0xff
                self.addr += 1
                if data[0] > 0xffff:
                    self.err("Value cannot be larger than 65535")
            else:
                self.hexbuf[self.addr] = data[0] & 0xff
                self.addr += 1
                if mn in (6, 1) and k < 0:    # ACALL/AJMP 数字目标
                    r = set11(
                        self.hexbuf[self.addr - 2],
                        self.hexbuf[self.addr],
                        data[0],
                        self.cur_addr(),
                    )
                    if r is None:
                        self.err("Address not in the same page")
                    else:
                        self.hexbuf[self.addr - 2], self.hexbuf[self.addr] = r
                elif data[0] > 0xff:
                    self.err("Value cannot be larger than 255")
        if data[1] > -1:
            self.hexbuf[self.addr] = data[1] & 0xff
            self.addr += 1
            if data[1] > 0xff:
                self.err("Value cannot be larger than 255")

        if k > -1:                            # 标签引用: 登记回填
            lid = self.search_label(ops_s[k])
            slot = T[op][1 + k]
            mode = 1 if slot == OFS else (2 if slot == A16 else (3 if slot == A11 else 0))
            self.subs.append([(mode << 14) | lid, self.addr - 1, self.cur_addr() - 1])
            if slot == A16:
                self.addr += 1

    def substitute(self):
        """把占位字节替换为标签真实值."""
        for mid, hx, ia in self.subs:
            mode = mid >> 14
            lid = mid & 0x3fff
            name, la = self.labels[lid]
            if la == 0xffff:
                self.err("Label not defined", name)
            if mode == 1:
                ofs = la - ia
                if ofs > 127 or ofs < -128:
                    self.err("Label offset out of range", name)
                self.hexbuf[hx] = (255 + ofs if ofs < 0 else ofs - 1) & 0xff
            elif mode == 2:
                self.hexbuf[hx] = (la >> 8) & 0xff
                self.hexbuf[hx + 1] = la & 0xff
            elif mode == 3:
                r = set11(self.hexbuf[hx - 1], self.hexbuf[hx], la, ia)
                if r is None:
                    self.err("Label is not in the same page for ACALL", name)
                else:
                    self.hexbuf[hx - 1], self.hexbuf[hx] = r

    def pack(self, fn):
        """输出 Intel HEX(每记录 16 字节,CRLF 换行)."""
        lines = []
        for oa, st, en in self.orgs:
            if st == en:
                continue
            cnt = 0
            ad = oa
            data = []
            cs = 0
            i = st
            while i <= en:
                cs += self.hexbuf[i]
                data.append(self.hexbuf[i])
                i += 1
                cnt += 1
                if cnt == 16 or i == en + 1:
                    cs += cnt + (ad >> 8) + (ad & 0xff)
                    cs = (~cs + 1) & 0xff
                    lines.append(":%02X%04X00%s%02X" % (cnt, ad, "".join("%02X" % b for b in data), cs))
                    ad += cnt
                    cnt = 0
                    cs = 0
                    data = []
        lines.append(":00000001FF")
        with open(fn, "w", newline="") as f:
            f.write("\r\n".join(lines))

    def assemble_file(self, path):
        try:
            f = open(path, "r", encoding="utf-8")
        except OSError:
            print("error: file '%s' not found" % path)
            return False
        with f:
            for line in f:
                result = self.parse_line(line, self.cur_addr())
                if result:
                    self.assemble(*result)
        return True

    def finish(self, output):
        self.orgs[-1][2] = self.addr - 1
        self.substitute()
        if self.errors == 0:
            self.pack(output)
        return self.errors == 0

    @classmethod
    def from_args(cls, argv):
        fi = None
        fo = "a.hex"
        mode = "i"
        gi = go = False
        for arg in argv:
            if arg.startswith("-"):
                o = arg[1] if len(arg) > 1 else ""
                if o == "h":
                    print("usage: main2.py input.asm [-o output.hex]")
                    return None, None, 1
                if o == "v":
                    print("simple-asm51: version 0.2.10")
                    return None, None, 1
                if o == "o":
                    mode = "o"
                elif o == "d":
                    pass
                else:
                    print("error: invalid option -" + o)
                    return None, None, 0
            else:
                if mode == "i":
                    if gi:
                        print("error: multiple input files")
                        return None, None, 0
                    fi = arg
                    gi = True
                else:
                    if go:
                        print("error: multiple output files")
                        return None, None, 0
                    fo = arg
                    go = True
                    mode = "i"
        if not gi:
            print("error: no input file")
            return None, None, 0
        return fi, fo, 0

    @classmethod
    def run(cls, argv):
        fi, fo, code = cls.from_args(argv)
        if fi is None:
            return code
        asm = cls()
        if not asm.assemble_file(fi):
            return 0
        asm.finish(fo)
        return 0

# ---------- 主流程 ----------
def main():
    return Assembler.run(sys.argv[1:])

if __name__ == "__main__":
    sys.exit(main())
