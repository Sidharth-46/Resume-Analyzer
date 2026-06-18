from src.resume_parser import ResumeParser
import json

parser = ResumeParser()
pdf = "uploads/Sidharth_Resume.pdf"
parsed = parser.parse(pdf)

print("--- RAW TEXT ---")
print(parsed['raw_text'])
print("\n--- SECTIONS ---")
sections = parser._identify_sections(parsed['raw_text'])
for k, v in sections.items():
    print(f"[{k.upper()}]")
    print(v)
    print()
