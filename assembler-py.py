#!/usr/bin/env python3
"""Simple assembler — mnemonic to bytecode."""
import sys,re

OPCODES={
    'HLT':(0x00,0),'MOV':(0x01,2),'ADD':(0x03,2),'SUB':(0x04,2),
    'MUL':(0x05,2),'CMP':(0x06,2),'JMP':(0x10,1),'JZ':(0x11,1),
    'JNZ':(0x12,1),'INC':(0x30,1),'DEC':(0x31,1),
}

def parse_reg(s):
    s=s.strip().rstrip(',')
    if s.startswith('R') or s.startswith('r'):return int(s[1:])
    return None

def assemble(source):
    lines=[l.strip() for l in source.strip().split('\n') if l.strip() and not l.strip().startswith(';')]
    # First pass: collect labels
    labels={};addr=0
    for line in lines:
        if ':' in line:
            label,rest=line.split(':',1);labels[label.strip()]=addr
            line=rest.strip()
        if not line:continue
        parts=line.split()
        op=parts[0].upper()
        if op in OPCODES:addr+=1+OPCODES[op][1]
    # Second pass: emit bytes
    code=[];addr=0
    for line in lines:
        if ':' in line:_,line=line.split(':',1);line=line.strip()
        if not line:continue
        parts=line.split(None,1);op=parts[0].upper()
        args=parts[1].split(',') if len(parts)>1 else []
        args=[a.strip() for a in args]
        if op not in OPCODES:raise ValueError(f"Unknown: {op}")
        opcode,nargs=OPCODES[op]
        code.append(opcode)
        for arg in args[:nargs]:
            r=parse_reg(arg)
            if r is not None:code.append(r)
            elif arg in labels:code.append(labels[arg])
            else:code.append(int(arg))
    return code

def main():
    if len(sys.argv)>1 and sys.argv[1]=="--test":
        src="MOV R0, 5\nMOV R1, 3\nADD R0, R1\nHLT"
        code=assemble(src)
        assert code==[0x01,0,5,0x01,1,3,0x03,0,1,0x00]
        # Labels
        src2="MOV R0, 10\nloop: DEC R0\nJNZ loop\nHLT"
        code2=assemble(src2)
        assert 0x12 in code2  # JNZ
        # Find the JNZ target — should point to DEC
        jnz_idx=code2.index(0x12)
        assert code2[jnz_idx+1]==3  # loop label at addr 3
        print("All tests passed!")
    else:
        src="MOV R0, 6\nMOV R1, 7\nMUL R0, R1\nHLT"
        code=assemble(src);print(f"Bytecode: {[hex(b) for b in code]}")
if __name__=="__main__":main()
