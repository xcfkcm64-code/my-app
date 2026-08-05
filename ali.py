import datetime
import json
import os
import streamlit as st

DATA_FILE = "tasks.json"


def load_tasks():
  if os.path.exists(DATA_FILE):
    try:
      with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)
    except:
      return []
  return []


def save_tasks_to_file(tasks):
  with open(DATA_FILE, "w", encoding="utf-8") as f:
    json.dump(tasks, f, ensure_ascii=False, indent=4)


st.set_page_config(
    page_title="مسار - مدير المهام الذكي والزمني",
    page_icon="⚡",
    layout="centered",
)

# واجهة جذابة
st.image(
    "https://images.unsplash.com/photo-1517841905240-472988babdf9?w=800&auto=format&fit=crop&q=60",
    use_container_width=True,
)
st.title("⚡ مسار | نظام إدارة الوقت والمهام الذكي")

# جلب التاريخ الحالي الحقيقي
now = datetime.datetime.now()
today_date_str = now.strftime("%Y-%m-%d")

# تحميل المهام
if "tasks" not in st.session_state:
  st.session_state.tasks = load_tasks()

# --- حساب الساعات المتبقية لمنتصف الليل بدقة ---
midnight = datetime.datetime.combine(
    now.date() + datetime.timedelta(days=1), datetime.time(0, 0)
)
remaining_seconds = (midnight - now).total_seconds()
remaining_hours = int(remaining_seconds // 3600)
remaining_minutes = int((remaining_seconds % 3600) // 60)

st.sidebar.title("🛠️ لوحة التحكم الزمنية")
st.sidebar.info(
    f"📅 **تاريخ اليوم:** {today_date_str}\n⏰ **الوقت الحالي:**"
    f" {now.strftime('%I:%M %p')}\n⏳ **المتبقي لمنتصف الليل:**"
    f" `{remaining_hours}س` و `{remaining_minutes}د`"
)

# مفاجأة 1: وضع التركيز في الشريط الجانبي
focus_mode = st.sidebar.checkbox("🎯 تفعيل وضع التركيز السينمائي")
if focus_mode:
  st.sidebar.success(
      "وضع التركيز مفعل! ابتعد عن المشتتات وأنجز مهمتك الحالية."
  )
  quran_or_quote = "﴿وَمَنْ يَتَّقِ اللَّهَ يَجْعَلْ لَهُ مَخْرَجًا﴾ [الطلاق: 2]"
  st.sidebar.markdown(f"💡 **رسالة إلهام لك:**\n> {quran_or_quote}")

# --- إدخال المهام مع تاريخها التلقائي ---
st.markdown("---")
new_task = st.text_input("✍️ ما هي المهمة التي تريد تسجيلها؟")

c1, c2 = st.columns([1, 1])
if c1.button("➕ إضافة المهمة لليوم الحالي", type="primary"):
  if new_task.strip():
    st.session_state.tasks.append({
        "text": new_task.strip(),
        "completed": False,
        "date": today_date_str,
        "time": now.strftime("%I:%M %p"),
    })
    save_tasks_to_file(st.session_state.tasks)
    st.toast("تم حفظ المهمة وتوثيقها بنجاح!", icon="🚀")
    st.rerun()
  else:
    st.warning("الرجاء كتابة اسم المهمة.")

if c2.button("🗑️ حذف جميع السجلات"):
  st.session_state.tasks = []
  save_tasks_to_file(st.session_state.tasks)
  st.rerun()

st.markdown("---")
st.subheader("📅 مهام اليوم والمهام المرحّلة")

if not st.session_state.tasks:
  st.info("لا توجد مهام مسجلة حالياً. أضف مهمتك الأولى بالأعلى!")

completed_count = 0
pending_count = 0

for i, task in enumerate(st.session_state.tasks):
  # التحقق مما إذا كانت المهمة تعود ليوم قديم ولم تنجز (تتحول تلقائياً لمهام اليوم التالي)
  task_date = task.get("date", today_date_str)
  is_old_pending = (not task["completed"]) and (task_date < today_date_str)

  prefix_label = ""
  if is_old_pending:
    prefix_label = "📌 [مرحلة من أمس] "

  col1, col2, col3 = st.columns([0.62, 0.19, 0.19])

  is_done = col1.checkbox(
      f"{prefix_label}{task['text']}  *(سجلت: {task['date']} - {task['time']})*",
      value=task["completed"],
      key=f"task_{i}",
  )

  if task["completed"] != is_done:
    st.session_state.tasks[i]["completed"] = is_done
    save_tasks_to_file(st.session_state.tasks)
    st.rerun()

  if is_done:
    completed_count += 1
  else:
    pending_count += 1

  # زر ترحيل يدوي لليوم القادم
  if col2.button("🔄 ترحيل للغد", key=f"postpone_{i}"):
    next_day = (now + datetime.timedelta(days=1)).strftime("%Y-%m-%d")
    st.session_state.tasks[i]["date"] = next_day
    save_tasks_to_file(st.session_state.tasks)
    st.success("تم ترحيل المهمة لليوم التالي بنجاح!")
    st.rerun()

  if col3.button("❌ حذف", key=f"delete_{i}"):
    del st.session_state.tasks[i]
    save_tasks_to_file(st.session_state.tasks)
    st.rerun()

# --- مفاجأة 2: نظام الأوسمة الذكية وتقييم الأداء التفاعلي ---
st.markdown("---")
st.subheader("🏆 لوحة الأوسمة وتقييم الإنتاجية الخارق")

total_tasks = len(st.session_state.tasks)
if total_tasks > 0:
  progress_percent = int((completed_count / total_tasks) * 100)
  st.progress(progress_percent / 100)

  # منح أوسمة بناءً على نسبة الإنجاز والوقت المتبقي
  if progress_percent == 100:
    st.balloons()
    st.success(
        "🥇 **وسام الأستاذية:** لقد أتممت مهامك بنجاح كامل قبل منتصف الليل!"
        " أنت إنسان منظم ومذهل."
    )
  elif progress_percent >= 60:
    st.info(
        f"🥈 **وسام المثابرة:** نسبة إنجازك `{progress_percent}%`. أنت تسيطر"
        " على الوقت ببراعة، واصل حتى النهاية!"
    )
  else:
    st.warning(
        f"🥉 **وسام التحدي:** نسبة إنجازك `{progress_percent}%`. الوقت ينفد"
        f" خلال `{remaining_hours} ساعة`، شد حيلك لترفع رصيدك!"
    )
else:
  st.write("أضف مهامك لتبدأ في جمع الأوسمة والنقاط اليومية!")

st.markdown(
    f"📊 **الملخص المالي/الزمني:** المنجزة (`{completed_count}`) | المتبقية"
    f" (`{pending_count}`) | المجموع (`{total_tasks}`)"
)