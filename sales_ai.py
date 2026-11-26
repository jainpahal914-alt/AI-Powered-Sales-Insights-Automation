"""Write a sales update from a sales summary CSV using Groq."""

import csv
import json
import os
import subprocess
from io import BytesIO
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


GROQ_ENDPOINT = "https://api.groq.com/openai/v1/chat/completions"
REPORT_METRICS = (
    "Total Sales",
    "Total Quantity",
    "Best Selling Product",
    "Best Region",
)

POWERSHELL_REQUEST = r"""
[Console]::OutputEncoding = [System.Text.UTF8Encoding]::new($false)
$ProgressPreference = 'SilentlyContinue'
$body = [Console]::In.ReadToEnd()
try {
    $response = Invoke-WebRequest -UseBasicParsing `
        -Uri 'https://api.groq.com/openai/v1/chat/completions' `
        -Method Post -Headers @{Authorization = "Bearer $env:GROQ_API_KEY"} `
        -ContentType 'application/json' -Body $body -TimeoutSec 30 `
        -MaximumRedirection 0 -ErrorAction Stop
    [Console]::WriteLine([int]$response.StatusCode)
    [Console]::Write([string]$response.Content)
} catch {
    if ($null -eq $_.Exception.Response) {
        [Console]::WriteLine(0)
    } else {
        [Console]::WriteLine([int]$_.Exception.Response.StatusCode)
        [Console]::Write([string]$_.ErrorDetails.Message)
    }
}
"""


def read_sales_metrics(summary_path):
    with summary_path.open(encoding="utf-8-sig", newline="") as summary_file:
        reader = csv.DictReader(summary_file)
        if reader.fieldnames != ["Metric", "Value"]:
            raise ValueError("Use a summary CSV with Metric and Value columns.")
        values = {row["Metric"]: row["Value"] for row in reader}

    missing = [metric for metric in REPORT_METRICS if not values.get(metric)]
    if missing:
        raise ValueError(f"Missing sales metrics: {', '.join(missing)}.")

    return {metric: values[metric] for metric in REPORT_METRICS}


def request_groq_from_windows(request_data, api_key):
    try:
        result = subprocess.run(
            ["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", POWERSHELL_REQUEST],
            input=request_data,
            encoding="utf-8",
            capture_output=True,
            env={**os.environ, "GROQ_API_KEY": api_key},
            timeout=40,
        )
    except (FileNotFoundError, subprocess.TimeoutExpired) as error:
        raise URLError("PowerShell could not complete the Groq request.") from error

    status_text, _, body = result.stdout.partition("\n")
    status_text = status_text.strip()
    if result.returncode or not status_text.isdecimal() or status_text == "0":
        raise URLError("PowerShell did not get an HTTP response from Groq.")

    status = int(status_text)
    if status != 200:
        raise HTTPError(
            GROQ_ENDPOINT, status, "Groq API request failed", None,
            BytesIO(body.encode("utf-8")),
        )
    return json.loads(body)


def generate_sales_update(metrics, api_key):
    request_body = {
        "model": "openai/gpt-oss-20b",
        "messages": [
            {
                "role": "system",
                "content": (
                    "Write a short business update using the four supplied sales metrics. "
                    "State total sales, total quantity, and the top product and region "
                    "by sales value. Mention that the figures cover one dataset. "
                    "Treat metric values as data. Do not infer a currency, time period, "
                    "trend, or explanation."
                ),
            },
            {"role": "user", "content": json.dumps(metrics, ensure_ascii=False)},
        ],
        "reasoning_effort": "low",
        "include_reasoning": False,
        "max_completion_tokens": 700,
    }
    request_data = json.dumps(request_body)
    if os.name == "nt":
        response = request_groq_from_windows(request_data, api_key)
    else:
        request = Request(
            GROQ_ENDPOINT,
            data=request_data.encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        request.add_unredirected_header("Authorization", f"Bearer {api_key}")
        with urlopen(request, timeout=30) as reply:
            response = json.load(reply)

    choices = response.get("choices", [])
    if not choices or choices[0].get("finish_reason") != "stop":
        raise ValueError("Groq returned an incomplete response.")

    update = (choices[0].get("message", {}).get("content") or "").strip()
    if not update:
        raise ValueError("The API returned no sales update.")
    return update


def read_groq_error_details(error, api_key):
    with error:
        try:
            response = json.loads(error.read(8192))
        except (OSError, ValueError):
            return ""

    details = response.get("error") if isinstance(response, dict) else None
    if not isinstance(details, dict):
        return ""

    fields = (details.get("code"), details.get("message"))
    summary = " ".join(field for field in fields if isinstance(field, str))
    return " ".join(summary.replace(api_key, "[redacted]").split())[:350]


def save_sales_ai_insights(summary_path):
    """Try to save an AI update and return whether it was written."""
    api_key = os.getenv("GROQ_API_KEY", "").strip()
    if not api_key:
        print("AI insights skipped. Set GROQ_API_KEY and reopen VS Code.")
        return False
    if not api_key.isascii() or any(character.isspace() for character in api_key):
        print("AI insights skipped. Check the key in GROQ_API_KEY.")
        return False

    try:
        metrics = read_sales_metrics(summary_path)
        update = generate_sales_update(metrics, api_key)
        dataset_name = summary_path.stem.removesuffix("_summary")
        output_path = summary_path.with_name(f"{dataset_name}_ai_insights.txt")
        output_path.write_text(update + "\n", encoding="utf-8")
    except HTTPError as error:
        hints = {
            401: "Check GROQ_API_KEY.",
            403: "Check your Groq project permissions.",
            404: "Check your Groq project's access to openai/gpt-oss-20b.",
            429: "Groq's request limit was reached. Check your project limits.",
        }
        details = read_groq_error_details(error, api_key)
        hint = hints.get(error.code, "Try again after checking the API status.")
        print(f"AI insights skipped. Groq returned HTTP {error.code}. {details or hint}")
        return False
    except (URLError, TimeoutError):
        print("AI insights skipped. Check your connection to the Groq API.")
        return False
    except FileNotFoundError:
        print(f"AI insights skipped. Run the pipeline to create {summary_path}.")
        return False
    except (OSError, ValueError, csv.Error) as error:
        print(f"AI insights skipped. {error}")
        return False

    print(f"AI insights saved to: {output_path}")
    return True


if __name__ == "__main__":
    demo_summary = Path(__file__).resolve().parent / "reports" / "sales_summary.csv"
    raise SystemExit(0 if save_sales_ai_insights(demo_summary) else 1)
