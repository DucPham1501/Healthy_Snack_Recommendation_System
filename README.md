
# Healthy Snack Recommendation App
Healthy Snack Recommendation App – A web-based application that helps users make healthier snack choices. Users can enter the snack’s barcode or search for it by name, then receive clear nutritional information along with healthier alternatives. Using simple machine learning logic, the app tailors recommendations to promote balanced eating habits and overall well-being.

## Core Features

- Search or scan snacks by name or barcode
- Choose your preference: 
  - High protein
  - Low sugar
  - Low saturated fats
  - Low calories
  - Low carbs
- View nutritional information of the selected snack
- Swipe-style interface (like/dislike) to explore healthier alternatives
- Recommender system using k-Nearest Neighbors (kNN) based on user interaction

---

## Project Structure

```
├── app.py                      # Main Streamlit app
├── requirements.txt            # Python dependencies
├── database/
│   └── dataset.xlsx   # Product database
├── users/
│   └── [user logs]             # Log files storing user interaction data
├── configs.py                  # Data and model configs
├── model_utils.py              # Data loader and feature builder for model training
├── product_recommendation.py   # Main method for product recommendation
├── user_profile.py             # Logging method to store user logs
├── ui_utils.py                 # Utils functions for UI display
├── nutrition_display.py        # Utils function for displaying product nutrition charts
```

---

## Dataset Structure

The dataset contains two main groups of attributes for each snack item:

### Product Information
| Field | Description |
|-------|-------------|
| **Nr.** | Unique product ID |
| **Produkt** | Product name |
| **Kategorie** | Product category |
| **Barcode** | Product barcode |
| **Eco Score (falls vorhanden)** | Eco score (if available) |
| **Product description** | Text description of the product |
| **Brand** | Brand name |
| **Categories** | Additional categories/tags |
| **Shop** | Shop or retailer name |

### Nutritional Values *(per 100g)*
| Field | Description |
|-------|-------------|
| **Kalorien pro 100g (kcal)** | Calories |
| **Kohlenhydrate pro 100g** | Carbohydrates |
| **Zucker pro 100g** | Sugar |
| **Protein pro 100g** | Protein |
| **gesättigte Fettsäuren pro 100g (g)** | Saturated fats |

---

## Installation Instructions

1. Make sure you have **Python 3.10+** installed.

2. Install the required packages:
```bash
   pip install -r requirements.txt
```

---




## How to Run the App

Make sure the cleaned CSV file is inside the `database` folder and formatted correctly.

Start the Streamlit application by running:

```bash
   streamlit run app.py
```
The app will launch in your default web browser.

---

## Notes

- **CSV Format Warning**: Ensure all numerical values in your database file use a period (`.`) as the decimal separator, **not a comma (`,`)**. Please see the sreenshots in `database/error_lines` for more details.
- **Logs**: User feedback is saved automatically inside the `users/` folder.