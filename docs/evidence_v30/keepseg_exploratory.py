# Exploratory: correct_words() from tools/correct.py applied to the model's OWN words (no re-segmentation).
import sys, json, unicodedata
src = open(sys.argv[1], encoding='utf-8').read()
src = src[:src.index("inp = json.load")]
saved = sys.argv; sys.argv = ['x']
exec(compile(src, 'correct.py', 'exec'))
sys.argv = saved
inp = json.load(open(sys.argv[2], encoding='utf-8'))
out = []
for h in inp:
    t = unicodedata.normalize('NFC', h['hypotheses'][0])
    ws = [''.join(c for c in w if ('\u0980' <= c <= '\u09ff' and c not in 'ৰৱ') or c.isdigit()) for w in t.split()]
    ws = [w for w in ws if w and not unicodedata.category(w[0]).startswith('M')] 
    out.append({"file": h['file'], "hypotheses": [' '.join(correct_words(ws))]})
json.dump(out, open(sys.argv[3], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
