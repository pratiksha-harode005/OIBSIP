# BMI Calculator (PyQt5)

A modern, dark-themed desktop **Body Mass Index (BMI) Calculator** built with **Python**, **PyQt5**, **SQLite**, and **Matplotlib**.

## Features

- **BMI Calculation & Categories**: Computes `BMI = weight / (height ** 2)` rounded to 2 decimal places and classifies results into:
  - **Underweight** (`< 18.5`) — Blue
  - **Normal** (`18.5` to `< 25`) — Green
  - **Overweight** (`25` to `< 30`) — Orange
  - **Obese** (`30` and above) — Red
- **Interactive Scale Bar**: Custom colour-coded BMI scale bar with a live marker showing where your BMI falls.
- **Multi-User Support & SQLite Storage**: Save records with date and time per user in `bmi_records.db` and switch between saved users from the dropdown.
- **History Table**: View all saved measurements for the selected user in a structured table.
- **Embedded Trend Chart**: Matplotlib line chart embedded directly in the **Trend** tab showing the selected user's BMI over time.
- **Input Validation & Error Handling**: Validates empty, non-numeric, zero, and negative inputs, and handles SQLite errors with friendly messages without crashing.

## Project Structure

- `main.py` — Application entry point; initializes Qt, SQLite database, and main window.
- `ui.py` — PyQt5 dark-theme dashboard UI (`Result`, `History`, `Trend` tabs), `BMIScaleBar`, and embedded `TrendChart`.
- `database.py` — SQLite persistence layer (`BMIDatabase` and `DatabaseError`).
- `bmi.py` — Input validation, BMI formula, category mapping, and healthy weight range helpers.
- `requirements.txt` — Python dependencies (`PyQt5`, `matplotlib`).

## How to Run

1. Navigate to the project folder:
   ```bash
   cd OIBSIP/Python-Task2-BMICalculator
   ```

2. Install the dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Run the application:
   ```bash
   python main.py
   ```

## Screenshots

### Result Tab
![Result Tab](screenshots/result_tab.png)

### History Tab
![History Tab](screenshots/history_tab.png)

### Trend Tab
![Trend Tab](screenshots/trend_tab.png)
