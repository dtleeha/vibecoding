import json,re
NORM=[("Highlands","Hai lân"),("???","hả hả hả"),("...",""),("45cm","bốn lăm xăng ti mét"),("cm"," xăng ti mét"),("P/S","P S"),("mAh","mili am pe giờ"),("Ugreen","Yu grin")]
SLANG=[("ko","không"),("k","không"),("dc","được"),("đc","được"),("r","rồi"),("j","gì"),("nt","nhắn tin"),("nyc","người yêu cũ"),("z","vậy"),("vcl","trời ơi"),("vl","quá trời"),("rep","trả lời"),("pass","mật khẩu"),("iu","yêu")]
def norm(t):
    for a,b in NORM: t=t.replace(a,b)
    for a,b in SLANG: t=re.sub(r"(?<![\wÀ-ỹ])"+a+r"(?![\wÀ-ỹ])",b,t)
    t=t.strip()
    return 'hả' if re.fullmatch(r'\?+',t) else t
def load_script(path):
    if path.endswith(".json"): return json.load(open(path,encoding="utf-8"))
    vids=[];cur=None;sc=None
    for raw in open(path,encoding="utf-8"):
        l=raw.rstrip("\n")
        if not l.strip() or l.startswith("#"): continue
        if l.startswith("=="):
            p=[x.strip() for x in l[2:].split("|")]; cur={"id":p[0],"title":p[1] if len(p)>1 else p[0],"scenes":[]}; vids.append(cur); continue
        if l.startswith("--"):
            p=[x.strip() for x in l[2:].split("|")]; k=p[0]; p+=[""]*10
            if k=="chat":
                sc={"poster":p[1],"time":p[2],"contact":p[3],"dark":p[4]=="dark","caption":p[5],"pair":p[6] or "F1M1","color":"#9a1427","msgs":[],"vo":""}
            elif k=="thread":
                sc={"thread":True,"theme":p[1],"user":p[2],"voice":p[3] or "F1","img":p[4],"poster":p[5],"msgs":[],"meta":[],"vo":""}
            elif k=="meme":
                sc={"meme":True,"file":p[1],"text":p[2],"ss":float(p[3] or 1),"dur":float(p[4] or 1.6),"green":p[5]!="0","vol":float(p[6] or 0.5)}
            elif k=="cover":
                sc={"cover":True,"hook":p[1],"vo":p[1].replace("//",",")}
            elif k=="product":
                sc={"product":True,"name":p[1],"note":p[2] or "Giỏ hàng ở góc trái video 👈","img":p[3],"vo":""}
            cur["scenes"].append(sc); continue
        m=re.match(r"^(a|b):\s*(.*)$",l)
        if m:
            t=m.group(2); e=re.match(r"^\{(\w+)\}\s*(.*)$",t)
            if e: sc.setdefault("emo",{})[len(sc["msgs"])]=e.group(1); t=e.group(2)
            sc["msgs"].append(["in" if m.group(1)=="a" else "out",t]); continue
        m=re.match(r"^(post|cmt):\s*(.*)$",l)
        if m:
            if m.group(1)=="post":
                t=m.group(2); meta={"kind":"post","user":sc["user"],"voice":sc["voice"],"img":sc["img"]}
            else:
                u,vc,t=[x.strip() for x in m.group(2).split("|",2)]; meta={"kind":"cmt","user":u,"voice":vc}
            e=re.match(r"^\{(\w+)\}\s*(.*)$",t)
            if e: sc.setdefault("emo",{})[len(sc["msgs"])]=e.group(1); t=e.group(2)
            sc["msgs"].append(["in",t]); sc["meta"].append(meta); continue
        if l.startswith("vo:"): sc["vo"]=l[3:].strip()
    return vids
def lines_for(path,voices):
    L=[]
    for v in load_script(path):
        for i,s in enumerate(v["scenes"]):
            if s.get("meme"): continue
            if s.get("product") or s.get("cover"): L.append({"key":f"{v['id']}_{i}_vo","voice":voices["narr"],"text":s["vo"]}); continue
            if s.get("thread"):
                for j,(k,t) in enumerate(s["msgs"]): L.append({"key":f"{v['id']}_{i}_{j}","voice":voices[s["meta"][j]["voice"]],"text":norm(t)})
                continue
            pr=s.get("pair","F1M1"); vm={"in":voices[pr[:2]],"out":voices[pr[2:]]}
            for j,(k,t) in enumerate(s["msgs"]):
                if not t.startswith("IMG:"): L.append({"key":f"{v['id']}_{i}_{j}","voice":vm[k],"text":norm(t)})
    return L
