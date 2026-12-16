import numpy as np
from sklearn.linear_model import LinearRegression


def predict_sales(data):

    X = np.arange(len(data)).reshape(-1, 1)

    y = data["Sales"].values

    model = LinearRegression()

    model.fit(X, y)

    next_day = np.array([[len(data)]])

    prediction = model.predict(next_day)

    return round(float(prediction[0]), 2)   