from datetime import datetime, timezone
from email import encoders
from email.header import Header
from email.mime.base import MIMEBase
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
import html
import os
import re
import smtplib
import xml.etree.ElementTree as ET
from ddgs import DDGS
import requests

# إحداثيات بوزريعة / بن عكنون - الجزائر العاصمة لجلب الطقس والإشعاع الشمسي
LAT, LON = 36.78, 3.01

# محاور الرصد المتخصصة
TOPICS = {
    "algeria": {
        "title": "🇩🇿 مستجدات الطاقة المتجددة والمشاريع في الجزائر",
        "ddg": "الطاقات المتجددة الجزائر الطاقة الشمسية سونلغاز سوناطراك",
        "rss": (
            "https://news.google.com/rss/search?q=%D8%A7%D9%84%D8%B7%D8%A7%D9%82%D8%A7%D8%AA+%D8%A7%D9%84%D9%85%D8%AA%D8%AC%D8%AF%D8%AF%D8%A9+%D8%A7%D9%84%D8%AC%D8%B2%D8%A7%D8%A6%D8%B1+when:30d&hl=ar&gl=DZ&ceid=DZ:ar"
        ),
    },
    "standards": {
        "title": "🔬 معايير الاختبار الكهروضوئية (IEC / ISO 17025) والمخابر",
        "ddg": (
            '"IEC 61215" OR "IEC 61730" OR "IEC 60904" OR "ISO 17025"'
            " photovoltaic solar testing"
        ),
        "rss": (
            "https://news.google.com/rss/search?q=IEC+61215+OR+IEC+61730+OR+photovoltaic+testing+when:30d&hl=en-US&gl=US&ceid=US:en"
        ),
    },
    "global": {
        "title": "🌍 أبرز التطورات العالمية في الطاقة الشمسية وتخزين الطاقة",
        "ddg": "solar photovoltaic module efficiency battery storage news",
        "rss": (
            "https://news.google.com/rss/search?q=solar+photovoltaic+battery+storage+when:7d&hl=en-US&gl=US&ceid=US:en"
        ),
    },
}


def clean_text(raw_text: str) -> str:
  if not raw_text:
    return ""
  unescaped = html.unescape(raw_text)
  no_tags = re.sub(r"<[^>]+>", " ", unescaped)
  return re.sub(r"\s+", " ", no_tags).strip()


def fetch_solar_weather() -> dict:
  """جلب توقعات اليوم للإشعاع الشمسي ودرجة الحرارة في الجزائر العاصمة مجاناً بدون API Key."""
  url = (
      f"https://api.open-meteo.com/v1/forecast?latitude={LAT}&longitude={LON}"
      "&daily=temperature_2m_max,temperature_2m_min,shortwave_radiation_sum,uv_index_max"
      "&timezone=Africa%2FAlgiers&forecast_days=1"
  )
  try:
    resp = requests.get(url, timeout=15)
    resp.raise_for_status()
    daily = resp.json().get("daily", {})
    return {
        "temp_max": daily.get("temperature_2m_max", ["—"])[0],
        "temp_min": daily.get("temperature_2m_min", ["—"])[0],
        "radiation": daily.get("shortwave_radiation_sum", ["—"])[0],  # MJ/m²
        "uv": daily.get("uv_index_max", ["—"])[0],
    }
  except Exception as e:
    return {"error": str(e)}


def fetch_news_for_topic(
    ddg_query: str, rss_url: str, max_items: int = 5
) -> list[dict]:
  items = []
  # 1. بحث DuckDuckGo الإخباري للأسبوع الأخير
  try:
    with DDGS() as ddgs:
      for r in ddgs.news(ddg_query, timelimit="w", max_results=max_items):
        title = clean_text(r.get("title", ""))
        if title:
          items.append({
              "title": title,
              "url": (r.get("url") or r.get("href") or "").strip(),
              "snippet": clean_text(r.get("body", "")),
              "date": (r.get("date") or "").strip(),
              "source": (r.get("source") or "").strip(),
          })
  except Exception:
    pass

  # 2. دعم من Google News RSS إذا كانت النتائج أقل من المطلوب
  if len(items) < 3:
    try:
      resp = requests.get(rss_url, timeout=15)
      resp.raise_for_status()
      root = ET.fromstring(resp.content)
      for item in root.findall(".//item")[:max_items]:
        title = clean_text(item.findtext("title") or "")
        link = (item.findtext("link") or "").strip()
        pub_date = (item.findtext("pubDate") or "").strip()
        src_el = item.find("source")
        source = clean_text(src_el.text) if src_el is not None else ""
        if title:
          items.append({
              "title": title,
              "url": link,
              "snippet": "",
              "date": pub_date,
              "source": source,
          })
    except Exception:
      pass

  # إزالة التكرار
  seen = set()
  unique = []
  for it in items:
    key = it["title"].lower()
    if key not in seen:
      seen.add(key)
      unique.append(it)
  return unique[:max_items]


def build_txt_report(
    now_str: str, weather: dict, all_news: dict[str, list[dict]]
) -> str:
  lines = [
      "=" * 70,
      "🌱 النشرة اليومية للطاقات المتجددة ومعايير الاختبار الكهروضوئية",
      f"تاريخ التوليد: {now_str}",
      "=" * 70,
      "",
      "☀️ مؤشرات الطقس والإشعاع الشمسي اليوم (الجزائر العاصمة - بوزريعة / بن عكنون):",
  ]
  if "error" in weather:
    lines.append(f"   - تعذر جلب بيانات الأرصاد: {weather['error']}")
  else:
    lines.append(
        f"   - الحرارة: {weather['temp_min']}°C إلى {weather['temp_max']}°C | "
        f"الإشعاع الشمسي التراكمي: {weather['radiation']} MJ/m² | "
        f"مؤشر الأشعة فوق البنفسجية الأقصى: {weather['uv']}"
    )
  lines.append("")

  for key, meta in TOPICS.items():
    lines.append("-" * 70)
    lines.append(meta["title"])
    lines.append("-" * 70)
    news_list = all_news.get(key, [])
    if not news_list:
      lines.append("   لا توجد مستجدات مسجلة في هذا القسم اليوم.\n")
      continue
    for idx, item in enumerate(news_list, 1):
      lines.append(f"{idx}. {item['title']}")
      info = " | ".join([x for x in [item["source"], item["date"]] if x])
      if info:
        lines.append(f"   المصدر: {info}")
      if item["snippet"]:
        lines.append(f"   الملخص: {item['snippet']}")
      if item["url"]:
        lines.append(f"   الرابط: {item['url']}")
      lines.append("")

  return "\n".join(lines)


def build_html_dashboard(
    now_str: str, weather: dict, all_news: dict[str, list[dict]]
) -> str:
  """توليد صفحة HTML أنيقة تصلح للإيميل وللعرض المباشر على GitHub Pages."""
  weather_html = (
      "<p>تعذر جلب بيانات الأرصاد اليوم.</p>"
      if "error" in weather
      else f"""
        <div class="weather-grid">
            <div class="metric"><span>🌡️ الحرارة</span><strong>{weather['temp_min']}° / {weather['temp_max']}°C</strong></div>
            <div class="metric"><span>☀️ الإشعاع الشمسي</span><strong>{weather['radiation']} MJ/m²</strong></div>
            <div class="metric"><span>🔆 مؤشر UV الأقصى</span><strong>{weather['uv']}</strong></div>
        </div>
        """
  )

  sections_html = []
  for key, meta in TOPICS.items():
    cards = []
    for item in all_news.get(key, []):
      meta_info = " • ".join([x for x in [item["source"], item["date"]] if x])
      snippet_html = (
          f"<p class='snippet'>{html.escape(item['snippet'])}</p>"
          if item["snippet"]
          else ""
      )
      cards.append(f"""
            <article class="card">
                <h3><a href="{html.escape(item['url'])}" target="_blank">{html.escape(item['title'])}</a></h3>
                <div class="meta">{html.escape(meta_info)}</div>
                {snippet_html}
            </article>
            """)
    if not cards:
      cards.append("<p class='empty'>لا توجد مستجدات حديثة في هذا القسم.</p>")

    sections_html.append(f"""
        <section class="topic-section">
            <h2>{meta['title']}</h2>
            {''.join(cards)}
        </section>
        """)

  return f"""<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>مرصد الطاقات المتجددة والمعايير الكهروضوئية</title>
    <style>
        body {{ font-family: 'Segoe UI', Tahoma, Arial, sans-serif; background: #f4f7f6; color: #1e293b; margin: 0; padding: 20px; line-height: 1.6; }}
        .container {{ max-width: 860px; margin: auto; background: #ffffff; border-radius: 14px; padding: 28px; box-shadow: 0 6px 24px rgba(0,0,0,0.06); }}
        header {{ border-bottom: 2px solid #e2e8f0; padding-bottom: 16px; margin-bottom: 24px; }}
        header h1 {{ margin: 0 0 6px; color: #0f766e; font-size: 24px; }}
        header .date {{ color: #64748b; font-size: 14px; }}
        .weather-box {{ background: linear-gradient(135deg, #ecfdf5, #f0f9ff); border: 1px solid #bae6fd; border-radius: 10px; padding: 16px; margin-bottom: 24px; }}
        .weather-box h2 {{ margin: 0 0 12px; font-size: 16px; color: #0369a1; }}
        .weather-grid {{ display: flex; flex-wrap: wrap; gap: 12px; }}
        .metric {{ flex: 1; min-width: 150px; background: #fff; padding: 10px 14px; border-radius: 8px; border: 1px solid #e0f2fe; }}
        .metric span {{ display: block; font-size: 13px; color: #475569; }}
        .metric strong {{ font-size: 18px; color: #0f172a; }}
        .topic-section {{ margin-bottom: 28px; }}
        .topic-section h2 {{ color: #0f766e; font-size: 19px; border-right: 4px solid #14b8a6; padding-right: 10px; }}
        .card {{ background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 10px; padding: 14px 18px; margin-bottom: 12px; }}
        .card h3 {{ margin: 0 0 6px; font-size: 16px; }}
        .card h3 a {{ color: #0284c7; text-decoration: none; }}
        .card h3 a:hover {{ text-decoration: underline; }}
        .meta {{ font-size: 12px; color: #64748b; margin-bottom: 6px; }}
        .snippet {{ margin: 0; font-size: 14px; color: #334155; }}
        footer {{ text-align: center; font-size: 12px; color: #94a3b8; border-top: 1px solid #e2e8f0; padding-top: 14px; margin-top: 20px; }}
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>🌱 المرصد الآلي للطاقات المتجددة والمعايير الكهروضوئية</h1>
            <div class="date">آخر تحديث تلقائي: {now_str}</div>
        </header>
        <div class="weather-box">
            <h2>☀️ مؤشرات الإشعاع الشمسي والطقس اليوم (الجزائر العاصمة)</h2>
            {weather_html}
        </div>
        {''.join(sections_html)}
        <footer>تم التوليد والأرشفة آلياً عبر GitHub Actions بدون مفاتيح API خارجية</footer>
    </div>
</body>
</html>
"""


def send_email(html_body: str, txt_filepath: str, date_stamp: str):
  sender_email = os.getenv("SENDER_EMAIL")
  receiver_email = os.getenv("RECEIVER_EMAIL")
  app_password = os.getenv("EMAIL_APP_PASSWORD")

  if not sender_email or not receiver_email or not app_password:
    print("ℹ️ بيانات البريد غير مضبوطة، تم الاكتفاء بالأرشفة المحلية.")
    return

  msg = MIMEMultipart()
  msg["From"] = sender_email
  msg["To"] = receiver_email
  msg["Subject"] = Header(
      f"🌱 نشرة الطاقات المتجددة والمعايير الكهروضوئية ({date_stamp})",
      "utf-8",
  )

  # محتوى HTML منسق يظهر مباشرة في Gmail
  msg.attach(MIMEText(html_body, "html", "utf-8"))

  # إرفاق ملف TXT الأرشيفي
  with open(txt_filepath, "rb") as f:
    part = MIMEBase("text", "plain", charset="utf-8")
    part.set_payload(f.read())
  encoders.encode_base64(part)
  part.add_header(
      "Content-Disposition",
      f'attachment; filename="{os.path.basename(txt_filepath)}"',
  )
  msg.attach(part)

  try:
    with smtplib.SMTP("smtp.gmail.com", 587, timeout=30) as server:
      server.starttls()
      server.login(sender_email, app_password)
      server.sendmail(sender_email, receiver_email, msg.as_string())
    print("✅ تم إرسال النشرة المنسقة (HTML + TXT) إلى بريدك بنجاح!")
  except Exception as e:
    print(f"❌ خطأ في إرسال البريد: {e}")


if __name__ == "__main__":
  now_utc = datetime.now(timezone.utc)
  date_stamp = now_utc.strftime("%Y-%m-%d")
  now_str = now_utc.strftime("%Y-%m-%d %H:%M UTC")

  print("## 🚀 جاري تشغيل المرصد المتكامل... ##")
  weather_data = fetch_solar_weather()
  collected_news = {
      key: fetch_news_for_topic(meta["ddg"], meta["rss"], max_items=5)
      for key, meta in TOPICS.items()
  }

  # 1. إنشاء مجلد الأرشيف وحفظ ملف TXT
  os.makedirs("archive", exist_ok=True)
  txt_path = os.path.join("archive", f"report_{date_stamp}.txt")
  txt_content = build_txt_report(now_str, weather_data, collected_news)
  with open(txt_path, "w", encoding="utf-8") as f:
    f.write(txt_content)
  print(f"📁 تم حفظ الأرشيف النصي: {txt_path}")

  # 2. إنشاء وتحديث صفحة الويب في docs/index.html لعرضها عبر GitHub Pages
  os.makedirs("docs", exist_ok=True)
  html_path = os.path.join("docs", "index.html")
  html_content = build_html_dashboard(now_str, weather_data, collected_news)
  with open(html_path, "w", encoding="utf-8") as f:
    f.write(html_content)
  print(f"🌐 تم تحديث لوحة العرض: {html_path}")

  # 3. إرسال النشرة عبر البريد الإلكتروني
  send_email(html_content, txt_path, date_stamp)
