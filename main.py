from datetime import datetime, timezone
import os
import smtplib
from email.header import Header
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
import xml.etree.ElementTree as ET
from ddgs import DDGS
import requests

# استعلامات البحث المجانية عبر DuckDuckGo
QUERIES = {
    "global": (
        "renewable energy solar wind battery storage news 2026"
    ),
    "algeria": (
        "الطاقات المتجددة الجزائر الطاقة الشمسية سونلغاز سوناطراك"
    ),
}

# مصادر RSS احتياطية مجانية (لا تحتاج لأي مفتاح)
RSS_FEEDS = [
    (
        "https://news.google.com/rss/search?q=renewable+energy+solar+wind&hl=en-US&gl=US&ceid=US:en"
    ),
    (
        "https://news.google.com/rss/search?q=%D8%A7%D9%84%D8%B7%D8%A7%D9%82%D8%A7%D8%AA+%D8%A7%D9%84%D9%85%D8%AA%D8%AC%D8%AF%D8%AF%D8%A9+%D8%A7%D9%84%D8%AC%D8%B2%D8%A7%D8%A6%D8%B1&hl=ar&gl=DZ&ceid=DZ:ar"
    ),
]


def fetch_ddg_news(query: str, max_results: int = 5) -> list[dict]:
  """جلب نتائج بحث مجانية من DuckDuckGo دون أي API Key."""
  items = []
  try:
    with DDGS() as ddgs:
      for r in ddgs.text(query, max_results=max_results):
        items.append({
            "title": (r.get("title") or "").strip(),
            "url": (r.get("href") or "").strip(),
            "snippet": (r.get("body") or "").strip(),
        })
  except Exception as e:
    items.append({
        "title": "تنبيه أثناء البحث عبر DuckDuckGo",
        "url": "",
        "snippet": str(e),
    })
  return items


def fetch_rss_items(feed_url: str, limit: int = 4) -> list[dict]:
  """جلب أخبار من خلاصة RSS مباشرة كبديل أو داعم مجاني."""
  items = []
  try:
    resp = requests.get(feed_url, timeout=15)
    resp.raise_for_status()
    root = ET.fromstring(resp.content)
    for item in root.findall(".//item")[:limit]:
      title = (item.findtext("title") or "").strip()
      link = (item.findtext("link") or "").strip()
      desc = (item.findtext("description") or "").strip()
      if title:
        items.append({"title": title, "url": link, "snippet": desc})
  except Exception:
    pass
  return items


def format_section(title: str, items: list[dict]) -> str:
  lines = [f"## {title}", ""]
  if not items:
    lines.append("- لا توجد أخبار متاحة حالياً في هذا القسم.")
    lines.append("")
    return "\n".join(lines)

  for idx, item in enumerate(items, start=1):
    t = item.get("title") or "بدون عنوان"
    u = item.get("url") or ""
    s = item.get("snippet") or ""
    lines.append(f"{idx}. **{t}**")
    if s:
      lines.append(f"   - ملخص: {s}")
    if u:
      lines.append(f"   - المصدر: {u}")
    lines.append("")
  return "\n".join(lines)


def build_report() -> str:
  now_str = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

  global_news = fetch_ddg_news(QUERIES["global"], max_results=5)
  algeria_news = fetch_ddg_news(QUERIES["algeria"], max_results=5)

  # دعم إضافي من RSS في حال كانت نتائج البحث قليلة
  if len(global_news) < 2:
    global_news.extend(fetch_rss_items(RSS_FEEDS[0], limit=3))
  if len(algeria_news) < 2:
    algeria_news.extend(fetch_rss_items(RSS_FEEDS[1], limit=3))

  report_parts = [
      "# 🌱 تقرير أخبار الطاقات المتجددة اليومي (بدون API Key)",
      f"**تاريخ التوليد:** {now_str}",
      "",
      "## مقدمة قصيرة",
      (
          "تجميع آلي مجاني لأحدث المستجدات المتعلقة بالطاقات المتجددة"
          " (الشمسية، الرياح، وتخزين الطاقة) عالمياً وفي الجزائر دون الاعتماد"
          " على مفاتيح API خارجية للنماذج."
      ),
      "",
      format_section("التطورات العالمية في الطاقات المتجددة", global_news),
      format_section("المستجدات والمشاريع في الجزائر", algeria_news),
      "## خاتمة ومؤشرات",
      (
          f"- عدد العناصر المجمّعة للتطورات العالمية: {len(global_news)}\n"
          f"- عدد العناصر المجمّعة للجزائر: {len(algeria_news)}\n"
          "- تم توليد هذا التقرير تلقائياً عبر سكربت بايثون مستقل."
      ),
  ]
  return "\n".join(report_parts)


def send_email_report(report_content: str):
  """إرسال التقرير عبر البريد الإلكتروني إذا تم ضبط بيانات Gmail؛ وإلا يتم تخطيه."""
  sender_email = os.getenv("SENDER_EMAIL")
  receiver_email = os.getenv("RECEIVER_EMAIL")
  app_password = os.getenv("EMAIL_APP_PASSWORD")

  if not sender_email or not receiver_email or not app_password:
    print(
        "ℹ️ لم يتم ضبط متغيرات البريد الإلكتروني، تم الاكتفاء بعرض التقرير"
        " في السجل."
    )
    return

  msg = MIMEMultipart()
  msg["From"] = sender_email
  msg["To"] = receiver_email
  msg["Subject"] = Header(
      "🌱 تقرير أخبار الطاقات المتجددة اليومي", "utf-8"
  )
  msg.attach(MIMEText(report_content, "plain", "utf-8"))

  try:
    with smtplib.SMTP("smtp.gmail.com", 587, timeout=30) as server:
      server.starttls()
      server.login(sender_email, app_password)
      server.sendmail(sender_email, receiver_email, msg.as_string())
    print("✅ تم إرسال التقرير عبر البريد الإلكتروني بنجاح!")
  except Exception as e:
    print(f"❌ تعذر إرسال البريد الإلكتروني: {e}")


if __name__ == "__main__":
  print("## 🚀 جاري تشغيل التقرير المجاني بدون أي API Key... ##")
  final_report = build_report()
  print("\n" + final_report + "\n")
  send_email_report(final_report)
