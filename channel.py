"""Kanalga avtomatik post: botga yangi kino qo'shilganda kanalga kinoning rasmi (afisha) va tagida tugmalar chiqadi.
Tugmalar: «Botda ko'rish» (t.me/bot?start=m_ID) va ixtiyoriy «Mini App'da ko'rish» (t.me/bot?startapp=mID).
Sozlama: Mini App -> Admin -> Sozlamalar -> «Kanalga avtomatik post». Bot kanalda admin bo'lishi shart.
Kanal postlarida premium emoji ishlatilmaydi (Telegram kanallarda botga ruxsat bermaydi)."""
import logging

import config
import db
import tgapi

log = logging.getLogger("channel")


def chat_id() -> int:
    v = db.get_text("post_channel", "")
    return int(v) if v.lstrip("-").isdigit() else 0


def enabled() -> bool:
    return bool(chat_id()) and db.get_text("post_on", "1") == "1"


def app_button() -> bool:
    return db.get_text("post_app_btn", "0") == "1"


def keyboard(mid: int) -> dict:
    bot = config.BOT_USERNAME
    rows = [[{"text": "Botda ko‘rish", "url": f"https://t.me/{bot}?start=m_{mid}"}]]
    if app_button():
        rows.append([{"text": "Mini App’da ko‘rish", "url": f"https://t.me/{bot}?startapp=m{mid}"}])
    return {"inline_keyboard": rows}


async def _send(cid: int, m, mid: int) -> dict:
    kb = keyboard(mid)
    med = db.media_get(f"poster_{mid}") if m["poster_ver"] else None
    if med:
        mime = med["mime"] or "image/jpeg"
        gif = mime == "image/gif"
        ext = {"image/png": "png", "image/webp": "webp", "image/gif": "gif"}.get(mime, "jpg")
        return await tgapi.upload("sendAnimation" if gif else "sendPhoto", "animation" if gif else "photo", f"poster.{ext}",
                                  bytes(med["data"]), mime, _premium=False, chat_id=str(cid), reply_markup=kb)
    if m["poster_url"]:
        return await tgapi.call("sendPhoto", _premium=False, chat_id=cid, photo=m["poster_url"], reply_markup=kb)
    return await tgapi.call("sendMessage", _premium=False, chat_id=cid, text=m["title"], reply_markup=kb)      # afisha yo'q — hech bo'lmasa nomi


async def post_movie(mid: int, force: bool = False) -> str:
    """'ok' | 'off' | 'none' | 'fail: sabab'. Xato kinoni saqlashga halaqit bermaydi."""
    try:
        if not force and not enabled():
            return "off"
        cid = chat_id()
        m = db.movie_get(mid)
        if not cid:
            return "off"
        if not m or not m["active"]:
            return "none"
        if not config.BOT_USERNAME:
            return "fail: bot username noma’lum"
        d = await _send(cid, m, mid)
        if d.get("ok"):
            return "ok"
        log.warning("kanalga post yuborilmadi: %s", d)
        return "fail: " + str(d.get("description", "noma’lum xato"))
    except Exception as e:
        log.exception("kanalga post xatosi")
        return "fail: " + str(e)


async def post_latest() -> str:
    r = db._q("SELECT id FROM movies WHERE active=1 ORDER BY id DESC LIMIT 1", one=True)
    return await post_movie(r["id"], force=True) if r else "none"
