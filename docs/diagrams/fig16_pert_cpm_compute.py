acts={
'A':('Booklet, log book, approvals',7,[]),
'B':('Literature survey (10 papers)',14,['A']),
'C':('SRS and use cases',7,['A']),
'D':('Diagrams (DFD, UML, ER)',10,['C']),
'E':('Repo, schema, Docker Compose',7,['A']),
'F':('Webhook, queue, workers',10,['E']),
'G':('Normalizer and fingerprint',10,['F']),
'H':('AI explanation service',10,['G']),
'I':('PR bot',7,['H']),
'J':('Incident engine',7,['G']),
'K':('Dashboard',21,['F']),
'L':('Integration and tests',7,['H','I','J','K']),
'M':('Report chapters 1 to 7',21,['B','C','D']),
'N':('PPT update',10,['D']),
'O':('Paper 1 writing',21,['B']),
'P':('Plagiarism check and final',5,['L','M','N','O']),
}
ES={};EF={}
def fw(k):
    if k in EF: return EF[k]
    s=max([fw(p) for p in acts[k][2]] or [0]); ES[k]=s; EF[k]=s+acts[k][1]; return EF[k]
for k in acts: fw(k)
T=max(EF.values())
succ={k:[j for j in acts if k in acts[j][2]] for k in acts}
LF={};LS={}
def bw(k):
    if k in LS: return LS[k]
    f=min([bw(s) for s in succ[k]] or [T]); LF[k]=f; LS[k]=f-acts[k][1]; return LS[k]
for k in acts: bw(k)
slack={k:LS[k]-ES[k] for k in acts}
crit=[k for k in acts if slack[k]==0]
print('T',T,'critical',crit)
for k in acts: print(k,acts[k][1],ES[k],EF[k],LS[k],LF[k],slack[k])
lines=['digraph G{','rankdir=TB;nodesep=0.35;ranksep=0.45;bgcolor=white;','node [shape=plain,fontname="Times New Roman",fontsize=11];','edge [fontname="Times New Roman",arrowsize=0.7];']
for k,(n,d,p) in acts.items():
    pen='3' if slack[k]==0 else '1'
    lines.append(f'{k} [label=<<TABLE BORDER="{pen}" CELLBORDER="1" CELLSPACING="0" CELLPADDING="3"><TR><TD>{ES[k]}</TD><TD>{d}d</TD><TD>{EF[k]}</TD></TR><TR><TD COLSPAN="3"><B>{k}: {n}</B></TD></TR><TR><TD>{LS[k]}</TD><TD>{slack[k]}</TD><TD>{LF[k]}</TD></TR></TABLE>>];')
lines.append('S [shape=circle,label="Start",fontname="Times New Roman",fontsize=11];E_ [shape=doublecircle,label="End",fontname="Times New Roman",fontsize=11];')
for k,(n,d,p) in acts.items():
    if not p: lines.append(f'S->{k} [penwidth=3];')
    for q in p:
        c=slack[k]==0 and slack[q]==0 and EF[q]==ES[k]
        lines.append(f'{q}->{k} [penwidth={3 if c else 1}{"" if c else ",style=dashed"}];')
    if not succ[k]: lines.append(f'{k}->E_ [penwidth=3];')
lines.append('}')
open('pert.dot','w').write('\n'.join(lines))
