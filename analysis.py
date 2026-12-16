import pandas as pd

def analyze_sales(data):

    total_sales = data["Sales"].sum()
    average_sales = data["Sales"].mean()
    total_orders = len(data)

    return {
        "Total Sales": total_sales,
        "Average Sales": average_sales,
        "Total Orders": total_orders
    }