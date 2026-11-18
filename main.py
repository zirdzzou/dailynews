import os
import smtplib
from email.header import Header
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from crewai import Agent, Crew, LLM, Task
from crewai_tools import SerperDevTool

# 1. إعداد نموذج Groq عبر توافقية OpenAI المباشرة (لا يحتاج لحزم إضافية)
groq_llm = LLM(
    model="openai/llama-3.3-70b-versatile",
    base_url="https://api.groq.com/openai/v1",
    api_key=os.getenv("GROQ_API_KEY"),
)

# 2. أداة البحث السريع عبر الويب
search_tool = SerperDevTool(n_results=5)

# 3. إعداد وكيل البحث والتحليل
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
    tools=[search_tool],
    llm=groq_llm,
    verbose=True,
)

# 4. تحديد المهمة البحثية
research_task = Task(
    description=(
        "ابحث في شبكة الويب عن أحدث أخبار الطاقات المتجددة الحديثة.\nقم بتضمين:\n1."
        " أبرز التطورات العالمية في الطاقة المتجددة (شمسية، رياح، تخزين الطاقة).\n2."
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

# 5. تجميع فريق العمل (الوكيل والمهمة)
renewable_crew = Crew(
    agents=[renewable_researcher], tasks=[research_task], verbose=True
)


# 6. دالة إرسال التقرير عبر البريد الإلكتروني (Gmail SMTP)
def send_email_report(report_content):
  sender_email = os.getenv("SENDER_EMAIL")
  receiver_email = os.getenv("RECEIVER_EMAIL")
  app_password = os.getenv("EMAIL_APP_PASSWORD")

  if not sender_email or not receiver_email or not app_password:
    print("⚠️ تحذير: معلومات البريد الإلكتروني غير متكاملة، لم يتم الإرسال.")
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
    server = smtplib.SMTP("smtp.gmail.com", 587)
    server.starttls()
    server.login(sender_email, app_password)
    server.sendmail(sender_email, receiver_email, msg.as_string())
    server.quit()
    print("✅ تم إرسال البريد الإلكتروني بنجاح!")
  except Exception as e:
    print(f"❌ حدث خطأ أثناء إرسال البريد الإلكتروني: {e}")


if __name__ == "__main__":
  print("## 🚀 جاري تشغيل وكيل أخبار الطاقات المتجددة عبر Groq المجاني... ##")

  final_report = renewable_crew.kickoff()

  print("\n--- 📋 نص التقرير الناتج ---")
  print(final_report)
  print("---------------------------\n")

  send_email_report(str(final_report))
