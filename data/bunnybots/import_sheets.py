import time
import requests

SHEET_ID = "1PMBuoGj_KuTfB14ro0VuUT2bF9AcT7NEeq23NkGEmbM"
GID = "0"  # Usually 0 for the first tab
TSV_URL = f"https://docs.google.com/spreadsheets/d/1PMBuoGj_KuTfB14ro0VuUT2bF9AcT7NEeq23NkGEmbM/edit?gid=0#gid=0"
OUTPUT_FILE = "../mock_data/scouted_data.tsv"

while True:
    try:
        response = requests.get(TSV_URL)
        response.raise_for_status()

        with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
            f.write(response.text)
            print(response.text)

        print("TSV updated successfully.")
    except Exception as e:
        print(f"Error updating TSV: {e}")

    time.sleep(30)  # Checks for updates every 30 seconds
