import importlib.util, json, sys, subprocess, os, collections, unicodedata, re
R='/Users/shawon/StudioProjects/chatga_lekha/'; B=R+'data/external/ben10_chittagong/'
S='/private/tmp/claude-501/s/057490247605/scratchpad/'; O=S+'beam/'
spec=importlib.util.spec_from_file_location('lbd', R+'tools/lm_beam_decode.py'); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
vocab, items = m.load_logits(S+'logits_in/dev_logits_int8.npz', S+'logits_in/dev_logits_meta.json')
man=json.load(open(B+'manifest_dev_r42.json'))
A={x['file'] for i,x in enumerate(man) if i%2==0}; Bh={x['file'] for i,x in enumerate(man) if i%2==1}
for name,sub in (('A',A),('B',Bh)):
    json.dump([x for x in man if x['file'] in sub], open(O+f'man_{name}.json','w'), ensure_ascii=False)
lms={'v3':m.ArpaLM(B+'chatgaiya_lm_v3.arpa'),'v4':m.ArpaLM(B+'chatgaiya_lm_v4_v28.arpa')}
sp=vocab.index(' ')
P='।,.;:!?()[]{}"\'“”‘’—–-<>'
def n(s):
    s=unicodedata.normalize('NFC',s or '').replace('<>',' ')
    for p in P: s=s.replace(p,' ')
    return re.sub(r'\s+',' ',s).strip()
lex=json.load(open(R+'data/external/chatgaiyyaalap/lexicon_candidates.json'))
D={n(e['chatgaiya']) for e in lex if e['chatgaiya']!=e['standard_bn']}
def meas(hyps, mf):
    hp=O+'tmp_hyp.json'; json.dump(hyps,open(hp,'w'),ensure_ascii=False)
    out=subprocess.run([sys.executable,'-I',R+'tools/measure.py',mf,hp,'--lexicon',R+'data/external/chatgaiyyaalap/lexicon_candidates.json'],capture_output=True,text=True,cwd=O,check=True).stdout
    j=json.loads(out[out.index('{'):out.rindex('}')+1])
    ref={x['file']:x['transcript'] for x in json.load(open(mf))}; hd=hit=0
    for h in hyps:
        if h['file'] not in ref: continue
        rc=collections.Counter(w for w in n(ref[h['file']]).split() if w in D); hc=collections.Counter(w for w in n(h['hypotheses'][0]).split() if w in D)
        hit+=sum((rc&hc).values()); hd+=sum(hc.values())
    return {k:j[k] for k in ('WER','CER_grapheme','CER_codepoint','dialect_recall')} | {'precision':round(hit/max(hd,1),4)}
def run(lm, a, b, sub):
    return [{'file':f,'hypotheses':[t for t,_ in m.decode_clip(lp,vocab,lms[lm],a,b,32,3,sp)]} for f,lp in items if f in sub]
res={}
mode=sys.argv[1]
if mode=='grid':
    res['base_A']=meas(run('v4',0,0,A),O+'man_A.json'); print('base A',res['base_A'],flush=True)
    for a in (0.3,0.5,0.8,1.2):
        for b in (0.0,1.0,2.0,3.0):
            r=meas(run('v4',a,b,A),O+'man_A.json'); res[f'v4_a{a}_b{b}_A']=r; print(a,b,r,flush=True)
    json.dump(res,open(O+'grid_A.json','w'),indent=1)
else:
    a,b=float(sys.argv[2]),float(sys.argv[3])
    for lm in ('v3','v4'):
        for part,sub,mf in (('B',Bh,O+'man_B.json'),('all',A|Bh,B+'manifest_dev_r42.json')):
            h=run(lm,a,b,sub); r=meas(h,mf); res[f'{lm}_{part}']=r; print(lm,part,r,flush=True)
            if part=='all': json.dump(h,open(O+f'dev_hyp_int8_beam_{lm}_a{a}_b{b}.json','w'),ensure_ascii=False,indent=1)
    for part,sub,mf in (('B',Bh,O+'man_B.json'),('all',A|Bh,B+'manifest_dev_r42.json')):
        h=run('v4',0,0,sub); r=meas(h,mf); res[f'nolm_{part}']=r; print('nolm',part,r,flush=True)
        if part=='all': json.dump(h,open(O+'dev_hyp_int8_beam_nolm.json','w'),ensure_ascii=False,indent=1)
    json.dump(res,open(O+f'eval_a{a}_b{b}.json','w'),indent=1)
