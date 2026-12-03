"""Build two standalone SVG proposals. The Final report is not an output."""
import argparse
import json
import re
import sys
from html import escape
from pathlib import Path
from xml.etree import ElementTree as ET

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS
NAVY = "#18364B"
BLUE = "#3976A8"
HEAT = "#A65D29"
TEAL = "#328579"
INK = "#223F50"
TINT = {NAVY:"#DCE8ED", BLUE:"#DDEEF8", HEAT:"#F8E3CA", TEAL:"#DDEFE8"}
S = "{http://www.w3.org/2000/svg}"

# Geometry is drawn on a common 64 by 48 equipment grid.
ICONS = {
    "silo": '<path d="M14 14 32 5l18 9v22H14z M14 36l18 8 18-8 M18 38v8m28-8v8M14 14h36M26 45h12"/>',
    "scale": '<path d="M13 11h38l-8 13H21z M32 24v6M7 33h50v8H7z M15 41v5m34-5v5M21 37h22"/><circle cx="13" cy="37" r="2"/><circle cx="51" cy="37" r="2"/>',
    "cyclone": '<path d="M15 4h31v10H34 M15 4v40m31-30v29m-31-19h31M15 36h31M22 9h13v8l-6.5 5-6.5-5z M25 22v4h18v7l-6 5-6-5v-7 M36 38v6M29 9V5"/>',
    "calciner": '<path d="M12 8h23v9l9 9v12L32 45h-8V34l-9-10v-7H8m24 28v-7m12-9h12v-8M24 21v7l6 6"/><path d="M38 29c0 5-5 7-5 2 0-2 2-4 3-6 0 2 2 3 2 4z"/>',
    "kiln": '<path d="M7 21 49 10c10-2 14 12 6 16L12 38c-8 2-13-13-5-17z M49 10c-8 3-3 18 6 16 M21 17c-5 3 0 17 5 17 M36 13c-6 3-1 17 5 17M20 36l-4 10h13m16-16 5 16H39M13 46h41"/>',
    "cooler": '<path d="M6 11h14l8 8h29v19H6z M10 27h43M8 37l11-10m1 11 11-11m0 11 11-11m0 11 11-11M12 39v6m39-6v6M17 23V16m21 10v-6m10 6v-6"/>',
    "fan": '<path d="M29 41a17 17 0 1 1 0-34h27v14H46a17 17 0 0 1-17 20z M22 41v5m15-6v6"/><circle cx="29" cy="24" r="10"/><path d="M29 24c-7 0-9-5-5-8 4-1 6 5 5 8 6-4 11-2 10 2-2 4-7 3-10-2 0 7-4 10-7 7-3-4 3-7 7-7z"/>',
    "mill": '<path d="M13 12h37c13 0 13 23 0 23H13c-13 0-13-23 0-23z M20 12v23m22-23v23M13 35v8m37-8v8M7 44h51"/><ellipse cx="50" cy="23.5" rx="6" ry="9"/>',
    "config": '<path d="M17 6h25l8 8v29H17z m25 0v9h8M23 22h21m-21 7h21m-21 7h21m-14-16v4m11 3v4m-15 3v4"/>',
    "solver": '<rect x="14" y="7" width="36" height="34" rx="4"/><path d="M20 2v5m12-5v5m12-5v5M20 41v5m12-5v5m12-5v5M8 15h6m-6 9h6m-6 9h6m36-18h6m-6 9h6m-6 9h6m-29-14-6 5 6 5m10-10 6 5-6 5m-3-7-4 14"/>',
    "signals": '<path d="M7 24h11l5-12 8 26 7-23 6 9h13M8 8v33h49"/><circle cx="23" cy="12" r="2"/><circle cx="38" cy="15" r="2"/>',
    "api": '<path d="M12 12h40v24H12z M12 19h40m-32 7 5 4-5 4m24-8-5 4 5 4m-9-9-4 11"/><circle cx="17" cy="16" r="1"/>',
    "explorer": '<rect x="8" y="7" width="48" height="31" rx="3"/><path d="M32 38v7m-11 0h22M16 18h12v11H16z m12 5h10m0-11h10v7H38zm5 7v5h8"/>',
    "bridge": '<path d="M12 22h10m20 0h10m-20 7v9m-14 0h28M22 16h20v13H22z"/><circle cx="8" cy="22" r="4"/><circle cx="56" cy="22" r="4"/><circle cx="18" cy="39" r="3"/><circle cx="46" cy="39" r="3"/>',
    "database": '<ellipse cx="31" cy="11" rx="16" ry="6"/><path d="M15 11v25c0 8 32 8 32 0V11M15 23c0 8 32 8 32 0"/>',
    "trend": '<path d="M10 7v34h44M17 34l10-11 8 3 13-15M41 11h7v7"/>',
    "mqtt": '<rect x="4" y="18" width="12" height="12" rx="2"/><path d="M16 24h10m-3-3 3 3-3 3 M38 24h7V10h6m-6 14h6m-6 0v14h6m-3-31 3 3-3 3m0 8 3 3-3 3m0 8 3 3-3 3"/><rect x="26" y="15" width="12" height="18" rx="2"/><rect x="51" y="6" width="9" height="8" rx="1"/><rect x="51" y="20" width="9" height="8" rx="1"/><rect x="51" y="34" width="9" height="8" rx="1"/>',
    "opc": '<path d="M31 23 16 12m15 11 17-11M31 23l-13 12m13-12 14 13"/><circle cx="31" cy="23" r="4"/><circle cx="16" cy="12" r="5"/><circle cx="48" cy="12" r="5"/><circle cx="18" cy="35" r="5"/><circle cx="45" cy="36" r="5"/>',
}

# Separate silhouettes keep pipework, frames and internal marks unfilled.
SILHOUETTES = {
    "silo":"M14 14 32 5l18 9v22l-18 8-18-8z",
    "scale":"M13 11h38l-8 13H21z M7 33h50v8H7z",
    "cyclone":"M15 4h31v40H15z",
    "calciner":"M12 8h23v9l9 9v12L32 45h-8V34l-9-10v-7H8z",
    "kiln":"M7 21 49 10c10-2 14 12 6 16L12 38c-8 2-13-13-5-17z",
    "cooler":"M6 11h14l8 8h29v19H6z",
    "fan":"M29 41a17 17 0 1 1 0-34h27v14H46a17 17 0 0 1-17 20z",
    "mill":"M13 12h37c13 0 13 23 0 23H13c-13 0-13-23 0-23z",
    "config":"M17 6h25l8 8v29H17z",
    "solver":"M14 7h36v34H14z",
    "api":"M12 12h40v24H12z",
    "explorer":"M8 7h48v31H8z",
    "bridge":"M22 16h20v13H22z",
    "database":"M15 11c0-8 32-8 32 0v25c0 8-32 8-32 0z",
    "mqtt":"M4 18h12v12H4z M26 15h12v18H26z M51 6h9v8h-9z M51 20h9v8h-9z M51 34h9v8h-9z",
    "crusher":"M8 9h48L43 30v12H21V30z",
    "belt":"M10 16h44c9 0 9 16 0 16H10c-9 0-9-16 0-16z",
    "stockpile":"M5 38 20 23l5 4 13-17 21 28z",
    "reclaimer":"M7 13h50v7H7z",
    "hopper":"M12 7h40v14l-14 16H26L12 21z",
    "separator":"M12 12a20 7 0 0 1 40 0v12L38 40H26L12 24z",
    "packer":"M12 8h40v10H12z M22 27h20l4 16H18z",
    "loader":"M10 8h44v10H10z M26 18h12l-2 15h-8z",
    "truck":"M5 15h33v15H5z M38 20h12l8 10v5H38z",
}
ICONS.update({
    "crusher":'<path d="M8 9h48L43 30v12H21V30z M8 9l9-4 8 4 9-4 11 4 M24 25l4 3 4-6 5 5 5-4"/><circle cx="32" cy="30" r="7"/>',
    "belt":'<path d="M10 16h44c9 0 9 16 0 16H10c-9 0-9-16 0-16z M15 32l-5 12m39-12 5 12"/><circle cx="11" cy="24" r="4"/><circle cx="32" cy="24" r="4"/><circle cx="53" cy="24" r="4"/>',
    "stockpile":'<path d="M5 38 20 23l5 4 13-17 21 28z M10 42h44 M25 28l5 4m7-10 8 10"/>',
    "reclaimer":'<path d="M7 13h50v7H7z M10 20v22m44-22v22M19 20l24 18h9M23 25v8m6-4v8m6-4v8M8 43h49"/>',
    "hopper":'<path d="M12 7h40v14l-14 16H26L12 21z M12 21h40M26 37v6h12v-6M17 27v16m30-16v16"/>',
    "separator":'<path d="M12 12a20 7 0 0 1 40 0v12L38 40H26L12 24z M12 12c0 9 40 9 40 0M32 4v15m-10 4 10 4 9-4M26 40v5h12v-5"/>',
    "packer":'<path d="M12 8h40v10H12z M16 18v27m32-27v27M32 18v9M22 27h20l4 16H18z M25 34h14"/>',
    "loader":'<path d="M10 8h44v10H10z M26 18h12l-2 15h-8z M13 18v27m38-27v27M16 42h32M30 35v3m4-3v3"/>',
    "truck":'<path d="M5 15h33v15H5z M38 20h12l8 10v5H38z M5 30v5h9m8 0h24m8 0h4M5 44h54"/><circle cx="18" cy="36" r="4"/><circle cx="50" cy="36" r="4"/>',
})
ICONS["mill"] += '<path d="M22 19h16M22 27h16"/>'
ICONS["silo"] += '<path d="M18 24h28M18 29h28"/>'
ICONS["cooler"] += '<path d="M14 32h3m10 0h3m10 0h3m8 0h3"/>'


def flat_icon(key, x, y, color, scale):
    shape = SILHOUETTES.get(key)
    fill = f'<path d="{shape}" stroke="none" fill="{TINT[color]}"/>' if shape else ""
    return (f'<g transform="translate({x-32*scale} {y-24*scale}) scale({scale})" '
            f'fill="none" stroke="{color}" stroke-width="2.1" stroke-linecap="round" '
            f'stroke-linejoin="round">{fill}{ICONS[key]}</g>')


class Figure:
    def __init__(self, height):
        self.height = height
        self.layers = []
        self.edges = []
        self.nodes = []

    def text(self, x, y, text, size=20, bold=False, anchor="middle"):
        return (f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" '
                f'font-weight="{700 if bold else 400}">{escape(text)}</text>')

    def band(self, x, y, width, height, fill, label):
        self.layers.append(f'<rect x="{x}" y="{y}" width="{width}" height="{height}" fill="{fill}"/>')
        self.layers.append(self.text(x+13,y+23,label,15,True,"start"))

    def icon(self, key, x, y, color, scale=1.15):
        return flat_icon(key,x,y,color,scale)

    def node(self, key, x, y, name, details, glyphs, color, *, scale=1.35, detail_size=19, title_size=21, label_offset=0):
        group = [f'<g data-node="{key}"><title>{escape(name)}</title>']
        if isinstance(glyphs,str):
            group.append(self.icon(glyphs,x,y,color,scale))
        else:
            group.append(self.icon(glyphs[0],x-55,y,color,1.02))
            group.append(self.icon(glyphs[1],x+55,y,color,1.02))
            left, right = name.split(" → ")
            group.append(self.text(x-55,y+46,left,20,True))
            group.append(self.text(x+55,y+46,right,20,True))
            group.append(self.text(x,y+46,"→",22,True))
            group.append(f'<path d="M{x-19} {y}h38m-6-5 6 5-6 5" stroke="{color}" fill="none"/>')
        if isinstance(glyphs,str):
            group.append(self.text(x,y+46+label_offset,name,title_size,True))
        for index,line in enumerate(details):
            group.append(self.text(x,y+70+label_offset+index*21,line,detail_size))
        group.append('</g>')
        self.nodes.append(''.join(group))

    def edge(self, source, target, kind, points, label="", at=None):
        color = {"heat":HEAT,"material":NAVY,"data":BLUE}[kind]
        dash = ' stroke-dasharray="9 6"' if kind=="heat" else ""
        coords = " ".join(f"{x},{y}" for x,y in points)
        self.edges.append(f'<g data-source="{source}" data-target="{target}" data-kind="{kind}">'
                          f'<title>{escape(label or kind)}</title>'
                          f'<polyline points="{coords}" fill="none" stroke="{color}" stroke-width="{3.5 if kind == "material" else 2.5}" '
                          f'stroke-linejoin="round"{dash} marker-end="url(#{kind})"/></g>')
        if at:
            self.edges.append(self.text(*at,label,18))

    def write(self, name):
        markers = "".join(f'<marker id="{kind}" viewBox="0 0 10 10" markerWidth="9" markerHeight="9" '
                          f'refX="9" refY="5" markerUnits="userSpaceOnUse" orient="auto">'
                          f'<path d="M0 0 10 5 0 10z" fill="{color}"/></marker>'
                          for kind,color in [("material",NAVY),("heat",HEAT),("data",BLUE)])
        text = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 {self.height}" width="800" '
                f'height="{self.height}" fill="{INK}" font-family="Arial, sans-serif">'
                f'<defs>{markers}</defs><rect width="800" height="{self.height}" fill="#fff"/>')
        path = ROOT/f"{name}.svg"
        path.write_text(text+"\n".join(self.layers+self.edges+self.nodes)+"</svg>\n",encoding="utf8")
        return path


def kiln():
    d = Figure(480)
    d.band(12,12,776,452,"#FCFAF7","Z02  /  TUYẾN VẬT LIỆU VÀ KHÍ")
    d.band(196,226,162,108,"#F3F8FC","Z01")
    for key,x,y,label,glyph in [
        ("SL-301",89,75,"Bột liệu","silo"),("KF-301",277,75,"Cân cấp lò","scale"),
        ("PH-301",487,75,"Tháp cyclone","cyclone"),("PC-301",702,75,"Tiền nung","calciner"),
        ("CF-301",89,253,"Quạt hút","fan"),("RM-201",277,253,"Nghiền–sấy","mill"),
        ("SL-302",277,382,"Silo clinker","silo"),("CL-301",487,382,"Làm nguội clinker","cooler"),
        ("KL-301",702,382,"Lò quay","kiln"),
    ]:
        color = BLUE if key=="RM-201" else NAVY if key.startswith("SL-") else HEAT
        d.node(key,x,y,key,[label],glyph,color,label_offset=5)
    for a,b,x1,x2,y in [("SL-301","KF-301",132,234,75),("KF-301","PH-301",320,444,75),
                       ("PH-301","PC-301",530,659,75),("KL-301","CL-301",659,530,382),
                       ("CL-301","SL-302",444,320,382)]:
        d.edge(a,b,"material",[(x1+5,y),(x2-5,y)] if x1<x2 else [(x1-5,y),(x2+5,y)])
    d.edge("PC-301","KL-301","material",[(744,91),(770,91),(770,367),(750,367)])
    d.edge("PH-301","CF-301","heat",[(466,96),(414,96),(414,177),(89,177),(89,218)],"khí",(183,168))
    d.edge("PH-301","RM-201","heat",[(500,100),(552,100),(552,208),(277,208),(277,218)],"nhiệt",(353,199))
    d.edge("KL-301","PH-301","heat",[(658,365),(615,365),(615,153),(575,153),(575,87),(520,87)],"nhiệt",(609,143))
    d.edge("CL-301","KL-301","heat",[(529,396),(552,396),(552,420),(631,420),(631,396),(657,396)],"nhiệt",(592,412))
    d.layers.append(d.text(28,369,"Dòng vật liệu",16,False,"start"))
    d.layers.append(d.text(28,405,"Khí / nhiệt",16,False,"start"))
    d.layers.append(f'<path d="M29 377h83" stroke="{NAVY}" stroke-width="2.5" marker-end="url(#material)"/>')
    d.layers.append(f'<path d="M29 413h83" stroke="{HEAT}" stroke-dasharray="9 6" stroke-width="2.5" marker-end="url(#heat)"/>')
    return d.write("Hinh_2.3")


def architecture():
    d = Figure(511)
    d.band(12,12,776,204,"#F6F9FC","ĐẦU VÀO VÀ XỬ LÝ")
    d.band(12,224,776,128,"#F7F9FB","TRUY CẬP VÀ PHÂN PHỐI")
    d.band(12,360,776,139,"#F4F9F7","HAI NHÁNH GIÁM SÁT")
    d.node("input",112,76,"Đầu vào mô phỏng",["Cấu hình nhà máy","Mô hình thiết bị","Kịch bản"],"config",BLUE)
    d.node("solver",297,76,"Bộ giải Python",["Dòng vật liệu · nhiệt","Tồn kho · trạng thái","và liên động"],"solver",BLUE,detail_size=18,title_size=20)
    d.node("signals",501,76,"Lớp công bố tín hiệu",["Danh mục SCADA","Xử lý phép đo","Cảnh báo · kết quả mẫu"],"signals",BLUE,detail_size=18,title_size=20)
    d.node("http",701,76,"HTTP API",["Trạng thái phiên","và dữ liệu công bố"],"api",BLUE,detail_size=18,title_size=20)
    d.edge("input","solver","data",[(150,76),(250,76)])
    d.edge("solver","signals","data",[(344,76),(454,76)])
    d.edge("signals","http","data",[(548,76),(654,76)])
    d.node("explorer",276,266,"Explorer",["Sơ đồ, tín hiệu và sự cố"],"explorer",BLUE,scale=1.08,detail_size=18)
    d.node("bridge",589,266,"Telemetry bridge",["Lấy mẫu API và phân phối telemetry"],"bridge",BLUE,scale=1.08,detail_size=18)
    d.edge("http","explorer","data",[(701,176),(701,202),(276,202),(276,241)])
    d.edge("http","bridge","data",[(701,176),(701,202),(589,202),(589,241)])
    d.node("grafana",252,405,"TDengine → Grafana",["Lưu và hiển thị lịch sử"],("database","trend"),TEAL,detail_size=18)
    d.node("opc",628,405,"MQTT → OPC UA",["Cung cấp telemetry chỉ đọc"],("mqtt","opc"),TEAL,detail_size=18)
    d.edge("bridge","grafana","data",[(589,342),(589,358),(197,358),(197,379)])
    d.edge("bridge","opc","data",[(589,342),(589,358),(573,358),(573,379)])
    return d.write("Hinh_3.1")



# The production-flow layouts reuse the existing routed edges and node positions.
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT.parent / "assets_final"))
from generate_diagrams import Diagram, overview, raw_mill, finish_mills, gas

PROCESS_ICONS = {
    "source":"stockpile", "l01":"crusher", "l02":"mill", "s301":"silo", "kiln":"kiln",
    "s302":"silo", "fan":"fan", "z3A":"mill", "z3B":"mill", "sA":"silo", "sB":"silo",
    "z4A":"packer", "z4B":"truck",
    "CR":"crusher", "BC":"belt", "ST":"stockpile", "RC":"reclaimer", "BN":"hopper",
    "WF":"scale", "PH":"cyclone", "FN":"fan", "RM":"mill", "SP":"separator",
    "SL":"silo", "CM":"mill", "FD":"hopper", "PK":"packer", "LD":"loader", "WS":"truck",
}
ZONE_COLORS = {"z1":BLUE,"z2":HEAT,"z3":TEAL,"z4":NAVY,"neutral":NAVY}
PANELS = {"z1":"#F4F9FD","z2":"#FCF8F3","z3":"#F3F9F6","z4":"#F5F7FA","neutral":"#F7F9FA"}


class IndustrialProcess(Diagram):
    def node_markup(self, key, node):
        x,y,w,h,label,desc,zone = node
        icon = "loader" if key=="SP-502" else (
            PROCESS_ICONS[key] if key in PROCESS_ICONS else PROCESS_ICONS[key.split("-")[0]])
        color = ZONE_COLORS[zone]
        scale = .73 if w>=210 else .65
        panel = (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4" fill="{PANELS[zone]}" '
                 f'stroke="{color}" stroke-width="1"/>')
        # Thin zone rails identify grouped process blocks without enclosing the glyph.
        icon_markup = flat_icon(icon,x+31,y+h/2,color,scale)
        label_markup = self.text(label,x+60,y+h/2+(-1 if desc else 7),21,bold=True,anchor="start")
        detail = self.text(desc,x+60,y+h/2+21,(18 if w<175 else 19),anchor="start") if desc else ""
        return f'<g data-node="{key}">{panel}{icon_markup}{label_markup}{detail}</g>'

    def save(self, name):
        super().save(name,ROOT)


class StateMachine(Diagram):
    def node_markup(self,key,node):
        if key=="initial":
            return super().node_markup(key,node)
        x,y,w,h,label,_,zone = node
        color=ZONE_COLORS[zone]
        title=self.text(label,x+w/2,y+h/2+7,22,bold=True)
        return (f'<g data-node="{key}"><rect x="{x}" y="{y}" width="{w}" height="{h}" '
                f'rx="18" fill="{PANELS[zone]}" stroke="{color}" stroke-width="2"/>'
                f'<circle cx="{x+16}" cy="{y+h/2}" r="3.8" fill="{color}"/>{title}</g>')

    def save(self,name):
        self.height += 25
        self.bands.append((12,402,776,148,"neutral"))
        self.notes=[(value,x,y+23) for value,x,y in self.notes]
        self.notes.insert(0,("Điều kiện chuyển trạng thái",25,422))
        super().save(name,ROOT)


FILES = {"overview":"overview","z01":"z01","z02":"Hinh_2.3","z34":"z34",
         "gas":"gas","architecture":"Hinh_3.1"}


def normalize(text):
    return re.sub(r"[·\s]+"," ",text).strip().casefold()


def technical_content(path, is_state=False):
    root = ET.parse(path)
    nodes = {}
    edges = []
    node_text = set()
    for e in root.iter():
        if e.get("data-node"):
            text=[t.text for t in e.iter(S+"text") if t.text]
            if e.get("data-node") in {"grafana","opc"} and len(text)==4:
                text=[text[0]+" "+text[2]+" "+text[1],text[3]]
            nodes[e.get("data-node")]=normalize(" ".join(text))
            node_text.update(e.iter(S+"text"))
        if e.get("data-source"):
            kind=e.get("data-kind")
            assert e.find(S+"polyline").get("marker-end")==f"url(#{kind})"
            edges.append([e.get("data-source"),e.get("data-target"),kind,e.findtext(S+"title")])
    condition_labels = sorted(normalize(t.text) for t in root.iter(S+"text")
                              if is_state and t not in node_text and t.text and re.match(r"^[1-7](?: |$)",t.text))
    if not is_state:
        visible={normalize(t.text) for t in root.iter(S+"text") if t not in node_text and t.text}
        assert all(normalize(label) in visible for _,_,kind,label in edges if label!=kind), path
    return {"nodes":nodes,"edges":sorted(edges),"conditions":condition_labels}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate and verify the six Final report SVG diagrams.")
    parser.add_argument("output", type=Path, help="Directory for generated SVG files")
    ROOT = parser.parse_args().output.resolve()
    ROOT.mkdir(parents=True, exist_ok=True)
    snapshot = TOOLS / "final_topology_reference.json"
    reference=json.loads(snapshot.read_text(encoding="utf8"))
    overview(IndustrialProcess)
    raw_mill(IndustrialProcess)
    kiln()
    finish_mills(IndustrialProcess)
    gas(StateMachine)
    architecture()
    for original,candidate in FILES.items():
        content=technical_content(ROOT/f"{candidate}.svg",original=="gas")
        for field,values in content.items():
            assert values==reference[original][field], (original,field,values,reference[original][field])
        print(f"{candidate}: {len(content['nodes'])} nodes, {len(content['edges'])} edges; labels verified.")
