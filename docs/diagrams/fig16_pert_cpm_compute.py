acts1={
'A':('Booklet, log book, approvals',7,[]),
'B':('Literature survey (10 papers)',14,['A']),
'C':('SRS and use cases',7,['A']),
'D':('Diagrams (DFD, UML, ER)',10,['C']),
'E':('Repo, schema, Docker Compose',7,['A']),
'F':('Webhook, queue, workers',10,['E']),
'G':('Normalizer and fingerprint',10,['F']),
'M':('Report chapters 1 to 7',21,['B','C','D']),
'N':('PPT update',10,['D']),
'O':('Paper 1 writing',21,['B']),
'P':('Plagiarism check and final',5,['G','M','N','O']),
}
acts2={
'H':('AI explanation service',10,[]),
'I':('PR bot',7,['H']),
'J':('Incident engine',7,[]),
'K':('Dashboard',21,[]),
'L':('Integration and tests',7,['H','I','J','K']),
}
def cpm(acts):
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
    return ES,EF,LS,LF,slack,succ,T
out=['digraph G{','rankdir=TB;nodesep=0.35;ranksep=0.4;bgcolor=white;compound=true;','node [shape=plain,fontname="Times New Roman",fontsize=12];','edge [fontname="Times New Roman",arrowsize=0.7];']
for tag,acts,lab in (('1',acts1,'Stage I (Semester I)'),('2',acts2,'Stage II (Semester II)')):
    ES,EF,LS,LF,slack,succ,T=cpm(acts)
    print(lab,'duration',T,'critical',[k for k in acts if slack[k]==0])
    for k in acts: print(k,acts[k][1],ES[k],EF[k],LS[k],LF[k],slack[k])
    out.append(f'subgraph cluster{tag}{{label="{lab}: project duration {T} days";fontname="Times New Roman";fontsize=14;style=rounded;color="#64748b";')
    for k,(n,d,p) in acts.items():
        pen='3' if slack[k]==0 else '1'
        out.append(f'{k} [label=<<TABLE BORDER="{pen}" CELLBORDER="1" CELLSPACING="0" CELLPADDING="3"><TR><TD>{ES[k]}</TD><TD>{d}d</TD><TD>{EF[k]}</TD></TR><TR><TD COLSPAN="3"><B>{k}: {n}</B></TD></TR><TR><TD>{LS[k]}</TD><TD>{slack[k]}</TD><TD>{LF[k]}</TD></TR></TABLE>>];')
    out.append(f'S{tag} [shape=circle,label="Start"];E{tag} [shape=doublecircle,label="End"];')
    for k,(n,d,p) in acts.items():
        if not p: out.append(f'S{tag}->{k} [penwidth=3];' if slack[k]==0 else f'S{tag}->{k} [style=dashed];')
        for q in p:
            c=slack[k]==0 and slack[q]==0 and EF[q]==ES[k]
            out.append(f'{q}->{k} [penwidth={3 if c else 1}{"" if c else ",style=dashed"}];')
        if not succ[k]: out.append(f'{k}->E{tag} [penwidth=3];')
    out.append('}')
out.append('E1->S2 [style=dotted,label="  Stage I report submitted; Stage II starts",constraint=true];')
out.append('}')
open('pert.dot','w').write('\n'.join(out))
