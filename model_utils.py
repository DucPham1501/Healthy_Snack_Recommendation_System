import pandas as pd
from sentence_transformers import SentenceTransformer, util
from configs import VALUE_COL_MAPPING, COL_NAME_MAPPING

# =========================
# 📦 Class: DataLoader
# =========================
class DataLoader:
    """
    This class handles the process of loading the product database from an Excel file,
    cleaning the nutritional values, and constructing text-based descriptions used
    for product similarity comparisons.

    In this healthy-snack recommendation project, it ensures that:
    - All nutritional values are in numeric form (e.g., '15g' → 15.0)
    - Product metadata (brand, category, etc.) is concatenated into a readable description
      for the sentence embedding model.
    """

    def __init__(self, filepath, sheet_name, description_col):
        """
        Initialize the data loader with file location and config values.
        :param filepath: Path to the Excel file with product data
        :param sheet_name: Sheet name containing product records
        :param description_col: List of columns used to create the product description
        """
        self.filepath = filepath
        self.sheet_name = sheet_name
        self.description_col = description_col

    def build_description(self, row):
        """
        Construct a multiline string from selected metadata fields for each product.
        This description will later be used to compute semantic similarity using embeddings.
        :param row: A row in the product dataframe
        :return: String representation of the product's descriptive information
        """
        parts = []
        for col in self.description_col:
            value = str(row[col]).strip()
            if value and value.lower() != "nan":
                parts.append(f"{col}: {value}")
        return "\n".join(parts)

    def load_and_clean(self):
        """
        Loads the Excel file and processes it:
        - Converts nutritional values into numeric form
        - Renames columns using display-friendly names
        - Adds a new 'description' column for embedding purposes
        :return: Cleaned pandas DataFrame ready for recommendation use
        """
        df = pd.read_excel(self.filepath, sheet_name=self.sheet_name)

        # Convert nutritional values to pure float values
        for col, unit in VALUE_COL_MAPPING.items():
            df[col] = pd.to_numeric(
                df[col].astype(str).str.replace(unit, '', regex=False).str.strip(),
                errors='coerce'
            )

        # Rename columns using the English-friendly mapping
        df = df.rename(columns=COL_NAME_MAPPING)

        # Generate description used by the similarity model
        df['description'] = df.apply(self.build_description, axis=1)

        # Drop rows without product name
        return df.dropna(subset=['Produkt'])


# =========================
# 🧠 Class: FeatureBuilder
# =========================
class FeatureBuilder:
    """
    This class is responsible for:
    - Computing semantic similarity between products
    - Building numerical feature vectors for machine learning
    - Identifying if a candidate product is healthier based on a given metric (e.g., sugar)

    It is a critical component in both the rule-based and ML-based recommendation flows.
    """

    def __init__(self, model):
        """
        Initialize with a sentence-transformer model used for product embedding.
        :param model: Pretrained sentence-transformer model
        """
        self.model = model

    def compute_similarity(self, p1, p2):
        """
        Compute the semantic similarity between two products using their name + description.
        Used to rank how "similar" a healthier product is to the original.
        :param p1: First product row
        :param p2: Second product row
        :return: Cosine similarity score (float)
        """
        emb1 = self.model.encode(f"{p1['Produkt']}\n\n{p1.get('description', '')}", convert_to_tensor=True)
        emb2 = self.model.encode(f"{p2['Produkt']}\n\n{p2.get('description', '')}", convert_to_tensor=True)
        return util.cos_sim(emb1, emb2).item()

    @staticmethod
    def is_healthier_by_col(main, cand, col, kind):
        """
        Determine whether a candidate product is healthier than the main product
        based on a specific nutritional metric.
        :param main: Main product row
        :param cand: Candidate product row
        :param col: Nutritional column (e.g., Sugar)
        :param kind: "low" or "high" — indicating if lower/higher is better
        :return: True if candidate is healthier, else False
        """
        if kind == "low":
            return cand[col] < main[col]
        elif kind == "high":
            return cand[col] > main[col]
        return False

    def build_sample(self, main, cand, col, kind, user_score):
        """
        Construct a feature vector representing the relationship between the main and candidate product.
        This includes similarity, category match, difference in nutrient values, and a target label.
        :param main: Main product row
        :param cand: Candidate product row
        :param col: Target nutrition column for health goal
        :param kind: "low" or "high"
        :param user_score: 1 (like) or 0 (dislike), used for ML training
        :return: Dictionary of features
        """
        sample = {
            'similarity_score': self.compute_similarity(main, cand),
            'value_diff_Sugar': main['Sugar'] - cand['Sugar'],
            'value_diff_Carbs': main['Carbs'] - cand['Carbs'],
            'value_diff_Calories': main['Calories'] - cand['Calories'],
            'value_diff_Protein': cand['Protein'] - main['Protein'],
            'value_diff_SaturatedFat': main['SaturatedFat'] - cand['SaturatedFat'],
            'is_same_category': int(main['Kategorie'] == cand['Kategorie']),
            'is_healthier': int(self.is_healthier_by_col(main, cand, col, kind)),
            'user_score': user_score,
        }
        return sample

    def create_training_data(self, df, main_product_name, col, kind, user_likes, user_dislikes):
        """
        Build the full training dataset (X, y) from liked and disliked products.
        Each sample is built by comparing the main product with a liked or disliked candidate.
        :param df: The full product dataframe
        :param main_product_name: The current product selected by the user
        :param col: Target nutritional column
        :param kind: "low" or "high"
        :param user_likes: List of product names the user liked
        :param user_dislikes: List of product names the user disliked
        :return: DataFrame of training samples with feature columns and 'user_score' target
        """
        if len(user_likes) == 0 and len(user_dislikes) == 0:
            print("No data to train!")
            return None

        main = df[df['Produkt'] == main_product_name].iloc[0]
        samples = []

        for name in user_likes:
            cand = df[df['Produkt'] == name].iloc[0]
            samples.append(self.build_sample(main, cand, col, kind, user_score=1))

        for name in user_dislikes:
            cand = df[df['Produkt'] == name].iloc[0]
            samples.append(self.build_sample(main, cand, col, kind, user_score=0))

        return pd.DataFrame(samples)

