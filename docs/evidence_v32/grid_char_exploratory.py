import importlib.util, json, sys, subprocess, collections, unicodedata, re
R='/Users/shawon/StudioProjects/chatga_lekha/'; B=R+'data/external/ben10_chittagong/'
S='/private/tmp/claude-501/s/057490247605/scratchpad/'; O=S+'beam/'
def load(name, path):
    sp=importlib.util.spec_from_file_location(name, path); mod=importlib.util.module_from_spec(sp); sp.loader.exec_module(mod); return mod
m=load('lbd',R+'tools/lm_beam_decode.py'); cl=load('clm',R+'tools/char_lm.py')
vocab, items = m.load_logits(S+'logits_in/dev_logits_int8.npz', S+'logits_in/dev_logits_meta.json')
clm=cl.CharLM(B+'corpus_v2_v28.txt', vocab[1:], order=6)
man=json.load(open(B+'manifest_dev_r42.json'))
A={x['file'] for i,x in enumerate(man) if i%2==0}; Bh={x['file'] for i,x in enumerate(man) if i%2==1}
P='।,.;:!?()[]{}"\'“”‘’—–-<>'
def n(s):
    s=unicodedata.normalize('NFC',s or '').replace('<>',' ')
    for p in P: s=s.replace(p,' ')
    return re.sub(r'\s+',' ',s).strip()
D={n(e['chatgaiya']) for e in json.load(open(R+'data/external/chatgaiyyaalap/lexicon_candidates.json')) if e['chatgaiya']!=e['standard_bn']}
sp=vocab.index(' ')
def meas(hyps, mf):
    hp=O+'tmp_hyp.json'; json.dump(hyps,open(hp,'w'),ensure_ascii=False)
    out=subprocess.run([sys.executable,'-I',R+'tools/measure.py',mf,hp,'--lexicon',R+'data/external/chatgaiyyaalap/lexicon_candidates.json'],capture_output=True,text=True,cwd=O,check=True).stdout
    j=json.loads(out[out.index('{'):out.rindex('}')+1])
    ref={x['file']:x['transcript'] for x in json.load(open(mf))}; hd=hit=hw=0
    for h in hyps:
        rc=collections.Counter(w for w in n(ref[h['file']]).split() if w in D); hws=n(h['hypotheses'][0]).split(); hw+=len(hws)
        hc=collections.Counter(w for w in hws if w in D); hit+=sum((rc&hc).values()); hd+=sum(hc.values())
    return {k:j[k] for k in ('WER','CER_grapheme','CER_codepoint','dialect_recall')} | {'precision':round(hit/max(hd,1),4),'hyp_words':hw,'ref_words':j['ref_words']}
def run(a,b,sub):
    return [{'file':f,'hypotheses':[t for t,_ in m.decode_clip(lp,vocab,None,a,b,32,3,sp,char_lm=clm)]} for f,lp in items if f in sub]
res={}
if sys.argv[1]=='grid':
    for a in (0.1,0.2,0.3,0.5,0.8):
        for b in (0.0,0.5,1.0):
            r=meas(run(a,b,A),O+'man_A.json'); res[f'a{a}_b{b}']=r; print(a,b,r,flush=True)
    json.dump(res,open(O+'grid_char_A.json','w'),indent=1)
elif sys.argv[1]=='eval':
    a,b=float(sys.argv[2]),float(sys.argv[3])
    for part,sub,mf in (('B',Bh,O+'man_B.json'),('all',A|Bh,B+'manifest_dev_r42.json')):
        h=run(a,b,sub); r=meas(h,mf); res[part]=r; print('char',part,r,flush=True)
        if part=='all': json.dump(h,open(O+f'dev_hyp_int8_beam_char6_a{a}_b{b}.json','w'),ensure_ascii=False,indent=1)
    for part,mf,hf in (('B',O+'man_B.json',O+'dev_hyp_int8_beam_nolm.json'),('all',B+'manifest_dev_r42.json',O+'dev_hyp_int8_beam_nolm.json')):
        ids={x['file'] for x in json.load(open(mf))}
        r=meas([h for h in json.load(open(hf)) if h['file'] in ids],mf); res['nolm_'+part]=r; print('nolm',part,r,flush=True)
    json.dump(res,open(O+f'eval_char6_a{a}_b{b}.json','w'),indent=1)

if sys.argv[1]=='gridB':
    res={}
    for a in (0.1,0.2,0.3,0.5,0.8):
        for b in (0.0,0.5,1.0):
            r=meas(run(a,b,Bh),O+'man_B.json'); res[f'a{a}_b{b}']=r; print(a,b,r,flush=True)
    json.dump(res,open(O+'grid_char_B.json','w'),indent=1)
if sys.argv[1]=='evalA':
    a,b=float(sys.argv[2]),float(sys.argv[3])
    r=meas(run(a,b,A),O+'man_A.json'); print('char A',a,b,r,flush=True)
    json.dump(r,open(O+f'evalA_char6_a{a}_b{b}.json','w'),indent=1)
if sys.argv[1]=='beam':
    import time
    res={}
    for bw in (16,32,64):
        t0=time.time()
        h=[{'file':f,'hypotheses':[t for t,_ in m.decode_clip(lp,vocab,None,0.5,0.5,bw,3,sp,char_lm=clm)]} for f,lp in items]
        r=meas(h,B+'manifest_dev_r42.json'); r['seconds']=round(time.time()-t0,1); res[bw]=r; print('beam',bw,r,flush=True)
        json.dump(h,open(O+f'dev_hyp_char6_beam{bw}.json','w'),ensure_ascii=False,indent=1)
    json.dump(res,open(O+'beam_width_char6.json','w'),indent=1)
