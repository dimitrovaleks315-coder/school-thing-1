"""Дигитален помощник на учителя - Streamlit приложение.

Структура:
  1. Настройки и работа с файлове (JSON хранилище в папка data/)
  2. Дизайн (потребителски CSS)
  3. Страници: Табло, Ученици, Уроци, Асистент, Инструменти
"""
import shutil
import html
import json
import os
import random
import re
import time
import uuid
from datetime import date, datetime, timedelta
from pathlib import Path

import streamlit as st

# ---------------------------------------------------------------------------
# 1. НАСТРОЙКИ И ФАЙЛОВО ХРАНИЛИЩЕ
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Дигитален помощник на учителя",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

DATA_DIR = Path(__file__).parent / "data"
DATA_DIR.mkdir(exist_ok=True)  # папката се създава автоматично
STUDENTS_FILE = DATA_DIR / "students.json"
LESSONS_FILE = DATA_DIR / "lessons.json"
HOMEWORK_FILE = DATA_DIR / "homework.json"
UPLOAD_DIR = DATA_DIR / "uploads"  # тук се пазят качените работи
UPLOAD_DIR.mkdir(exist_ok=True)
SUBJECTS = ["Математика", "Български език", "Информатика", "История", "География",
            "Физика", "Биология", "Английски език", "Изобразително изкуство", "Друг"]


def load_json(path: Path, default):
    """Чете JSON файл; ако го няма или е повреден, връща стойност по подразбиране."""
    if path.exists():
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            return default
    return default


def save_json(path: Path, data) -> None:
    """Записва данните в JSON файл (ensure_ascii=False пази кирилицата четима)."""
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def new_id() -> str:
    return uuid.uuid4().hex[:8]


def esc(text) -> str:
    return html.escape(str(text))


# session_state пази данните между прекарванията на скрипта
if "students" not in st.session_state:
    st.session_state.students = load_json(STUDENTS_FILE, [])
if "lessons" not in st.session_state:
    st.session_state.lessons = load_json(LESSONS_FILE, [])
if "homework" not in st.session_state:
    st.session_state.homework = load_json(HOMEWORK_FILE, [])
if "chat" not in st.session_state:
    st.session_state.chat = [
        {"role": "assistant",
         "content": "Здравей! Аз съм твоят дигитален асистент. Питай ме за ученици, уроци, "
                    "план на урок, тест или кажи „помощ“ за всички команди."}
    ]


def persist():
    save_json(STUDENTS_FILE, st.session_state.students)
    save_json(LESSONS_FILE, st.session_state.lessons)
    save_json(HOMEWORK_FILE, st.session_state.homework)


def load_demo():
    names = [("Александра Петрова", "8А"), ("Борис Георгиев", "8А"), ("Виктория Иванова", "8Б"),
             ("Георги Димитров", "8Б"), ("Дарина Стоянова", "9А"), ("Емил Колев", "9А"),
             ("Жана Тодорова", "9А"), ("Здравко Попов", "8А")]
    st.session_state.students = [
        {"id": new_id(), "name": n, "class": c, "email": "", "note": ""} for n, c in names
    ]
    today = date.today()
    demo = [("Квадратни уравнения", "Математика", "8А", 0, "09:00"),
            ("Цикли във Python", "Информатика", "9А", 0, "11:00"),
            ("Българското възраждане", "История", "8Б", 1, "10:00"),
            ("Фотосинтеза", "Биология", "8А", 2, "12:00"),
            ("Present Perfect", "Английски език", "9А", 4, "08:00")]
    st.session_state.lessons = [
        {"id": new_id(), "title": t, "subject": s, "class": c,
         "date": (today + timedelta(days=d)).isoformat(), "time": tm,
         "duration": 45, "notes": "", "done": False}
        for t, s, c, d, tm in demo
    ]
        # примерни домашни с оценки, за да заработи „Радарът на класа“
    homework = []
    for title, klass, days_ago in [("Задачи от стр. 45", "8А", 21), ("Есе: Моят роден край", "8А", 14),
                                   ("Работен лист 3", "8А", 7), ("Задачи по Python", "9А", 10),
                                   ("Проект: Алгоритми", "9А", 3)]:
        subs = []
        for s in [x for x in st.session_state.students if x["class"] == klass]:
            if random.random() < 0.85:
                subs.append({"student_id": s["id"], "filename": "", "path": "",
                             "submitted_at": today.isoformat(),
                             "grade": random.choice([3, 3.5, 4, 4.5, 5, 5.5, 6]), "comment": ""})
        homework.append({"id": new_id(), "title": title, "class": klass,
                         "due": (today - timedelta(days=days_ago)).isoformat(),
                         "description": "", "submissions": subs})
    st.session_state.homework = homework
    persist()

# ---------------------------------------------------------------------------
# 2. ДИЗАЙН
# ---------------------------------------------------------------------------
CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Unbounded:wght@400;600;800&family=Manrope:wght@400;500;700&display=swap');

:root{
  --ink:#0a0f1e; --panel:rgba(255,255,255,.045); --line:rgba(255,255,255,.10);
  --mint:#5eead4; --amber:#fbbf24; --rose:#fb7185; --violet:#a78bfa; --text:#e8eefb; --muted:#8d9bb8;
}
html, body, [class*="css"], .stApp { font-family:'Manrope', sans-serif; color:var(--text); }
.stApp{
  background:
    radial-gradient(900px 500px at 8% -8%, rgba(94,234,212,.16), transparent 60%),
    radial-gradient(800px 500px at 100% 0%, rgba(167,139,250,.20), transparent 60%),
    radial-gradient(700px 500px at 50% 110%, rgba(251,191,36,.10), transparent 60%),
    var(--ink);
}
/* фина решетка като тетрадка */
.stApp::before{
  content:""; position:fixed; inset:0; pointer-events:none; z-index:0;
  background-image:linear-gradient(rgba(255,255,255,.025) 1px, transparent 1px),
                   linear-gradient(90deg, rgba(255,255,255,.025) 1px, transparent 1px);
  background-size:36px 36px;
  mask-image:radial-gradient(ellipse at center, black 30%, transparent 80%);
}
header[data-testid="stHeader"]{ background:transparent; }
.block-container{ padding-top:2rem; max-width:1200px; position:relative; z-index:1; }
h1,h2,h3{ font-family:'Unbounded', sans-serif !important; letter-spacing:-.02em; }

/* sidebar */
[data-testid="stSidebar"]{
  background:linear-gradient(180deg, rgba(15,23,42,.95), rgba(10,15,30,.98));
  border-right:1px solid var(--line);
}
.brand{ display:flex; align-items:center; gap:.7rem; margin:.2rem 0 1.2rem; }
.brand .logo{
  width:44px; height:44px; border-radius:14px; display:grid; place-items:center; font-size:1.4rem;
  background:linear-gradient(135deg,var(--mint),var(--violet)); box-shadow:0 8px 24px rgba(94,234,212,.3);
}
.brand b{ font-family:'Unbounded'; font-size:.95rem; line-height:1.1; display:block; }
.brand span{ color:var(--muted); font-size:.75rem; }
[data-testid="stSidebar"] [role="radiogroup"] label{
  background:var(--panel); border:1px solid var(--line); border-radius:14px;
  padding:.65rem .9rem; margin-bottom:.4rem; transition:all .2s; width:100%;
}
[data-testid="stSidebar"] [role="radiogroup"] label:hover{ border-color:var(--mint); transform:translateX(4px); }
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked){
  background:linear-gradient(135deg, rgba(94,234,212,.22), rgba(167,139,250,.22));
  border-color:var(--mint);
}
[data-testid="stSidebar"] [role="radiogroup"] label > div:first-child{ display:none; }

/* hero */
.hero{
  position:relative; overflow:hidden; border-radius:28px; padding:2.4rem 2.4rem 2.2rem;
  border:1px solid var(--line); margin-bottom:1.4rem;
  background:linear-gradient(120deg, rgba(94,234,212,.14), rgba(167,139,250,.16) 55%, rgba(251,191,36,.10));
}
.hero::after{
  content:"∑ π √ ∞ A+"; position:absolute; right:-10px; top:-20px; font-family:'Unbounded';
  font-size:5rem; font-weight:800; color:rgba(255,255,255,.05); white-space:nowrap; transform:rotate(-6deg);
}
.hero h1{ font-size:2.1rem; margin:0 0 .4rem; font-weight:800; }
.hero h1 em{ font-style:normal; background:linear-gradient(90deg,var(--mint),var(--amber));
  -webkit-background-clip:text; background-clip:text; color:transparent; }
.hero p{ color:var(--muted); margin:0; max-width:560px; }
.page-title{ font-size:1.6rem; margin:.2rem 0 1rem; }
.page-title small{ display:block; font-family:'Manrope'; font-weight:500; font-size:.9rem; color:var(--muted); margin-top:.3rem; letter-spacing:0; }

/* карти */
.stat{
  background:var(--panel); border:1px solid var(--line); border-radius:22px; padding:1.2rem 1.3rem;
  backdrop-filter:blur(8px); position:relative; overflow:hidden; transition:transform .25s, border-color .25s;
}
.stat:hover{ transform:translateY(-4px); border-color:var(--c, var(--mint)); }
.stat::before{ content:""; position:absolute; left:0; top:0; height:100%; width:4px; background:var(--c, var(--mint)); }
.stat .n{ font-family:'Unbounded'; font-size:2.1rem; font-weight:800; color:var(--c, var(--mint)); }
.stat .l{ color:var(--muted); font-size:.85rem; }

.card{
  background:var(--panel); border:1px solid var(--line); border-radius:18px;
  padding:1rem 1.2rem; margin-bottom:.6rem; backdrop-filter:blur(8px); transition:all .2s;
}
.card:hover{ border-color:rgba(94,234,212,.5); background:rgba(255,255,255,.07); }
.card .t{ font-weight:700; font-size:1.02rem; }
.card .s{ color:var(--muted); font-size:.85rem; margin-top:.15rem; }
.avatar{
  width:42px; height:42px; border-radius:14px; display:inline-grid; place-items:center; font-weight:800;
  font-family:'Unbounded'; color:#0a0f1e; margin-right:.8rem; vertical-align:middle;
}
.chip{
  display:inline-block; padding:.18rem .65rem; border-radius:999px; font-size:.75rem; font-weight:700;
  border:1px solid var(--line); margin-right:.35rem; background:rgba(255,255,255,.05);
}
.chip.mint{ color:var(--mint); border-color:rgba(94,234,212,.4); }
.chip.amber{ color:var(--amber); border-color:rgba(251,191,36,.4); }
.chip.violet{ color:var(--violet); border-color:rgba(167,139,250,.4); }
.chip.rose{ color:var(--rose); border-color:rgba(251,113,133,.4); }
.daytag{
  font-family:'Unbounded'; font-size:.8rem; color:var(--amber); margin:1.1rem 0 .5rem;
  letter-spacing:.06em; text-transform:uppercase;
}
.empty{
  text-align:center; padding:2.5rem 1rem; border:2px dashed var(--line); border-radius:22px; color:var(--muted);
}
.bigname{
  font-family:'Unbounded'; font-size:2.4rem; font-weight:800; text-align:center; padding:1.6rem 1rem;
  border-radius:26px; border:1px solid var(--line);
  background:linear-gradient(120deg, rgba(94,234,212,.18), rgba(167,139,250,.2));
}
.team{ border-radius:20px; padding:1rem 1.2rem; border:1px solid var(--line); background:var(--panel); margin-bottom:.7rem; }
.team h4{ font-family:'Unbounded'; font-size:.9rem; margin:0 0 .5rem; color:var(--mint); }

/* бутони и полета */
.stButton > button, .stFormSubmitButton > button{
  border-radius:14px; border:1px solid var(--line); font-weight:700; transition:all .2s;
  background:var(--panel); color:var(--text);
}
.stButton > button:hover, .stFormSubmitButton > button:hover{ border-color:var(--mint); color:var(--mint); transform:translateY(-1px); }
.stFormSubmitButton > button, .stButton > button[kind="primary"]{
  background:linear-gradient(135deg,var(--mint),#38bdf8); color:#05101c; border:none;
  box-shadow:0 8px 22px rgba(94,234,212,.28);
}
.stFormSubmitButton > button:hover, .stButton > button[kind="primary"]:hover{ color:#05101c; filter:brightness(1.08); }
[data-testid="stForm"]{ border:1px solid var(--line); border-radius:22px; background:var(--panel); padding:1.2rem; }
.stTextInput input, .stTextArea textarea, .stDateInput input, .stTimeInput input, .stNumberInput input,
div[data-baseweb="select"] > div{ border-radius:12px !important; }
[data-testid="stChatMessage"]{ background:var(--panel); border:1px solid var(--line); border-radius:18px; }
.stTabs [data-baseweb="tab"]{ font-weight:700; }
#MainMenu, footer{ visibility:hidden; }
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)
st.markdown("""
<style>
.grade{ font-family:'Unbounded'; font-weight:800; font-size:1.5rem; float:right; color:var(--mint); }
.grade.low{ color:var(--rose); }
.grade.mid{ color:var(--amber); }
.tip{ color:var(--muted); font-size:.86rem; margin-top:.55rem; }
.tip b{ color:var(--mint); }
</style>
""", unsafe_allow_html=True)

AVATAR_COLORS = ["#5eead4", "#fbbf24", "#a78bfa", "#fb7185", "#38bdf8", "#86efac"]


def avatar(name: str) -> str:
    initials = "".join(p[0] for p in name.split()[:2]).upper() or "?"
    color = AVATAR_COLORS[sum(map(ord, name)) % len(AVATAR_COLORS)]
    return f'<span class="avatar" style="background:{color}">{esc(initials)}</span>'


def page_title(title: str, sub: str = ""):
    st.markdown(f'<h2 class="page-title">{esc(title)}<small>{esc(sub)}</small></h2>', unsafe_allow_html=True)


WEEKDAYS = ["понеделник", "вторник", "сряда", "четвъртък", "петък", "събота", "неделя"]
MONTHS = ["януари", "февруари", "март", "април", "май", "юни", "юли", "август",
          "септември", "октомври", "ноември", "декември"]


def bg_date(iso: str) -> str:
    d = date.fromisoformat(iso)
    return f"{WEEKDAYS[d.weekday()]}, {d.day} {MONTHS[d.month - 1]}"


def sorted_lessons(only_open=False):
    items = [l for l in st.session_state.lessons if not (only_open and l["done"])]
    return sorted(items, key=lambda l: (l["date"], l["time"]))


def lesson_card(l, show_actions=False):
    status = '<span class="chip mint">✓ проведен</span>' if l["done"] else '<span class="chip amber">предстои</span>'
    st.markdown(
        f"""<div class="card"><div class="t">{esc(l['title'])}</div>
        <div class="s">{status}<span class="chip violet">{esc(l['subject'])}</span>
        <span class="chip">клас {esc(l['class'])}</span>
        <span class="chip">🕒 {esc(l['time'])} · {esc(l['duration'])} мин</span></div>
        {f'<div class="s" style="margin-top:.5rem">{esc(l["notes"])}</div>' if l.get("notes") else ''}</div>""",
        unsafe_allow_html=True,
    )
    if show_actions:
        c1, c2, _ = st.columns([1, 1, 5])
        if c1.button("✓ / ↺", key=f"done_{l['id']}", help="Отбележи като проведен"):
            l["done"] = not l["done"]
            persist()
            st.rerun()
        if c2.button("🗑", key=f"del_l_{l['id']}", help="Изтрий урока"):
            st.session_state.lessons = [x for x in st.session_state.lessons if x["id"] != l["id"]]
            persist()
            st.rerun()


# ---------------------------------------------------------------------------
# 3. СТРАНИЦИ
# ---------------------------------------------------------------------------
def page_dashboard():
    students, lessons = st.session_state.students, st.session_state.lessons
    upcoming = [l for l in sorted_lessons(True) if l["date"] >= date.today().isoformat()]
    st.markdown(
        f"""<div class="hero"><h1>Добре дошли,<br><em>уважаеми учителю</em></h1>
        <p>Днес е {esc(bg_date(date.today().isoformat()))}. Всичко за учениците и уроците ти – на едно място.</p></div>""",
        unsafe_allow_html=True,
    )
    tiles = [("Ученици", len(students), "#5eead4"), ("Всички уроци", len(lessons), "#a78bfa"),
             ("Предстоящи", len(upcoming), "#fbbf24"),
             ("Проведени", sum(l["done"] for l in lessons), "#fb7185")]
    for col, (label, n, color) in zip(st.columns(4), tiles):
        col.markdown(f'<div class="stat" style="--c:{color}"><div class="n">{n}</div><div class="l">{label}</div></div>',
                     unsafe_allow_html=True)
    st.write("")
    left, right = st.columns([3, 2], gap="large")
    with left:
        st.subheader("Следващи уроци")
        if upcoming:
            for l in upcoming[:4]:
                st.caption(bg_date(l["date"]))
                lesson_card(l)
        else:
            st.markdown('<div class="empty">Няма предстоящи уроци.<br>Добави първия от страница „Уроци“.</div>',
                        unsafe_allow_html=True)
    with right:
        st.subheader("Ученици по клас")
        if students:
            counts = {}
            for s in students:
                counts[s["class"]] = counts.get(s["class"], 0) + 1
            st.bar_chart(counts, color="#5eead4")
        else:
            st.markdown('<div class="empty">Все още няма ученици.</div>', unsafe_allow_html=True)


def page_students():
    page_title("Ученици", "Въвеждай, търси и управлявай учениците си")
    with st.form("add_student", clear_on_submit=True):
        c1, c2 = st.columns([2, 1])
        name = c1.text_input("Име и фамилия")
        klass = c2.text_input("Клас", placeholder="напр. 8А")
        c3, c4 = st.columns(2)
        email = c3.text_input("Имейл (по желание)")
        note = c4.text_input("Бележка (по желание)")
        if st.form_submit_button("➕ Добави ученик", use_container_width=True):
            if name.strip() and klass.strip():
                st.session_state.students.append(
                    {"id": new_id(), "name": name.strip(), "class": klass.strip().upper(),
                     "email": email.strip(), "note": note.strip()})
                persist()
                st.toast("Ученикът е добавен ✔")
                st.rerun()
            else:
                st.error("Попълни поне име и клас.")

    students = st.session_state.students
    st.write("")
    f1, f2 = st.columns([2, 1])
    query = f1.text_input("🔎 Търсене по име", placeholder="Започни да пишеш...")
    classes = sorted({s["class"] for s in students})
    chosen = f2.selectbox("Клас", ["Всички"] + classes)
    shown = [s for s in students
             if query.lower() in s["name"].lower() and chosen in ("Всички", s["class"])]
    st.caption(f"Показани: {len(shown)} от {len(students)}")
    if not shown:
        st.markdown('<div class="empty">Няма ученици за показване.</div>', unsafe_allow_html=True)
    for s in sorted(shown, key=lambda x: (x["class"], x["name"])):
        c1, c2 = st.columns([12, 1])
        extra = f' · {esc(s["email"])}' if s["email"] else ""
        note = f'<div class="s">📝 {esc(s["note"])}</div>' if s["note"] else ""
        c1.markdown(
            f'<div class="card">{avatar(s["name"])}<b>{esc(s["name"])}</b> '
            f'<span class="chip mint">клас {esc(s["class"])}</span>'
            f'<span class="s">{extra}</span>{note}</div>', unsafe_allow_html=True)
        if c2.button("🗑", key=f"del_s_{s['id']}", help="Изтрий ученика"):
            st.session_state.students = [x for x in students if x["id"] != s["id"]]
            persist()
            st.rerun()


def page_lessons():
    page_title("Уроци", "Планирай уроците си и следи кои са проведени")
    with st.form("add_lesson", clear_on_submit=True):
        title = st.text_input("Тема на урока")
        c1, c2, c3 = st.columns(3)
        subject = c1.selectbox("Предмет", SUBJECTS)
        classes = sorted({s["class"] for s in st.session_state.students})
        klass = c2.text_input("Клас", placeholder=", ".join(classes[:3]) or "напр. 8А")
        duration = c3.number_input("Продължителност (мин)", 10, 180, 45, step=5)
        c4, c5 = st.columns(2)
        day = c4.date_input("Дата", date.today())
        hour = c5.time_input("Начален час", datetime.strptime("09:00", "%H:%M").time())
        notes = st.text_area("Бележки", height=80)
        if st.form_submit_button("➕ Добави урок", use_container_width=True):
            if title.strip() and klass.strip():
                st.session_state.lessons.append(
                    {"id": new_id(), "title": title.strip(), "subject": subject, "class": klass.strip().upper(),
                     "date": day.isoformat(), "time": hour.strftime("%H:%M"), "duration": int(duration),
                     "notes": notes.strip(), "done": False})
                persist()
                st.toast("Урокът е добавен ✔")
                st.rerun()
            else:
                st.error("Попълни тема и клас.")

    st.write("")
    view = st.segmented_control("Покажи", ["Предстоящи", "Проведени", "Всички"], default="Предстоящи")
    items = sorted_lessons()
    if view == "Предстоящи":
        items = [l for l in items if not l["done"]]
    elif view == "Проведени":
        items = [l for l in items if l["done"]]
    if not items:
        st.markdown('<div class="empty">Няма уроци в този изглед.</div>', unsafe_allow_html=True)
    last = None
    for l in items:
        if l["date"] != last:
            st.markdown(f'<div class="daytag">{esc(bg_date(l["date"]))}</div>', unsafe_allow_html=True)
            last = l["date"]
        lesson_card(l, show_actions=True)


# ---------- Асистент ----------
def lesson_plan(topic: str, subject: str = "", minutes: int = 45) -> str:
    a, b, c, d = round(minutes * .1), round(minutes * .35), round(minutes * .3), round(minutes * .15)
    e = max(minutes - a - b - c - d, 1)
    return (
        f"### 📋 План на урок: {topic} {f'({subject})' if subject else ''}\n"
        f"**Продължителност:** {minutes} мин\n\n"
        f"1. **Загрявка ({a} мин)** – въпрос-провокация или кратка задача, свързана с „{topic}“.\n"
        f"2. **Нов материал ({b} мин)** – обясни основната идея с 2–3 нагледни примера.\n"
        f"3. **Съвместна практика ({c} мин)** – решавайте задача заедно на дъската.\n"
        f"4. **Самостоятелна работа ({d} мин)** – по двойки или индивидуално.\n"
        f"5. **Обобщение ({e} мин)** – „билет за изход“: всеки пише едно нещо, което е научил.\n\n"
        f"💡 *Съвет:* приключи с въпрос, на който учениците отговарят с вдигане на ръка."
    )


def quiz(topic: str, n: int = 5) -> str:
    types = ["Дефиниция: Какво означава „{t}“?", "Пример: Дай реален пример, свързан с „{t}“.",
             "Сравнение: В какво се различава „{t}“ от близко понятие?", "Приложение: Къде използваме „{t}“ в живота?",
             "Грешка: Коя е най-честата грешка при „{t}“ и как се избягва?",
             "Задача: Измисли собствена задача по „{t}“.", "Обяснение: Обясни „{t}“ на съученик с прости думи."]
    lines = [f"{i + 1}. {types[i % len(types)].format(t=topic)}" for i in range(n)]
    return f"### 📝 Мини тест: {topic}\n" + "\n".join(lines)


def assistant_reply(text: str) -> str:
    q = text.lower().strip()
    students, lessons = st.session_state.students, st.session_state.lessons
    today = date.today()

    if any(w in q for w in ("помощ", "help", "какво можеш")):
        return ("Мога да:\n- **„колко ученици“** / **„ученици от клас 8А“**\n- **„уроци днес“**, **„уроци утре“**, "
                "**„уроци тази седмица“**, **„следващ урок“**\n- **„намери Борис“**\n"
                "- **„план на урок Фотосинтеза“**\n- **„тест по Дроби“**\n- **„случаен ученик“**\n- **„направи 3 отбора“**")

    m = re.search(r"клас\s+(\d+\s?[а-яa-z]?)", q)
    if m and "ученик" in q:
        k = m.group(1).replace(" ", "").upper()
        found = [s["name"] for s in students if s["class"].replace(" ", "") == k]
        return f"В клас **{k}** има {len(found)} ученици:\n- " + "\n- ".join(found) if found else f"Не намерих ученици в клас {k}."

    if "колко" in q and "ученик" in q:
        return f"Имаш общо **{len(students)}** ученици в **{len({s['class'] for s in students})}** класа."
    if "колко" in q and "урок" in q:
        return f"Имаш **{len(lessons)}** урока – **{sum(not l['done'] for l in lessons)}** предстоящи."

    if "урок" in q and any(w in q for w in ("днес", "утре", "седмиц", "следващ")):
        if "днес" in q:
            sel, label = [l for l in lessons if l["date"] == today.isoformat()], "днес"
        elif "утре" in q:
            sel, label = [l for l in lessons if l["date"] == (today + timedelta(days=1)).isoformat()], "утре"
        elif "седмиц" in q:
            end = (today + timedelta(days=7)).isoformat()
            sel, label = [l for l in lessons if today.isoformat() <= l["date"] <= end], "през следващите 7 дни"
        else:
            up = [l for l in sorted_lessons(True) if l["date"] >= today.isoformat()]
            sel, label = up[:1], "следващ"
        if not sel:
            return f"Нямаш уроци ({label})."
        sel = sorted(sel, key=lambda l: (l["date"], l["time"]))
        return f"Уроци – {label}:\n" + "\n".join(
            f"- **{l['time']}** · {l['title']} ({l['subject']}, {l['class']}) – {bg_date(l['date'])}" for l in sel)

    if "план" in q or "идеи за урок" in q:
        topic = re.sub(r".*?(план(\s+на)?(\s+урок)?(\s+за|\s+по)?|идеи за урок)\s*", "", text, flags=re.I).strip() or "новата тема"
        return lesson_plan(topic)
    if "тест" in q or "въпроси" in q:
        topic = re.sub(r".*?(тест|въпроси)(\s+по|\s+за|\s+върху)?\s*", "", text, flags=re.I).strip() or "темата"
        return quiz(topic)

    if "случаен" in q or "кой да" in q:
        return f"🎲 Избрах: **{random.choice(students)['name']}**" if students else "Първо добави ученици."
    m = re.search(r"(\d+)\s*(отбор|групи|група)", q)
    if m:
        n = max(1, int(m.group(1)))
        if not students:
            return "Първо добави ученици."
        pool = students[:]
        random.shuffle(pool)
        return "\n\n".join(f"**Отбор {i + 1}:** " + ", ".join(s["name"] for s in pool[i::n]) for i in range(n))

    for s in students:
        parts = [p for p in s["name"].lower().split() if len(p) > 2]
        if any(p in q for p in parts):
            return (f"**{s['name']}** – клас {s['class']}"
                    + (f"\n- Имейл: {s['email']}" if s["email"] else "")
                    + (f"\n- Бележка: {s['note']}" if s["note"] else ""))

    # По желание: свободен разговор с Claude, ако има API ключ
    key = os.environ.get("ANTHROPIC_API_KEY")
    if not key:
        try:
            key = st.secrets.get("ANTHROPIC_API_KEY")
        except Exception:  # няма secrets.toml - нормално е
            key = None
    if key:
        try:
            import anthropic
            client = anthropic.Anthropic(api_key=key)
            r = client.messages.create(
                model="claude-sonnet-5-5", max_tokens=700,
                system="Ти си помощник на учител. Отговаряй кратко на български.",
                messages=[{"role": "user", "content": text}])
            return r.content[0].text
        except Exception as exc:  # noqa: BLE001
            return f"Не успях да се свържа с AI модела ({exc})."
    return "Не съм сигурен, че разбрах 🤔. Напиши **„помощ“**, за да видиш какво мога."


def page_assistant():
    page_title("Асистент на учителя", "Питай на естествен език – отговарям с твоите данни")
    cols = st.columns(4)
    quick = ["Уроци днес", "Колко ученици имам?", "План на урок Дроби", "Случаен ученик"]
    clicked = None
    for c, qtxt in zip(cols, quick):
        if c.button(qtxt, use_container_width=True):
            clicked = qtxt
    for msg in st.session_state.chat:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
    prompt = st.chat_input("Напиши въпрос или команда...") or clicked
    if prompt:
        st.session_state.chat.append({"role": "user", "content": prompt})
        st.session_state.chat.append({"role": "assistant", "content": assistant_reply(prompt)})
        st.rerun()

# ---------- Домашни, оценки и Радар на класа ----------
def fmt_grade(g) -> str:
    return f"{g:.2f}".replace(".", ",")


def students_of(klass):
    return [s for s in st.session_state.students if s["class"] == klass]


def get_submission(hw, student_id):
    return next((x for x in hw["submissions"] if x["student_id"] == student_id), None)


def ensure_submission(hw, student_id):
    sub = get_submission(hw, student_id)
    if sub is None:
        sub = {"student_id": student_id, "filename": "", "path": "",
               "submitted_at": date.today().isoformat(), "grade": None, "comment": ""}
        hw["submissions"].append(sub)
    return sub


def save_upload(hw_id, student_id, uploaded):
    """Записва качения файл в data/uploads/<id на домашното>/ и връща пътя му."""
    folder = UPLOAD_DIR / hw_id
    folder.mkdir(parents=True, exist_ok=True)
    safe = re.sub(r"[^\w.\-]", "_", Path(uploaded.name).name)
    path = folder / f"{student_id}_{safe}"
    path.write_bytes(uploaded.getbuffer())
    return path


def sub_status(sub) -> str:
    if sub is None:
        return "⏳ не е предадено"
    if sub.get("grade") is not None:
        return f"✅ оценка {fmt_grade(sub['grade'])}"
    return "📥 предадено, чака оценка"


def student_stats(student) -> dict:
    """Среден успех, непредадени работи и тенденция (последни оценки срещу първите)."""
    today = date.today().isoformat()
    grades, missing = [], 0
    for hw in st.session_state.homework:
        if hw["class"] != student["class"]:
            continue
        sub = get_submission(hw, student["id"])
        if sub is None:
            if hw["due"] < today:
                missing += 1
        elif sub.get("grade") is not None:
            grades.append((hw["due"], sub["grade"]))
    values = [g for _, g in sorted(grades)]
    avg = sum(values) / len(values) if values else None
    trend = None
    if len(values) >= 2:
        half = len(values) // 2
        trend = sum(values[half:]) / len(values[half:]) - sum(values[:half]) / half
    return {"avg": avg, "missing": missing, "trend": trend}


def student_flags(info) -> list:
    flags = []
    if info["avg"] is not None and info["avg"] < 3.5:
        flags.append(("rose", "⚠ Нужда от подкрепа"))
    if info["trend"] is not None and info["trend"] <= -0.75:
        flags.append(("rose", "📉 Спад"))
    if info["missing"] >= 1:
        flags.append(("amber", f"📭 Непредадени: {info['missing']}"))
    if info["trend"] is not None and info["trend"] >= 0.75:
        flags.append(("mint", "📈 Напредък"))
    if info["avg"] is not None and info["avg"] >= 5.5:
        flags.append(("violet", "⭐ Отличник"))
    return flags


def student_tip(info) -> str:
    if info["avg"] is None and info["missing"] == 0:
        return "Още няма оценки – задай първото домашно."
    if info["avg"] is not None and info["avg"] < 3.5:
        return "Предложи кратка индивидуална консултация и по-малки задачи за затвърдяване."
    if info["trend"] is not None and info["trend"] <= -0.75:
        return "Оценките падат – поговори насаме какво се е променило."
    if info["missing"] >= 2:
        return "Много непредадени работи – свържи се с ученика или родителите."
    if info["missing"] == 1:
        return "Напомни за непредадената работа и попитай дали има пречка."
    if info["avg"] is not None and info["avg"] >= 5.5:
        return "Похвали публично и предложи допълнителна предизвикателна задача."
    if info["trend"] is not None and info["trend"] >= 0.75:
        return "Видим напредък – отбележи го, мотивацията расте."
    return "Всичко е наред – продължавай в същия дух."


def page_homework():
    page_title("Домашни и оценки", "Задавай домашни, качвай работи и оценявай")
    classes = sorted({s["class"] for s in st.session_state.students})
    if not classes:
        st.markdown('<div class="empty">Първо добави ученици от страница „Ученици“.</div>', unsafe_allow_html=True)
        return
    tab1, tab2 = st.tabs(["📌 Ново домашно", "✍️ Работи и оценки"])

    with tab1:
        with st.form("add_hw", clear_on_submit=True):
            title = st.text_input("Заглавие")
            c1, c2 = st.columns(2)
            klass = c1.selectbox("Клас", classes)
            due = c2.date_input("Срок за предаване", date.today() + timedelta(days=7))
            desc = st.text_area("Описание", height=80)
            if st.form_submit_button("➕ Задай домашно", use_container_width=True):
                if title.strip():
                    st.session_state.homework.append(
                        {"id": new_id(), "title": title.strip(), "class": klass, "due": due.isoformat(),
                         "description": desc.strip(), "submissions": []})
                    persist()
                    st.toast("Домашното е зададено ✔")
                    st.rerun()
                else:
                    st.error("Напиши заглавие.")

    with tab2:
        items = sorted(st.session_state.homework, key=lambda h: h["due"], reverse=True)
        if not items:
            st.markdown('<div class="empty">Още няма домашни. Задай първото от другия раздел.</div>',
                        unsafe_allow_html=True)
            return
        labels = {h["id"]: f"{h['title']} · клас {h['class']} · срок {h['due']}" for h in items}
        hw_id = st.selectbox("Избери домашно", list(labels), format_func=labels.get)
        hw = next(h for h in items if h["id"] == hw_id)
        pupils = students_of(hw["class"])
        done = sum(1 for s in pupils if get_submission(hw, s["id"]))
        st.caption(f"Предадени: {done} от {len(pupils)}"
                   + (f" · {hw['description']}" if hw["description"] else ""))
        for s in pupils:
            sub = get_submission(hw, s["id"])
            key = f"{hw['id']}_{s['id']}"
            with st.expander(f"{s['name']} — {sub_status(sub)}"):
                up = st.file_uploader("Качи работата (по желание)", key=f"up_{key}")
                if up is not None and st.button("📎 Запази файла", key=f"savef_{key}"):
                    path = save_upload(hw["id"], s["id"], up)
                    sub = ensure_submission(hw, s["id"])
                    sub["filename"] = up.name
                    sub["path"] = str(path.relative_to(DATA_DIR))
                    persist()
                    st.toast("Файлът е запазен ✔")
                    st.rerun()
                if sub and sub.get("path") and (DATA_DIR / sub["path"]).exists():
                    st.download_button(f"⬇ {sub['filename']}", (DATA_DIR / sub["path"]).read_bytes(),
                                       file_name=sub["filename"], key=f"dl_{key}")
                g1, g2 = st.columns([1, 3])
                current = float(sub["grade"]) if sub and sub.get("grade") is not None else 4.0
                grade = g1.number_input("Оценка", 2.0, 6.0, current, step=0.5, key=f"gr_{key}")
                comment = g2.text_input("Коментар", value=(sub or {}).get("comment", ""), key=f"cm_{key}")
                if st.button("💾 Запази оценката", key=f"saveg_{key}"):
                    sub = ensure_submission(hw, s["id"])
                    sub["grade"] = float(grade)
                    sub["comment"] = comment.strip()
                    persist()
                    st.toast("Оценката е записана ✔")
                    st.rerun()
        st.write("")
        if st.button("🗑 Изтрий това домашно", key=f"delhw_{hw['id']}"):
            shutil.rmtree(UPLOAD_DIR / hw["id"], ignore_errors=True)
            st.session_state.homework = [h for h in st.session_state.homework if h["id"] != hw["id"]]
            persist()
            st.rerun()


def page_radar():
    page_title("Радар на класа", "Кой има нужда от внимание и кой заслужава похвала")
    students = st.session_state.students
    if not students or not st.session_state.homework:
        st.markdown('<div class="empty">Радарът се включва, когато има ученици и домашни с оценки.<br>'
                    'Зареди примерни данни от менюто или задай домашно.</div>', unsafe_allow_html=True)
        return
    classes = sorted({s["class"] for s in students})
    chosen = st.selectbox("Клас", ["Всички"] + classes)
    rows = [(s, student_stats(s)) for s in students if chosen in ("Всички", s["class"])]

    avgs = [i["avg"] for _, i in rows if i["avg"] is not None]
    tiles = [
        ("Среден успех", fmt_grade(sum(avgs) / len(avgs)) if avgs else "–", "#5eead4"),
        ("Нуждаят се от подкрепа", sum(any(c == "rose" for c, _ in student_flags(i)) for _, i in rows), "#fb7185"),
        ("Отличници", sum(1 for _, i in rows if i["avg"] is not None and i["avg"] >= 5.5), "#a78bfa"),
        ("Непредадени работи", sum(i["missing"] for _, i in rows), "#fbbf24"),
    ]
    for col, (label, value, color) in zip(st.columns(4), tiles):
        col.markdown(f'<div class="stat" style="--c:{color}"><div class="n">{value}</div>'
                     f'<div class="l">{label}</div></div>', unsafe_allow_html=True)

    if avgs:
        st.write("")
        st.subheader("Среден успех по ученик")
        st.bar_chart({s["name"]: i["avg"] for s, i in rows if i["avg"] is not None}, color="#a78bfa")

    st.subheader("Кой има нужда от внимание")

    def priority(row):
        flags = [c for c, _ in student_flags(row[1])]
        return (0 if "rose" in flags else 1 if "amber" in flags else 2, row[1]["avg"] or 0)

    for s, info in sorted(rows, key=priority):
        chips = "".join(f'<span class="chip {c}">{esc(t)}</span>' for c, t in student_flags(info))
        if info["avg"] is None:
            avg_html = '<span class="grade">–</span>'
        else:
            cls = "low" if info["avg"] < 3.5 else "mid" if info["avg"] < 4.5 else ""
            avg_html = f'<span class="grade {cls}">{fmt_grade(info["avg"])}</span>'
        st.markdown(
            f'<div class="card">{avg_html}{avatar(s["name"])}<b>{esc(s["name"])}</b> '
            f'<span class="chip">клас {esc(s["class"])}</span>{chips}'
            f'<div class="tip"><b>Съвет:</b> {esc(student_tip(info))}</div></div>',
            unsafe_allow_html=True)
# ---------- Нова функционалност: Колело на късмета и отбори ----------
def page_tools():
    page_title("Колелото на късмета", "Кой отговаря? Кой в кой отбор? Остави съдбата да реши.")
    students = st.session_state.students
    if len(students) < 2:
        st.markdown('<div class="empty">Добави поне двама ученици, за да ползваш инструментите.</div>',
                    unsafe_allow_html=True)
        return
    classes = sorted({s["class"] for s in students})
    chosen = st.selectbox("За кой клас?", ["Всички"] + classes)
    pool = [s for s in students if chosen in ("Всички", s["class"])]
    tab1, tab2 = st.tabs(["🎡 Случаен ученик", "👥 Отбори"])

    with tab1:
        if "picked" not in st.session_state:
            st.session_state.picked = []
        remaining = [s for s in pool if s["id"] not in st.session_state.picked] or pool
        c1, c2 = st.columns([3, 1])
        no_repeat = c1.toggle("Без повторение, докато не отговорят всички", value=True)
        if c2.button("↺ Нулирай"):
            st.session_state.picked = []
            st.rerun()
        if st.button("🎲 Завърти!", type="primary", use_container_width=True):
            source = remaining if no_repeat else pool
            stage = st.empty()
            for _ in range(14):
                stage.markdown(f'<div class="bigname" style="opacity:.55">{esc(random.choice(pool)["name"])}</div>',
                               unsafe_allow_html=True)
                time.sleep(0.07)
            winner = random.choice(source)
            if winner["id"] not in st.session_state.picked:
                st.session_state.picked.append(winner["id"])
            stage.markdown(f'<div class="bigname">🎉 {esc(winner["name"])}</div>', unsafe_allow_html=True)
            st.balloons()
        st.caption(f"Вече отговорили: {len(st.session_state.picked)} от {len(pool)}")

    with tab2:
        n = st.slider("Брой отбори", 2, max(2, min(8, len(pool))), 2)
        if st.button("🔀 Раздели на отбори", type="primary", use_container_width=True):
            shuffled = pool[:]
            random.shuffle(shuffled)
            st.session_state.teams = [shuffled[i::n] for i in range(n)]
        for i, team in enumerate(st.session_state.get("teams", []), 1):
            members = "".join(f'<span class="chip">{esc(s["name"])}</span>' for s in team)
            st.markdown(f'<div class="team"><h4>Отбор {i} · {len(team)} ученици</h4>{members}</div>',
                        unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# НАВИГАЦИЯ
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown('<div class="brand"><div class="logo">🎓</div><div><b>Помощник<br>на учителя</b>'
                '<span>цифровата класна стая</span></div></div>', unsafe_allow_html=True)
    page = st.radio("Навигация", ["Табло", "Ученици", "Уроци", "Асистент", "Колело на късмета"],
                    label_visibility="collapsed")
    st.divider()
    if not st.session_state.students and not st.session_state.lessons:
        if st.button("✨ Зареди примерни данни", use_container_width=True):
            load_demo()
            st.rerun()
    st.caption(f"💾 Данните се пазят в `{DATA_DIR.name}/`")

{"Табло": page_dashboard, "Ученици": page_students, "Уроци": page_lessons,
 "Асистент": page_assistant, "Колело на късмета": page_tools}[page]()
