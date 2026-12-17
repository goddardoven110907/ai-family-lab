# -*- coding: utf-8 -*-
import json, os
base = os.path.dirname(os.path.abspath(__file__))
proj = os.path.abspath(os.path.join(base, '..', '..', '..'))
ep_path = os.path.join(base, 'episodes.json')
with open(ep_path, encoding='utf-8') as f:
    d = json.load(f)
by = {e['id']: e for e in d['episodes']}
sample = os.path.join(proj, 'mvp', 'v06', 'sample')
names = ['p1','p2','p3b','p4','p5','p6','p7']
by['llm']['prompts'] = [open(os.path.join(sample, n + '.txt'), encoding='utf-8').read().strip() for n in names]
by['genai']['narr'][3] = '同一个题目，它每次画出来的，都不太一样。'
by['genai']['narr'][4] = '可它画出来的，不一定是真的：细节也可能错。'
by['genai']['narr'][5] = '训练材料偏了，它也会带着偏见——需要人来把关。'
by['genai']['narr'][6] = '说清要求、多改几遍、再检查；会创作，也要你来做主。'
by['multimodal']['narr'][1] = '比如看到一只小鸟，它先看清照片里的样子。'
by['multimodal']['narr'][2] = '再听听它的叫声，把照片和声音放在一起。'
by['multimodal']['narr'][5] = '把图、声、字合起来，是它厉害的地方。'
by['agent']['narr'][3] = '它也会走错：一步没踩稳，后面就可能跟着偏。'
with open(ep_path, 'w', encoding='utf-8', newline='\n') as f:
    json.dump(d, f, ensure_ascii=False, indent=2)
    f.write('\n')
changed = [('genai',4),('genai',5),('genai',6),('genai',7),('multimodal',2),('multimodal',3),('agent',4)]
jobs = []
for eid, n in changed:
    jobs.append({'id': eid, 'line': n, 'text': by[eid]['narr'][n-1], 'rate': 6,
                 'path': os.path.join(base, 'audio', 'raw', f'{eid}-{n:02d}.wav').replace('\\', '/')})
jobs_path = os.path.join(base, 'tts_jobs_fix1.json')
with open(jobs_path, 'w', encoding='utf-8', newline='\n') as f:
    json.dump(jobs, f, ensure_ascii=False, indent=2)
    f.write('\n')
print('OK episodes updated; jobs', len(jobs))
