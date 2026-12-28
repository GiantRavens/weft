"""Latin endings whose vowel length follows from case and number, and the passive infinitive, checked against the classical sound line. Read only.
Usage, from the repo: uv run python tools/latin-epic/endings.py <work> [<work> ...]
A finding is a wrong length, a wrong tag, or a word outside the rule: a Greek accusative in -ăs (Troas, hyadas), a satis that is
the adverb, or an ending the verse runs into one syllable (aureis). Rule on each one."""
import yaml,glob,sys,re,collections
L=getattr(yaml,"CSafeLoader",yaml.SafeLoader)
V="aeiouyɪɛʊɔʏ"
def corrected(w):
    c={}
    for f in sorted(glob.glob(f"texts/{w}/curated/*.yaml")):
        y=yaml.load(open(f),L)
        for b in (y if isinstance(y,list) else [y]):
            for k,v in ((b or {}).get("set") or {}).items():
                if isinstance(v,dict): c.setdefault(k,{}).update(v)
    return c
for w in sys.argv[1:]:
    C=corrected(w)
    bad=collections.OrderedDict(); n=0
    for f in sorted(glob.glob(f"texts/{w}/gen/*.yaml")):
        if "run" in f or "quant" in f: continue
        d=yaml.load(open(f),L); lines=d if isinstance(d,list) else d.get("lines") or d.get("sections") or []
        for l in lines:
            for t in l.get("tokens",[]):
                m=C.get(t["id"],{}).get("morph") or t.get("morph") or ""; s=re.sub(r"[^a-z]","",(t.get("surface") or "").lower())
                ipa=((C.get(t["id"],{}).get("sound") or t.get("sound") or {}).get("classical") or {}).get("ipa","").replace("ˈ","").replace(".","")
                if t.get("enclitic") or C.get(t["id"],{}).get("enclitic"):      # ipsāque: the ending before -que
                    if not s.endswith("que"): continue
                    s,ipa=s[:-3],re.sub("kʷɛ$","",ipa)
                if re.match(r"v--.np",m) and ipa and s.endswith("i"):          # the passive infinitive: rumpī
                    n+=1
                    if not ipa.endswith("ː"): bad.setdefault((s,m,ipa),[]).append(t["id"])
                    continue
                if len(m)<9 or not ipa or m[0] not in "napv" or m[7] not in "nvagdb": continue
                num,cas=m[2],m[7]
                want=None
                if s.endswith("is") and cas in "db" and num=="p" and s not in("vobis","nobis"): want="ː"
                elif s.endswith("is") and cas=="a" and num=="p": want="ː"          # omnīs, tālīs
                elif s.endswith("is") and cas=="g" and num=="s" and not s.endswith(("ius",)): want=""
                elif s.endswith("os") and cas=="a" and num=="p": want="ː"
                elif s.endswith("as") and cas=="a" and num=="p" and m[6]=="f": want="ː"
                elif s.endswith("o") and cas in "db" and num=="s": want="ː"
                elif s.endswith("a") and cas=="b" and num=="s": want="ː"
                elif s.endswith("a") and cas in "nav" and num=="p" and m[6]=="n": want=""
                elif s.endswith("a") and cas=="n" and num=="s" and m[6]=="f": want=""
                elif s.endswith("i") and num=="s" and cas in "gd" and m[0] in "na": want="ː"
                if want is None: continue
                n+=1; e=re.search(r"["+V+r"](ː?)(̃?)s?z?$",ipa)
                if e and e.group(1)!=want: bad.setdefault((s,m,ipa),[]).append(t["id"])
    print("==",w,"checked",n,"odd",sum(map(len,bad.values())))
    for k,v in list(bad.items()): print("  ",*k,len(v),v[:4])
