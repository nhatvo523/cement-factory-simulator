"""Render the six Final report diagrams from explicit, directed topology."""
from html import escape
from pathlib import Path

OUT = Path(__file__).parent
NAVY = "#18364B"
PALETTE = {"z1": "#3976A8", "z2": "#C47A36", "z3": "#328579", "z4": "#697D96",
           "neutral": NAVY}
FILL = {"z1":"#EAF3FA", "z2":"#FFF2E5", "z3":"#EAF6F2", "z4":"#EEF2F7",
        "neutral":"#F1F5F9"}
STYLES = {"material":(NAVY,""), "return":("#328579","9 6"), "heat":("#A45C20","9 6"),
          "data":("#3976A8",""), "condition":("#536479","5 4")}
WIDTH = 800


class Diagram:
    def __init__(self, height):
        self.height = height
        self.nodes = {}
        self.edges = []
        self.notes = []
        self.bands = []

    def node(self, key, x, y, w, label, desc="", zone="neutral", h=58):
        assert key not in self.nodes
        self.nodes[key] = (x,y,w,h,label,desc,zone)

    def point(self, key, side):
        x,y,w,h,*_ = self.nodes[key]
        return {"t":(x+w/2,y), "b":(x+w/2,y+h), "l":(x,y+h/2), "r":(x+w,y+h/2)}[side]

    def edge(self, source, target, kind="material", label="", *, ports="bt", via=(), at=None, start=None, end=None):
        points = [start or self.point(source,ports[0]),*via,end or self.point(target,ports[1])]
        self.edges.append((source,target,kind,label,points,at))

    def chain(self, *keys, ports="bt", kind="material"):
        for source,target in zip(keys,keys[1:]):
            self.edge(source,target,kind,ports=ports)

    def text(self, value, x, y, size=23, *, bold=False, anchor="middle"):
        return (f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" '
                f'font-weight="{700 if bold else 400}">{escape(value)}</text>')

    def node_markup(self, key, node):
        x,y,w,h,label,desc,zone = node
        if key == "initial":
            return f'<circle data-node="{key}" cx="{x+w/2}" cy="{y+h/2}" r="6"/>'
        title = self.text(label,x+w/2,y+h/2+(8 if not desc else -3),24,bold=True)
        detail = self.text(desc,x+w/2,y+h/2+21,22) if desc else ""
        return (f'<g data-node="{key}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
                f'fill="{FILL[zone]}" stroke="{PALETTE[zone]}" stroke-width="1.8"/>'
                f'{title}{detail}</g>')

    def save(self, name, directory=OUT):
        parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {self.height}" '
                 f'width="{WIDTH}" height="{self.height}" font-family="Arial, sans-serif" fill="{NAVY}">',
                 '<defs>']
        for kind,(color,_) in STYLES.items():
            parts.append(f'<marker id="{kind}" markerWidth="9" markerHeight="9" refX="8" refY="4" '
                         f'orient="auto" markerUnits="userSpaceOnUse" viewBox="0 0 9 8">'
                         f'<path d="M0 0 L9 4 L0 8 Z" fill="{color}"/></marker>')
        parts.extend(['</defs>', '<rect width="100%" height="100%" fill="white"/>'])
        for x,y,w,h,zone in self.bands:
            parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{FILL[zone]}"/>')
        for source,target,kind,label,points,at in sorted(self.edges, key=lambda edge: 0 if name == "gas" and edge[0] == "DRYING" and edge[1] == "NO_KILN_GAS" else 1):
            color,dash = STYLES[kind]
            coords = " ".join(f"{x},{y}" for x,y in points)
            if name == "gas" and label in {"3", "5"}:
                y = 256.5 if label == "3" else 164.5
                parts.append(f'<path d="M301 {y} H319" stroke="white" stroke-width="12"/>')
            parts.append(f'<g data-source="{source}" data-target="{target}" data-kind="{kind}">'
                         f'<title>{escape(label or kind)}</title><polyline points="{coords}" '
                         f'fill="none" stroke="{color}" stroke-width="2.8" stroke-linejoin="round" '
                         f'stroke-dasharray="{dash or "none"}" marker-end="url(#{kind})"/></g>')
            if at:
                x,y = at
                parts.append(self.text(label,x,y,21))
        for key,node in self.nodes.items():
            parts.append(self.node_markup(key,node))
        for value,x,y in self.notes:
            parts.append(self.text(value,x,y,19,anchor="start"))
        parts.append('</svg>')
        (directory/f"{name}.svg").write_text("\n".join(parts),encoding="utf-8")


def overview(factory=Diagram):
    d=factory(680)
    d.node("source",225,12,350,"Nguồn nguyên liệu",h=44)
    d.node("l01",165,75,470,"Z01 L01","Đập, vận chuyển và lưu kho","z1")
    d.node("l02",165,154,470,"Z01 L02","Định lượng, nghiền sấy, phân ly","z1")
    d.node("s301",250,233,300,"SL-301","Bột liệu")
    d.node("kiln",165,312,470,"Z02 L01","Cấp liệu, nung và làm nguội","z2")
    d.node("s302",240,391,320,"SL-302","Clinker")
    d.node("fan",631,398,153,"CF-301",zone="z2")
    for suffix,x,line,output in (("A",33,"L01","Đóng bao và xếp"),("B",425,"L02","Nạp rời và cân")):
        d.node("z3"+suffix,x,470,342,f"Z03 {line}",f"Nghiền {suffix}","z3")
        d.node("s"+suffix,x,541,342,"SL-401",f"Ô {suffix}")
        d.node("z4"+suffix,x,612,342,f"Z04 {line}",output,"z4")
        d.edge("s302","z3"+suffix,ports=("l" if suffix=="A" else "r")+"t",
               via=((x+171,420),))
        d.chain("z3"+suffix,"s"+suffix,"z4"+suffix)
    d.chain("source","l01","l02","s301","kiln","s302")
    d.edge("kiln","l02","heat","PH-301: nhiệt sấy",ports="rr",via=((750,341),(750,183)),at=(650,258))
    d.edge("kiln","fan","heat","PH-301: khí hút",ports="bt",
           via=((624,388),(707.5,388)),at=(711,371),start=(624,370))
    d.save("overview")


def raw_mill(factory=Diagram):
    d=factory(500)
    items=[("CR-101","Máy đập","z1"),("BC-101","Băng tải","z1"),("ST-101","Kho","neutral"),
           ("RC-101","Thu hồi","z1"),("BN-101","Phễu","neutral"),("WF-201","Cân","z1")]
    for i,(key,label,zone) in enumerate(items):
        x=(24,286,548)[i%3 if i<3 else 2-i%3]
        d.node(key,x,18+100*(i//3),228,key,label,zone)
    d.chain("CR-101","BC-101","ST-101",ports="rl")
    d.edge("ST-101","RC-101")
    d.chain("RC-101","BN-101","WF-201",ports="lr")
    d.node("PH-301",286,216,228,"PH-301","Tháp cyclone","z2")
    d.node("FN-201",548,216,228,"FN-201","Quạt nghiền liệu","z1")
    d.node("RM-201",286,333,228,"RM-201","Nghiền–sấy","z1")
    d.node("SP-201",548,333,228,"SP-201","Phân ly","z1")
    d.node("SL-301",548,426,228,"SL-301","Bột liệu")
    d.edge("WF-201","RM-201",ports="bl",via=((138,362),))
    d.edge("PH-301","RM-201","heat","nhiệt",at=(429,310))
    d.edge("FN-201","RM-201","heat","khí",ports="bl",
           via=((662,303),(473,303)),at=(602,298),end=(473,333))
    d.edge("RM-201","SP-201",ports="rl")
    d.edge("SP-201","RM-201","return","hồi lưu",ports="bb",via=((585,409),(400,409)),at=(500,434),start=(585,391))
    d.chain("SP-201","SL-301")
    d.save("z01")


def kiln():
    d=Diagram(545)
    for i,(key,label) in enumerate([("SL-301","Bột liệu"),("KF-301","Cân cấp lò"),
         ("PH-301","Tháp cyclone"),("PC-301","Tiền nung"),("KL-301","Lò quay"),
         ("CL-301","Làm nguội clinker"),("SL-302","Silo clinker")]):
        d.node(key,48,14+i*75,230,key,label,"neutral" if key.startswith("SL") else "z2")
    d.chain("SL-301","KF-301","PH-301","PC-301","KL-301","CL-301","SL-302")
    d.node("CF-301",535,116,230,"CF-301","Quạt hút","z2")
    d.node("RM-201",535,205,230,"RM-201","Nghiền–sấy","z1")
    d.edge("PH-301","CF-301","heat","khí",ports="rl",via=((421,179),(421,145)),at=(470,135),start=(278,179))
    d.edge("PH-301","RM-201","heat","nhiệt",ports="rl",via=((391,203),(391,234)),at=(464,225),start=(278,203))
    d.edge("KL-301","PH-301","heat","nhiệt",ports="rr",via=((345,333),(345,222)),at=(395,294),start=(278,333),end=(278,222))
    d.edge("CL-301","KL-301","heat","nhiệt",ports="rr",via=((452,418),(452,355)),at=(488,389),end=(278,355))
    d.save("z02")


def finish_mills(factory=Diagram):
    d=factory(666)
    d.bands.extend([(14,90,772,243,"z3"),(14,410,772,236,"z4")])
    d.node("SL-302",262,12,276,"SL-302","Silo clinker")
    for suffix,x,ship,fed,finish in (("A",25,"bao","PK-501","BC-501"),("B",429,"rời","SP-502","WS-502")):
        wf,fn,cm,sp,silo,fd=(f"WF-401{suffix}",f"FN-401{suffix}",f"CM-401{suffix}",
                             f"SP-401{suffix}",f"SL-401{suffix}",f"FD-50{1 if suffix=='A' else 2}")
        d.node(wf,x,103,162,wf,zone="z3",h=47)
        d.node(fn,x+181,103,162,fn,zone="z3",h=47)
        d.node(cm,x,188,162,cm,zone="z3",h=47)
        d.node(sp,x,270,162,sp,zone="z3",h=47)
        d.node(silo,x,344,162,"SL-401",f"Ô {suffix}")
        d.node(fd,x,418,162,fd,f"Cấp {ship}","z4")
        d.node(fed,x,492,162,fed,"Đóng bao" if suffix=="A" else "Nạp rời","z4")
        d.node(finish,x,566,162,finish,"Chuyển bao" if suffix=="A" else "Cân xe","z4")
        d.edge("SL-302",wf,ports=("l" if suffix=="A" else "r")+"t",via=((x+81,41),))
        d.chain(wf,cm,sp,silo,fd,fed,finish)
        d.edge(fn,cm,"heat","khí",ports="br",via=((x+262,200),),at=(x+300,189),end=(x+162,200))
        d.edge(sp,cm,"return","hồi lưu",ports="rr",via=((x+215,293.5),(x+215,224)),end=(x+162,224),
               at=(x+273,263))
    d.node("LD-501",219,566,147,"LD-501","Xếp bao","z4")
    d.edge("BC-501","LD-501",ports="rl")
    d.save("z34")


def gas(factory=Diagram):
    d=factory(490)
    d.node("initial",380,6,20,"",h=20)
    d.node("DRYING",302,43,176,"DRYING",zone="z1",h=45)
    d.node("TO_BYPASS",60,142,211,"TO_BYPASS",zone="z2",h=45)
    d.node("BYPASS",60,234,211,"BYPASS",zone="z2",h=45)
    d.node("TO_DRYING",513,142,211,"TO_DRYING",zone="z1",h=45)
    d.node("NO_KILN_GAS",270,330,240,"NO_KILN_GAS",h=45)
    d.edge("initial","DRYING",start=(390,22))
    d.edge("DRYING","TO_BYPASS","condition","1",ports="lt",via=((165.5,65.5),),at=(220,55))
    d.edge("TO_BYPASS","BYPASS","condition","2",at=(187,219))
    d.edge("BYPASS","TO_DRYING","condition","3",ports="rl",via=((452,256.5),(452,179)),at=(383,245),end=(513,179))
    d.edge("TO_DRYING","DRYING","condition","4",ports="tr",via=((618.5,65.5),),at=(555,55))
    d.edge("TO_DRYING","TO_BYPASS","condition","5",ports="lr",at=(383,155))
    d.edge("DRYING","NO_KILN_GAS","condition","6",via=((310,304),(390,304)),at=(328,128),start=(310,88))
    d.edge("TO_BYPASS","NO_KILN_GAS","condition","6",ports="ll",via=((30,164.5),(30,352.5)),at=(48,192))
    d.edge("BYPASS","NO_KILN_GAS","condition","6",ports="bt",via=((165.5,320),(283,320)),at=(183,311),end=(283,330))
    d.edge("TO_DRYING","NO_KILN_GAS","condition","6",ports="br",via=((618.5,338),(542,338),(542,352.5)),at=(637,315))
    d.edge("NO_KILN_GAS","DRYING","condition","7",ports="bt",
           via=((390,388),(763,388),(763,33),(449,33)),at=(777,203),end=(449,43))
    labels=["1  Máy nghiền chưa sẵn sàng hoặc xác nhận dừng", "2  Cửa điều tiết hết hành trình",
            "3  Máy nghiền chạy ổn định và khí đủ nóng", "4  Hết hành trình về tuyến sấy",
            "5  Mất điều kiện hoặc khí quá lạnh", "6  Lò dừng", "7  Lò hoạt động lại"]
    d.height=540
    for i,label in enumerate(labels):
        x,y = (25,420+27*i) if i<4 else (500,420+27*(i-4))
        d.notes.append((label,x,y))
    d.save("gas")


def architecture():
    d=Diagram(460)
    for i,(key,title,desc) in enumerate([
        ("input","Đầu vào mô phỏng","Cấu hình nhà máy · mô hình thiết bị · kịch bản"),
        ("solver","Bộ giải Python","Dòng vật liệu · nhiệt · tồn kho · trạng thái và liên động"),
        ("signals","Lớp công bố tín hiệu","Danh mục SCADA · xử lý phép đo · cảnh báo · kết quả mẫu"),
        ("http","HTTP API","Trạng thái phiên và dữ liệu công bố")]):
        d.node(key,95,12+76*i,610,title,desc,"z1")
    d.chain("input","solver","signals","http",kind="data")
    d.node("explorer",20,316,280,"Explorer","Sơ đồ, tín hiệu và sự cố","neutral")
    d.node("bridge",324,316,460,"Telemetry bridge","Lấy mẫu API và phân phối telemetry","z1")
    d.node("grafana",146,392,306,"TDengine → Grafana","Lưu và hiển thị lịch sử","z3")
    d.node("opc",478,392,306,"MQTT → OPC UA","Cung cấp telemetry chỉ đọc","z4")
    d.edge("http","explorer","data",via=((400,308),(160,308)))
    d.edge("http","bridge","data",via=((400,308),(554,308)))
    d.edge("bridge","grafana","data",via=((554,382),(299,382)))
    d.edge("bridge","opc","data",via=((554,382),(631,382)))
    d.save("architecture")


if __name__ == "__main__":
    raise SystemExit("Use ../diagram_review/generate_samples.py to build the current report illustrations.")