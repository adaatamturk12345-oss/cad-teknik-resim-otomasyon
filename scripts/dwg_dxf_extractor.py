import json
import subprocess
from collections import Counter
from pathlib import Path
import ezdxf
from ezdxf import bbox


def convert_dwg_to_dxf(dwg_path: str, output_dir: str, oda_exe: str = r"C:\Program Files\ODA\ODAFileConverter\ODAFileConverter.exe") -> Path:
    """ODA File Converter kuruluysa DWG dosyasini R2010 DXF formatina cevirir."""
    src = Path(dwg_path)
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)

    cmd = [
        oda_exe,
        str(src.parent),
        str(out),
        "ACAD2010",
        "DXF",
        "0",  # alt klasorleri tarama
        "1",  # audit acik
        src.name,
    ]
    subprocess.run(cmd, check=True)
    return out / f"{src.stem}.dxf"


def extract_dxf_data(dxf_path: str) -> dict:
    """DXF dosyasindan katmanlari, dis olculeri, delikleri, olculendirmeleri ve yazilari ceker."""
    doc = ezdxf.readfile(dxf_path)
    msp = doc.modelspace()

    # Parca dis sinir olculeri (Bounding Box)
    extents = bbox.extents(msp)
    if extents.has_data:
        size_x = round(extents.size.x, 3)
        size_y = round(extents.size.y, 3)
    else:
        size_x, size_y = 0.0, 0.0

    # Delik caplarini grupla (CIRCLE)
    hole_diameters = Counter()
    for c in msp.query("CIRCLE"):
        dia = round(c.dxf.radius * 2, 2)
        hole_diameters[f"Ø{dia}"] += 1

    # Metinler (Antet ve teknik notlar)
    texts = []
    for t in msp.query("TEXT"):
        val = t.dxf.text.strip()
        if val:
            texts.append(val)
    for mt in msp.query("MTEXT"):
        val = mt.plain_text().strip()
        if val:
            texts.append(val)

    # Olculendirmeler (DIMENSION)
    dimensions = []
    for d in msp.query("DIMENSION"):
        override = d.dxf.text.strip() if d.dxf.hasattr("text") else ""
        actual = round(d.dxf.actual_measurement, 3) if d.dxf.hasattr("actual_measurement") else None
        dimensions.append({"olculen": actual, "metin": override})

    return {
        "dosya": Path(dxf_path).name,
        "katmanlar": [layer.dxf.name for layer in doc.layers],
        "dis_olcu_mm": {"X": size_x, "Y": size_y},
        "delik_ozeti": dict(hole_diameters),
        "olculendirme_sayisi": len(dimensions),
        "olculendirmeler": dimensions,
        "metinler_ve_notlar": texts,
    }


if __name__ == "__main__":
    # Ornek kullanim:
    # dxf = convert_dwg_to_dxf("ornek.dwg", "./out_dxf")
    # rapor = extract_dxf_data(str(dxf))
    rapor = extract_dxf_data("ornek.dxf")
    print(json.dumps(rapor, ensure_ascii=False, indent=2))
