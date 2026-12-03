"""Compare regenerated SVG topology to the transcription of the original figures."""
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1] / "assets_final"
SVG = "{http://www.w3.org/2000/svg}"


def chain(*nodes):
    return [(a,b,"material","") for a,b in zip(nodes,nodes[1:])]


overview = chain("source","l01","l02","s301","kiln","s302")
overview += [("kiln","l02","heat","PH-301: nhiệt sấy"),("kiln","fan","heat","PH-301: khí hút")]
for suffix in "AB":
    overview += chain("s302",f"z3{suffix}",f"s{suffix}",f"z4{suffix}")
raw = chain("CR-101","BC-101","ST-101","RC-101","BN-101","WF-201","RM-201","SP-201","SL-301")
raw += [("PH-301","RM-201","heat","nhiệt"),("FN-201","RM-201","heat","khí"),
        ("SP-201","RM-201","return","hồi lưu")]
kiln = chain("SL-301","KF-301","PH-301","PC-301","KL-301","CL-301","SL-302")
kiln += [("PH-301","CF-301","heat","khí"),("PH-301","RM-201","heat","nhiệt"),
         ("KL-301","PH-301","heat","nhiệt"),("CL-301","KL-301","heat","nhiệt")]
finish = []
for s, tail in (("A",("FD-501","PK-501","BC-501","LD-501")),("B",("FD-502","SP-502","WS-502"))):
    wf,fn,cm,sp,silo = (f"{key}-401{s}" for key in ("WF","FN","CM","SP","SL"))
    finish += chain("SL-302",wf,cm,sp,silo,*tail)
    finish += [(fn,cm,"heat","khí"),(sp,cm,"return","hồi lưu")]
gas = [("initial","DRYING","material",""),
       ("DRYING","TO_BYPASS","condition","1"),("TO_BYPASS","BYPASS","condition","2"),
       ("BYPASS","TO_DRYING","condition","3"),("TO_DRYING","DRYING","condition","4"),
       ("TO_DRYING","TO_BYPASS","condition","5"),("NO_KILN_GAS","DRYING","condition","7")]
gas += [(state,"NO_KILN_GAS","condition","6") for state in ("DRYING","TO_BYPASS","BYPASS","TO_DRYING")]
gas_labels = (
    "Máy nghiền chưa sẵn sàng hoặc xác nhận dừng", "Cửa điều tiết hết hành trình",
    "Máy nghiền chạy ổn định và khí đủ nóng", "Hết hành trình về tuyến sấy",
    "Mất điều kiện hoặc khí quá lạnh", "Lò dừng", "Lò hoạt động lại",
)
arch = [(a,b,"data","") for a,b in (
    ("input","solver"),("solver","signals"),("signals","http"),("http","explorer"),
    ("http","bridge"),("bridge","grafana"),("bridge","opc"),
)]

for name, expected in (("overview",overview),("z01",raw),("z02",kiln),("z34",finish),
                       ("gas",gas),("architecture",arch)):
    image = ET.parse(ROOT/f"{name}.svg")
    nodes = [e.get("data-node") for e in image.iter() if e.get("data-node")]
    assert len(nodes) == len(set(nodes))
    assert set(nodes) == {node for src,dst,*_ in expected for node in (src,dst)}
    actual = []
    for edge in (e for e in image.iter() if e.get("data-source")):
        kind = edge.get("data-kind")
        label = edge.findtext(SVG+"title")
        assert edge.find(SVG+"polyline").get("marker-end") == f"url(#{kind})"
        actual.append((edge.get("data-source"),edge.get("data-target"),kind,
                       "" if label == kind else label))
    assert sorted(actual) == sorted(expected), name
    if name == "gas":
        text = {e.text for e in image.iter(SVG+"text")}
        assert all(f"{i}  {label}" in text for i,label in enumerate(gas_labels,1))
    print(f"{name}: {len(nodes)} nodes, {len(actual)} directed edges")
