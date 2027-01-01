"""BMI calculation, input validation, and category classification logic."""

import math
from typing import Dict, Tuple


# Category definitions with thresholds and UI badge colors
BMI_CATEGORIES = [
    {"name": "Underweight", "max": 18.5, "color": "#38BDF8", "bg": "#0C4A6E"},
    {"name": "Normal", "max": 25.0, "color": "#22C55E", "bg": "#14532D"},
    {"name": "Overweight", "max": 30.0, "color": "#F59E0B", "bg": "#78350F"},
    {"name": "Obese", "max": float("inf"), "color": "#EF4444", "bg": "#7F1D1D"},
]


def validate_inputs(name: str, weight_text: str, height_text: str) -> Tuple[str, float, float]:
    """Validate user name, weight (kg), and height (m).

    Returns (clean_name, weight, height) or raises ValueError with a friendly message.
    """
    clean_name = name.strip()
    if not clean_name:
        raise ValueError("Please enter a user name.")

    weight_str = weight_text.strip()
    height_str = height_text.strip()
    if not weight_str or not height_str:
        raise ValueError("Please enter both weight (kg) and height (m).")

    try:
        weight = float(weight_str)
        height = float(height_str)
    except ValueError as exc:
        raise ValueError("Weight and height must be valid numbers.") from exc

    if math.isnan(weight) or math.isinf(weight) or math.isnan(height) or math.isinf(height):
        raise ValueError("Weight and height must be finite numbers.")

    if weight <= 0:
        raise ValueError("Weight must be greater than zero.")

    if height <= 0:
        raise ValueError("Height must be greater than zero.")

    return clean_name, weight, height


def calculate_bmi(weight_kg: float, height_m: float) -> float:
    """Compute BMI = weight / (height ** 2), rounded to 2 decimal places."""
    if weight_kg <= 0 or height_m <= 0:
        raise ValueError("Weight and height must be positive numbers.")
    return round(weight_kg / (height_m ** 2), 2)


def get_bmi_category(bmi: float) -> Dict[str, str]:
    """Return category name and colors for the given BMI value."""
    for cat in BMI_CATEGORIES:
        if bmi < cat["max"]:
            return {
                "name": cat["name"],
                "color": cat["color"],
                "bg": cat["bg"],
            }
    return {
        "name": "Obese",
        "color": "#EF4444",
        "bg": "#7F1D1D",
    }


def healthy_weight_range(height_m: float) -> Tuple[float, float]:
    """Return the healthy weight range (kg) for a given height (BMI 18.5 to 24.9)."""
    min_w = round(18.5 * (height_m ** 2), 1)
    max_w = round(24.9 * (height_m ** 2), 1)
    return min_w, max_w
