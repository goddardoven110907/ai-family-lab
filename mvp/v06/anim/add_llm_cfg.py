# -*- coding: utf-8 -*-
import os, shutil
p = r"C:/Users/黎昊/.pi/telegram/workspace/ai-family-lab/mvp/v06/anim/mk_episode.py"
with open(p, encoding="utf-8", newline="") as f:
    s = f.read()
if '"llm": {' not in s:
    block = ''' "llm": {
   "no": 4, "name": "大语言模型",
   "stickers": [
     ("banner", [("它怎么说话？", 34, CREAM), ("一个词一个词猜下一个", 46, GOLD)]),
     ("banner", [("每个词都算个概率", 34, CREAM), ("下雨出门带什么？", 48, GOLD)]),
     ("banner", [("挑最像的词", 34, CREAM), ("接着往下猜", 50, GOLD)]),
     ("banner", [("猜得多了", 34, CREAM), ("它也会编故事：会飞的土豆", 42, GOLD)]),
     ("banner", [("这本书？这个人？", 34, CREAM), ("它不知道，只是猜的", 44, GOLD)]),
     ("banner", [("说得肯定，不等于对", 36, CREAM), ("核实三问：谁说的？原文？第二来源？", 34, GOLD)]),
     ("end", ("大语言模型", "会猜词，也会犯错", "说得肯定不等于对", "第 4 站 · 猜词与捉幻觉")),
   ],
   "hi": ["一个词一个词猜下一个", "概率", "最像的", "编故事", "不知道", "先核实", "会犯错"],
 },
'''
    marker = "\n}\ndef load_episode"
    pos = s.index(marker)
    s = s[:pos+1] + block + s[pos+1:]
    old2 = '(llm uses sample/mk_sample.py)'
    s = s.replace(old2, '')
    with open(p,"w",encoding="utf-8",newline="") as f:
        f.write(s)
else:
    print("llm config already present")
src_dir = r"D:/AI/tela/out"
srcs = ["v06-s1.mp4","v06-s2.mp4","v06-s3b.mp4","v06-s4.mp4","v06-s5.mp4","v06-s6.mp4","v06-s7.mp4"]
for i,fn in enumerate(srcs,1):
    a=os.path.join(src_dir,fn)
    b=os.path.join(src_dir,"v06-llm-s%d.mp4"%i)
    print(fn, os.path.getsize(a), "->", os.path.basename(b))
    shutil.copy2(a,b)
print("llm config + shots ready")
