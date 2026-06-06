import streamlit as st
import pickle
import matplotlib.pyplot as plt
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import inch
from io import BytesIO

st.set_page_config(
    page_title="AI Career Compass",
    page_icon="🧭",
    layout="centered",
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;700;800&family=DM+Sans:wght@300;400;500&display=swap');

html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }

.stApp {
    background: linear-gradient(135deg, #0f0c29 0%, #302b63 50%, #24243e 100%);
    min-height: 100vh;
}

.hero-title {
    font-family: 'Syne', sans-serif;
    font-size: 2.8rem;
    font-weight: 800;
    background: linear-gradient(90deg, #f9c74f, #f3722c, #f94144);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    text-align: center;
    line-height: 1.1;
    margin-bottom: 0;
}
.hero-sub {
    text-align: center;
    color: #a9a9c8;
    font-size: 1rem;
    margin-bottom: 2rem;
    font-weight: 300;
    letter-spacing: 0.04em;
}
.card {
    background: rgba(255,255,255,0.05);
    border: 1px solid rgba(255,255,255,0.10);
    border-radius: 16px;
    padding: 1.5rem 1.8rem;
    margin-bottom: 1.2rem;
    backdrop-filter: blur(8px);
}
.card-title {
    font-family: 'Syne', sans-serif;
    font-size: 1.1rem;
    font-weight: 700;
    color: #f9c74f;
    margin-bottom: 0.75rem;
}
.section-label {
    font-family: 'Syne', sans-serif;
    font-size: 0.72rem;
    font-weight: 700;
    letter-spacing: 0.18em;
    color: #f94144;
    text-transform: uppercase;
    margin-bottom: 0.3rem;
}
.pill-row { display: flex; flex-wrap: wrap; gap: 0.45rem; margin-top: 0.3rem; }
.pill { display: inline-block; padding: 0.25rem 0.8rem; border-radius: 999px; font-size: 0.8rem; font-weight: 500; }
.pill-green  { background: rgba(76,201,148,0.18); color: #4cc994; border: 1px solid rgba(76,201,148,0.3); }
.pill-red    { background: rgba(249,65,68,0.18);  color: #f94144; border: 1px solid rgba(249,65,68,0.3); }
.pill-yellow { background: rgba(249,199,79,0.18); color: #f9c74f; border: 1px solid rgba(249,199,79,0.3); }

.course-item {
    display: flex;
    align-items: flex-start;
    gap: 0.8rem;
    padding: 0.85rem 1rem;
    background: rgba(255,255,255,0.04);
    border-radius: 12px;
    border-left: 3px solid #f3722c;
    margin-bottom: 0.7rem;
}
.course-icon { font-size: 1.3rem; line-height: 1.2; }
.course-name { font-weight: 600; color: #ffffff; font-size: 0.92rem; margin-bottom: 0.3rem; }
.course-link { font-size: 0.8rem; }
.course-link a { color: #f9c74f; text-decoration: none; margin-right: 0.6rem; }
.course-link a:hover { text-decoration: underline; }

.score-big {
    text-align: center;
    font-family: 'Syne', sans-serif;
    font-size: 3.2rem;
    font-weight: 800;
    color: #4cc994;
    line-height: 1;
}
.score-label { text-align: center; color: #a9a9c8; font-size: 0.88rem; margin-top: 0.2rem; }
.divider { border: none; border-top: 1px solid rgba(255,255,255,0.08); margin: 1.6rem 0; }

div[data-testid="stCheckbox"] label { color: #d0d0e8 !important; font-size: 0.92rem; }
.stButton > button {
    background: linear-gradient(90deg, #f94144, #f3722c) !important;
    color: white !important;
    border: none !important;
    border-radius: 10px !important;
    font-family: 'Syne', sans-serif !important;
    font-weight: 700 !important;
    font-size: 0.98rem !important;
    padding: 0.6rem 2rem !important;
    width: 100% !important;
}
.stProgress > div > div {
    background: linear-gradient(90deg, #f94144, #f9c74f) !important;
    border-radius: 999px !important;
}
</style>
""", unsafe_allow_html=True)


REQUIRED_SKILLS = {
    "Data Scientist":       ["Python", "SQL", "Machine Learning"],
    "Backend Developer":    ["Python", "SQL", "Java"],
    "Frontend Developer":   ["HTML", "CSS", "JavaScript"],
    "Full Stack Developer": ["Python", "SQL", "HTML", "CSS", "JavaScript"],
    "ML Engineer":          ["Python", "SQL", "Machine Learning"],
    "Java Developer":       ["Java"],
}

DOMAIN_SKILLS = {
    "Web Development":       ["HTML", "CSS", "JavaScript", "Python"],
    "Data Science":          ["Python", "SQL", "Machine Learning"],
    "Machine Learning / AI": ["Python", "Machine Learning", "SQL"],
    "Android / Mobile Dev":  ["Java", "JavaScript"],
    "Backend Engineering":   ["Python", "Java", "SQL"],
    "Full Stack":            ["Python", "SQL", "HTML", "CSS", "JavaScript"],
    "DevOps / Cloud":        ["Python", "SQL", "Java"],
    "Cybersecurity":         ["Python", "SQL", "Java"],
}

COURSES = {
    "Python": {
        "name": "Python Programming Bootcamp",
        "icon": "🐍",
        "links": [
            ("freeCodeCamp (Free)",       "https://www.freecodecamp.org/learn/scientific-computing-with-python/"),
            ("CS50P – Harvard (Free)",    "https://cs50.harvard.edu/python/2022/"),
            ("Udemy – Python Bootcamp",   "https://www.udemy.com/course/complete-python-bootcamp/"),
        ],
    },
    "SQL": {
        "name": "SQL for Data & Backends",
        "icon": "🗄️",
        "links": [
            ("SQLZoo (Free)",             "https://sqlzoo.net/"),
            ("Mode SQL Tutorial (Free)",  "https://mode.com/sql-tutorial/"),
            ("Udemy – SQL Bootcamp",      "https://www.udemy.com/course/the-complete-sql-bootcamp/"),
        ],
    },
    "Java": {
        "name": "Java Programming Masterclass",
        "icon": "☕",
        "links": [
            ("Codecademy Java (Free)",    "https://www.codecademy.com/learn/learn-java"),
            ("MOOC.fi Java (Free)",       "https://java-programming.mooc.fi/"),
            ("Udemy – Java Masterclass",  "https://www.udemy.com/course/java-the-complete-java-developer-course/"),
        ],
    },
    "HTML": {
        "name": "HTML Fundamentals",
        "icon": "🌐",
        "links": [
            ("MDN Web Docs (Free)",       "https://developer.mozilla.org/en-US/docs/Learn/HTML"),
            ("freeCodeCamp HTML (Free)",  "https://www.freecodecamp.org/learn/2022/responsive-web-design/"),
            ("Coursera – HTML, CSS, JS",  "https://www.coursera.org/learn/html-css-javascript-for-web-developers"),
        ],
    },
    "CSS": {
        "name": "CSS & Modern Layouts",
        "icon": "🎨",
        "links": [
            ("CSS-Tricks Guides (Free)",  "https://css-tricks.com/guides/"),
            ("freeCodeCamp CSS (Free)",   "https://www.freecodecamp.org/learn/2022/responsive-web-design/"),
            ("Scrimba CSS (Free)",        "https://scrimba.com/learn/introtocss"),
        ],
    },
    "JavaScript": {
        "name": "JavaScript Essentials",
        "icon": "⚡",
        "links": [
            ("javascript.info (Free)",    "https://javascript.info/"),
            ("freeCodeCamp JS (Free)",    "https://www.freecodecamp.org/learn/javascript-algorithms-and-data-structures/"),
            ("Udemy – JS Bootcamp",       "https://www.udemy.com/course/the-complete-javascript-course/"),
        ],
    },
    "Machine Learning": {
        "name": "Machine Learning Fundamentals",
        "icon": "🤖",
        "links": [
            ("Andrew Ng – Coursera",      "https://www.coursera.org/specializations/machine-learning-introduction"),
            ("fast.ai (Free)",            "https://www.fast.ai/"),
            ("Google ML Crash Course",    "https://developers.google.com/machine-learning/crash-course"),
        ],
    },
}

# ──────────────────────────────────────────────────────────────────────
#  HERO
# ──────────────────────────────────────────────────────────────────────
st.markdown('<div class="hero-title">🧭 AI Career Compass</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="hero-sub">Discover your ideal tech career & a personalised learning roadmap</div>',
    unsafe_allow_html=True,
)

# ──────────────────────────────────────────────────────────────────────
#  STEP 1 – DOMAIN
# ──────────────────────────────────────────────────────────────────────
st.markdown('<p class="section-label">Step 1 — Your Domain</p>', unsafe_allow_html=True)
st.markdown('<div class="card"><div class="card-title">🏷️ What domain interests you most?</div>', unsafe_allow_html=True)
domain = st.selectbox(
    "domain",
    options=["— Select your domain —"] + list(DOMAIN_SKILLS.keys()),
    label_visibility="collapsed",
)
st.markdown('</div>', unsafe_allow_html=True)

if domain != "— Select your domain —":
    domain_req  = DOMAIN_SKILLS[domain]
    pills       = "".join(f'<span class="pill pill-yellow">{s}</span>' for s in domain_req)
    st.markdown(
        f'<div class="card"><div class="card-title">📌 Key skills for <em>{domain}</em></div>'
        f'<div class="pill-row">{pills}</div></div>',
        unsafe_allow_html=True,
    )

st.markdown('<hr class="divider">', unsafe_allow_html=True)

# ──────────────────────────────────────────────────────────────────────
#  STEP 2 – SKILLS
# ──────────────────────────────────────────────────────────────────────
st.markdown('<p class="section-label">Step 2 — Skills You Have</p>', unsafe_allow_html=True)
st.markdown('<div class="card"><div class="card-title">✅ Tick every skill you already know</div>', unsafe_allow_html=True)
col1, col2 = st.columns(2)
with col1:
    python_skill = st.checkbox("🐍 Python")
    sql_skill    = st.checkbox("🗄️ SQL")
    java_skill   = st.checkbox("☕ Java")
    html_skill   = st.checkbox("🌐 HTML")
with col2:
    css_skill    = st.checkbox("🎨 CSS")
    js_skill     = st.checkbox("⚡ JavaScript")
    ml_skill     = st.checkbox("🤖 Machine Learning")
st.markdown('</div>', unsafe_allow_html=True)

user_skills = [s for s, checked in {
    "Python": python_skill, "SQL": sql_skill, "Java": java_skill,
    "HTML": html_skill, "CSS": css_skill, "JavaScript": js_skill,
    "Machine Learning": ml_skill,
}.items() if checked]

st.markdown('<hr class="divider">', unsafe_allow_html=True)

# ──────────────────────────────────────────────────────────────────────
#  STEP 3 – PREDICT
# ──────────────────────────────────────────────────────────────────────
st.markdown('<p class="section-label">Step 3 — Get Your Results</p>', unsafe_allow_html=True)

if st.button("🔍  Analyse My Career Path"):
    if not user_skills:
        st.warning("Please select at least one skill before analysing.")
        st.stop()

    data = [[
        int(python_skill), int(sql_skill), int(java_skill),
        int(html_skill),   int(css_skill), int(js_skill), int(ml_skill),
    ]]
    try:
        model  = pickle.load(open("model.pkl", "rb"))
        career = model.predict(data)[0]
    except Exception:
        career = "Data Scientist"   # graceful fallback when no model file

    st.session_state["result"] = {
        "career":      career,
        "user_skills": user_skills,
        "domain":      domain if domain != "— Select your domain —" else None,
    }

# ──────────────────────────────────────────────────────────────────────
#  RESULTS
# ──────────────────────────────────────────────────────────────────────
if "result" in st.session_state:
    r            = st.session_state["result"]
    career       = r["career"]
    user_skills  = r["user_skills"]
    chosen_dom   = r["domain"]

    required     = REQUIRED_SKILLS.get(career, [])
    missing      = [s for s in required if s not in user_skills]
    total        = len(required) if required else 1
    score        = int(((total - len(missing)) / total) * 100)

    # ── Career result card ──────────────────────────────────────────
    st.markdown(f"""
    <div class="card" style="border-color:rgba(249,199,79,0.4); background:rgba(249,199,79,0.06);">
      <div class="card-title" style="font-size:1.3rem;">🎯 Recommended Career</div>
      <div style="font-family:'Syne',sans-serif; font-size:2rem; font-weight:800;
                  background:linear-gradient(90deg,#f9c74f,#f3722c);
                  -webkit-background-clip:text; -webkit-text-fill-color:transparent;">
        {career}
      </div>
    </div>
    """, unsafe_allow_html=True)

    # ── Readiness score ─────────────────────────────────────────────
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<div class="card-title">📊 Career Readiness</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="score-big">{score}%</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="score-label">Ready for {career}</div>', unsafe_allow_html=True)
    st.progress(score / 100)
    st.markdown('</div>', unsafe_allow_html=True)

    # ── Skills breakdown ────────────────────────────────────────────
    have_pills  = "".join(f'<span class="pill pill-green">✓ {s}</span>'  for s in user_skills if s in required)
    miss_pills  = "".join(f'<span class="pill pill-red">✗ {s}</span>'    for s in missing)
    bonus_pills = "".join(f'<span class="pill pill-yellow">+ {s}</span>' for s in user_skills if s not in required)

    matched_html = (f'<div style="margin-bottom:.6rem"><span style="color:#4cc994;font-size:.75rem;font-weight:700;">MATCHED</span><br>'
                    f'<div class="pill-row">{have_pills}</div></div>') if have_pills else ""
    missing_html = (f'<div style="margin-bottom:.6rem"><span style="color:#f94144;font-size:.75rem;font-weight:700;">MISSING</span><br>'
                    f'<div class="pill-row">{miss_pills}</div></div>') if miss_pills else ""
    bonus_html   = (f'<div><span style="color:#f9c74f;font-size:.75rem;font-weight:700;">BONUS SKILLS</span><br>'
                    f'<div class="pill-row">{bonus_pills}</div></div>') if bonus_pills else ""

    st.markdown(f'<div class="card"><div class="card-title">🧩 Skills Breakdown</div>'
                f'{matched_html}{missing_html}{bonus_html}</div>', unsafe_allow_html=True)

    # ── Pie chart ───────────────────────────────────────────────────
    matched_count = len([s for s in user_skills if s in required])
    if matched_count + len(missing) > 0:
        fig, ax = plt.subplots(figsize=(4, 3), facecolor="none")
        ax.pie(
            [matched_count, len(missing)],
            labels=["You Have", "Missing"],
            colors=["#4cc994", "#f94144"],
            autopct="%1.0f%%",
            startangle=90,
            textprops={"color": "white", "fontsize": 9},
            wedgeprops={"linewidth": 2, "edgecolor": "#302b63"},
        )
        ax.set_facecolor("none")
        fig.patch.set_alpha(0)
        st.pyplot(fig, use_container_width=False)

    # ── Domain gap analysis ─────────────────────────────────────────
    domain_missing = []
    if chosen_dom:
        domain_req     = DOMAIN_SKILLS[chosen_dom]
        domain_missing = [s for s in domain_req if s not in user_skills]
        domain_have    = [s for s in domain_req if s in user_skills]

        dh_pills = "".join(f'<span class="pill pill-green">✓ {s}</span>' for s in domain_have)
        dm_pills = "".join(f'<span class="pill pill-red">✗ {s}</span>'   for s in domain_missing)

        dh_block = (f'<div style="margin-bottom:.6rem"><span style="color:#4cc994;font-size:.75rem;font-weight:700;">YOU HAVE</span>'
                    f'<div class="pill-row">{dh_pills}</div></div>') if domain_have else ""
        dm_block = (f'<div><span style="color:#f94144;font-size:.75rem;font-weight:700;">NEED TO LEARN</span>'
                    f'<div class="pill-row">{dm_pills}</div></div>') if domain_missing else \
                    '<div style="color:#4cc994;">🎉 You already have all skills for this domain!</div>'

        st.markdown(
            f'<div class="card" style="border-color:rgba(243,114,44,0.4);">'
            f'<div class="card-title">🗺️ Domain Gap — {chosen_dom}</div>'
            f'{dh_block}{dm_block}</div>',
            unsafe_allow_html=True,
        )

    # ── Courses ─────────────────────────────────────────────────────
    all_missing = list(dict.fromkeys(missing + [s for s in domain_missing if s not in missing]))

    if all_missing:
        st.markdown('<div class="card"><div class="card-title">📚 Your Personalised Learning Path</div>', unsafe_allow_html=True)
        for skill in all_missing:
            c = COURSES.get(skill)
            if not c:
                continue
            links_html = " &nbsp;·&nbsp; ".join(
                f'<a href="{url}" target="_blank">{label}</a>' for label, url in c["links"]
            )
            st.markdown(f"""
            <div class="course-item">
              <div class="course-icon">{c["icon"]}</div>
              <div>
                <div class="course-name">{c["name"]}</div>
                <div class="course-link">{links_html}</div>
              </div>
            </div>
            """, unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
    else:
        st.success("🎉 You have all the required skills for your career & domain!")

    # ── PDF Export ──────────────────────────────────────────────────
    st.markdown('<hr class="divider">', unsafe_allow_html=True)
    st.markdown('<p class="section-label">Export</p>', unsafe_allow_html=True)

    if st.button("📄  Generate PDF Report"):
        buf    = BytesIO()
        doc    = SimpleDocTemplate(
            buf,
            leftMargin=0.75*inch, rightMargin=0.75*inch,
            topMargin=0.75*inch,  bottomMargin=0.75*inch,
        )
        styles = getSampleStyleSheet()
        T = ParagraphStyle("T", parent=styles["Title"],
                            fontSize=20, textColor=colors.HexColor("#f3722c"), spaceAfter=4)
        H = ParagraphStyle("H", parent=styles["Heading2"],
                            fontSize=12, textColor=colors.HexColor("#302b63"),
                            spaceBefore=12, spaceAfter=3)
        B = ParagraphStyle("B", parent=styles["Normal"],
                            fontSize=10, textColor=colors.HexColor("#333"), spaceAfter=3)
        L = ParagraphStyle("L", parent=styles["Normal"],
                            fontSize=9, textColor=colors.HexColor("#f3722c"),
                            spaceAfter=2, leftIndent=14)

        elems = [
            Paragraph("AI Career Compass Report", T),
            HRFlowable(width="100%", thickness=1, color=colors.HexColor("#f3722c")),
            Spacer(1, 8),
            Paragraph(f"Recommended Career: <b>{career}</b>", B),
            Paragraph(f"Career Readiness Score: <b>{score}%</b>", B),
        ]
        if chosen_dom:
            elems.append(Paragraph(f"Target Domain: <b>{chosen_dom}</b>", B))

        # Skills table
        elems += [Spacer(1, 8), Paragraph("Skills Summary", H)]
        tdata = [["Skill", "Status"]]
        for s in required:
            tdata.append([s, "Have  ✔" if s in user_skills else "Missing  ✘"])
        tbl = Table(tdata, colWidths=[3*inch, 2*inch])
        tbl.setStyle(TableStyle([
            ("BACKGROUND",     (0, 0), (-1, 0),  colors.HexColor("#302b63")),
            ("TEXTCOLOR",      (0, 0), (-1, 0),  colors.white),
            ("FONTNAME",       (0, 0), (-1, 0),  "Helvetica-Bold"),
            ("FONTSIZE",       (0, 0), (-1, -1), 9),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.HexColor("#f7f7f7"), colors.white]),
            ("GRID",           (0, 0), (-1, -1), 0.4, colors.HexColor("#dddddd")),
        ]))
        elems.append(tbl)

        # Courses
        if all_missing:
            elems += [Spacer(1, 8), Paragraph("Recommended Courses", H)]
            for skill in all_missing:
                c = COURSES.get(skill)
                if not c:
                    continue
                elems.append(Paragraph(f"<b>{c['name']}</b>", B))
                for label, url in c["links"]:
                    elems.append(Paragraph(f'• <a href="{url}" color="#f3722c">{label}</a>', L))

        doc.build(elems)
        buf.seek(0)
        st.download_button(
            label="⬇️  Download PDF Report",
            data=buf,
            file_name="Career_Compass_Report.pdf",
            mime="application/pdf",
        )