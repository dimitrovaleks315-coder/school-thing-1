
import streamlit as st
from datetime import date

# Настройки на страницата
st.set_page_config(
    page_title="Дигитален помощник на учителя",
    page_icon="📚",
    layout="wide"
)

# Дизайн
st.markdown("""
<style>
    .main {
        background-color: #f5f7fb;
    }
    h1 {
        color: #234477;
    }
    .stButton>button {
        border-radius: 10px;
        background-color: #315b96;
        color: white;
    }
</style>
""", unsafe_allow_html=True)

# Заглавие
st.title("📚 Дигитален помощник на учителя")
st.write("Добре дошли! Тук можете да управлявате ученици, уроци и учебни дейности.")

# Съхраняване на данните
if "students" not in st.session_state:
    st.session_state.students = []

if "lessons" not in st.session_state:
    st.session_state.lessons = []

# Навигация
st.sidebar.title("📌 Меню")
page = st.sidebar.radio(
    "Изберете функционалност:",
    ["Начало", "Ученици", "Уроци", "Асистент на учителя"]
)

# НАЧАЛО
if page == "Начало":
    st.header("🏠 Начална страница")

    col1, col2 = st.columns(2)

    with col1:
        st.metric("👨‍🎓 Брой ученици", len(st.session_state.students))

    with col2:
        st.metric("📖 Брой уроци", len(st.session_state.lessons))

    st.divider()

    st.subheader("Добре дошли в приложението!")
    st.write("""
    Това приложение е създадено, за да улесни работата на учителя.

    Чрез него можете:
    - Да добавяте и управлявате ученици.
    - Да създавате и преглеждате уроци.
    - Да използвате асистент за генериране на учебни идеи.
    """)

# УЧЕНИЦИ
elif page == "Ученици":
    st.header("👨‍🎓 Управление на ученици")

    st.subheader("Добавяне на нов ученик")

    with st.form("student_form"):
        name = st.text_input("Име и фамилия")
        student_class = st.text_input("Клас (например 8А)")
        student_number = st.number_input(
            "Номер в класа",
            min_value=1,
            max_value=40,
            step=1
        )

        submitted = st.form_submit_button("Добави ученик")

        if submitted:
            if name.strip() and student_class.strip():
                st.session_state.students.append({
                    "name": name.strip(),
                    "class": student_class.strip(),
                    "number": student_number
                })
                st.success(f"Ученикът {name} беше добавен успешно!")
            else:
                st.error("Моля, попълнете името и класа.")

    st.divider()
    st.subheader("📋 Списък с ученици")

    if st.session_state.students:
        for i, student in enumerate(st.session_state.students):
            with st.container(border=True):
                col1, col2 = st.columns([4, 1])

                with col1:
                    st.write(f"**{student['name']}**")
                    st.write(
                        f"Клас: {student['class']} | "
                        f"Номер: {student['number']}"
                    )

                with col2:
                    if st.button("🗑️ Изтрий", key=f"delete_student_{i}"):
                        st.session_state.students.pop(i)
                        st.rerun()
    else:
        st.info("Все още няма добавени ученици.")

# УРОЦИ
elif page == "Уроци":
    st.header("📖 Управление на уроци")

    st.subheader("Добавяне на нов урок")

    with st.form("lesson_form"):
        subject = st.selectbox(
            "Предмет",
            ["Математика", "Български език", "Информатика",
             "История", "География", "Биология", "Физика", "Друг"]
        )

        topic = st.text_input("Тема на урока")
        lesson_class = st.text_input("Клас")
        lesson_date = st.date_input("Дата на урока", value=date.today())
        description = st.text_area("Описание на урока")

        submitted = st.form_submit_button("Добави урок")

        if submitted:
            if topic.strip() and lesson_class.strip():
                st.session_state.lessons.append({
                    "subject": subject,
                    "topic": topic.strip(),
                    "class": lesson_class.strip(),
                    "date": str(lesson_date),
                    "description": description
                })

                st.success("Урокът беше добавен успешно!")
            else:
                st.error("Моля, въведете тема и клас.")

    st.divider()
    st.subheader("📚 Създадени уроци")

    if st.session_state.lessons:
        for i, lesson in enumerate(st.session_state.lessons):
            with st.container(border=True):
                st.markdown(f"### {lesson['topic']}")
                st.write(f"**Предмет:** {lesson['subject']}")
                st.write(f"**Клас:** {lesson['class']}")
                st.write(f"**Дата:** {lesson['date']}")
                st.write(f"**Описание:** {lesson['description']}")

                if st.button("🗑️ Изтрий урок", key=f"delete_lesson_{i}"):
                    st.session_state.lessons.pop(i)
                    st.rerun()
    else:
        st.info("Все още няма добавени уроци.")

# АСИСТЕНТ НА УЧИТЕЛЯ
elif page == "Асистент на учителя":
    st.header("🤖 Асистент на учителя")

    st.write(
        "Асистентът помага при подготовката на уроци, "
        "упражнения и идеи за учебния процес."
    )

    subject = st.selectbox(
        "Изберете предмет:",
        ["Математика", "Български език", "Информатика",
         "История", "География", "Биология", "Физика"]
    )

    topic = st.text_input("Въведете тема на урока:")

    grade = st.selectbox(
        "Изберете клас:",
        ["5 клас", "6 клас", "7 клас", "8 клас",
         "9 клас", "10 клас", "11 клас", "12 клас"]
    )

    task_type = st.selectbox(
        "От каква помощ имате нужда?",
        [
            "План на урок",
            "Идеи за упражнения",
            "Въпроси за проверка на знанията",
            "Домашна работа"
        ]
    )

    if st.button("✨ Генерирай помощ", use_container_width=True):
        if topic.strip():
            st.subheader("📋 Предложение от асистента")

            if task_type == "План на урок":
                st.markdown(f"""
                **Предмет:** {subject}

                **Тема:** {topic}

                **Клас:** {grade}

                **Примерен план на урока:**

                1. Въведение и представяне на темата.
                2. Обяснение на основните понятия.
                3. Демонстрация с примери.
                4. Практическа работа на учениците.
                5. Обобщение на наученото.
                6. Проверка на знанията.
                """)

            elif task_type == "Идеи за упражнения":
                st.markdown(f"""
                **Тема:** {topic}

                1. Учениците да решат три практически задачи по темата.
                2. Работа по двойки с обсъждане на резултатите.
                3. Групова задача с представяне пред класа.
                4. Кратко самостоятелно упражнение.
                """)

            elif task_type == "Въпроси за проверка на знанията":
                st.markdown(f"""
                **Въпроси по тема: {topic}**

                1. Какво знаете за {topic}?
                2. Кои са основните понятия по темата?
                3. Можете ли да дадете пример?
                4. Как бихте приложили наученото на практика?
                5. Какво ново научихте?
                """)

            elif task_type == "Домашна работа":
                st.markdown(f"""
                **Домашна работа по {subject}**

                **Тема:** {topic}

                1. Преговорете основните понятия.
                2. Направете кратко резюме на темата.
                3. Подгответе три примера по темата.
                4. Напишете какво ви е било най-интересно.
                """)

            st.info(
                "Това са примерни предложения. Учителят може да ги "
                "променя според нивото и нуждите на учениците."
            )
        else:
            st.warning("Моля, въведете тема на урока.")

# Долен колонтитул
st.sidebar.divider()
st.sidebar.caption("📚 Дигитален помощник на учителя")
st.sidebar.caption("Създаден със Streamlit")
