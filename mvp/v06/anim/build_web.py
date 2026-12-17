# -*- coding: utf-8 -*-
"""v0.6 web packaging: compress a 1080p episode master to 720p/30 web mp4 + poster + vtt + meta.
Usage:
  python build_web.py --id llm --master <mp4> --poster <jpg> --vtt <vtt> [--crf 28] [--adopt]
  python build_web.py --id llm --adopt          # keep existing web/<id>.mp4 (for interim QA only)
"""
import argparse, datetime, json, os, shutil, subprocess, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
MVP = os.path.dirname(os.path.dirname(ROOT))
WEB = os.path.join(MVP, 'v06', 'web')
META = os.path.join(WEB, 'meta.json')

def run(cmd):
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding='utf-8', errors='replace')
    if p.returncode != 0:
        sys.stderr.write(p.stderr[-2000:] + '\n')
        raise SystemExit('command failed: ' + ' '.join(cmd))
    return p

def probe(path):
    p = run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
             'stream=width,height,r_frame_rate:format=duration,size', '-of', 'json', path])
    j = json.loads(p.stdout)
    st = j['streams'][0]
    fps = st.get('r_frame_rate', '30/1')
    try:
        a, b = fps.split('/'); fps = round(float(a) / float(b), 2)
    except Exception:
        fps = 30
    return {'width': int(st['width']), 'height': int(st['height']), 'fps': fps,
            'duration': round(float(j['format']['duration']), 2), 'bytes': int(j['format']['size'])}

def load_meta():
    if os.path.isfile(META):
        with open(META, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {'version': '0.6', 'episodes': {}}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--id', required=True)
    ap.add_argument('--master')
    ap.add_argument('--poster')
    ap.add_argument('--vtt')
    ap.add_argument('--crf', type=int, default=28)
    ap.add_argument('--adopt', action='store_true')
    a = ap.parse_args()
    os.makedirs(WEB, exist_ok=True)
    out_mp4 = os.path.join(WEB, a.id + '.mp4')
    out_jpg = os.path.join(WEB, a.id + '.jpg')
    out_vtt = os.path.join(WEB, a.id + '.vtt')
    if not a.adopt:
        if not (a.master and a.poster and a.vtt):
            raise SystemExit('need --master/--poster/--vtt unless --adopt')
        run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-i', a.master,
             '-vf', 'scale=1280:720:flags=lanczos', '-r', '30',
             '-c:v', 'libx264', '-preset', 'medium', '-crf', str(a.crf), '-profile:v', 'high', '-level', '4.0',
             '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '128k', '-ar', '48000',
             '-movflags', '+faststart', out_mp4])
        run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-i', a.poster,
             '-vf', 'scale=1280:720:flags=lanczos', '-q:v', '5', out_jpg])
        shutil.copyfile(a.vtt, out_vtt)
    else:
        for p in (out_mp4, out_jpg, out_vtt):
            if not os.path.isfile(p):
                raise SystemExit('adopt missing: ' + p)
    info = probe(out_mp4)
    assert info['width'] == 1280 and info['height'] == 720, 'web video must be 720p'
    meta = load_meta()
    meta.setdefault('episodes', {})[a.id] = {
        'duration': info['duration'], 'width': 1280, 'height': 720, 'fps': 30,
        'bytes': info['bytes'], 'crf': a.crf if not a.adopt else 27,
        'voice': 'pending re-record' if a.adopt else 'OmniVoice D child clone, speed 2.3',
        'built_at': datetime.datetime.now().isoformat(timespec='seconds')
    }
    meta['version'] = '0.6'
    with open(META, 'w', encoding='utf-8') as f:
        json.dump(meta, f, ensure_ascii=False, indent=1)
    print('WEB OK', a.id, info['duration'], 's', info['bytes'], 'bytes', '%.2fMB' % (info['bytes'] / 1048576.0))

if __name__ == '__main__':
    main()
