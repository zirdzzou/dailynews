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

# استعلامات البحث عن الأخبار الحديثة
QUERIES = {
    "global": "renewable energy solar wind battery storage",
    "algeria": "الطاقات المتجددة الجزائر الطاقة الشمسية سونلغاز سوناطراك",
}

# خلاصات Google News RSS للأخبار الحديثة (آخر 7 أيام عبر when:7d)
RSS_FEEDS = {
    "global": (
        "https://news.google.com/rss/search?q=renewable+energy+solar+wind+when:7d&hl=en-US&gl=US&ceid=US:en"
    ),
    "algeria": (
        "https://news.google.com/rss/search?q=%D8%A7%D9%84%D8%B7%D8%A7%D9%82%D8%A7%D8%AA+%D8%A7%D9%84%D9%85%D8%AA%D8%AC%D8%AF%D8%AF%D8%A9+%D8%A7%D9%84%D8%AC%D8%B2%D8%A7%D8%A6%D8%B1+when:30d&hl=ar&gl=DZ&ceid=DZ:ar"
    ),
}


def clean_html_text(raw_text: str) -> str:
  """تنظيف النصوص من وسوم HTML والرموز الزائدة لتبدو نظيفة في ملف TXT."""
  if not raw_text:
    return ""
  unescaped = html.unescape(raw_text)
  no_tags = re.sub(r"<[^>]+>", " ", unescaped)
  cleaned = re.sub(r"\s+", " ", no_tags).strip()
  return cleaned


def fetch_recent_ddg_news(query: str, max_results: int = 5) -> list[dict]:
  """جلب الأخبار الحديثة من تبويب الأخبار في DuckDuckGo."""
  items = []
  try:
    with DDGS() as ddgs:
      # timelimit="w" يجلب أخبار الأسبوع الأخير فقط (مما يبعد المقالات القديمة مثل 2023 و2024)
      for r in ddgs.news(query, timelimit="w", max_results=max_results):
        title = clean_html_text(r.get("title", ""))
        url = (r.get("url") or r.get("href") or "").strip()
        snippet = clean_html_text(r.get("body", ""))
        date_str = (r.get("date") or "").strip()
        source = (r.get("source") or "").strip()
        if title:
          items.append({
              "title": title,
              "url": url,
              "snippet": snippet,
              "date": date_str,
              "source": source,
          })
  except Exception as e:
    print(f"⚠️ تنبيه في بحث DuckDuckGo News ({query}): {e}")
  return items


def fetch_rss_items(feed_url: str, limit: int = 5) -> list[dict]:
  """جلب الأخبار الحديثة من Google News RSS وتنظيفها."""
  items = []
  try:
    resp = requests.get(feed_url, timeout=15)
    resp.raise_for_status()
    root = ET.fromstring(resp.content)
    for item in root.findall(".//item")[:limit]:
      title = clean_html_text(item.findtext("title") or "")
      link = (item.findtext("link") or "").strip()
      pub_date = (item.findtext("pubDate") or "").strip()
      source_el = item.find("source")
      source = clean_html_text(source_el.text) if source_el is not None else ""
      if title:
        items.append({
            "title": title,
            "url": link,
            "snippet": "",
            "date": pub_date,
            "source": source,
        })
  except Exception as e:
    print(f"⚠️ تنبيه في جلب RSS: {e}")
  return items


def format_section_txt(section_title: str, items: list[dict]) -> str:
  separator = "=" * 65
  lines = [separator, section_title, separator, ""]

  if not items:
    lines.append("- لا توجد أخبار حديثة متاحة حالياً في هذا القسم.")
    lines.append("")
    return "\n".join(lines)

  for idx, item in enumerate(items, start=1):
    title = item.get("title") or "بدون عنوان"
    source = item.get("source") or ""
    date_str = item.get("date") or ""
    snippet = item.get("snippet") or ""
    url = item.get("url") or ""

    lines.append(f"{idx}. {title}")
    meta = [m for m in [source, date_str] if m]
    if meta:
      lines.append(f"   المصدر والتاريخ: {' | '.join(meta)}")
    if snippet:
      lines.append(f"   الملخص: {snippet}")
    if url:
      lines.append(f"   الرابط: {url}")
    lines.append("-" * 45)
  lines.append("")
  return "\n".join(lines)


def build_report_and_save_txt() -> tuple[str, str]:
  now_utc = datetime.now(timezone.utc)
  date_stamp = now_utc.strftime("%Y-%m-%d")
  now_str = now_utc.strftime("%Y-%m-%d %H:%M UTC")

  # جلب الأخبار الحديثة فقط
  global_news = fetch_recent_ddg_news(QUERIES["global"], max_results=5)
  if len(global_news) < 3:
    global_news.extend(fetch_rss_items(RSS_FEEDS["global"], limit=5))

  algeria_news = fetch_recent_ddg_news(QUERIES["algeria"], max_results=5)
  if len(algeria_news) < 3:
    algeria_news.extend(fetch_rss_items(RSS_FEEDS["algeria"], limit=5))

  # إزالة التكرار إن وجد بناءً على العنوان
  def deduplicate(news_list: list[dict]) -> list[dict]:
    seen = set()
    unique = []
    for n in news_list:
      key = n["title"].lower()
      if key not in seen:
        seen.add(key)
        unique.append(n)
    return unique[:6]

  global_news = deduplicate(global_news)
  algeria_news = deduplicate(algeria_news)

  report_parts = [
      "🌱 تقرير أخبار الطاقات المتجددة اليومي (أحدث العناوين والأخبار)",
      f"تاريخ التوليد: {now_str}",
      "",
      format_section_txt(
          "1. أبرز العناوين والأخبار العالمية في الطاقات المتجددة", global_news
      ),
      format_section_txt(
          "2. أحدث المستجدات والمشاريع في الجزائر", algeria_news
      ),
      "ملاحظة: تم تجميع هذه الأخبار آلياً وتصفيتها للتركيز على المستجدات الحديثة.",
  ]
  report_text = "\n".join(report_parts)

  # حفظ التقرير في ملف TXT
  filename = f"renewable_news_{date_stamp}.txt"
  with open(filename, "w", encoding="utf-8") as f:
    f.write(report_text)

  print(f"📄 تم توليد ملف التقرير بنجاح: {filename}")
  return report_text, filename


def send_email_with_txt_attachment(report_content: str, txt_filepath: str):
  """إرسال التقرير في نص الرسالة + إرفاق ملف TXT في البريد الإلكتروني."""
  sender_email = os.getenv("SENDER_EMAIL")
  receiver_email = os.getenv("RECEIVER_EMAIL")
  app_password = os.getenv("EMAIL_APP_PASSWORD")

  if not sender_email or not receiver_email or not app_password:
    print(
        "ℹ️ لم يتم ضبط متغيرات البريد الإلكتروني، تم حفظ الملف محلياً فقط."
    )
    return

  msg = MIMEMultipart()
  msg["From"] = sender_email
  msg["To"] = receiver_email
  msg["Subject"] = Header(
      f"🌱 نشرة أخبار الطاقات المتجددة - {os.path.basename(txt_filepath)}",
      "utf-8",
  )

  # نص الرسالة في البريد
  email_body = (
      "مرحباً،\n\n"
      "مرفق طي هذا البريد ملف نصي (.txt) يتضمن أحدث العناوين والأخبار في مجال"
      " الطاقات المتجددة عالمياً وفي الجزائر.\n\n"
      + report_content
  )
  msg.attach(MIMEText(email_body, "plain", "utf-8"))

  # إرفاق ملف TXT
  with open(txt_filepath, "rb") as attachment:
    part = MIMEBase("text", "plain", charset="utf-8")
    part.set_payload(attachment.read())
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
    print(
        f"✅ تم إرسال البريد الإلكتروني مرفقاً بملف {txt_filepath} بنجاح!"
    )
  except Exception as e:
    print(f"❌ تعذر إرسال البريد الإلكتروني: {e}")


if __name__ == "__main__":
  print("## 🚀 جاري جلب أحدث الأخبار وتوليد ملف TXT... ##")
  report_text, generated_file = build_report_and_save_txt()
  print("\n" + report_text + "\n")
  send_email_with_txt_attachment(report_text, generated_file)
