import ezdxf
from ezdxf import units


def create_standard_dxf(filename="yeni_teknik_resim.dxf"):
    """ISO imalat katmanlariyla bos bir R2010 DXF teknik resmi olusturur."""
    doc = ezdxf.new("R2010", setup=True)
    doc.units = units.MM

    # Standart katmanlar (Isim, Renk Kodu, Cizgi Tipi, Kalinlik 1/100 mm)
    layers_cfg = [
        ("0_ANA_CIZGI", 7, "CONTINUOUS", 35),
        ("1_EKSEN", 1, "CENTER", 18),
        ("2_KESIKLI", 2, "DASHED", 25),
        ("3_OLCU", 3, "CONTINUOUS", 18),
        ("4_ANTET", 4, "CONTINUOUS", 25),
    ]
    for name, color, linetype, lineweight in layers_cfg:
        if name not in doc.layers:
            doc.layers.add(
                name=name,
                color=color,
                linetype=linetype,
                lineweight=lineweight,
            )

    return doc, doc.modelspace()


def add_hole_with_centerlines(msp, cx, cy, diameter, overshoot=4.0):
    """Belirtilen koordinata delik ve kirmizi eksen cizgilerini cizer."""
    r = diameter / 2.0
    msp.add_circle((cx, cy), radius=r, dxfattribs={"layer": "0_ANA_CIZGI"})
    msp.add_line((cx - r - overshoot, cy), (cx + r + overshoot, cy), dxfattribs={"layer": "1_EKSEN"})
    msp.add_line((cx, cy - r - overshoot), (cx, cy + r + overshoot), dxfattribs={"layer": "1_EKSEN"})


def add_linear_dim(msp, p1, p2, offset=15.0, angle=0.0):
    """Iki nokta arasina standart olculendirme ekler."""
    base = ((p1[0] + p2[0]) / 2.0, (p1[1] + p2[1]) / 2.0 + offset) if angle == 0.0 else (p1[0] + offset, (p1[1] + p2[1]) / 2.0)
    dim = msp.add_linear_dim(
        base=base,
        p1=p1,
        p2=p2,
        angle=angle,
        dimstyle="EZDXF",
        dxfattribs={"layer": "3_OLCU"},
    )
    dim.render()


if __name__ == "__main__":
    # Ornek: 120x80 mm plaka, merkezde Ø30 delik
    doc, msp = create_standard_dxf("ornek_plaka.dxf")
    msp.add_lwpolyline([(0, 0), (120, 0), (120, 80), (0, 80)], close=True, dxfattribs={"layer": "0_ANA_CIZGI"})
    add_hole_with_centerlines(msp, 60, 40, diameter=30.0)
    add_linear_dim(msp, (0, 80), (120, 80), offset=15.0, angle=0.0)
    add_linear_dim(msp, (120, 0), (120, 80), offset=15.0, angle=90.0)
    doc.saveas("ornek_plaka.dxf")
