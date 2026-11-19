import os
import smtplib
from email.header import Header
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from crewai import Agent, Crew, LLM, Task
from crewai.tools import tool
from dotenv import load_dotenv

load_dotenv()


def check_required_env_vars():
  if not os.getenv("GROQ_API_KEY"):
    raise EnvironmentError(
        "❌ متغير البيئة GROQ_API_KEY مفقود! أضفه في GitHub Secrets أو ملف .env"
    )


check_required_env_vars()

# 1. نموذج Groq المجاني عبر المزوّد المدمج openai مع base_url
groq_llm = LLM(
    model="openai/llama-3.3-70b-versatile",
    base_url="https://api.groq.com/openai/v1",
    api_key=os.getenv("GROQ_API_KEY").strip(),
)


# 2. أداة بحث مجانية بالكامل عبر DuckDuckGo بدون أي API Key إضافي
@tool("free_web_search")
def free_web_search(query: str) -> str:
  """يبحث في الويب عن أحدث الأخبار والمعلومات باستخدام DuckDuckGo دون الحاجة لمفتاح API."""
  try:
    from ddgs import DDGS

    results = []
    with DDGS() as ddgs:
      for r in ddgs.text(query, max_results=5):
        title = r.get("title", "")
        href = r.get("href", "")
        body = r.get("body", "")
        results.append(f"- العنوان: {title}\n  الرابط: {href}\n  الملخص: {body}")
    return "\n\n".join(results) if results else "لم يتم العثور على نتائج."
  except Exception as e:
    return f"تعذر إجراء البحث حالياً: {e}"


# 3. وكيل البحث والتحليل
renewable_researcher = Agent(
    role="باحث متخصص في أخبار الطاقات المتجددة",
    goal=(
        "جمع أحدث الأخبار العالمية والمحلية في الجزائر حول الطاقات المتجددة"
        " وتلخيصها بدقة واحترافية."
    ),
    backstory=(
        "خبير مخضرم في تحليل أسواق الطاقة والتقنيات النظيفة، يتابع باستمرار"
        " التطورات الحديثة في الطاقة الشمسية، الرياح، وتخزين الطاقة، بالإضافة إلى"
        " المشاريع الاستراتيجية في الجزائر."
    ),
    tools=[free_web_search],
    llm=groq_llm,
    verbose=True,
)

# 4. المهمة البحثية
research_task = Task(
    description=(
        "ابحث في شبكة الويب عن أحدث أخبار الطاقات المتجددة.\nقم بتضمين:\n1."
        " أبرز التطورات العالمية في الطاقة الشمسية، الرياح، وتخزين الطاقة.\n2."
        " المستجدات والمشاريع الخاصة بالجزائر في مجال الطاقات المتجددة (مثل مشاريع"
        " الطاقة الشمسية، خطط سوناطراك أو سونلغاز أو وزارة الطاقة).\n"
        "اكتب التقرير بلغة عربية فصحى احترافية ومقسماً بشكل منظم."
    ),
    expected_output=(
        "تقرير احترافي ومنظم باللغة العربية يتضمن الأقسام التالية:\n- مقدمة"
        " قصيرة\n- التطورات العالمية\n- المستجدات والمشاريع في الجزائر\n- خاتمة"
        " ومؤشرات"
    ),
    agent=renewable_researcher,
)

# 5. تجميع فريق العمل
renewable_crew = Crew(
    agents=[renewable_researcher],
    tasks=[research_task],
    verbose=True,
)


# 6. إرسال التقرير عبر البريد الإلكتروني (اختياري؛ يُتخطى تلقائياً إذا لم تُضبط بيانات البريد)
def send_email_report(report_content: str):
  sender_email = os.getenv("SENDER_EMAIL")
  receiver_email = os.getenv("RECEIVER_EMAIL")
  app_password = os.getenv("EMAIL_APP_PASSWORD")

  if not sender_email or not receiver_email or not app_password:
    print(
        "⚠️ معلومات البريد الإلكتروني غير مضبوطة، تم تخطي الإرسال عبر البريد"
        " والاكتفاء بطباعة التقرير."
    )
    return

  msg = MIMEMultipart()
  msg["From"] = sender_email
  msg["To"] = receiver_email
  msg["Subject"] = Header(
      "🌱 تقرير أخبار الطاقات المتجددة اليومي - AI Agent", "utf-8"
  )
  msg.attach(MIMEText(report_content, "plain", "utf-8"))

  try:
    print("📧 جاري إرسال التقرير إلى بريدك الإلكتروني...")
    with smtplib.SMTP("smtp.gmail.com", 587, timeout=30) as server:
      server.starttls()
      server.login(sender_email, app_password)
      server.sendmail(sender_email, receiver_email, msg.as_string())
    print("✅ تم إرسال البريد الإلكتروني بنجاح!")
  except Exception as e:
    print(f"❌ حدث خطأ أثناء إرسال البريد الإلكتروني: {e}")


if __name__ == "__main__":
  print("## 🚀 جاري تشغيل وكيل أخبار الطاقات المتجددة عبر Groq... ##")
  result = renewable_crew.kickoff()
  report_text = getattr(result, "raw", str(result))

  print("\n--- 📋 نص التقرير الناتج ---")
  print(report_text)
  print("---------------------------\n")

  send_email_report(report_text)
