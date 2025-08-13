import streamlit as st
import matplotlib.pyplot as plt

class NutritionDisplay:
    """
    This class handles the UI rendering of nutritional information and charts
    for a selected snack product in the Streamlit application.

    It provides:
    - A clean and styled summary of nutritional metrics
    - A pastel-colored bar chart for comparison
    - Blur-glass effect boxes for a modern UI look
    """

    def __init__(self, df):
        """
        Initialize with the product DataFrame.
        :param df: Pandas DataFrame containing all product records
        """
        self.df = df

    def blurred_metric(self, label, value, unit=""):
        """
        Display a single nutrition metric in a styled, blurred-glass box.
        Used inside a Streamlit column for a compact and elegant layout.
        :param label: Label for the metric (e.g., "Calories")
        :param value: Numeric value (e.g., 150)
        :param unit: Optional unit (e.g., "g", "kcal")
        """
        st.markdown(f"""
        <div style='
            background-color: rgba(255, 255, 255, 0.6);
            backdrop-filter: blur(10px);
            -webkit-backdrop-filter: blur(10px);
            padding: 10px 15px;
            border-radius: 12px;
            margin: 5px 0;
            text-align: center;
            font-family: Poppins, sans-serif;
        '>
            <div style='font-size: 0.9rem; color: #333;'>{label}</div>
            <div style='font-size: 1.5rem; font-weight: 600; color: #000;'>{value} {unit}</div>
        </div>
        """, unsafe_allow_html=True)

    def plot_nutrition_chart(self, snack_dict, title="Nutritional values per 100g", fontsize=10):
        """
        Draw a bar chart comparing nutrition values (per 100g) for a product.
        Useful for at-a-glance comparison of multiple nutrients.
        :param snack_dict: Dictionary with nutrient name as key and value as float
        :param title: Title of the chart 
        :param fontsize: Font size for chart labels and titles
        """
        pastel_colors = ['#A8D5BA', '#FBC687', '#F4978E', '#A6C6EA', '#E3C0D3']
        fig, ax = plt.subplots(figsize=(5, 3))
        labels = list(snack_dict.keys())
        values = list(snack_dict.values())
        bars = ax.bar(labels, values, color=pastel_colors)
        ax.set_xticklabels(labels, fontsize=fontsize, color="#FFFFFF")
        ax.set_title(title, fontsize=fontsize+2, color='white')
        ax.set_ylabel("g per 100g", fontsize=fontsize, color="#F9F9F9")   
        ax.set_ylim(0, max(values) + 20)  
        ax.tick_params(axis='y', labelsize=fontsize, colors="#FFFFFF")  

        
        # Styling the chart
        ax.set_facecolor("#ffffffcc")
        fig.patch.set_alpha(0.0)
        ax.set_title(title, fontsize=fontsize+2)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.spines["left"].set_alpha(0.2)
        ax.spines["bottom"].set_alpha(0.2)
        ax.tick_params(axis='x', rotation=20)

        # Add value labels on top of bars
        for bar in bars:
            height = bar.get_height()
            ax.annotate(f'{height:.1f}',
                        xy=(bar.get_x() + bar.get_width() / 2, height),
                        xytext=(0, 10),
                        textcoords="offset points",
                        ha='center', va='bottom', fontsize=fontsize-1, color="#F9F9F9")
            bar.set_edgecolor("#444")
            bar.set_linewidth(0.5)

        st.pyplot(fig)

    def nutrition_info(self, produkt, label):
        """
        Display all nutrition metrics and a chart for a selected product.
        Combines metric boxes and a bar chart into a single visual section.
        :param produkt: Product name selected by user
        :param label: Additional context label (e.g., "Selected Snack" or "Alternative")
        """
        selected = self.df[self.df["Produkt"] == produkt].iloc[0]

        st.markdown(f"""
        <div class='blur-box' style='font-size: 1.75rem; color: #004d40; font-weight: 600; text-align: center;'>
            Nutritional values of {label}: {produkt}
        </div>
        """, unsafe_allow_html=True)

        # Two-column layout for metrics
        col1, col2 = st.columns(2)
        with col1:
            self.blurred_metric("Calories", selected["Kalorien pro 100g (kcal)"], "kcal")
            self.blurred_metric("Protein", selected["Protein pro 100g"], "g")
            self.blurred_metric("Carbs", selected["Kohlenhydrate pro 100g"], "g")
        with col2:
            self.blurred_metric("Sugar", selected["Zucker pro 100g"], "g")
            self.blurred_metric("Saturated Fat", selected["gesättigte Fettsäuren pro 100g in g"], "g")

        # Show bar chart of all values
        self.plot_nutrition_chart({
            "Calories": selected["Kalorien pro 100g (kcal)"],
            "Sugar": selected["Zucker pro 100g"],
            "Protein": selected["Protein pro 100g"],
            "Saturated Fat": selected["gesättigte Fettsäuren pro 100g in g"],
            "Carbs": selected["Kohlenhydrate pro 100g"]
        })
