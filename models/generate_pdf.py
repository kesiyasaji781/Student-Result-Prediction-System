import os
from reportlab.lib.pagesizes import letter
from reportlab.lib.colors import HexColor
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.pdfgen import canvas

class NumberedCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super(NumberedCanvas, self).__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            super(NumberedCanvas, self).showPage()
        super(NumberedCanvas, self).save()

    def draw_page_decorations(self, page_count):
        # Do not draw headers/footers on the cover page (Page 1)
        if self._pageNumber == 1:
            return

        self.saveState()
        
        # Header line (Top of page)
        self.setStrokeColor(HexColor("#2563EB")) # Vibrant Blue
        self.setLineWidth(1.0)
        self.line(54, 748, letter[0] - 54, 748)
        
        # Footer line (Bottom of page)
        self.line(54, 45, letter[0] - 54, 45)
        
        self.restoreState()

class RoundedBackgroundTable(Table):
    def __init__(self, data, colWidths=None, rowHeights=None, style=None, repeatRows=0, cornerRadius=12, backgroundColor=HexColor('#1E3A8A'), **kwargs):
        super().__init__(data, colWidths, rowHeights, style, repeatRows, **kwargs)
        self.cornerRadius = cornerRadius
        self.backgroundColor = backgroundColor

    def draw(self):
        self.canv.saveState()
        self.canv.setFillColor(self.backgroundColor)
        # x, y, width, height, radius
        self.canv.roundRect(0, 0, self._width, self._height, self.cornerRadius, fill=True, stroke=False)
        self.canv.restoreState()
        super().draw()

def build_pdf(filename="Student_Result_Prediction_DPR.pdf"):
    # Page setup: letter size is 612 x 792 points. Margins: 0.75" (54 pt)
    doc = SimpleDocTemplate(
        filename,
        pagesize=letter,
        leftMargin=54,
        rightMargin=54,
        topMargin=54,
        bottomMargin=54
    )
    
    styles = getSampleStyleSheet()
    
    # Custom Palette
    c_primary = HexColor("#1E3A8A")
    c_secondary = HexColor("#2563EB")
    c_text = HexColor("#1E293B")
    c_border = HexColor("#CBD5E1")
    c_bg_light = HexColor("#F1F5F9")
    
    # Styles Definition
    styles.add(ParagraphStyle(
        name='CoverTitleText',
        fontName='Helvetica-Bold',
        fontSize=24,
        leading=30,
        textColor=HexColor('#FFFFFF'),
        alignment=1
    ))
    
    styles.add(ParagraphStyle(
        name='CoverSubtext',
        fontName='Helvetica',
        fontSize=13,
        leading=16,
        textColor=HexColor('#C7D2FE'),
        alignment=1
    ))
    
    styles.add(ParagraphStyle(
        name='CoverDescText',
        fontName='Helvetica',
        fontSize=10.5,
        leading=14,
        textColor=HexColor('#E2E8F0'),
        alignment=1
    ))

    styles.add(ParagraphStyle(
        name='SectionHeading',
        fontName='Helvetica-Bold',
        fontSize=14,
        leading=18,
        textColor=HexColor("#4F46E5"),
        spaceBefore=12,
        spaceAfter=6,
        keepWithNext=True
    ))

    styles.add(ParagraphStyle(
        name='SubSectionHeading',
        fontName='Helvetica-Bold',
        fontSize=11,
        leading=14,
        textColor=c_secondary,
        spaceBefore=8,
        spaceAfter=4,
        keepWithNext=True
    ))

    # Standard body text
    styles['Normal'].textColor = c_text
    styles['Normal'].fontSize = 10
    styles['Normal'].leading = 14
    styles['Normal'].spaceAfter = 6

    # Table Text Styling
    style_th = ParagraphStyle(
        name='TableHead',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        textColor=HexColor("#FFFFFF"),
        spaceAfter=0
    )
    style_tb = ParagraphStyle(
        name='TableBody',
        parent=styles['Normal'],
        spaceAfter=0
    )
    style_tb_bold = ParagraphStyle(
        name='TableBodyBold',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        textColor=c_primary,
        spaceAfter=0
    )

    # Code block styling
    styles.add(ParagraphStyle(
        name='CodeSnippet',
        fontName='Courier',
        fontSize=8.5,
        leading=11,
        textColor=HexColor("#0F172A"),
        backColor=c_bg_light,
        borderPadding=6,
        spaceBefore=4,
        spaceAfter=6,
        keepWithNext=True
    ))

    story = []
    
    # ------------------ PAGE 1: COVER PAGE ------------------
    story.append(Spacer(1, 40))
    # Title Box (Blue Rounded Container Banner)
    title_data = [
        [Paragraph("■ Student Result Prediction", styles['CoverTitleText'])],
        [Spacer(1, 4)],
        [Paragraph("Detailed Project Report (DPR)", styles['CoverSubtext'])],
        [Spacer(1, 4)],
        [Paragraph("Machine Learning Web Application using Python & Streamlit", styles['CoverDescText'])]
    ]
    title_table = RoundedBackgroundTable(title_data, colWidths=[504])
    title_table.setStyle(TableStyle([
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING', (0,0), (-1,-1), 18),
        ('BOTTOMPADDING', (0,0), (-1,-1), 18),
        ('LEFTPADDING', (0,0), (-1,-1), 20),
        ('RIGHTPADDING', (0,0), (-1,-1), 20),
    ]))
    story.append(title_table)
    story.append(Spacer(1, 40))
    
    # Metadata Table
    meta_rows = [
        ["Project Title", "Student Result Prediction System"],
        ["Technology", "Python, Streamlit, scikit-learn, Pandas, NumPy, Matplotlib, Seaborn"],
        ["Domain", "Machine Learning / Data Science"],
        ["Model Used", "Logistic Regression"],
        ["Dataset", "500 Synthetic Student Records"],
        ["Developed By", "Gourinandhana A M"],
        ["Organization", "VaultSphere AI Technologies Pvt. Ltd."],
        ["Date", "June 2026"]
    ]
    
    meta_table_data = []
    for row in meta_rows:
        meta_table_data.append([
            Paragraph(row[0], style_tb_bold),
            Paragraph(row[1], style_tb)
        ])
        
    meta_table = Table(meta_table_data, colWidths=[140, 364])
    ts = TableStyle([
        ('GRID', (0,0), (-1,-1), 0.5, HexColor('#C7D2FE')),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING', (0,0), (-1,-1), 8),
        ('BOTTOMPADDING', (0,0), (-1,-1), 8),
        ('LEFTPADDING', (0,0), (-1,-1), 10),
        ('RIGHTPADDING', (0,0), (-1,-1), 10),
    ])
    
    for i in range(len(meta_rows)):
        ts.add('BACKGROUND', (0, i), (0, i), HexColor('#EEF2FF'))
        bg = HexColor('#FFFFFF') if i % 2 == 0 else HexColor('#F8FAFC')
        ts.add('BACKGROUND', (1, i), (1, i), bg)
        
    meta_table.setStyle(ts)
    story.append(meta_table)
    story.append(PageBreak())
 
    # ------------------ PAGE 2: SECTIONS 1, 2, 3 ------------------
    story.append(Paragraph("1. Abstract", styles['SectionHeading']))
    story.append(Paragraph(
        "The Student Result Prediction System is a Machine Learning web application built using Python and "
        "Streamlit. It predicts whether a student will PASS or FAIL based on five key academic and lifestyle "
        "features: study hours, attendance percentage, previous exam marks, number of assignments "
        "completed, and sleep hours. The application uses Logistic Regression trained on a synthetic dataset "
        "of 500 students and provides real-time predictions along with confidence scores, interactive data "
        "visualizations, and model performance metrics.", styles['Normal']))
    
    story.append(Spacer(1, 10))
    story.append(Paragraph("2. Objectives", styles['SectionHeading']))
    story.append(Paragraph("• Build a real-world ML-powered web application from scratch using Python.", styles['Normal']))
    story.append(Paragraph("• Train a Logistic Regression classifier on a realistic student dataset.", styles['Normal']))
    story.append(Paragraph("• Provide instant PASS / FAIL predictions with confidence percentages.", styles['Normal']))
    story.append(Paragraph("• Visualize data insights using Matplotlib and Seaborn graphs.", styles['Normal']))
    story.append(Paragraph("• Display model performance metrics: Accuracy, Precision, Recall, F1 Score, and Confusion Matrix.", styles['Normal']))
    story.append(Paragraph("• Demonstrate the complete Data Science pipeline — from data to deployment.", styles['Normal']))
    
    story.append(Spacer(1, 10))
    story.append(Paragraph("3. Problem Statement", styles['SectionHeading']))
    story.append(Paragraph(
        "In educational institutions, identifying at-risk students early can help teachers and administrators take "
        "corrective action before final examinations. Traditional methods rely on manual observation, which is "
        "slow and error-prone. This project automates the prediction using a trained ML model that analyses "
        "multiple student parameters simultaneously and delivers an instant, data-driven verdict.", styles['Normal']))
    story.append(PageBreak())
 
    # ------------------ PAGE 3: SECTIONS 4, 5 ------------------
    story.append(Paragraph("4. Tools & Technologies Used", styles['SectionHeading']))
    
    tools_headers = ["Tool / Library", "Version", "Purpose"]
    tools_rows = [
        ["Python", "3.10+", "Core programming language"],
        ["Streamlit", "1.35+", "Web application framework — converts Python into a live website"],
        ["scikit-learn", "1.4+", "ML library — Logistic Regression, train/test split, metrics"],
        ["Pandas", "2.0+", "Data manipulation and DataFrame operations"],
        ["NumPy", "1.26+", "Numerical computations and synthetic data generation"],
        ["Matplotlib", "3.8+", "Scatter plots, histograms, bar charts"],
        ["Seaborn", "0.13+", "Confusion matrix heatmap visualisation"]
    ]
    
    tools_table_data = [[Paragraph(h, style_th) for h in tools_headers]]
    for row in tools_rows:
        tools_table_data.append([
            Paragraph(row[0], style_tb_bold),
            Paragraph(row[1], style_tb),
            Paragraph(row[2], style_tb)
        ])
        
    tools_table = Table(tools_table_data, colWidths=[110, 70, 324])
    tools_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), HexColor('#4F46E5')),
        ('GRID', (0,0), (-1,-1), 0.5, c_border),
        ('TOPPADDING', (0,0), (-1,-1), 5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [HexColor('#FFFFFF'), HexColor('#F8FAFC')]),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
    ]))
    story.append(tools_table)
    story.append(Spacer(1, 15))
    
    story.append(Paragraph("5. Dataset Description", styles['SectionHeading']))
    story.append(Paragraph(
        "A synthetic dataset of 500 student records was generated using NumPy random functions with a "
        "realistic marks formula to simulate real-world conditions.", styles['Normal']))
    
    feat_headers = ["Feature", "Range", "Description"]
    feat_rows = [
        ["Hours_Study", "1 – 12", "Daily study hours"],
        ["Attendance", "40 – 100%", "Class attendance percentage"],
        ["Previous_Marks", "30 – 100", "Marks in previous exam"],
        ["Assignments_Done", "0 – 10", "Number of assignments submitted"],
        ["Sleep_Hours", "4 – 10", "Average daily sleep hours"],
        ["Result (Target)", "0 / 1", "0 = Fail (marks < 50), 1 = Pass (marks >= 50)"]
    ]
    
    feat_table_data = [[Paragraph(h, style_th) for h in feat_headers]]
    for row in feat_rows:
        feat_table_data.append([
            Paragraph(row[0], style_tb_bold),
            Paragraph(row[1], style_tb),
            Paragraph(row[2], style_tb)
        ])
        
    feat_table = Table(feat_table_data, colWidths=[120, 80, 304])
    feat_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), HexColor('#4F46E5')),
        ('GRID', (0,0), (-1,-1), 0.5, c_border),
        ('TOPPADDING', (0,0), (-1,-1), 5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [HexColor('#FFFFFF'), HexColor('#F8FAFC')]),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
    ]))
    story.append(feat_table)
    story.append(PageBreak())
 
    # ------------------ PAGE 4: SECTIONS 6, 7 ------------------
    story.append(Paragraph("6. System Architecture", styles['SectionHeading']))
    story.append(Paragraph("The application follows a straightforward single-tier pipeline:", styles['Normal']))
    
    arch_headers = ["Step", "Component", "Description"]
    arch_rows = [
        ["1", "Data Generation", "NumPy generates 500 synthetic student records"],
        ["2", "Pre-processing", "Pandas DataFrame + StandardScaler normalisation"],
        ["3", "Model Training", "80/20 train-test split, Logistic Regression fit"],
        ["4", "Prediction", "User input → scaled → model.predict() → PASS/FAIL"],
        ["5", "Visualisation", "Matplotlib/Seaborn charts rendered inside Streamlit"],
        ["6", "Web UI", "Streamlit serves the entire app on localhost:8501"]
    ]
    
    arch_table_data = [[Paragraph(h, style_th) for h in arch_headers]]
    for row in arch_rows:
        arch_table_data.append([
            Paragraph(row[0], style_tb_bold),
            Paragraph(row[1], style_tb_bold),
            Paragraph(row[2], style_tb)
        ])
        
    arch_table = Table(arch_table_data, colWidths=[50, 110, 344])
    arch_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), HexColor('#4F46E5')),
        ('GRID', (0,0), (-1,-1), 0.5, c_border),
        ('TOPPADDING', (0,0), (-1,-1), 6),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [HexColor('#FFFFFF'), HexColor('#F8FAFC')]),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
    ]))
    story.append(arch_table)
    story.append(Spacer(1, 15))
    
    story.append(Paragraph("7. Application Features (3 Tabs)", styles['SectionHeading']))
    story.append(Paragraph(
        "• <b>Tab 1 — Predict Result:</b> User enters 5 student parameters via sliders. On clicking Predict, the "
        "model returns PASS or FAIL with a confidence percentage and an input summary table.", styles['Normal']))
    story.append(Paragraph(
        "• <b>Tab 2 — Data Analysis:</b> Displays 4 graphs: Study Hours vs Marks (scatter), Attendance vs "
        "Marks (scatter), Pass/Fail pie chart, and Marks distribution histogram. Also shows summary "
        "statistics (total students, pass count, fail count, pass rate).", styles['Normal']))
    story.append(Paragraph(
        "• <b>Tab 3 — Model Performance:</b> Shows Accuracy, Precision, Recall, and F1 Score metric cards, "
        "a Confusion Matrix heatmap, a Feature Importance bar chart, and a plain-English explanation of "
        "each metric.", styles['Normal']))
    story.append(PageBreak())
 
    # ------------------ PAGE 5: SECTIONS 8, 9, 10 ------------------
    story.append(Paragraph("8. Machine Learning Model", styles['SectionHeading']))
    story.append(Paragraph(
        "Algorithm: <b>Logistic Regression</b> (binary classification). Logistic Regression models the probability "
        "that a given student will pass by fitting a sigmoid function to the feature set. It is interpretable, fast to "
        "train, and highly suitable for binary classification problems with tabular data.", styles['Normal']))
    
    story.append(Paragraph("Training Configuration:", styles['SubSectionHeading']))
    story.append(Paragraph("• Train / Test Split: 80% training (400 students), 20% testing (100 students)", styles['Normal']))
    story.append(Paragraph("• Feature Scaling: StandardScaler (zero mean, unit variance)", styles['Normal']))
    story.append(Paragraph("• Solver: lbfgs | Max Iterations: 1000 | Random State: 42", styles['Normal']))
    
    story.append(Spacer(1, 10))
    story.append(Paragraph("9. Model Performance Metrics", styles['SectionHeading']))
    
    metrics_headers = ["Metric", "Expected Value", "What It Means"]
    metrics_rows = [
        ["Accuracy", "~88 – 93%", "% of students correctly classified"],
        ["Precision", "~87 – 92%", "When model says PASS, how often is it right?"],
        ["Recall", "~90 – 95%", "Of all students who passed, how many were caught?"],
        ["F1 Score", "~88 – 93%", "Harmonic mean of Precision and Recall"]
    ]
    
    metrics_table_data = [[Paragraph(h, style_th) for h in metrics_headers]]
    for row in metrics_rows:
        metrics_table_data.append([
            Paragraph(row[0], style_tb_bold),
            Paragraph(row[1], style_tb),
            Paragraph(row[2], style_tb)
        ])
        
    metrics_table = Table(metrics_table_data, colWidths=[110, 110, 284])
    metrics_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), HexColor('#4F46E5')),
        ('GRID', (0,0), (-1,-1), 0.5, c_border),
        ('TOPPADDING', (0,0), (-1,-1), 5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [HexColor('#FFFFFF'), HexColor('#F8FAFC')]),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
    ]))
    story.append(metrics_table)
    
    story.append(Spacer(1, 10))
    story.append(Paragraph("10. Key Code Snippets", styles['SectionHeading']))
    
    story.append(Paragraph("Model Training:", styles['SubSectionHeading']))
    code_train = (
        "scaler = StandardScaler()\n"
        "X_train_sc = scaler.fit_transform(X_train)\n"
        "model = LogisticRegression(max_iter=1000)\n"
        "model.fit(X_train_sc, y_train)"
    )
    story.append(Paragraph(code_train.replace('\n', '<br/>').replace(' ', '&nbsp;'), styles['CodeSnippet']))
    
    story.append(Paragraph("Prediction with Confidence:", styles['SubSectionHeading']))
    code_pred = (
        "input_data = scaler.transform([[hours, attendance, prev_marks, assignments, sleep]])\n"
        "prediction = model.predict(input_data)[0] # 0 or 1\n"
        "prob = model.predict_proba(input_data)[0] # [fail_prob, pass_prob]"
    )
    story.append(Paragraph(code_pred.replace('\n', '<br/>').replace(' ', '&nbsp;'), styles['CodeSnippet']))
    story.append(PageBreak())
 
    # ------------------ PAGE 6: SECTIONS 11, 12, 13 ------------------
    story.append(Paragraph("11. How to Run the Project", styles['SectionHeading']))
    
    story.append(Paragraph("• Step 1 — Install dependencies:", styles['Normal']))
    story.append(Paragraph("pip install streamlit scikit-learn pandas numpy matplotlib seaborn", styles['CodeSnippet']))
    
    story.append(Paragraph("• Step 2 — Save the file:", styles['Normal']))
    story.append(Paragraph("Save the Python file as Projectt.py inside your project folder", styles['CodeSnippet']))
    
    story.append(Paragraph("• Step 3 — Open terminal in project folder:", styles['Normal']))
    story.append(Paragraph("Right-click folder in File Explorer → Open in Terminal", styles['CodeSnippet']))
    
    story.append(Paragraph("• Step 4 — Run the application:", styles['Normal']))
    story.append(Paragraph("python -m streamlit run Projectt.py", styles['CodeSnippet']))
    
    story.append(Paragraph("• Step 5 — Open in browser:", styles['Normal']))
    story.append(Paragraph("The app launches automatically at http://localhost:8501", styles['CodeSnippet']))
    
    story.append(Spacer(1, 5))
    story.append(Paragraph("12. Future Scope", styles['SectionHeading']))
    story.append(Paragraph("• Connect to a real student database (MySQL / PostgreSQL) instead of synthetic data.", styles['Normal']))
    story.append(Paragraph("• Add more ML models (Random Forest, SVM, XGBoost) and compare their accuracy.", styles['Normal']))
    story.append(Paragraph("• Deploy the app online for free using Streamlit Cloud (share.streamlit.io).", styles['Normal']))
    story.append(Paragraph("• Add student login and role-based access (Teacher / Student / Admin).", styles['Normal']))
    story.append(Paragraph("• Integrate email alerts for at-risk students automatically.", styles['Normal']))
    story.append(Paragraph("• Export prediction reports as downloadable PDF files.", styles['Normal']))
    
    story.append(Spacer(1, 5))
    story.append(Paragraph("13. Conclusion", styles['SectionHeading']))
    story.append(Paragraph(
        "The Student Result Prediction System successfully demonstrates the complete Machine Learning development "
        "lifecycle — from data generation and preprocessing, through model training and evaluation, to deployment "
        "as a fully interactive web application. Built entirely in Python without any HTML or JavaScript, it "
        "showcases how modern Data Science tools (Streamlit, scikit-learn, Pandas, Matplotlib) work together "
        "to create real-world AI products. This project is well-suited as an internship-level portfolio project "
        "and provides an excellent foundation for more advanced enhancements.", styles['Normal']))
    
    story.append(Spacer(1, 15))
    
    # Bottom Signature Bar
    sig_data = [[
        Paragraph("Developed by: Gourinandhana A M | VaultSphere AI Technologies Pvt. Ltd. | June 2026", 
                  ParagraphStyle('SigStyle', fontName='Helvetica-Bold', fontSize=8.5, leading=12, textColor=HexColor('#FFFFFF'), alignment=1))
    ]]
    sig_table = Table(sig_data, colWidths=[504])
    sig_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), HexColor('#1E3A8A')),
        ('TOPPADDING', (0,0), (-1,-1), 8),
        ('BOTTOMPADDING', (0,0), (-1,-1), 8),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
    ]))
    story.append(sig_table)

    # Build the document
    doc.build(story, canvasmaker=NumberedCanvas)

if __name__ == "__main__":
    build_pdf()
    print("PDF Generation Script Completed Successfully!")
