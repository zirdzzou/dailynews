import os
import smtplib
from email.header import Header
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from crewai import Agent, Crew, Process, Task
from crewai_tools import SerperDevTool

# ==========================================
# 1. ضبط متغيرات البيئة ومفاتيح الأمان
# ==========================================
os.environ["OPENAI_API_KEY"] = os.getenv("OPENAI_API_KEY", "YOUR_OPENAI_API_KEY")
os.environ["SERPER_API_KEY"] = os.getenv("SERPER_API_KEY", "YOUR_SERPER_API_KEY")

# إعدادات البريد الإلكتروني
SENDER_EMAIL = os.getenv("SENDER_EMAIL", "your_email@gmail.com")
RECEIVER_EMAIL = os.getenv("RECEIVER_EMAIL", "receiver_email@gmail.com")
EMAIL_APP_PASSWORD = os.getenv(
    "EMAIL_APP_PASSWORD", "YOUR_GMAIL_APP_PASSWORD"
)  # كلمة مرور التطبيق من Google


# ==========================================
# 2. دالة إرسال التقرير عبر البريد الإلكتروني
# ==========================================
def send_email_report(report_text):
  msg = MIMEMultipart()
  msg["From"] = SENDER_EMAIL
  msg["To"] = RECEIVER_EMAIL
  msg["Subject"] = Header(
      "🌿 التقرير اليومي للطاقات المتجددة (عالمي و جزائري)", "utf-8"
  )

  # محتوى الرسالة بصيغة نصية أو HTML مبسط
  body = (
      "مرحباً،\n\nإليك تقرير الطاقات المتجددة ليومنا هذا:\n\n"
      + str(report_text)
  )
  msg.attach(MIMEText(body, "plain", "utf-8"))

  try:
    # الاتصال بخادم Gmail الآمن
    server = smtplib.SMTP("smtp.gmail.com", 587)
    server.starttls()
    server.login(SENDER_EMAIL, EMAIL_APP_PASSWORD)
    server.sendmail(SENDER_EMAIL, RECEIVER_EMAIL, msg.as_string())
    server.quit()
    print("✅ تم إرسال التقرير عبر البريد الإلكتروني بنجاح!")
  except Exception as e:
    print(f"❌ حدث خطأ أثناء إرسال البريد الإلكتروني: {e}")


# ==========================================
# 3. إعداد أدوات والوكلاء (CrewAI)
# ==========================================
search_tool = SerperDevTool()

# وكيل البحث عن الأخبار
news_searcher = Agent(
    role="باحث متخصص في أخبار الطاقات المتجددة",
    goal=(
        "البحث بدقة عن أحدث أخبار الطاقات المتجددة ومشاريع الطاقة الشمسية"
        " وطاقة الرياح والهيدروجين الأخضر في العالم وفي الجزائر."
    ),
    backstory="""أنت صحفي وباحث تقني خبير في رصد أحدث المشاريع، 
    الاتفاقيات، والاختراقات التكنولوجية في قطاع الطاقة المتجددة، ولديك تركيز خاص على منطقة شمال إفريقيا والجزائر.""",
    tools=[search_tool],
    verbose=True,
)

# وكيل صياغة التقارير
report_writer = Agent(
    role="محرر تقارير طاقة محترف",
    goal="تحويل الأخبار الخام والبيانات المستخرجة إلى تقرير يومي منظم، جذاب، وباللغة العربية الفصحى.",
    backstory="""أنت محرر اقتصادي وتقني متميز، تبرع في تبسيط المعلومات المعقدة، 
    وتسليط الضوء على الفرص الاستثمارية والتطورات التقنية في قالب احترافي.""",
    verbose=True,
)

# ==========================================
# 4. تعريف المهام (Tasks)
# ==========================================
search_task = Task(
    description="""ابحث في شبكة الويب عن أحدث أخبار الطاقات المتجددة الحديثة. 
    قم بتضمين:
    1. أبرز التطورات العالمية في الطاقة المتجددة (شمسية، رياح، تخزين الطاقة).
    2. المستجدات والمشاريع الخاصة بالجزائر في مجال الطاقات المتجددة (مثل مشاريع الطاقة الشمسية، خطط سوناطراك أو سونلغاز أو وزارة الطاقة).""",
    expected_output=(
        "قائمة بالأخبار الخام والروابط والعناوين الحديثة المتعلقة بالطاقة"
        " المتجددة عالمياً وفي الجزائر."
    ),
    agent=news_searcher,
)

write_task = Task(
    description="""اعتماداً على نتائج البحث المقدمة، قم بإنشاء تقرير يومي احترافي ومنسق بصيغة Markdown.
    يجب أن يحتوي التقرير على الأقسام التالية:
    - 🌍 **المشهد العالمي للطاقة المتجددة** (أهم العناوين والابتكارات).
    - 🇩🇿 **الجزائر والطاقات المتجددة** (آخر المشاريع والمستجدات المحلية).
    - 💡 **رؤية تحليلية سريعة** حول انعكاسات هذه الأخبار.""",
    expected_output="تقرير نهائي احترافي ومرتب باللغة العربية وجاهز للنشر.",
    agent=report_writer,
)

# تجميع الفريق
renewable_crew = Crew(
    agents=[news_searcher, report_writer],
    tasks=[search_task, write_task],
    process=Process.sequential,
    verbose=True,
)


# ==========================================
# 5. التنفيذ الرئيسي
# ==========================================
if __name__ == "__main__":
  print("## جاري تشغيل وكيل أخبار الطاقات المتجددة... 🚀 ##")

  # بدء تنفيذ مهام الوكيل
  final_report = renewable_crew.kickoff()

  print("\n\n########################")
  print("## التقرير النهائي الصادر:")
  print("########################\n")
  print(final_report)

  # إرسال التقرير إلى البريد الإلكتروني تلقائياً
  send_email_report(final_report)