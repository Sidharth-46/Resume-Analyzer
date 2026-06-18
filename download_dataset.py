"""
Download the AI-Powered Resume Screening Dataset from Kaggle.

Usage:
    python download_dataset.py

Requires KAGGLE_USERNAME and KAGGLE_KEY environment variables,
or a configured ~/.kaggle/kaggle.json file.
"""

import os
import sys
import zipfile
import shutil


def download_dataset() -> None:
    """Download and extract the Kaggle dataset to data/resumes.csv."""
    data_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
    os.makedirs(data_dir, exist_ok=True)
    target_path = os.path.join(data_dir, "resumes.csv")

    if os.path.exists(target_path):
        print(f"Dataset already exists at {target_path}")
        return

    try:
        from kaggle.api.kaggle_api_extended import KaggleApi
    except ImportError:
        print("ERROR: kaggle package not installed. Run: pip install kaggle")
        print("\nManual download instructions:")
        print("1. Go to: https://www.kaggle.com/datasets/samayashar/ai-powered-resume-screening-dataset")
        print(f"2. Download the CSV and place it at: {target_path}")
        sys.exit(1)

    try:
        api = KaggleApi()
        api.authenticate()
        print("Downloading dataset from Kaggle...")

        dataset_slug = "samayashar/ai-powered-resume-screening-dataset"
        api.dataset_download_files(dataset_slug, path=data_dir, unzip=False)

        # Find and extract the downloaded zip file
        zip_files = [f for f in os.listdir(data_dir) if f.endswith(".zip")]
        if zip_files:
            zip_path = os.path.join(data_dir, zip_files[0])
            with zipfile.ZipFile(zip_path, "r") as zf:
                zf.extractall(data_dir)
            os.remove(zip_path)
            print(f"Extracted dataset to {data_dir}")

        # Locate the CSV — it may have a different name inside the zip
        csv_files = [f for f in os.listdir(data_dir) if f.endswith(".csv")]
        if csv_files and not os.path.exists(target_path):
            source = os.path.join(data_dir, csv_files[0])
            shutil.move(source, target_path)

        if os.path.exists(target_path):
            print(f"Dataset ready at {target_path}")
        else:
            print(f"ERROR: Could not find CSV in downloaded files.")
            print(f"Files in {data_dir}: {os.listdir(data_dir)}")
            print(f"Please rename the CSV to 'resumes.csv' manually.")
            sys.exit(1)

    except Exception as e:
        print(f"ERROR downloading dataset: {e}")
        print("\nManual download instructions:")
        print("1. Go to: https://www.kaggle.com/datasets/samayashar/ai-powered-resume-screening-dataset")
        print(f"2. Download the CSV and place it at: {target_path}")
        sys.exit(1)


if __name__ == "__main__":
    download_dataset()
