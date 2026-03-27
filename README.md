
# Healthy Snack Recommendation App
**Healthy Snack Recommendation System** is a [Streamlit](https://streamlit.io/) application that lets users look up snacks by name or barcode, view detailed nutritional information, and receive personalized healthier alternatives based on their dietary goals.

The system uses a **hybrid recommendation engine**:
- **Rule-based** (similarity search): when the user hasn't provided enough feedback yet, the app recommends the most nutritionally similar product that meets the health goal.
- **ML-based** (kNN classifier): once sufficient likes/dislikes are collected (≥ 5 interactions), the app trains a k-Nearest Neighbors model on user feedback to deliver personalized suggestions.

Product descriptions are encoded using a **multilingual sentence-transformer model** (`distiluse-base-multilingual-cased-v1`) to measure semantic similarity between snacks.

## Core Features

- **Search snacks** by product name or barcode
- **Choose a health goal:**
  - Low Sugar
  - Low Calories
  - Low Saturated Fat
  - High Protein
  - Low Carbs
- **Visual nutritional breakdown** — metric cards + pastel bar chart per product
- **Like / Dislike feedback** to train the personalized recommendation model
- **Adaptive recommender** — switches automatically from rule-based to ML-based once enough feedback is collected
- **Per-session user profiles** saved as JSON files in the `users/` folder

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

## Tech Stack

| Library | Purpose |
|---|---|
| [Streamlit](https://streamlit.io/) | Web UI framework |
| [sentence-transformers](https://www.sbert.net/) | Multilingual product embeddings for similarity |
| [scikit-learn](https://scikit-learn.org/) | kNN classifier + StandardScaler pipeline |
| [pandas](https://pandas.pydata.org/) | Data loading and processing |
| [openpyxl](https://openpyxl.readthedocs.io/) | Excel file reading |
| [matplotlib](https://matplotlib.org/) | Nutritional bar charts |
| Python 3.10+ | Core language |

---

## Notes

- **CSV Format Warning**: Ensure all numerical values in your database file use a period (`.`) as the decimal separator, **not a comma (`,`)**. Please see the sreenshots in `database/error_lines` for more details.
- **Logs**: User feedback is saved automatically inside the `users/` folder.