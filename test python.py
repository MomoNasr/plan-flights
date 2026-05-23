import requests
import logging
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes

logging.basicConfig(
    format="%(asctime)s | %(levelname)s | %(message)s",
    level=logging.INFO
)

BOT_TOKEN     = "8856571836:AAH8tfmcKsHq_IC3rR8rfB-sW6hxXju900g"
RAPIDAPI_KEY  = "ea6724a9c5msh2d7e7573c8ee16fp11937djsn1dac00ac7d54"
RAPIDAPI_HOST = "kiwi-com-cheap-flights.p.rapidapi.com"


def get_flights(origin: str, destination: str) -> str:
    url = f"https://{RAPIDAPI_HOST}/round-trip"

    params = {
        "source":      f"Country:{origin}",
        "destination": f"City:{destination}",
        "currency":    "usd",
        "locale":      "en",
        "adults":      "1",
        "cabinClass":  "ECONOMY",
        "sortBy":      "PRICE",
        "sortOrder":   "ASCENDING",
        "limit":       "5",
    }

    headers = {
        "x-rapidapi-key":  RAPIDAPI_KEY,
        "x-rapidapi-host": RAPIDAPI_HOST,
    }

    try:
        response = requests.get(url, headers=headers, params=params, timeout=20)
        data = response.json()

       
        print("STATUS:", response.status_code)
        print("TOP-LEVEL KEYS:", list(data.keys()) if isinstance(data, dict) else type(data).__name__)

        # اineraries = []
        if isinstance(data, dict):
            for key in ("itineraries", "data", "flights", "results", "items"):
                if isinstance(data.get(key), list):
                    itineraries = data[key]
                    print(f"Found flights under key: '{key}' ({len(itineraries)} items)")
                    break
        elif isinstance(data, list):
            itineraries = data

        if not itineraries:
            print("RAW RESPONSE:", response.text[:800])
            return "❌ مفيش رحلات متاحة أو الـ API مش شغالة."

        msg = f"✈️ أرخص الرحلات ({origin} → {destination}):\n\n"

        for i, item in enumerate(itineraries[:5], 1):

            
            price_raw = item.get("price", {})
            if isinstance(price_raw, dict):
                price = price_raw.get("amount") or price_raw.get("total") or "N/A"
            else:
                price = price_raw

            
            airline = "Unknown"
            sectors = item.get("outbound", {}).get("sectorSegments", [])
            if sectors:
                airline = sectors[0].get("carrier", {}).get("name", "Unknown")

            
            link = item.get("shareUrl") or item.get("deeplink") or item.get("bookingLink") or "—"

            msg += f"{i}) 💰 {price} USD\n"
            msg += f"   ✈️ {airline}\n"
            msg += f"   🔗 {link}\n\n"

        return msg

    except Exception as e:
        print("EXCEPTION:", e)
        return f"❌ خطأ: {e}"


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 أهلاً!\n\n"
        "استخدم الأمر بالشكل ده:\n"
        "/flight <كود_الدولة> <اسم_المدينة>\n\n"
        "مثال:\n"
        "/flight GB dubrovnik_hr\n"
        "/flight EG milan_it"
    )


async def flight(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if len(context.args) < 2:
        await update.message.reply_text(
            "❗ لازم تحدد الدولة والمدينة:\n/flight GB dubrovnik_hr"
        )
        return

    origin      = context.args[0].upper()
    destination = context.args[1].lower()

    await update.message.reply_text(
        f"🔎 جاري البحث عن رحلات من {origin} إلى {destination}…"
    )

    result = get_flights(origin, destination)
    await update.message.reply_text(result)


app = ApplicationBuilder().token(BOT_TOKEN).build()
app.add_handler(CommandHandler("start",  start))
app.add_handler(CommandHandler("flight", flight))
app.run_polling()