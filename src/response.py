import json, random, re
from pathlib import Path
import mention as men

P = Path(__file__).resolve().parent / "Responses.json"
IMG = "[⠀](https://cdn.discordapp.com/attachments/857906826494476309/1531971192410345586/image.png?ex=6afa319a&is=6af8e01a&hm=d1e01073faa6f78c220d761e48cba8e35594e92bf3c867e875bc3548a7de1783&)"
_ch = random.choice
typos = greetings = jarvis = normal = custom = ()

def mention(a): return men.ping(a, "")
def get_greetings(bin): return _ch(greetings)

def build():
    global typos, greetings, jarvis, normal, custom
    with open(P) as f: r = json.load(f)
    typos = tuple((t, t + " :face_holding_back_tears:") for t in r["Typos"])
    greetings = tuple(r["Greetings"])
    jarvis = tuple((t, tuple(s + IMG for s in v.split("|"))) for t, v in r["Jarvis"].items())
    normal = tuple((t, tuple(v.split("|"))) for t, v in r["Normal"].items())
    custom = []
    for t, v in r["Custom"].items():
        k = t.strip("%!"); fn = globals()[r["Chelper"][k]]
        custom.append((k, k + " ", re.compile(rf"{r['Chelper'][k]}\((.*?)\)").sub,
                       (lambda m, fn=fn: str(fn(m.group(1)))), v))
    custom = tuple(custom)

def main():
    try: build()
    except Exception as e: print("Could not Load Responses\n", e)

def reload_files():
    try:
        build(); return "Reloaded responses succesfully"
    except Exception as e:
        print("Could not Load Responses\n", e)
        return f"Could not Load responses {e}"

def check_response(m: str):
    for t, out in typos:
        if t in m: return out
    if "jarvis" in m:
        for t, c in jarvis:
            if t in m: return _ch(c)
        return "what? " + IMG
    for t, c in normal:
        if t in m: return _ch(c)
    for k, kp, sub, fn, v in custom:
        if m.startswith(k):
            return sub(fn, v.replace("%!", m.removeprefix(kp)))