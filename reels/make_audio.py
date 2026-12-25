"""Record each reel's voice lines with Soniox TTS (the app's own provider), trim the silence,
and write audio/<reel>/<line>.wav plus audio/<reel>/envelope.js (loudness per frame, drives the
animated sound bars).

Needs the voice key in the SONIOX_API_KEY environment variable (never put it in this repo):
    SONIOX_API_KEY=... python3 reels/make_audio.py [reel ...]

People speaking use tts-rt-v2 voices. The app's own voice (read-aloud, dubbing) is Adrian on
tts-rt-v1, the same as the app.
"""
import json
import math
import subprocess
import sys
import wave
from array import array
from pathlib import Path

import httpx

import os

KEY = os.environ.get('SONIOX_API_KEY') or sys.exit('Set SONIOX_API_KEY to record voices.')

APP = ('tts-rt-v1', 'Adrian')
REELS = {
    'conversation': [
        ('a_en', 'tts-rt-v2', 'Brooke', 'en', 'Hi! How can I help you today?'),
        ('a_fa', *APP, 'fa', 'سلام! امروز چطور می توانم کمکتان کنم؟'),
        ('b_fa', 'tts-rt-v2', 'Hazel', 'fa', 'سلام. سرما خورده ام و گلویم خیلی درد می کند.'),
        ('b_en', *APP, 'en', 'Hi. I have a cold, and my throat really hurts.'),
    ],
    'speech': [
        ('s1', 'tts-rt-v2', 'Walter', 'en', "Good morning, everyone. Today, we're talking about the heart."),
        ('s2', 'tts-rt-v2', 'Walter', 'en', 'It beats about a hundred thousand times a day.'),
        ('s3', 'tts-rt-v2', 'Walter', 'en', 'And it never takes a single day off.'),
    ],
    'subtitles': [
        ('v1', 'tts-rt-v2', 'Sloane', 'en', "I can't believe I'm seeing you here again, after all these years."),
        ('v2', 'tts-rt-v2', 'Logan', 'en', "I told you I'd come back."),
    ],
    'dub': [
        ('d_en', 'tts-rt-v2', 'Ruby', 'en', "Let's walk down these colourful streets, all the way to the harbour."),
        ('d_fa', *APP, 'fa', 'بیایید از کوچه های رنگارنگ به سمت بندر برویم.'),
    ],
    # everyday spoken Farsi, the way read-aloud talks; used by earphones/
    'earphones': [
        ('e0', 'tts-rt-v2', 'Brooke', 'en', 'Hey! I come here all the time. I love this place.'),
        ('e1', 'tts-rt-v2', 'Brooke', 'en', "You have to try the chocolate cake. It's so good!"),
        ('f1', *APP, 'fa', 'حتماً باید کیک شکلاتیش رو امتحان کنی، خیلی خوشمزه ست!'),
        ('t0', 'tts-rt-v2', 'Walter', 'en', 'Alright everyone, look up.'),
        ('t1', 'tts-rt-v2', 'Walter', 'en', "The light you're seeing left that star hundreds of years ago."),
        ('f2', *APP, 'fa', 'این نوری که می بینین، صدها سال پیش از اون ستاره راه افتاده.'),
    ],
}
SR = 48000
HERE = Path(__file__).resolve().parent


def record(reel):
    out = HERE / 'audio' / reel
    out.mkdir(parents=True, exist_ok=True)
    env = {}
    for name, model, voice, lang, text in REELS[reel]:
        r = httpx.post('https://tts-rt.soniox.com/tts', timeout=60,
                       headers={'Authorization': 'Bearer ' + KEY},
                       json={'model': model, 'voice': voice, 'language': lang, 'text': text,
                             'audio_format': 'pcm_s16le', 'sample_rate': SR})
        if r.status_code != 200:
            sys.exit(f'{reel}/{name}: {r.status_code} {r.text[:300]}')
        raw = out / f'{name}.raw.wav'
        with wave.open(str(raw), 'wb') as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(r.content)
        trim = 'silenceremove=start_periods=1:start_threshold=-45dB'
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', str(raw), '-af',
                        f'{trim},areverse,{trim},areverse', str(out / f'{name}.wav')], check=True)
        raw.unlink()
        with wave.open(str(out / f'{name}.wav')) as w:
            pcm = array('h', w.readframes(w.getnframes()))
        step = SR // 30
        rms = [math.sqrt(sum(x * x for x in pcm[i:i + step]) / max(1, len(pcm[i:i + step])))
               for i in range(0, len(pcm), step)]
        peak = max(rms) or 1
        env[name] = {'dur': round(len(pcm) / SR, 3), 'rms': [round(v / peak, 3) for v in rms]}
        print(f'{reel}/{name}: {voice} {env[name]["dur"]} s')
    (out / 'envelope.js').write_text('window.ENV=' + json.dumps(env) + ';\n')


for reel in sys.argv[1:] or REELS:
    record(reel)
