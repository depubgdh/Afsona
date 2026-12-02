# Kino bot + Mini App (v2)

Telegram bot: kino kodini yozasiz — bot kinoni yuboradi. Mini App: qidiruv, top kinolar, ko'rish (video/YouTube/sayt), profil, kino joylash, admin panel.

## Render sozlamalari
Build: `pip install -r requirements.txt`   Start: `python main.py`

Environment (Render → Environment):
| Nom | Qiymat |
|---|---|
| BOT_TOKEN | @BotFather bergan token |
| ADMIN_IDS | Sizning Telegram ID (raqam, @userinfobot dan). Bir nechta bo'lsa vergul bilan |
| WEBAPP_URL | Render manzilingiz, masalan https://kinobot.onrender.com (bo'sh qolsa RENDER_EXTERNAL_URL olinadi) |
| DB_PATH | /data/kinobot.sqlite3 (Render Disk ni /data ga ulang — aks holda bazа har deployda o'chadi) |
| BOT_USERNAME | ixtiyoriy (@siz) |
| BOT_API_URL | ixtiyoriy: o'z Bot API serveringiz (katta filmlarni Mini App'da ko'rsatish uchun) |

PORT avtomatik. Bepul tarif uxlab qoladi — pullik tarif yoki /health ga ping tavsiya etiladi.
BotFather: /setmenubutton shart emas (bot o'zi qo'yadi). Bot Mini App uchun Domain sifatida WEBAPP_URL ni oladi.

## Majburiy obuna
1. Botni kanal/guruhga ADMIN qiling — Mini App → Admin → Obuna ro'yxatida o'zi chiqadi (chiqmasa @username yoki t.me havola bilan qo'shing, «Yangilash»).
2. Kerakli kanallarni yoqing (eng ko'pi 15). Bot kod yozilganda, /start dan keyin va Mini App ochilganda obunani tekshiradi; «Tekshirish» tugmasi bor.

## Kino qo'shish (admin)
- Botga video yuborish → Mini App → Kino joylash.
- Telegram havola: guruh/kanaldagi post havolasini (t.me/kanal/123) Mini App'da «Telegram havola»ga yoki botga to'g'ridan-to'g'ri yuboring — bot videoni oladi (bot o'sha chatda a'zo bo'lishi, kontent himoyalanmagan bo'lishi kerak).
- YouTube / sayt havolasi: kod yozish shart emas, Mini App ichida ko'rsatiladi (.mp4, .m3u8, YouTube, boshqa sayt pleyeri).

## Eslatma
- Telegramda turgan katta (20 MB+) filmlar Mini App'da faqat o'z Bot API serveringiz (BOT_API_URL) yoki «video havolasi» bilan ko'rinadi; aks holda botga yuboriladi.
- Sayt pleyerida (iframe) majburiy reklama vaqt bo'yicha chiqadi, pleyerni to'xtata olmaydi.
- Mini App'da emoji yo'q; ranglar index.html boshidagi `:root` da.

## Baza zaxirasi (Render'da kinolar o'chib ketmasligi uchun)
Bot bazani har 2 daqiqada (o'zgarish bo'lsa) ADMIN_IDS dagi birinchi adminning chatiga `kinobot-backup.sqlite3` sifatida yuborib PIN qiladi. Deploydan keyin baza bo'sh bo'lsa, bot uni shu yerdan o'zi tiklaydi. Qo'lda: zaxira faylini botga yuborsangiz ham tiklanadi. Admin → Sozlamalar → «Hozir zaxira olish» tugmasi bor. Eng ishonchli yo'l baribir Render Disk (DB_PATH=/data/...).

## Premium emoji va kanalga avtomatik post

**Premium emoji** (bot egasida Telegram Premium bo'lishi shart; faqat bot chatidagi xabar va tugmalarda ishlaydi, Mini App ichida emas):
1. Admin botga emoji to'plami havolasini (`t.me/addemoji/NOM`) yuboradi yoki Mini App → Admin → Sozlamalar → «Bot xabarlaridagi emoji» da yuklaydi.
   Yoki kerakli emojilarni Premium emoji qilib botga bitta xabarda yuboradi — bot ularni o'rganadi. `/emoji` — holat va yetishmaydigan emojilar.
2. Rejim: «Premium emoji» yoki «Maxsus belgilar (hozirgi)» — o'sha sozlamalar bo'limida. To'plamda topilmagan emoji oddiy emoji bo'lib qoladi.
3. Telegram premium emojini rad etsa (masalan Premium tugasa) xabar oddiy emoji bilan o'zi qayta yuboriladi.

**Kanalga avtomatik post:** botni kanalga admin qiling → Mini App → Admin → Sozlamalar → «Kanalga avtomatik post» da kanalni tanlang (yoki @nom/havola/ID yozing).
Yangi kino qo'shilganda kanalga kinoning rasmi va tagida «Botda ko'rish» tugmasi chiqadi. «Mini App'da ko'rish» tugmasi faqat BotFather'da Mini App yoqilgan bo'lsa ishlaydi.
Kanal postlarida Telegram bot uchun premium emojiga ruxsat bermaydi, shuning uchun u yerda oddiy belgilar ishlatiladi.
