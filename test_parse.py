from src.resume_parser import ResumeParser
from src.feature_engine import FeatureEngine
from src.predictor import Predictor
import json
import glob

pdfs = glob.glob("uploads/*.pdf")
if not pdfs:
    print("No PDFs found")
    exit()

pdf = max(pdfs, key=lambda x: x)
print(f"Testing with: {pdf}")

parser = ResumeParser()
parsed = parser.parse(pdf)

print("\n--- Extracted Data ---")
for k, v in parsed.items():
    if k != 'raw_text':
        print(f"{k}: {v}")

print("\n--- Raw Text Snippet ---")
print(parsed['raw_text'][:500])

engine = FeatureEngine()
features = engine.compute_from_parsed_resume(parsed, ["c", "c++", "java", "python", ".net"])
print("\n--- Computed Features ---")
print(features)

try:
    predictor = Predictor()
    predictor.load_model()
    report = predictor.predict_from_pdf(pdf, ["c", "c++", "java", "python", ".net"])
    print("\n--- Predictor Report ---")
    print(json.dumps(report, indent=2))
except Exception as e:
    print(f"\nPrediction failed: {e}")

