import datetime
import json
import os
import random
import time
from zoneinfo import ZoneInfo
import streamlit as st

DATA_FILE = "tasks.json"
NOTES_FILE = "notes.json"

# --- ضبط المنطقة الزمنية لتوقيت بغداد ---
BAGHDAD_TZ = ZoneInfo("Asia/Baghdad")


# --- وظائف التخزين والحفظ التلقائي ---
def load_data(filepath, default_value):
  if os.path.exists(filepath):
    try:
      with open(filepath, "r", encoding="utf-8") as f:
        return json.load(f)
    except:
      return default_value
  return default_value


def save_data(filepath, data):
  with open(filepath, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=4)


# --- إعدادات الصفحة الأساسية ---
st.set_page_config(
    page_title="مسار - المتكامل لإدارة الوقت والمهام",
    page_icon="⚡",
    layout="wide",
)

# --- مفتاح الوضع الليلي والنهاري ---
theme_mode = st.sidebar.radio(
    "🎨 مظهر الواجهة:", ["🌙 ليلي (Dark)", "☀️ نهاري (Light)"]
)

if "🌙" in theme_mode:
  st.markdown(
      """
        <style>
        .stApp { background-color: #0f172a; color: #f8fafc; }
        .stButton>button { border-radius: 8px; }
        </style>
    """,
      unsafe_allow_html=True,
  )

# --- تغيير الصور المستمر والتلقائي ---
random_images = [
    "https://images.unsplash.com/photo-1517841905240-472988babdf9?w=1200&auto=format&fit=crop&q=80",
    "https://images.unsplash.com/photo-1484480974693-6ca0a78fb36b?w=1200&auto=format&fit=crop&q=80",
    "https://images.unsplash.com/photo-1507925921958-8a62f3d1a50d?w=1200&auto=format&fit=crop&q=80",
    "https://images.unsplash.com/photo-1434030216411-0b793f4b4173?w=1200&auto=format&fit=crop&q=80",
    "https://images.unsplash.com/photo-1499750310107-5fef28a66643?w=1200&auto=format&fit=crop&q=80",
]
st.image(random.choice(random_images), use_container_width=True)

st.title("⚡ مسار | نظام إدارة الإنتاجية الشامل")

# --- حساب الوقت المتبقي لمنتصف الليل (12:00 AM) بدقة حسب توقيت بغداد ---
now = datetime.datetime.now(BAGHDAD_TZ)
today_date_str = now.strftime("%Y-%m-%d")

midnight = datetime.datetime.combine(
    now.date() + datetime.timedelta(days=1),
    datetime.time(0, 0, 0),
    tzinfo=BAGHDAD_TZ,
)
remaining_diff = midnight - now
rem_hours, rem_remainder = divmod(int(remaining_diff.total_seconds()), 3600)
rem_minutes, rem_seconds = divmod(rem_remainder, 60)

st.sidebar.info(
    f"📅 **اليوم:** {today_date_str}\n\n"
    f"⏰ **الوقت الحالي (بغداد):** {now.strftime('%I:%M:%S %p')}\n\n"
    f"⏳ **المتبقي لـ 12 منتصف الليل:**\n"
    f"`{rem_hours}` ساعة و `{rem_minutes}` دقيقة"
)

# تحميل البيانات
if "tasks" not in st.session_state:
  st.session_state.tasks = load_data(DATA_FILE, [])
if "notes" not in st.session_state:
  st.session_state.notes = load_data(NOTES_FILE, "")

# --- إنشاء التبويبات الرئيسية ---
tab_tasks, tab_weekly, tab_pomodoro, tab_notes, tab_analytics = st.tabs([
    "📋 المهام اليومية",
    "📅 جدول الأسبوع",
    "⏱️ البومودورو والأصوات",
    "📝 المفكرة الجانبية",
    "📊 حاسبة الوقت والإنتاجية",
])

# ==================== TABS 1: المهام اليومية ====================
with tab_tasks:
  st.subheader("✍️ إضافة مهمة جديدة أو اختيار مهمة سريعة")

  # المساعد التفاعلي لإقترحات المهام
  st.caption("💡 **مقترحات سريعة بضغطة زر:**")
  col_s1, col_s2, col_s3, col_s4 = st.columns(4)
  quick_task = ""
  if col_s1.button("🏗️ دراسة خرسانة / هيدروليك"):
    quick_task = "دراسة وتلخيص مادة الهيدروليك والخرسانة"
  if col_s2.button("📦 جرد ومتابعة المستودع"):
    quick_task = "مراجعة وتحديث سجّلات جرد المواد في المستودع"
  if col_s3.button("🏋️‍♂️ الذهاب للتمارين الرياضية"):
    quick_task = "أداء تمارين الجيم اليومية"
  if col_s4.button("📖 قراءة ورد من القرآن"):
    quick_task = "قراءة الورد اليومي من القرآن الكريم"

  c_input, c_cat, c_dur = st.columns([0.5, 0.25, 0.25])
  task_text_val = quick_task if quick_task else ""
  new_task_text = c_input.text_input("عنوان المهمة:", value=task_text_val)
  category = c_cat.selectbox(
      "التصنيف:",
      [
          "🏗️ جامعة وهندسة",
          "📦 إدارة المستودع",
          "🎯 شخصي وصحة",
          "⚡ عام",
      ],
  )
  est_time = c_dur.number_input(
      "الوقت المتوقع (بالدقائق):", min_value=5, max_value=300, value=30, step=5
  )

  if st.button("➕ إضافة المهمة وحفظها", type="primary"):
    if new_task_text.strip():
      st.session_state.tasks.append({
          "text": new_task_text.strip(),
          "completed": False,
          "date": today_date_str,
          "time": now.strftime("%I:%M %p"),
          "category": category,
          "duration": est_time,
      })
      save_data(DATA_FILE, st.session_state.tasks)
      st.toast("تمت إضافة المهمة وحفظها!", icon="✅")
      st.rerun()

  st.markdown("---")
  st.subheader("📋 قائمة المهام اليومية")

  if not st.session_state.tasks:
    st.info("لا توجد مهام مسجلة. ابدأ بإضافة مهمتك الأولى!")

  for i, task in enumerate(st.session_state.tasks):
    t_date = task.get("date", today_date_str)
    is_old = (not task["completed"]) and (t_date < today_date_str)
    prefix = "📌 [مرحلة من أمس] " if is_old else ""

    col1, col2, col3, col4 = st.columns([0.5, 0.2, 0.15, 0.15])

    cat_tag = task.get("category", "⚡ عام")
    dur_tag = task.get("duration", 30)

    is_done = col1.checkbox(
        f"{prefix}**{task['text']}**  \n`{cat_tag}` | ⏱️ `{dur_tag} دقيقة` |"
        f" *(سجلت: {task['time']})*",
        value=task["completed"],
        key=f"t_{i}",
    )

    if task["completed"] != is_done:
      st.session_state.tasks[i]["completed"] = is_done
      save_data(DATA_FILE, st.session_state.tasks)
      st.rerun()

    if col2.button("🔄 ترحيل للغد", key=f"post_{i}"):
      next_d = (now + datetime.timedelta(days=1)).strftime("%Y-%m-%d")
      st.session_state.tasks[i]["date"] = next_d
      save_data(DATA_FILE, st.session_state.tasks)
      st.rerun()

    if col3.button("❌ حذف", key=f"del_{i}"):
      del st.session_state.tasks[i]
      save_data(DATA_FILE, st.session_state.tasks)
      st.rerun()

# ==================== TAB 2: جدول الأسبوع بالكامل ====================
with tab_weekly:
  st.subheader("📅 خطة الأسبوع الشاملة")
  days_map = {
      0: "الإثنين",
      1: "الثلاثاء",
      2: "الأربعاء",
      3: "الخميس",
      4: "الجمعة",
      5: "السبت",
      6: "الأحد",
  }

  today_weekday = now.weekday()
  start_of_week = now - datetime.timedelta(days=today_weekday)

  cols = st.columns(7)
  for idx in range(7):
    day_date = start_of_week + datetime.timedelta(days=idx)
    d_str = day_date.strftime("%Y-%m-%d")
    d_name = days_map[day_date.weekday()]

    with cols[idx]:
      st.markdown(f"### {d_name}\n`{d_str}`")
      day_tasks = [t for t in st.session_state.tasks if t.get("date") == d_str]
      if day_tasks:
        for dt in day_tasks:
          status = "✅" if dt["completed"] else "⏳"
          st.caption(f"{status} {dt['text']}")
      else:
        st.caption("— لا مهام —")

# ==================== TAB 3: البومودورو والأصوات ====================
with tab_pomodoro:
  col_p1, col_p2 = st.columns([1, 1])

  with col_p1:
    st.subheader("⏱️ مؤقت بومودورو للتركيز (Pomodoro)")
    p_minutes = st.number_input(
        "اختر مدة الجلسة (بالدقائق):", min_value=1, max_value=60, value=25
    )

    if st.button("🚀 ابدأ مؤقت التركيز"):
      progress_bar = st.progress(0)
      status_text = st.empty()
      total_sec = p_minutes * 60

      for elapsed in range(total_sec):
        time.sleep(1)
        percent = int(((elapsed + 1) / total_sec) * 100)
        progress_bar.progress(percent)
        rem_m, rem_s = divmod(total_sec - elapsed, 60)
        status_text.markdown(
            f"### 🎯 جاري التركيز... المتبقي: `{rem_m:02d}:{rem_s:02d}`"
        )

      st.balloons()
      st.success("🎉 انتهت جلسة التركيز! خذ استراحة لمدة 5 دقائق الآن.")

  with col_p2:
    st.subheader("🎵 أصوات الخلفية للتركيز")
    st.write("شغّل الأصوات الهادئة لمساعدتك على الدراسة أو العمل في المستودع:")

    st.write("🌧️ **صوت المطر الهادئ:**")
    st.audio(
        "https://www.soundjay.com/nature/sounds/rain-01.mp3", format="audio/mp3"
    )

    st.write("🌊 **صوت أمواج البحر:**")
    st.audio(
        "https://www.soundjay.com/nature/sounds/ocean-wave-1.mp3",
        format="audio/mp3",
    )

# ==================== TAB 4: المفكرة الجانبية ====================
with tab_notes:
  st.subheader("📝 المفكرة السريعة والملاحظات الطارئة")
  st.write("اكتب أفكارك وملاحظاتك هنا وسيعمل النظام على حفظها فوراً:")

  saved_notes = st.text_area(
      "ملاحظاتي:", value=st.session_state.notes, height=250
  )
  if saved_notes != st.session_state.notes:
    st.session_state.notes = saved_notes
    save_data(NOTES_FILE, saved_notes)
    st.toast("تم حفظ الملاحظات تلقائياً!", icon="💾")

# ==================== TAB 5: حاسبة الوقت والإنتاجية ====================
with tab_analytics:
  st.subheader("📊 إحصائيات وحاسبة الوقت اليومي")

  total_t = len(st.session_state.tasks)
  done_t = len([t for t in st.session_state.tasks if t["completed"]])
  total_minutes = sum([t.get("duration", 30) for t in st.session_state.tasks])
  done_minutes = sum([
      t.get("duration", 30) for t in st.session_state.tasks if t["completed"]
  ])

  c_m1, c_m2, c_m3 = st.columns(3)
  c_m1.metric("إجمالي المهام", total_t)
  c_m2.metric("المهام المنجزة", done_t)
  c_m3.metric("معدل الإنجاز الزمني", f"{done_minutes} / {total_minutes} دقيقة")

  if total_t > 0:
    st.progress(done_t / total_t)
    st.info(
        f"💡 أنجزت حتى الآن **{done_minutes} دقيقة** من أصل **{total_minutes}"
        " دقيقة** خططت لها اليوم!"
    )