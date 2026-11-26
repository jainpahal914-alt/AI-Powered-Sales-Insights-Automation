# Sales Dashboard

## Add it to AI_agents

1. Extract the ZIP and copy its contents into your `AI_agents` folder. Put `dashboard.py` and `Start_Dashboard.bat` beside `watch_sales.py`. The `data` folder contains a new sample CSV that you can copy into your existing `data` folder.
2. Double-click `Start_Dashboard.bat`. The first run installs Streamlit in the project’s `.venv` if needed. If the browser does not open, open the local address printed in the launcher window.
3. Choose a source in the sidebar.

| Source | What it shows |
| --- | --- |
| Project reports | Reads `reports/*_validated.csv` and displays the matching `*_ai_insights.txt` when available. Use **Refresh reports** after the watcher saves a new report. |
| Upload a CSV | Shows charts from a file selected in your browser. The file stays in the local dashboard session. |
| Sample data | Opens a bundled 48-row retail sample. The unfiltered totals are 1,556.01 in sales and 691 units. |

The dashboard displays sales by region and category and ranks the top 10 products by sales value. The region and category filters also update the totals and sales rows. Saved AI text covers the full dataset.

To generate fresh project reports and AI text, start `watch_sales.py` in VS Code and add a compatible CSV to `inbox/`. The dashboard uses saved results and can display charts without a Groq API key.

## CSV format

Use a comma-separated UTF-8 file with `Product`, `Category`, `Sales`, `Quantity`, and `Region` headers. Provide numeric sales amounts and quantities. `Order_ID` and other columns can be included.

## Run from PowerShell

In the project folder with `.venv` set up, use these commands if you prefer to run it from VS Code’s terminal.

```powershell
.\.venv\Scripts\python.exe -m pip install "streamlit>=1.50,<2"
.\.venv\Scripts\python.exe -m streamlit run dashboard.py --server.address localhost
```

The included sample is adapted from [Online Retail by Daqing Chen, UCI Machine Learning Repository (2015)](https://doi.org/10.24432/C5BW33), CC BY 4.0. The sample excludes postage, uses country as region, and calculates sales by multiplying unit price by quantity.
