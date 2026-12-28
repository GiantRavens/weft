"""text_diff.py BOOK [--work W]: the pinned file of the Latin against the scan texts of printed editions (sources_extra in the manifest, ids ending
in -scan whose name is not a translation's). Prints, for the file: its lines, odd attributes, numbering and tags; then, for each scan, W rows (the
words differ) and, for the edition itself, P rows (a stop or a capital differs), with the line. The scan text is read by a machine: every row is a
place to look at on the page image, and what the page has goes under edition.corrections."""
import difflib
from llib import *
import xml.etree.ElementTree as ET
WK,B,_=args(); MAN=manifest(WK); SC=[x for x in MAN["sources_extra"] if x["id"].endswith("-scan") and x["id"].split("-")[0] not in {t["id"] for t in MAN["translations"]} and not re.search("[Tt]ranslated", x["name"])]
T="{http://www.tei-c.org/ns/1.0}"
r=ET.parse(wdir(WK)/MAN["edition"]["file"]).getroot(); L={}
for d in r.iter(T+"div"):
    if d.get("subtype")=="book" and d.get("n")==str(B) and d.get("type")=="textpart":
        for l in d.iter(T+"l"): L[l.get("n")]=(" ".join("".join(l.itertext()).split()),l.attrib)
        X=ET.tostring(d,encoding="unicode")
print(len(L),"lines; odd attributes:",[(n,a) for n,(t,a) in L.items() if set(a)-{"n","rend"}])
nums=[int(re.sub(r"\D","",n)) for n in L]; print("numbering:",[(a,b) for a,b in zip(nums,nums[1:]) if b!=a+1], "tags:",sorted(set(re.findall(r"<(?:ns\d:)?(\w+)",X))))
norm=lambda w:re.sub(r"[^a-z]","",w.lower().replace("æ","ae").replace("œ","oe")).replace("v","u").replace("j","i")
pu=lambda w:re.sub(r"[^,;:.!?]","",w)
W=[(n,w) for n,(t,a) in L.items() for w in t.split() if norm(w)]
def words(raw): return [w for w in re.sub(r"\s+([;:!?.,])",r"\1",re.sub(r"-\s*\n\s*(?=[a-z])","",re.sub(r" +"," ",raw))).split() if norm(w)]
first=[norm(w) for _,w in W[:4]]; last=[norm(w) for _,w in W[-4:]]
for num,x in enumerate(SC):                       # the first scan is the edition the file was made from
    name=x["id"]; P=words((wdir(WK)/x["file"]).read_text(errors="ignore")); b=[norm(w) for w in P]
    at=lambda k,frm:next((i for i in range(frm,len(b)) if b[i:i+3]==k),None); a0=[norm(w) for _,w in W]
    s=next(at(a0[j:j+3],0)-j for j in range(40) if at(a0[j:j+3],0) is not None); n=len(a0); e=next(at(a0[n-j-3:n-j],s+n-300)+j+3 for j in range(60) if at(a0[n-j-3:n-j],s+n-300) is not None)
    P,b=P[s:e],b[s:e]; a=[norm(w) for _,w in W]; print("=====",name,len(a),len(b))
    for op,i,j,k,l in difflib.SequenceMatcher(None,a,b,autojunk=False).get_opcodes():
        if op=="equal" or op=="replace" and j-i==l-k:
            if num==0:
                for x in range(j-i):
                    if pu(W[i+x][1])!=pu(P[k+x]) or re.sub(r"\W","",W[i+x][1])[:1].isupper()!=re.sub(r"\W","",P[k+x])[:1].isupper(): print("P",W[i+x][0],W[i+x][1],"|",P[k+x],"||",L[W[i+x][0]][0])
        if op=="equal": continue
        A=" ".join(w for _,w in W[i:j]); Bb=" ".join(P[k:l])
        if op=="insert" and len(Bb)<4: continue
        print("W",W[min(i,len(W)-1)][0],"|",A,"|",Bb[:100])
