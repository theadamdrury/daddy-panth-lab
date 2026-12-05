"""Final safety-net scrub: neutralize leftover personal rank/record copy if a patch reintroduces it."""
import re, json

def _empty_mu_you(s: str) -> str:
    m = re.search(r'const MU\s*=', s)
    if not m:
        return s
    try:
        obj, end = json.JSONDecoder().raw_decode(s, m.end())
    except json.JSONDecodeError:
        return s
    if isinstance(obj, dict) and obj.get('you'):
        obj['you'] = {}
        s = s[:m.end()] + json.dumps(obj, ensure_ascii=False, separators=(',', ':')) + s[end:]
    return s

def scrub(s: str) -> str:
    s = _empty_mu_you(s)
    s = re.sub(r'<span>Rank <b>D4 \d+ LP</b>(?:\s*<small>[^<]*</small>)?</span>', '<span>Rank <b>—</b></span>', s)
    s = re.sub(r'<span>Ryze this season <b>\d+[–-]\d+</b></span>', '<span>Ryze this season <b>—</b></span>', s)
    s = re.sub(r'<span>Ryze mastery <b>[0-9.]+K</b></span>', '<span>Ryze mastery <b>—</b></span>', s)
    s = re.sub(r'<span>Jayce mastery <b>[0-9.]+K</b></span>', '<span>Jayce mastery <b>—</b></span>', s)
    s = re.sub(r'Peak <b>D2 \d+ LP</b>', 'Peak <b>—</b>', s)
    s = s.replace('>615K</text>', '>—</text>').replace('>303K</text>', '>—</text>')
    s = s.replace(
        '<span class="v g">615K</span><p>Your second-most-played champion ever, after Pantheon\'s 1.2 million.</p>',
        '<span class="v g">—</span><p>Your Ryze mastery will show here.</p>')
    s = s.replace(
        '<span class="v g">303K</span><p>Mastery 30, your third-most-played champion after Pantheon (1.2 million) and Ryze (615K).</p>',
        '<span class="v g">—</span><p>Your Jayce mastery will show here.</p>')
    return s
