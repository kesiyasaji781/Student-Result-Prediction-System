import streamlit as st
import pandas as pd
import numpy as np
import joblib
import os
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix

from utils.predict import predict_result
import utils.plots as plots

# Set up page configurations
st.set_page_config(
    page_title="Student Result Prediction System",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Load the dataset
@st.cache_data
def load_data():
    csv_path = os.path.join(os.path.dirname(__file__), "data", "student_data.csv")
    if not os.path.exists(csv_path):
        csv_path = "data/student_data.csv"
    return pd.read_csv(csv_path)

try:
    df = load_data()
except Exception as e:
    st.error(f"Error loading dataset: {e}")
    df = None

# Custom CSS for high-end dark-tech glassmorphism aesthetics
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700&display=swap');
    
    /* Apply base font and styles globally */
    html, body, [class*="css"], .stApp {
        font-family: 'Outfit', sans-serif;
        background-color: #0b0f19;
        color: #e2e8f0;
    }
    
    /* Radial lighting aura background effect */
    .stApp {
        background: radial-gradient(circle at 80% 10%, rgba(139, 92, 246, 0.12) 0%, transparent 50%),
                    radial-gradient(circle at 10% 80%, rgba(6, 182, 212, 0.12) 0%, transparent 50%),
                    #0b0f19 !important;
    }
    
    /* Main dashboard title styling */
    .main-title {
        background: linear-gradient(135deg, #a78bfa 0%, #22d3ee 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: 42px;
        font-weight: 700;
        margin-bottom: 5px;
        text-align: center;
        letter-spacing: -0.02em;
    }
    .subtitle {
        color: #94a3b8;
        font-size: 17px;
        text-align: center;
        margin-bottom: 35px;
        font-weight: 300;
    }
    
    /* Streamlit native tab overrides */
    div[data-baseweb="tab-list"] {
        gap: 32px !important;
        border-bottom: 1px solid rgba(255, 255, 255, 0.08) !important;
        padding-bottom: 0px !important;
        justify-content: center !important;
        margin-bottom: 25px !important;
    }
    button[data-baseweb="tab"] {
        font-size: 15px !important;
        font-weight: 500 !important;
        color: #94a3b8 !important;
        background-color: transparent !important;
        border: none !important;
        padding: 12px 6px !important;
        transition: color 0.2s ease !important;
    }
    button[data-baseweb="tab"]:hover {
        color: #e2e8f0 !important;
    }
    button[data-baseweb="tab"][aria-selected="true"] {
        color: #22d3ee !important;
        border-bottom: 2px solid #22d3ee !important;
    }
    
    /* Glassmorphic card design system */
    .glass-card {
        background: rgba(17, 24, 39, 0.65);
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        border-radius: 16px;
        padding: 26px;
        border: 1px solid rgba(255, 255, 255, 0.07);
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.35);
        margin-bottom: 20px;
    }
    
    /* Result card styling */
    .result-pass {
        background: linear-gradient(135deg, rgba(16, 185, 129, 0.1) 0%, rgba(5, 150, 105, 0.18) 100%);
        border: 1px solid rgba(16, 185, 129, 0.3);
        border-radius: 16px;
        padding: 28px;
        color: #34d399;
        font-weight: 500;
        box-shadow: 0 8px 24px rgba(16, 185, 129, 0.08);
        text-align: center;
    }
    .result-fail {
        background: linear-gradient(135deg, rgba(239, 68, 68, 0.1) 0%, rgba(220, 38, 38, 0.18) 100%);
        border: 1px solid rgba(239, 68, 68, 0.3);
        border-radius: 16px;
        padding: 28px;
        color: #f87171;
        font-weight: 500;
        box-shadow: 0 8px 24px rgba(239, 68, 68, 0.08);
        text-align: center;
    }
    .result-value {
        font-size: 44px;
        font-weight: 700;
        margin: 12px 0;
        letter-spacing: 0.02em;
    }
    
    /* KPI metric cards for summary panels */
    .metric-card {
        background: rgba(17, 24, 39, 0.5);
        border-radius: 14px;
        padding: 22px;
        border: 1px solid rgba(255, 255, 255, 0.06);
        text-align: center;
        margin-bottom: 15px;
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    .metric-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(0, 0, 0, 0.3);
        border-color: rgba(255, 255, 255, 0.12);
    }
    .metric-title {
        font-size: 13px;
        color: #94a3b8;
        text-transform: uppercase;
        font-weight: 600;
        letter-spacing: 0.06em;
    }
    .metric-value-text {
        font-size: 34px;
        font-weight: 700;
        color: #ffffff;
        margin: 6px 0;
    }
    .metric-desc {
        font-size: 11px;
        color: #64748b;
        line-height: 1.4;
    }
    
    /* Section Headers */
    .section-header {
        font-size: 20px;
        font-weight: 600;
        color: #ffffff;
        margin-bottom: 18px;
        border-left: 4px solid #8b5cf6;
        padding-left: 12px;
        letter-spacing: -0.01em;
    }
    
    /* Primary CTA Button override */
    div.stButton > button {
        background: linear-gradient(135deg, #7c3aed 0%, #06b6d4 100%) !important;
        color: #ffffff !important;
        border: none !important;
        padding: 12px 28px !important;
        border-radius: 10px !important;
        font-weight: 600 !important;
        font-size: 16px !important;
        box-shadow: 0 4px 18px rgba(124, 58, 237, 0.25) !important;
        transition: all 0.2s ease !important;
        width: 100% !important;
        margin-top: 10px !important;
        cursor: pointer !important;
    }
    div.stButton > button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 6px 22px rgba(124, 58, 237, 0.4) !important;
        border: none !important;
    }
    div.stButton > button:active {
        transform: translateY(0px) !important;
    }
    
    /* Sidebar enhancements */
    section[data-testid="stSidebar"] {
        background-color: #080b13 !important;
        border-right: 1px solid rgba(255, 255, 255, 0.05) !important;
    }
    .sidebar-text {
        font-size: 13.5px;
        line-height: 1.6;
        color: #94a3b8;
    }
    .sidebar-highlight {
        color: #22d3ee;
        font-weight: 500;
    }
    
    /* Style Dataframe and inputs natively where possible */
    div[data-testid="stDataFrame"] {
        background: rgba(17, 24, 39, 0.5) !important;
        border: 1px solid rgba(255, 255, 255, 0.06) !important;
        border-radius: 10px !important;
    }
    </style>
    """, unsafe_allow_html=True)

# Sidebar Layout
st.sidebar.markdown(f"""
    <div style='text-align: center; margin-bottom: 25px;'>
        <h2 style='color: #ffffff; font-weight: 700; letter-spacing: -0.02em;'>🎓 System Menu</h2>
    </div>
    <hr style='margin-bottom: 25px; border-color: rgba(255,255,255,0.06);'>
    """, unsafe_allow_html=True)

st.sidebar.markdown("""
    <div class='sidebar-text'>
        <h3>Project Information</h3>
        <p><b>Project Title:</b><br>Student Result Prediction System</p>
        <p><b>Developer:</b><br><span class='sidebar-highlight'>Gourinandhana A M</span></p>
        <hr style='margin: 20px 0; border-color: rgba(255,255,255,0.06);'>
        <h3>Model Technical Details</h3>
        <p><b>Classifier:</b> Logistic Regression</p>
        <p><b>Features:</b> 5 Academic & Lifestyle metrics</p>
        <p><b>Scaling:</b> StandardScaler</p>
        <p><b>Split:</b> 80% Train, 20% Test</p>
    </div>
    """, unsafe_allow_html=True)

# Header Section
st.markdown("<div class='main-title'>Student Result Prediction System</div>", unsafe_allow_html=True)
st.markdown("<div class='subtitle'>A Machine Learning-Powered Web Application for Identifying At-Risk Students Early</div>", unsafe_allow_html=True)

# Create 3 Tabs
tab1, tab2, tab3 = st.tabs([
    "🎯 Predict Result", 
    "📊 Data Analysis", 
    "📈 Model Performance"
])

# ==================== TAB 1: PREDICT RESULT ====================
with tab1:
    st.markdown("<div class='section-header'>Enter Student Parameters</div>", unsafe_allow_html=True)
    
    # 2-column input sliders wrapped inside a card
    st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
    col1, col2 = st.columns(2)
    
    with col1:
        hours_study = st.slider("Daily Study Hours", min_value=1, max_value=12, value=6, step=1, help="Number of hours the student studies daily.")
        attendance = st.slider("Class Attendance Percentage (%)", min_value=40, max_value=100, value=75, step=1, help="Student's classroom attendance rate.")
        sleep_hours = st.slider("Average Daily Sleep Hours", min_value=4, max_value=10, value=7, step=1, help="Average hours of sleep per night.")
        
    with col2:
        prev_marks = st.slider("Marks in Previous Exam", min_value=30, max_value=100, value=65, step=1, help="Score obtained in the previous examination.")
        assignments = st.slider("Number of Assignments Submitted", min_value=0, max_value=10, value=6, step=1, help="Assignments completed and submitted.")
    
    predict_clicked = st.button("Predict Result", type="primary")
    st.markdown("</div>", unsafe_allow_html=True)

    if predict_clicked:
        try:
            result, confidence = predict_result(
                study_hours=hours_study,
                attendance=attendance,
                previous_marks=prev_marks,
                assignments_done=assignments,
                sleep_hours=sleep_hours
            )
            
            # Outputs display
            st.markdown("<div class='section-header'>Prediction Output</div>", unsafe_allow_html=True)
            res_col1, res_col2 = st.columns([1, 1])
            
            with res_col1:
                if result == "PASS":
                    st.markdown(f"""
                        <div class='result-pass'>
                            <span style='font-size: 20px; text-transform: uppercase; tracking: 0.05em; opacity: 0.8;'>🎉 Prediction Verdict</span>
                            <div class='result-value'>{result}</div>
                            <span style='font-size: 16px; opacity: 0.9;'>Confidence Score: <b>{confidence:.2f}%</b></span>
                        </div>
                        """, unsafe_allow_html=True)
                else:
                    st.markdown(f"""
                        <div class='result-fail'>
                            <span style='font-size: 20px; text-transform: uppercase; tracking: 0.05em; opacity: 0.8;'>⚠️ Prediction Verdict</span>
                            <div class='result-value'>{result}</div>
                            <span style='font-size: 16px; opacity: 0.9;'>Confidence Score: <b>{confidence:.2f}%</b></span>
                        </div>
                        """, unsafe_allow_html=True)
            
            with res_col2:
                # Summary table
                st.markdown("<div style='font-size:15px; font-weight:600; color: #ffffff; margin-bottom:10px;'>Input Parameter Summary</div>", unsafe_allow_html=True)
                summary_data = {
                    "Parameter": [
                        "Daily Study Hours", 
                        "Class Attendance (%)", 
                        "Previous Exam Marks", 
                        "Assignments Completed", 
                        "Daily Sleep Hours"
                    ],
                    "Value": [
                        f"{hours_study} hrs", 
                        f"{attendance}%", 
                        f"{prev_marks} / 100", 
                        f"{assignments} / 10", 
                        f"{sleep_hours} hrs"
                    ]
                }
                summary_df = pd.DataFrame(summary_data)
                st.dataframe(summary_df, use_container_width=True, hide_index=True)
                
        except Exception as e:
            st.error(f"Error during prediction: {e}")

# ==================== TAB 2: DATA ANALYSIS ====================
with tab2:
    if df is not None:
        # Calculate summary statistics
        total_students = len(df)
        pass_count = int(df['Result'].sum())
        fail_count = total_students - pass_count
        pass_rate = (pass_count / total_students) * 100
        
        st.markdown("<div class='section-header'>Dataset Summary Statistics</div>", unsafe_allow_html=True)
        
        # Display styled metrics cards in responsive layout
        kpi1, kpi2, kpi3, kpi4 = st.columns(4)
        with kpi1:
            st.markdown(f"""
                <div class='metric-card' style='border-top: 4px solid #8b5cf6;'>
                    <div class='metric-title'>Total Students</div>
                    <div class='metric-value-text'>{total_students}</div>
                    <div class='metric-desc'>Total records in synthetic dataset</div>
                </div>
                """, unsafe_allow_html=True)
        with kpi2:
            st.markdown(f"""
                <div class='metric-card' style='border-top: 4px solid #10b981;'>
                    <div class='metric-title'>Passed Students</div>
                    <div class='metric-value-text'>{pass_count}</div>
                    <div class='metric-desc'>Students with final mark ≥ 50</div>
                </div>
                """, unsafe_allow_html=True)
        with kpi3:
            st.markdown(f"""
                <div class='metric-card' style='border-top: 4px solid #ef4444;'>
                    <div class='metric-title'>Failed Students</div>
                    <div class='metric-value-text'>{fail_count}</div>
                    <div class='metric-desc'>Students with final mark < 50</div>
                </div>
                """, unsafe_allow_html=True)
        with kpi4:
            st.markdown(f"""
                <div class='metric-card' style='border-top: 4px solid #06b6d4;'>
                    <div class='metric-title'>Pass Rate</div>
                    <div class='metric-value-text'>{pass_rate:.1f}%</div>
                    <div class='metric-desc'>Overall percentage of passing students</div>
                </div>
                """, unsafe_allow_html=True)
        
        st.markdown("<div class='section-header'>Data Insights & Visualizations</div>", unsafe_allow_html=True)
        
        # Create a 2x2 grid for charts
        row1_col1, row1_col2 = st.columns(2)
        row2_col1, row2_col2 = st.columns(2)
        
        with row1_col1:
            fig1 = plots.plot_study_hours_vs_marks(df)
            st.pyplot(fig1)
            
        with row1_col2:
            fig2 = plots.plot_attendance_vs_marks(df)
            st.pyplot(fig2)
            
        with row2_col1:
            fig3 = plots.plot_pass_fail_pie(df)
            st.pyplot(fig3)
            
        with row2_col2:
            fig4 = plots.plot_marks_distribution(df)
            st.pyplot(fig4)
    else:
        st.warning("No data loaded. Please make sure data/student_data.csv exists.")

# ==================== TAB 3: MODEL PERFORMANCE ====================
with tab3:
    if df is not None:
        try:
            # Recreate test split and model predictions to calculate exact metrics
            model_path = os.path.join(os.path.dirname(__file__), "saved_model", "model.pkl")
            scaler_path = os.path.join(os.path.dirname(__file__), "saved_model", "scaler.pkl")
            
            if not os.path.exists(model_path):
                model_path = "saved_model/model.pkl"
                scaler_path = "saved_model/scaler.pkl"
                
            model = joblib.load(model_path)
            scaler = joblib.load(scaler_path)
            
            # Split dataset
            X = df[["Hours_Study", "Attendance", "Previous_Marks", "Assignments_Done", "Sleep_Hours"]]
            y = df["Result"]
            X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
            
            X_test_scaled = scaler.transform(X_test)
            y_pred = model.predict(X_test_scaled)
            
            # Compute stats
            accuracy = accuracy_score(y_test, y_pred)
            precision = precision_score(y_test, y_pred)
            recall = recall_score(y_test, y_pred)
            f1 = f1_score(y_test, y_pred)
            cm = confusion_matrix(y_test, y_pred)
            
            st.markdown("<div class='section-header'>Model Evaluation Metrics</div>", unsafe_allow_html=True)
            
            # Display metrics cards
            m1, m2, m3, m4 = st.columns(4)
            with m1:
                st.markdown(f"""
                    <div class='metric-card' style='border-top: 4px solid #8b5cf6;'>
                        <div class='metric-title'>Accuracy</div>
                        <div class='metric-value-text'>{accuracy*100:.1f}%</div>
                        <div class='metric-desc'>Total correct predictions</div>
                    </div>
                    """, unsafe_allow_html=True)
            with m2:
                st.markdown(f"""
                    <div class='metric-card' style='border-top: 4px solid #10b981;'>
                        <div class='metric-title'>Precision</div>
                        <div class='metric-value-text'>{precision*100:.1f}%</div>
                        <div class='metric-desc'>Correct positive predictions</div>
                    </div>
                    """, unsafe_allow_html=True)
            with m3:
                st.markdown(f"""
                    <div class='metric-card' style='border-top: 4px solid #ef4444;'>
                        <div class='metric-title'>Recall</div>
                        <div class='metric-value-text'>{recall*100:.1f}%</div>
                        <div class='metric-desc'>Proportion of actual passes identified</div>
                    </div>
                    """, unsafe_allow_html=True)
            with m4:
                st.markdown(f"""
                    <div class='metric-card' style='border-top: 4px solid #06b6d4;'>
                        <div class='metric-title'>F1 Score</div>
                        <div class='metric-value-text'>{f1*100:.1f}%</div>
                        <div class='metric-desc'>Harmonic mean of Precision & Recall</div>
                    </div>
                    """, unsafe_allow_html=True)
            
            # Charts side by side
            st.markdown("<div class='section-header'>Performance Graphs</div>", unsafe_allow_html=True)
            graph_col1, graph_col2 = st.columns(2)
            
            with graph_col1:
                fig_cm = plots.plot_confusion_matrix(cm)
                st.pyplot(fig_cm)
                
            with graph_col2:
                feature_names = ["Hours_Study", "Attendance", "Previous_Marks", "Assignments_Done", "Sleep_Hours"]
                fig_fi = plots.plot_feature_importance(model, feature_names)
                st.pyplot(fig_fi)
                
            # Metric Explanations in Plain English
            st.markdown("<div class='section-header'>Understanding the Metrics</div>", unsafe_allow_html=True)
            st.markdown("""
            <div class='glass-card'>
                <ul style='line-height: 1.8; margin-bottom: 0; color: #cbd5e1;'>
                    <li><b>Accuracy ({accuracy_val:.1f}%):</b> Out of all 100 test students, the model correctly predicted <b>{correct_count}</b> of their results. It tells us how often the model is correct overall.</li>
                    <li><b>Precision ({precision_val:.1f}%):</b> When the model predicts that a student will <b>PASS</b>, it is correct <b>{precision_val:.1f}%</b> of the time. This measures the reliability of pass predictions.</li>
                    <li><b>Recall ({recall_val:.1f}%):</b> Of all the students who actually passed, the model successfully caught <b>{recall_val:.1f}%</b> of them. This shows the system's ability to find all successful students.</li>
                    <li><b>F1 Score ({f1_val:.1f}%):</b> The balanced score of both Precision and Recall. Since both are high, our model is highly reliable and does not suffer from extreme biases.</li>
                </ul>
            </div>
            """.format(
                accuracy_val=accuracy*100, 
                correct_count=int(accuracy*100),
                precision_val=precision*100, 
                recall_val=recall*100, 
                f1_val=f1*100
            ), unsafe_allow_html=True)
            
        except Exception as e:
            st.error(f"Error loading model metrics: {e}")
    else:
        st.warning("No data loaded. Please make sure data/student_data.csv exists.")
