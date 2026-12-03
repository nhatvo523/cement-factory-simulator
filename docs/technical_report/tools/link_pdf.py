"""Make the external URLs in the report references clickable in the exported PDF."""
import argparse
import re
from pathlib import Path
from xml.etree import ElementTree as ET

from pypdf import PdfReader, PdfWriter
from pypdf.generic import ArrayObject, DictionaryObject, NameObject, NumberObject, RectangleObject, TextStringObject

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("output", type=Path, help="Directory containing the rendered report and reference-bbox.html")
output = parser.parse_args().output
source = next(Path(__file__).resolve().parents[1].glob("*Report_Final.md"))
pdf = output / source.with_suffix(".pdf").name
references = re.findall(r"\[([^\]]+)\]\((https://[^)]+)\)", source.read_text(encoding="utf8"))

tree = ET.parse(output / "reference-bbox.html")
pages = [node for node in tree.iter() if node.tag.endswith("}page")]
expected = {url for _, url in references}
reader = PdfReader(pdf)


def external_urls(document):
    urls = set()
    for page in document.pages:
        for ref in page.get("/Annots", []):
            action = ref.get_object().get("/A", {})
            if action.get("/S") == "/URI":
                urls.add(action.get("/URI"))
    return urls


locations = {}
for text, url in references:
    target = text.split()
    hits = []
    for index, page in enumerate(pages):
        words = list(node for node in page.iter() if node.tag.endswith("}word"))
        for start in range(len(words) - len(target) + 1):
            span = words[start:start + len(target)]
            if [node.text.strip().rstrip(".") for node in span] == target:
                hits.append((index, float(page.get("height")), span))
    if len(hits) != 1:
        raise SystemExit(f"Reference must appear exactly once in rendered PDF: {text} ({len(hits)})")
    locations[url] = hits[0]

writer = PdfWriter(pdf, incremental=True)
writer.add_metadata({"/Keywords": "Cement Factory, Industrial Simulation, IIoT, SCADA, OPC UA"})
for url in expected - external_urls(reader):
    index, height, words = locations[url]
    # Add a separate rectangle for each printed line of a wrapped link label.
    lines = {}
    for word in words:
        lines.setdefault(round(float(word.get("yMin")), 1), []).append(word)
    for line in lines.values():
        rectangle = RectangleObject((
            min(float(word.get("xMin")) for word in line),
            height - max(float(word.get("yMax")) for word in line),
            max(float(word.get("xMax")) for word in line),
            height - min(float(word.get("yMin")) for word in line),
        ))
        writer.add_annotation(index, DictionaryObject({
            NameObject("/Type"): NameObject("/Annot"),
            NameObject("/Subtype"): NameObject("/Link"),
            NameObject("/Rect"): rectangle,
            NameObject("/Border"): ArrayObject([NumberObject(0)] * 3),
            NameObject("/A"): DictionaryObject({
                NameObject("/S"): NameObject("/URI"), NameObject("/URI"): TextStringObject(url)
            }),
        }))
temp = pdf.with_suffix(".pdf.tmp")
with temp.open("wb") as stream:
    writer.write(stream)
assert expected <= external_urls(PdfReader(temp))
temp.replace(pdf)
print(f"Verified {len(expected)} external reference URLs in PDF.")
