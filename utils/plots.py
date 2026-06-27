import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
import pandas as pd

# Set a stylish dark theme for the plots
sns.set_theme(style="dark")
plt.rcParams.update({
    'font.family': 'sans-serif',
    'font.size': 10,
    'text.color': '#E2E8F0',
    'axes.labelcolor': '#94A3B8',
    'xtick.color': '#94A3B8',
    'ytick.color': '#94A3B8',
    'axes.edgecolor': '#334155',
    'grid.color': '#1E293B',
    'figure.facecolor': '#0B0F19',
    'axes.facecolor': '#111827',
    'axes.labelsize': 11,
    'axes.titlesize': 12,
    'xtick.labelsize': 9,
    'ytick.labelsize': 9,
    'figure.titlesize': 14,
})

# Custom color palette matching a premium dark UI
PRIMARY_COLOR = '#8B5CF6'    # Violet
SECONDARY_COLOR = '#06B6D4'  # Cyan/Teal
ACCENT_COLOR = '#EF4444'     # Coral/Red
SUCCESS_COLOR = '#10B981'    # Emerald

def plot_study_hours_vs_marks(df):
    """Generates a scatter plot of Study Hours vs Marks with a regression line."""
    fig, ax = plt.subplots(figsize=(6, 4))
    sns.regplot(
        data=df,
        x='Hours_Study',
        y='Marks',
        scatter_kws={'alpha': 0.6, 'color': PRIMARY_COLOR},
        line_kws={'color': SECONDARY_COLOR, 'linewidth': 2},
        ax=ax
    )
    ax.set_title('Study Hours vs Final Marks', pad=15, fontweight='bold', color='#FFFFFF')
    ax.set_xlabel('Daily Study Hours')
    ax.set_ylabel('Calculated Marks')
    ax.set_xlim(0, 13)
    ax.grid(True, color='#1E293B')
    plt.tight_layout()
    return fig

def plot_attendance_vs_marks(df):
    """Generates a scatter plot of Attendance vs Marks with a regression line."""
    fig, ax = plt.subplots(figsize=(6, 4))
    sns.regplot(
        data=df,
        x='Attendance',
        y='Marks',
        scatter_kws={'alpha': 0.6, 'color': SECONDARY_COLOR},
        line_kws={'color': PRIMARY_COLOR, 'linewidth': 2},
        ax=ax
    )
    ax.set_title('Attendance vs Final Marks', pad=15, fontweight='bold', color='#FFFFFF')
    ax.set_xlabel('Attendance Percentage (%)')
    ax.set_ylabel('Calculated Marks')
    ax.set_xlim(35, 105)
    ax.grid(True, color='#1E293B')
    plt.tight_layout()
    return fig

def plot_pass_fail_pie(df):
    """Generates a pie chart of Pass vs Fail distribution."""
    counts = df['Result'].value_counts()
    labels = ['Pass' if idx == 1 else 'Fail' for idx in counts.index]
    colors = [SUCCESS_COLOR if lbl == 'Pass' else ACCENT_COLOR for lbl in labels]
    
    fig, ax = plt.subplots(figsize=(5, 5))
    ax.pie(
        counts, 
        labels=labels, 
        autopct='%1.1f%%', 
        startangle=90, 
        colors=colors,
        textprops={'fontweight': 'bold', 'color': '#FFFFFF'},
        wedgeprops={'edgecolor': '#111827', 'linewidth': 2, 'antialiased': True}
    )
    # Add a circle at the center to make it a donut chart
    centre_circle = plt.Circle((0,0),0.70,fc='#111827')
    fig.gca().add_artist(centre_circle)
    
    ax.set_title('Pass vs Fail Ratio', pad=15, fontweight='bold', color='#FFFFFF')
    plt.tight_layout()
    return fig

def plot_marks_distribution(df):
    """Generates a histogram with KDE curve of Marks distribution."""
    fig, ax = plt.subplots(figsize=(6, 4))
    sns.histplot(
        data=df,
        x='Marks',
        kde=True,
        color=PRIMARY_COLOR,
        alpha=0.4,
        ax=ax,
        bins=20
    )
    ax.axvline(50, color=ACCENT_COLOR, linestyle='--', linewidth=2, label='Passing Threshold (50)')
    ax.set_title('Distribution of Final Marks', pad=15, fontweight='bold', color='#FFFFFF')
    ax.set_xlabel('Final Marks')
    ax.set_ylabel('Count of Students')
    ax.legend(frameon=True, facecolor='#111827', edgecolor='none')
    ax.grid(True, color='#1E293B')
    plt.tight_layout()
    return fig

def plot_confusion_matrix(cm):
    """Generates a heatmap of the confusion matrix."""
    fig, ax = plt.subplots(figsize=(5, 4))
    sns.heatmap(
        cm,
        annot=True,
        fmt='d',
        cmap=sns.dark_palette(PRIMARY_COLOR, as_cmap=True),
        xticklabels=['Fail', 'Pass'],
        yticklabels=['Fail', 'Pass'],
        cbar=False,
        ax=ax,
        annot_kws={'size': 12, 'weight': 'bold', 'color': '#FFFFFF'}
    )
    ax.set_title('Confusion Matrix', pad=15, fontweight='bold', color='#FFFFFF')
    ax.set_xlabel('Predicted Label', labelpad=10, color='#94A3B8')
    ax.set_ylabel('True Label', labelpad=10, color='#94A3B8')
    plt.tight_layout()
    return fig

def plot_feature_importance(model, feature_names):
    """Generates a horizontal bar chart of feature coefficients."""
    coefficients = model.coef_[0]
    importance_df = pd.DataFrame({
        'Feature': [f.replace('_', ' ') for f in feature_names],
        'Coefficient': coefficients,
        'Absolute': np.abs(coefficients)
    }).sort_values(by='Absolute', ascending=True)
    
    fig, ax = plt.subplots(figsize=(6, 4))
    colors = [PRIMARY_COLOR if val >= 0 else ACCENT_COLOR for val in importance_df['Coefficient']]
    
    bars = ax.barh(
        importance_df['Feature'],
        importance_df['Coefficient'],
        color=colors,
        height=0.6,
        edgecolor='none'
    )
    
    # Add labels on bars
    for bar in bars:
        width = bar.get_width()
        x_pos = width + 0.05 if width >= 0 else width - 0.25
        ax.text(
            x_pos,
            bar.get_y() + bar.get_height()/2,
            f'{width:.2f}',
            va='center',
            ha='left' if width >= 0 else 'right',
            fontweight='bold',
            fontsize=9,
            color='#FFFFFF'
        )
        
    ax.axvline(0, color='#94A3B8', linewidth=1, linestyle='-')
    ax.set_title('Feature Importance (Model Coefficients)', pad=15, fontweight='bold', color='#FFFFFF')
    ax.set_xlabel('Coefficient Value')
    
    # Clean spines
    sns.despine(ax=ax, left=True, bottom=True)
    ax.grid(True, color='#1E293B', axis='x')
    plt.tight_layout()
    return fig
