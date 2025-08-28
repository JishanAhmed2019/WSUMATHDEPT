import streamlit as st
import pandas as pd
import numpy as np
import altair as alt

# ==================== Page Configuration ====================
st.set_page_config(
    page_title="MSDS Program KPI Dashboard",
    page_icon="📊",
    layout="wide"
)

# ==================== Custom CSS for Styling ====================
st.markdown("""
    <style>
    .main { background-color: #f8f9fa; }
    .kpi-box {
        padding: 10px 12px;
        border-radius: 12px;
        box-shadow: 0 2px 6px rgba(0,0,0,0.08);
        margin-bottom: 8px;
        color: white;
        text-align: center;
        min-height: 84px;
    }
    .kpi-title {
        font-size: 12px;
        font-weight: 800;
        letter-spacing: 0.3px;
        margin: 0;
        text-transform: uppercase;
        opacity: 0.95;
    }
    .kpi-value {
        font-size: 24px;
        font-weight: 800;
        margin: 4px 0 0 0;
    }
    .section-header {
        font-size: 22px;
        font-weight: 700;
        color: #1f2937;
        margin-top: 1.0rem;
        margin-bottom: 0.5rem;
        border-bottom: 2px solid #0072C6;
        padding-bottom: 0.25rem;
    }
    .stButton>button {
        background-color: #0072C6;
        color: white;
        border-radius: 6px;
    }
    .filter-header {
        font-weight: 700;
        color: #1f2937;
        margin-top: 0.5rem;
    }
    </style>
""", unsafe_allow_html=True)

# ==================== Load & Clean Data ====================
@st.cache_data
def load_data():
    try:
        df_courses = pd.read_excel("DashboardMSDS_CurrData.xlsx", sheet_name="Courses")
        df_univ = pd.read_excel("DashboardMSDS_CurrData.xlsx", sheet_name="Univ")
        df_job = pd.read_excel("JobTitle.xlsx")
    except Exception as e:
        st.error(f"Error loading files: {e}")
        st.stop()

    # Normalize column names / typos for "Electives"
    df_univ = df_univ.rename(columns={
        'Elecetives': 'Electives',
        'elecetives': 'Electives',
        'ELECETIVES': 'Electives'
    })

    # Ensure expected columns exist
    for col in ['CS', 'STAT', 'DS', 'Electives']:
        if col not in df_univ.columns:
            df_univ[col] = np.nan

    # Numeric coercion
    for col in ['CS', 'STAT', 'DS', 'Electives']:
        df_univ[col] = pd.to_numeric(df_univ[col], errors='coerce')

    # Total column for plotting
    if 'Total' in df_courses.columns:
        df_courses['Total'] = pd.to_numeric(df_courses['Total'], errors='coerce')
    else:
        df_courses['Total'] = 1

    # Ensure key columns exist in df_courses
    if 'Track' not in df_courses.columns:
        df_courses['Track'] = 'Unspecified'
    if 'Course Title' not in df_courses.columns:
        df_courses['Course Title'] = df_courses.get('Course', df_courses.index.astype(str))

    # Basic string cleanup
    if 'University' in df_univ.columns:
        df_univ['University'] = df_univ['University'].astype(str).str.strip()
    if 'Mode' in df_univ.columns:
        df_univ['Mode'] = df_univ['Mode'].astype(str).str.strip()

    return df_courses, df_univ, df_job

df_courses, df_univ, df_job = load_data()

# ==================== Sidebar Filters with "All" Option ====================
st.sidebar.markdown("<h2 style='color:#1f2937;'>🔍 Dashboard Filters</h2>", unsafe_allow_html=True)

# University Filter with "All"
if 'University' in df_univ.columns:
    universities = sorted([u for u in df_univ['University'].dropna().unique()])
else:
    universities = []
universities = ["All"] + universities
sel_univ = st.sidebar.selectbox("🎓 University", options=universities, index=0)

# Mode Filter with "All"
if 'Mode' in df_univ.columns:
    modes = sorted([m for m in df_univ['Mode'].dropna().unique()])
else:
    modes = []
modes = ["All"] + modes
sel_mode = st.sidebar.selectbox("📡 Mode", options=modes, index=0)

# Track Filter with "All"
track_values = ["All"] + sorted(df_courses['Track'].dropna().unique().tolist())
sel_track = st.sidebar.selectbox("📚 Track", options=track_values, index=0)

# Apply University/Mode filters to df_univ
filtered_univ = df_univ.copy()
if sel_univ != "All" and 'University' in filtered_univ.columns:
    filtered_univ = filtered_univ[filtered_univ['University'] == sel_univ]
if sel_mode != "All" and 'Mode' in filtered_univ.columns:
    filtered_univ = filtered_univ[filtered_univ['Mode'] == sel_mode]

if filtered_univ.empty:
    st.warning("No universities match your filters. Showing full dataset.")
    filtered_univ = df_univ.copy()

# ==================== Dashboard Header ====================
st.markdown("<h1 style='color:#0072C6;'>📊 MSDS Program KPI Dashboard</h1>", unsafe_allow_html=True)
st.markdown(
    "<p style='font-size:15px; color:#4a5568; margin-bottom: 1.0rem;'>"
    "Nationwide benchmarking to align curriculum with industry needs and reduce unnecessary entry barriers.</p>",
    unsafe_allow_html=True
)

# ==================== KPI Row - Compact Cards (Top) ====================
def safe_median(series):
    try:
        med = np.nanmedian(series)
        if np.isnan(med):
            return "NA"
        return int(med) if float(med).is_integer() else round(float(med), 1)
    except Exception:
        return "NA"

kpi_cs   = safe_median(filtered_univ['CS']) if 'CS' in filtered_univ.columns else "NA"
kpi_stat = safe_median(filtered_univ['STAT']) if 'STAT' in filtered_univ.columns else "NA"
kpi_ds   = safe_median(filtered_univ['DS']) if 'DS' in filtered_univ.columns else "NA"
kpi_elec = safe_median(filtered_univ['Electives']) if 'Electives' in filtered_univ.columns else "NA"

# Fixed KPIs (as placeholders if you do not compute them elsewhere)
median_credits = 30
wsu_credits = 266  # retain your provided value
time_to_completion = "NA"

st.markdown("<div class='section-header'>Key Program Metrics</div>", unsafe_allow_html=True)

kpi_cols = st.columns(7)
colors = ["#0072C6", "#28A745", "#D9534F", "#FFC107", "#6F42C1", "#17A2B8", "#FD7E14"]
kpi_data = [
    (kpi_cs, "CS (Median)", colors[0]),
    (kpi_stat, "STAT (Median)", colors[1]),
    (kpi_ds, "DS (Median)", colors[2]),
    (kpi_elec, "Electives (Median)", colors[3]),
    (median_credits, "Median Credits", colors[4]),
    (wsu_credits, "WSU Credits", colors[5]),
    (time_to_completion, "Completion", colors[6]),
]
for i, (value, title, color) in enumerate(kpi_data):
    with kpi_cols[i]:
        st.markdown(
            f"""
            <div class="kpi-box" style="background-color: {color};">
                <div class="kpi-title">{title}</div>
                <div class="kpi-value">{value}</div>
            </div>
            """,
            unsafe_allow_html=True
        )

# ==================== Course Bar Chart ====================
st.markdown("<div class='section-header'>Course Offerings by Title</div>", unsafe_allow_html=True)

plot_df = df_courses.copy()
if sel_track != "All":
    plot_df = plot_df[plot_df['Track'] == sel_track]

if plot_df.empty:
    st.info("No courses match the selected track.")
else:
    agg = (
        plot_df
        .groupby(['Course Title', 'Track'], as_index=False)['Total']
        .sum()
        .sort_values('Total', ascending=False)
    )

    chart = (
        alt.Chart(agg)
        .mark_bar()
        .encode(
            x=alt.X('Total:Q', title='Total Offerings', axis=alt.Axis(grid=False)),
            y=alt.Y('Course Title:N', sort='-x', title='Course Title'),
            color=alt.Color('Track:N', legend=alt.Legend(title="Track")),
            tooltip=['Course Title', 'Total', 'Track']
        )
        .properties(height=420)
        .configure_view(strokeWidth=0)
        .configure_axis(labelFontSize=12, titleFontSize=13)
    )

    st.altair_chart(chart, use_container_width=True)

# ==================== Insights & Talking Points ====================
st.markdown("<div class='section-header'>Insights & Talking Points</div>", unsafe_allow_html=True)
st.markdown("""
<ul style="font-size:15px; color:#2D3748; line-height:1.55;">
    <li><strong>Balanced Curriculum:</strong> Nationwide, MSDS programs avoid heavy front-loading of prerequisites. At WSU, both Math and CS prerequisites are higher than peer institutions, making the entry pathway more restrictive than necessary.</li>
    <li><strong>Student Access:</strong> Students have reported difficulty navigating multiple layers of prerequisites (advanced Math and CS) before even beginning graduate-level Data Science courses. Many competing programs resolve this with short bridge courses in statistics or programming.</li>
    <li><strong>Core Identity of Data Science:</strong> DS integrates statistics, computing, and domain knowledge. Overemphasizing either advanced Math theory or advanced CS programming dilutes the applied, interdisciplinary nature of the field.</li>
    <li><strong>Streamlined On-Ramps:</strong> Peer programs use co-requisite models (e.g., Python/R bootcamps or applied stats refreshers) rather than requiring entire undergraduate sequences in Math or CS. This lowers barriers while maintaining rigor.</li>
    <li><strong>Electives with Relevance:</strong> The most attractive programs differentiate with domain-focused electives (Healthcare Analytics, Finance, Environmental Data, AI Product, Cloud/MLOps), showing that DS is not only prediction or theory but also inference and application.</li>
    <li><strong>Path Forward:</strong> To grow enrollment, WSU must reduce unnecessary prerequisites across Math and CS, focus on applied graduate-level content, and build accessible on-ramps for students from diverse quantitative backgrounds.</li>
</ul>
""", unsafe_allow_html=True)


# ==================== Industry Job Titles Panel ====================
st.markdown("<div class='section-header'>Industry Job Titles</div>", unsafe_allow_html=True)
st.markdown(
    "<p style='color:#4a5568; font-size:14px;'>"
    "Representative roles across industries show that DS careers extend well beyond CS-focused positions. "
    "Many roles require strong foundations in statistics, inference, and domain knowledge."
    "</p>",
    unsafe_allow_html=True
)

job_categories = list(df_job.columns)
if len(job_categories) == 0:
    st.info("No job title categories found in JobTitle.xlsx.")
else:
    cols_per_row = 5
    for start in range(0, len(job_categories), cols_per_row):
        row_cats = job_categories[start:start + cols_per_row]
        row = st.columns(len(row_cats))
        for i, col_name in enumerate(row_cats):
            with row[i]:
                st.markdown(
                    f"<p style='font-weight:700; color:#1a365d; font-size:14px;'>{col_name}</p>",
                    unsafe_allow_html=True
                )
                titles = df_job[col_name].dropna().astype(str).unique().tolist()
                if titles:
                    st.markdown("<br>".join(
                        [f"<span style='font-size:13px; color:#4a5568;'>• {t}</span>" for t in titles[:25]]
                    ), unsafe_allow_html=True)
                else:
                    st.markdown("<span style='font-size:13px; color:#999;'>—</span>", unsafe_allow_html=True)

# ==================== Data Footnotes ====================
with st.expander("📘 Data Sources & Notes"):
    st.markdown("""
    - University Data (Univ sheet): CS, STAT, DS, Electives, Mode; normalized spelling for Electives.
    - Course Data (Courses sheet): Aggregated by Course Title and Track; color-coded by Track.
    - Job Titles (JobTitle.xlsx): Grouped by domain (e.g., Finance, Healthcare, Policy, Tech) to illustrate role diversity.
    - KPI Definitions: KPI cards display medians across the filtered university subset (except fixed items).
    - Fixed Metrics: Median Credits = 30; WSU Credits = 266; Completion = NA.
    - Filters: "All" shows the full dataset. University/Mode affect KPIs; Track filters the course bar chart.
    """, unsafe_allow_html=True)
