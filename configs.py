# Data path
# You can change the file path/sheet name here
PRODUCT_DATABASE_FILE = "database/250408_API_Food_Daten_neu.xlsx"
PRODUCT_DATABASE_SHEET_NAME = "Tabelle1"
# These are columns to use for text ranking to find similar products better
DESCRIPTION_COL = ["Product description", "Brand", "Categories", "Shop"]

# Columns that are numerical to use for scoring the healthy level
VALUE_COL_MAPPING = {
    "Zucker pro 100g": "g",
    "Protein pro 100g": "g",
    "gesättigte Fettsäuren pro 100g in g": "g",
    "Kalorien pro 100g (kcal)": "kcal",
    "Kohlenhydrate pro 100g": "g"
}
# Mapping name to display
COL_NAME_MAPPING = {
    'Kalorien pro 100g (kcal)': 'Calories',
    'Kohlenhydrate pro 100g': 'Carbs',
    'Zucker pro 100g': 'Sugar',
    'Protein pro 100g': 'Protein',
    'gesättigte Fettsäuren pro 100g in g': 'SaturatedFat'
}

# Health goals
# This is mapping between options to select on the app
# and which columns to use for calculate the healthy level
HEALTH_GOALS = {
    "Low Sugar": ("Sugar", "low"),
    "Low Calories": ("Calories", "low"),
    "Low Saturated Fat": ("SaturatedFat", "low"),
    "High Protein": ("Protein", "high"),
    "Low Carbs": ("Carbs","low")
}

# Embedding ML model to use for similarity ranking
EMBEDDING_MODEL = 'distiluse-base-multilingual-cased-v1'

# Model training configs
MIN_TRAINING_EXAMPLE = 5
N_NEIGHBORS = 3

