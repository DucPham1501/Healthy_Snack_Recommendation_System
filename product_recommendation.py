import numpy as np
from sentence_transformers import SentenceTransformer
from sklearn.neighbors import KNeighborsClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from model_utils import DataLoader, FeatureBuilder
from configs import (EMBEDDING_MODEL, MIN_TRAINING_EXAMPLE, N_NEIGHBORS,
                     PRODUCT_DATABASE_FILE, PRODUCT_DATABASE_SHEET_NAME, DESCRIPTION_COL)


# =========================
# 🎯 Class: ProductRecommender
# =========================
class ProductRecommender:
    """
    This class handles the core logic of recommending healthier snack alternatives to users.
    
    Main Functions:
    - Load and clean product database
    - Encode product descriptions into embeddings for similarity comparison
    - Identify healthier alternative products based on user-selected criteria (e.g., Low Sugar, High Protein)
    - Learn from user preferences (likes/dislikes) using a machine learning model (KNN)
    
    Recommendation Flow:
    1. If the user has not liked/disliked enough products → use a **rule-based approach** to find the most similar snack that is healthier.
    2. If enough feedback is available → train a **machine learning model** to learn user taste and return a personalized healthy snack.
    """

    def __init__(self):
        """
        Load product database, embedding model, and prepare the feature builder and classifier.
        """
        print("Load database...")
        self.product_database = DataLoader(PRODUCT_DATABASE_FILE,
                                           PRODUCT_DATABASE_SHEET_NAME,
                                           DESCRIPTION_COL).load_and_clean()
        print(f"There are {len(self.product_database)} products in database")

        print("Load embedding model...")
        self.embedding_model = SentenceTransformer(EMBEDDING_MODEL)

        print("Create Feature Builder...")
        self.fb = FeatureBuilder(self.embedding_model)

        print("Load Random Forest Classifier...")
        knn = KNeighborsClassifier(n_neighbors=N_NEIGHBORS, weights="distance")
        scaler = StandardScaler()
        self.clf = make_pipeline(scaler, knn)

    def suggest_rulebase(self, main_product_name, col, kind, user_likes, user_dislikes):
        """
        Suggest a healthier snack using a rule-based approach (no machine learning).
        
        Parameters:
            - main_product_name (str): The product selected by the user.
            - col (str): The nutritional column to optimize (e.g., 'Sugar').
            - kind (str): Optimization direction ('low' or 'high').
            - user_likes (list): Products the user has liked.
            - user_dislikes (list): Products the user has disliked.

        Returns:
            - A product name (str) that is in the same category, healthier than the selected product, and most similar.
        """
        print("Not enough data to train the suggestion model...")
        print("Recommend the best matched based on similarity...")

        # Get the main product row
        main = self.product_database[self.product_database['Produkt'] == main_product_name].iloc[0]

        # Filter candidates in the same category and not already rated by the user
        category_df = self.product_database[
            (self.product_database['Kategorie'] == main['Kategorie']) &
            (self.product_database['Produkt'] != main['Produkt']) &
            (~self.product_database['Produkt'].isin(user_likes + user_dislikes))
        ].copy()

        if category_df.empty:
            print("No remaining product with same Kategorie to suggest...")
            return None

        # Only keep candidates that are healthier based on selected criteria
        healthier_df = category_df[category_df.apply(
            lambda row: self.fb.is_healthier_by_col(main, row, col, kind), axis=1
        )]
        if healthier_df.empty:
            print("No remaining product with same Kategorie and healthier to suggest...")
            return None

        # Compute embedding similarity and pick the most similar
        healthier_df['similarity'] = healthier_df.apply(
            lambda row: self.fb.compute_similarity(main, row), axis=1
        )
        best_row = healthier_df.loc[healthier_df['similarity'].idxmax()]
        return best_row['Produkt']

    def suggest_ml(self, main_product_name, col, kind, user_likes, user_dislikes):
        """
        Suggest a healthier snack using a machine learning model (Random Forest) trained on user preferences.

        Parameters:
            - main_product_name (str): The product selected by the user.
            - col (str): The nutritional column to optimize (e.g., 'Sugar').
            - kind (str): Optimization direction ('low' or 'high').
            - user_likes (list): Products the user has liked.
            - user_dislikes (list): Products the user has disliked.

        Returns:
            - A product name (str) that is in the same category, healthier, and predicted to be liked by the user.
        """
        print("Train a recommendation model based on user selection...")

        # Build training set: products previously liked/disliked + feature extraction
        train_data = self.fb.create_training_data(
            self.product_database, main_product_name, col, kind, user_likes, user_dislikes
        )
        x_train = train_data.drop(columns=['user_score'])  # Features
        y_train = train_data['user_score']                 # Labels (1=like, 0=dislike)
        self.clf.fit(x_train, y_train)

        print("Get healthier candidates for scoring...")
        main = self.product_database[self.product_database['Produkt'] == main_product_name].iloc[0]

        # Get candidate products in the same category, not rated yet, and healthier
        candidates = self.product_database[
            (self.product_database['Kategorie'] == main['Kategorie']) &
            (self.product_database['Produkt'] != main_product_name) &
            (~self.product_database['Produkt'].isin(user_likes + user_dislikes))
        ]
        if candidates.empty:
            print("No remaining product with same Kategorie to suggest...")
            return None

        healthier_df = candidates[candidates.apply(
            lambda row: self.fb.is_healthier_by_col(main, row, col, kind), axis=1
        )]
        if healthier_df.empty:
            print("No remaining product with same Kategorie and healthier to suggest...")
            return None

        print("Use model to score...")

        # Prepare features of healthier products
        features = []
        product_names = []
        for _, cand in healthier_df.iterrows():
            sample = self.fb.build_sample(main, cand, col, kind, user_score=None)
            sample.pop("user_score", None)  # Not needed for prediction
            features.append(list(sample.values()))
            product_names.append(cand['Produkt'])

        # Predict probabilities of being liked
        probs = self.clf.predict_proba(features)
        if probs.shape[1] == 1:
            probs = np.hstack([1 - probs, probs])  # Handle edge case

        print("Select best matching option...")
        best_index = np.argmax(probs[:, 1])  # Choose product with highest "like" probability
        return product_names[best_index]

    def suggest(self, main_product_name, col, kind, user_likes, user_dislikes):
        """
        Wrapper method that decides whether to use rule-based or ML-based recommendation.

        - If not enough feedback data (likes/dislikes), fallback to rule-based.
        - Otherwise, use the trained ML model to provide a personalized recommendation.
        """
        if len(user_likes) == 0 or len(user_dislikes) == 0 or (len(user_likes) + len(user_dislikes)) < MIN_TRAINING_EXAMPLE:
            return self.suggest_rulebase(main_product_name, col, kind, user_likes, user_dislikes)
        else:
            # At least 1 like and 1 dislike to train the model
            return self.suggest_ml(main_product_name, col, kind, user_likes, user_dislikes)




