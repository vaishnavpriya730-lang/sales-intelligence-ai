# 📈 Sales Intelligence AI
https://sales-intelligence-ai-dpjkec2xbttbbxfmehhanv.streamlit.app

Dukaan ka sales data CSV me upload karo, aur turant insights, trend, product analysis, chetavani aur agle din ka andaza paao.

## Features

- CSV upload aur data ki safai (galat values hatana)
- Total sales, average sales, total orders aur growth %
- Din ke hisaab se sales trend chart
- Product wise sales (bar chart aur table) with filter
- Mahine ke hisaab se sales aur growth %
- Chetavani: agar kisi product ki sale pichle 7 din me 15% se zyada gir jaye
- Agle din ka andaza (trend line se) aur CSV download
- Prediction accuracy check (MAE aur MAPE) dikhata hai
## Technology

- Python
- Pandas (data handling)
- NumPy (trend calculation)
- Streamlit (web app)

## CSV format

Ye columns hone chahiye (Sales zaroori hai):

```
Date,Product,Quantity,Price,Sales
2026-01-01,Chai,20,15,300
2026-01-01,Samosa,10,12,120
```

## Kaise chalayein

1. Project folder me jao
2. Libraries install karo:
   ```
   pip install -r requirements.txt
   ```
3. App chalao:
   ```
   streamlit run app.py
   ```
4. Browser me khulne wale page par `sales.csv` upload karo.

## Screenshots
![Dashboard](screenshot1.png.jpg)
![Product wise Sales](screenshot2.png.jpg)
![Prediction and Alerts](screenshot3.png.jpg)
![Screenshot 4](screenshot4.png.jpg)
![Screenshot 5](screenshot5.png.jpg)

## Aage ka plan

- Behtar prediction model (Prophet ya Random Forest)
- Accuracy (MAE / MAPE) dikhana
- Asli dukaan ka data

## Author
vaishnavi
