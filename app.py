import streamlit as st
from product_recommendation import ProductRecommender
from configs import HEALTH_GOALS, PRODUCT_DATABASE_FILE, PRODUCT_DATABASE_SHEET_NAME
from nutrition_display import NutritionDisplay
from user_profile import UserProfile
import pandas as pd
from ui_utils import UIUtils

# """
# Healthy Snack Alternative Recommender App (Main Interface)

# This Streamlit application is designed to help users find **healthier alternatives** 
# to their current snacks based on **nutritional content** (e.g., less sugar, fewer calories, 
# more protein, etc.) and **user feedback** (like/dislike history).

# Main components:
# - Product selection: by product name or barcode
# - Nutritional display: original product vs. healthier suggestion
# - User profile management: stores user likes/dislikes/preferences in a JSON file
# - Personalized recommendation using a trained ML model
# - Stylish UI with background, logo, and blur effect

# This file contains the entire UI flow and integrates multiple backend modules:
# - `ProductRecommender`: core ML-based suggestion engine
# - `UserProfile`: handles session persistence and user data storage
# - `NutritionDisplay`: renders side-by-side nutrition information
# - `UIUtils`: adds background image, logo, and custom CSS styling
# """



# ============================
# User Profile Initialization
# ============================
# If there is no user profile in the session state, create and initialize it
if "user_profile" not in st.session_state:
    st.session_state.user_profile = UserProfile()
user_profile = st.session_state.user_profile

# ============================
# Recommender Initialization
# ============================
# Initialize the product recommender and load the product database
if "recommender" not in st.session_state:
    st.session_state.recommender = ProductRecommender()
    st.session_state.df = st.session_state.recommender.product_database
    st.session_state.nutrition_df = pd.read_excel(PRODUCT_DATABASE_FILE, sheet_name=PRODUCT_DATABASE_SHEET_NAME)
recommender = st.session_state.recommender
df = st.session_state.df
display = NutritionDisplay(st.session_state.nutrition_df)

# ============================
# Session State Initialization
# ============================
# Initialize session state variables if they don't exist
st.session_state.setdefault("user_likes", []) 
st.session_state.setdefault("user_dislikes", [])  
st.session_state.setdefault("recommended_product", None)  
st.session_state.setdefault("recommender_ready", False)  

# ============================
# 🎨 User Interface
# ============================

# Product Selection: search by name or barcode
with st.container(): 
    UIUtils.render_centered_text("HealthySnackFinder") 

    # Allow user to choose search option (Name or Barcode)
    search_option = st.radio("How would you like to search for a product?", ["Name Product", "Barcode Number"])
    main_product = None  

    if search_option == "Name Product":
        product_list = sorted(df["Produkt"].dropna().unique()) 
        main_product = st.selectbox("Select your snack:", product_list)  

    elif search_option == "Barcode Number":
        barcode_input = st.text_input("Enter the barcode").strip()  
        if barcode_input:
            match = df[df["Barcode"].astype(str).str.strip() == barcode_input]  
            if not match.empty:
                main_product = match.iloc[0]["Produkt"] 
                st.success(f"✅ Product found: {main_product}")  
            else:
                st.error("❌ No product found with this barcode.")  

# Nutrition Information Display
if main_product:
    display.nutrition_info(main_product, "Selected product")  
    user_profile.data["main_product"] = main_product  
    user_profile.save()  

# Health Goal Selection
with st.container():
    st.markdown("### 🎯 Select Your Health Goal")  

    # Dropdown for selecting health goal
    goal_label = st.selectbox("What is your health goal?", list(HEALTH_GOALS.keys()))
    col, kind = HEALTH_GOALS[goal_label]  

    # Save selected goal to user profile
    user_profile.data["health_goal"] = goal_label
    user_profile.save()  

# Recommendation: find healthier alternative
with st.container():
    st.markdown("---")  

    # Button to trigger the recommendation process
    if st.button("🔍 Find a Healthier Alternative"):
        with st.spinner("Analyzing and searching..."):  
            result = recommender.suggest(
                main_product, col, kind,
                st.session_state.user_likes,
                st.session_state.user_dislikes
            )  

        # Display result or error
        if result:
            st.success(f"✅ A healthier alternative to **{main_product}** is: **{result}** 🎯")  
            st.session_state.recommended_product = result  
            st.session_state.recommender_ready = True  
            display.nutrition_info(result, "Recommended product")  
        else:
            st.error("❌ No suitable alternative found.")  
            st.session_state.recommended_product = None
            st.session_state.recommender_ready = False

# Like / Dislike Feedback
if st.session_state.recommender_ready and st.session_state.recommended_product:
    st.markdown("### 🗳️ Do You Like the Recommended Product?")  
    col1, col2 = st.columns(2) 

    with col1:
        # If the user clicks "Like", add the product to their likes
        if st.button("👍 Like"):
            if st.session_state.recommended_product not in st.session_state.user_likes:
                st.session_state.user_likes.append(st.session_state.recommended_product)  # Add liked product
                user_profile.add_like(st.session_state.recommended_product)  # Update user profile with liked product
            st.info(f"You liked: **{st.session_state.recommended_product}**")  # Display confirmation
            st.session_state.recommender_ready = False  # Reset recommender status
            st.rerun()  

    with col2:
        # If the user clicks "Dislike", add the product to their dislikes
        if st.button("👎 Dislike"):
            if st.session_state.recommended_product not in st.session_state.user_dislikes:
                st.session_state.user_dislikes.append(st.session_state.recommended_product)  # Add disliked product
                user_profile.add_dislike(st.session_state.recommended_product)  # Update user profile with disliked product
            st.warning(f"You disliked: **{st.session_state.recommended_product}**")  # Display confirmation
            st.session_state.recommender_ready = False  # Reset recommender status
            st.rerun()  # Rerun the app to refresh state

# Display user preferences
with st.expander("📊 Your Preferences So Far", expanded=False):
    st.write("👍 Likes:", st.session_state.user_likes or "None")  
    st.write("👎 Dislikes:", st.session_state.user_dislikes or "None")  

# Reset preferences
if st.button("🔁 Reset Preferences"):
    st.session_state.user_likes.clear()  
    st.session_state.user_dislikes.clear()  
    st.session_state.recommended_product = None  
    st.session_state.recommender_ready = False  
    user_profile.reset()  # Reset the user profile data
    st.rerun()  # Rerun the app to refresh state
