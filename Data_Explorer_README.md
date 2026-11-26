# Data Explorer with Ask Your Data

## Start on Windows

1. Close the old dashboard CMD window if it is running.
2. Extract the ZIP, then copy its files into `AI_agents`, beside `watch_sales.py`. Choose **Replace the files in the destination** if Windows prompts. Both dashboard modes are available in the updated app.
3. Double-click `Start_Data_Explorer.bat`. The first launch installs Streamlit and the Excel reader if needed. Keep the CMD window open while you use the app.
4. In **Data Explorer**, use **Upload a data file** or turn on **Use sample student data**. For an Excel workbook, select the sheet you want to analyze.

## Ask Your Data

Open the **Ask Your Data** tab after loading a file. Type a question and click **Get answer**. The examples below use the built-in student sample.

| Question | Result |
| --- | --- |
| `Total Marks` | Sum of the Marks column |
| `Average Marks by Subject` | Average for each subject, with a chart |
| `Top 2 Subjects by Average Marks` | The two subjects with the highest average marks |
| `Monthly total Marks by Test Date` | Monthly totals and change from the previous calendar month |

With the Kaggle mobile sales CSV, try `Top 5 Brands by Quantity Sold` or `Kis brand ki sabse zyada units biki?`. Open **How this was calculated** to see the columns, row count and math used. Rows missing a value in a required column are excluded from that calculation. Month-over-month percentages compare adjacent calendar months with records and a nonzero previous value.

The question formats above work locally. To interpret other wording, enable **Use Groq for other wording**. This uses the existing `GROQ_API_KEY` and sends the question and column names and types to Groq when needed. Calculations use the dataset in the local dashboard. Analysis covers one column and, where requested, one grouping or date column. Filters, derived calculations, and forecasts are outside this version’s question formats.

## What the explorer does

- **Overview** reports missing cells and repeated rows, and describes the selected charts. It can display a numeric distribution, a group comparison, and monthly record counts, depending on the available columns.
- **Compare groups** can count rows or compute the average, total, or median of a numeric column. For a retail file, choose a category field as **Group by** and a revenue field as **Measure**. For marks, choose a subject field and a score field, then select **Average**.
- **Column profiles** shows inferred types, missing cells, distinct values, and numeric summaries. **Data preview** shows up to 500 rows. Calculations cover the full selected table.
- **AI explanation with Groq** is optional. It uses the existing `GROQ_API_KEY`. It runs when you click **Generate AI explanation** and sends counts, column names and numeric statistics for up to 20 columns. The local analysis works without a key.
- **Sales Dashboard** still opens the existing `reports/` outputs and any matching saved Groq report. The explorer reads uploads in the dashboard. The folder watcher processes its regular sales inputs separately.

## Supported inputs

Use a CSV, TSV, Excel `.xlsx`, JSON array of records, or JSON Lines (`.jsonl` or `.ndjson`). A JSON object with a `data` or `records` array also works. The explorer analyzes one file and one sheet at a time, up to 25 MB, 100,000 rows and 200 columns. CSV and TSV files should start with a header row. Clear year-first dates such as `2026-11-21` are detected automatically. If a numeric column includes text such as currency symbols, use a plain numeric column for comparisons.

Convert PDFs, images, and free-form text into a structured table if you want to use this explorer with them.
