"""Premium (custom) emoji. Bot xabarlaridagi oddiy emojilarni Telegram Premium emojisiga almashtiradi.

Qanday ishlaydi:
- Oddiy emoji -> premium emoji ID xaritasi bazada saqlanadi (settings: emoji_map). Xarita ikki yo'l bilan to'ldiriladi:
  1) emoji to'plami havolasi (t.me/addemoji/NOM): Mini App -> Admin -> Sozlamalar yoki adminning botga yuborgan havolasi;
  2) admin botga Premium emojilarni xabar qilib yuboradi — bot ularni o'rganib oladi.
- tgapi.call() har yuborishdan oldin shu yerdagi apply() ni chaqiradi: matndagi emojilar <tg-emoji> ga, tugma boshidagi emoji
  icon_custom_emoji_id ga o'giriladi. Xato bo'lsa (masalan Premium tugagan) — o'sha xabar oddiy emoji bilan qayta yuboriladi.
- Rejim: "premium" (premium emoji) yoki "symbol" (hozirgi oddiy belgilar o'zgarishsiz).
"""
import html
import json
import re

import db

_E = "[\U0001F300-\U0001FAFF☀-➿⭐⭕⌀-⏿]"
EMOJI = _E + "️?(?:‍" + _E + "️?)*"
_RE = re.compile(r"(<tg-emoji[^>]*>.*?</tg-emoji>)|(" + EMOJI + ")", re.S)
_ONE = re.compile("^" + EMOJI + "$")
_LEAD = re.compile("^(" + EMOJI + r")\s*")

# Bot ishlatadigan emojilar (to'plamdan faqat shular olinadi)
BOT_EMOJIS = ["🎬", "📝", "👤", "📅", "📞", "✉️", "🆔", "✅", "❌", "😕", "⚠️", "🛠", "🔒", "🔍", "🔖", "❤️", "📢", "🔗", "📺", "🗣", "🔞", "🏷"] + list(db.EMOTIONS.values())

_MAP = {}          # oddiy emoji (FE0F siz) -> custom_emoji_id
_MODE = "premium"


def norm(e: str) -> str:
    return e.replace("️", "")


def load():
    """Bazadan xarita va rejimni xotiraga o'qiydi (ishga tushganda va o'zgarganda)."""
    global _MAP, _MODE
    try:
        raw = json.loads(db.get_text("emoji_map", "{}") or "{}")
        _MAP = {str(k): str(v) for k, v in raw.items() if v}
    except Exception:
        _MAP = {}
    _MODE = "symbol" if db.get_text("emoji_mode", "premium") == "symbol" else "premium"


def _save():
    db.set_text("emoji_map", json.dumps(_MAP, ensure_ascii=False))


def active() -> bool:
    return _MODE == "premium" and bool(_MAP)


def set_mode(mode: str):
    global _MODE
    _MODE = "symbol" if mode == "symbol" else "premium"
    db.set_text("emoji_mode", _MODE)


def clear():
    _MAP.clear()
    _save()


def learn(pairs) -> int:
    """pairs: [(oddiy emoji, custom_emoji_id)]. Qo'shilganlar soni."""
    n = 0
    for e, cid in pairs:
        e = (e or "").strip()
        if cid and _ONE.match(e):
            _MAP[norm(e)] = str(cid)
            n += 1
    if n:
        _save()
    return n


def status() -> dict:
    want = {}
    for e in BOT_EMOJIS:
        want.setdefault(norm(e), e)
    have = [k for k in want if k in _MAP]
    return {"mode": _MODE, "active": active(), "count": len(have), "total": len(want), "missing": [want[k] for k in want if k not in _MAP]}


def parse_set(ref: str) -> str:
    m = re.search(r"addemoji/([A-Za-z0-9_]{2,64})", ref or "") or re.fullmatch(r"\s*([A-Za-z0-9_]{2,64})\s*", ref or "")
    if not m:
        raise db.DbError("bad_ref", "Emoji to‘plami havolasini yozing (t.me/addemoji/…)")
    return m.group(1)


async def load_set(name: str) -> dict:
    """Emoji to'plamidan botga kerakli emojilarning premium versiyasini oladi."""
    import tgapi
    d = await tgapi.call("getStickerSet", name=name)
    if not d.get("ok"):
        raise db.DbError("no_set", "Emoji to‘plami topilmadi: " + name)
    st = d["result"]
    if st.get("sticker_type") != "custom_emoji":
        raise db.DbError("bad_set", "Bu oddiy stiker to‘plami. Emoji to‘plamining havolasini (t.me/addemoji/…) yuboring.")
    want = {norm(e) for e in BOT_EMOJIS}
    found = {}
    for s in st.get("stickers", []):
        k = norm(s.get("emoji") or "")
        if k in want and s.get("custom_emoji_id") and k not in found:
            found[k] = s["custom_emoji_id"]
    _MAP.update(found)
    if found:
        _save()
    return {"found": len(found), "title": st.get("title", name)}


# ---------------- almashtirish ----------------
def _swap(m):
    if m.group(1):                                   # allaqachon <tg-emoji> — tegmaymiz
        return m.group(1)
    e = m.group(2)
    cid = _MAP.get(norm(e))
    return f'<tg-emoji emoji-id="{cid}">{e}</tg-emoji>' if cid else e


def html_(text: str) -> str:
    """HTML matndagi emojilarni premium emojiga o'giradi."""
    return _RE.sub(_swap, text)


def _has_mapped(text: str) -> bool:
    return any(norm(m.group(0)) in _MAP for m in re.finditer(EMOJI, text))


def keyboard(mk: dict) -> dict:
    """Inline tugmalar: matn boshidagi emoji -> icon_custom_emoji_id."""
    rows = []
    for row in mk.get("inline_keyboard", []):
        nr = []
        for b in row:
            b = dict(b)
            m = _LEAD.match(b.get("text", ""))
            if m and "icon_custom_emoji_id" not in b:
                cid = _MAP.get(norm(m.group(1)))
                rest = b["text"][m.end():]
                if cid and rest.strip():
                    b["icon_custom_emoji_id"] = cid
                    b["text"] = rest
            nr.append(b)
        rows.append(nr)
    out = dict(mk)
    out["inline_keyboard"] = rows
    return out


def apply(params: dict) -> dict:
    """tgapi.call dan oldin: matn/izoh va tugmalarni premium emojiga o'giradi. O'zgarish bo'lmasa o'sha params qaytadi."""
    if not active():
        return params
    p = dict(params)
    changed = False
    for k in ("text", "caption"):
        v = p.get(k)
        if not isinstance(v, str):
            continue
        pm = p.get("parse_mode")
        if pm == "HTML":
            nv = html_(v)
        elif not pm and _has_mapped(v):
            nv = html_(html.escape(v, quote=False))
            p["parse_mode"] = "HTML"
        else:
            continue
        if nv != v or p.get("parse_mode") != params.get("parse_mode"):
            p[k] = nv
            changed = True
    mk = p.get("reply_markup")
    if isinstance(mk, dict) and mk.get("inline_keyboard"):
        nk = keyboard(mk)
        if nk != mk:
            p["reply_markup"] = nk
            changed = True
    return p if changed else params
