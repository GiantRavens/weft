"""Greek vowels the page sounds short where the verse needs them long. Read only.
Usage, from the repo: uv run python tools/homer/meter_sound.py <work> [<work> ...]
Lines up the syllables of each hexameter's sound line with its meter. A finding is an open syllable inside a word, with a short
vowel and at most one consonant after it, in a long place. Lines whose syllable count differs from the meter (synizesis) are skipped.
Rule on each lemma: a length the lexicon gives belongs in pipeline/weft/data/grc_quantities_lemma.yaml or the work's own table;
a vowel lengthened only for the verse (metrical lengthening) stays as it is. `short` counts the same syllable in short places."""
import yaml,glob,re,sys,collections,unicodedata
L=getattr(yaml,"CSafeLoader",yaml.SafeLoader)
V="aeiouyɛɔɑæøœəɪʊ"
def syl(ipa): return [s for s in re.split(r"[.\s‿]",ipa.replace("ˈ",".").strip(".")) if s]
def nf(s): return "".join(c for c in unicodedata.normalize("NFD",s) if not unicodedata.combining(c) or c=="̯")
rows=collections.defaultdict(lambda:[[],[]]); lines=skip=0
for w in sys.argv[1:]:
    c={}
    for f in sorted(glob.glob(f"texts/{w}/curated/*.yaml")):
        y=yaml.load(open(f),L)
        for b in (y if isinstance(y,list) else [y]):
            for k,v in ((b or {}).get("set") or {}).items():
                if isinstance(v,dict): c.setdefault(k,{}).update(v)
    for f in sorted(glob.glob(f"texts/{w}/gen/*.yaml")):
        if ".run." in f: continue
        d=yaml.load(open(f),L)
        for l in (d if isinstance(d,list) else (d or {}).get("lines") or []):
            m=(c.get(l["id"],{}).get("metre") or l.get("metre") or "")
            pos=[x for x in m if x in "—◡×"]
            if len(pos)<12 or not l.get("tokens"): continue
            sy=[]
            for t in l["tokens"]:
                so=c.get(t["id"],{}).get("sound") or t.get("sound") or {}
                if not so: continue
                ip=nf(so[next(iter(so))].get("ipa",""))
                ss=[s for s in syl(ip)]
                vs=[s for s in ss if any(ch in V for ch in s)]
                for i,s in enumerate(vs): sy.append((t,i,len(vs),s))
            lines+=1
            if len(sy)!=len(pos): skip+=1; continue
            for i,(t,k,n,s) in enumerate(sy[:-1]):
                if k==n-1: continue
                nx=sy[i+1][3]; on=re.match(rf"[^{V}]*",nx).group(0).replace("ʰ","")
                if not re.search(rf"(?<![{V}ː])[{V}]$",s) or len(on)>1: continue
                le=c.get(t["id"],{}).get("lemma") or t.get("lemma") or ""
                rows[(le,re.sub(rf"^[^{V}]*","",s),k if False else s)][0 if pos[i]=="—" else 1].append((t["id"],t["surface"].strip(",.·;:")))
print("lines",lines,"skipped",skip)
for (le,_,s),(a,b) in sorted(rows.items(),key=lambda r:-len(r[1][0])):
    if a: print(f"{le}\t{s}\tlong {len(a)}\tshort {len(b)}\t"+" ".join(f"{x[0]}:{x[1]}" for x in a[:5]))
