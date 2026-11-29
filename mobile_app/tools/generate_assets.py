from pathlib import Path

from PIL import Image, ImageDraw


root = Path(__file__).resolve().parents[1]
sample = root / "assets" / "sample_chapter"
sample.mkdir(parents=True, exist_ok=True)

lines = [
    "Plants prepare their own food through",
    "photosynthesis.",
    "Leaves use sunlight, water and carbon",
    "dioxide to make glucose and oxygen.",
    "Chlorophyll gives leaves their green colour.",
]

for page in (1, 2):
    image = Image.new("RGB", (900, 1200), "#FFF6E0")
    draw = ImageDraw.Draw(image)
    draw.text((70, 70), "Class 5 Science - Our Environment", fill="#111827")
    for index, line in enumerate(lines):
        draw.text((70, 180 + index * 90), line, fill="#111827")
    image.save(sample / f"page-{page}.png")

print("Generated sample chapter pages")
