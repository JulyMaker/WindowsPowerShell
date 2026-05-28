import sys
import re
from pathlib import Path
from PIL import Image

FIELDS_TO_SCALE = {
    "size", "lineHeight", "base", "scaleW", "scaleH",
    "x", "y", "width", "height", "xoffset", "yoffset", "xadvance",
    "amount"
}

def scale_value(value, factor):
    return str(max(0, int(round(float(value) * factor))))

def process_line(line, factor):
    def repl(match):
        key = match.group(1)
        value = match.group(2)

        if key in FIELDS_TO_SCALE:
            return f"{key}={scale_value(value, factor)}"
        return match.group(0)

    return re.sub(r"(\w+)=(-?\d+)", repl, line)

def extract_png_name(lines):
    for line in lines:
        if line.startswith("page") and "file=" in line:
            match = re.search(r'file="([^"]+)"', line)
            if match:
                return match.group(1)
    return None

def scale_png(png_path, factor):
    img = Image.open(png_path)
    new_size = (
        max(1, int(img.width * factor)),
        max(1, int(img.height * factor))
    )
    return img.resize(new_size, Image.LANCZOS)

def scale_fnt_and_png(input_file, percent):
    factor = (100 - percent) / 100.0

    input_path = Path(input_file)
    base_dir = input_path.parent

    output_fnt = input_path.with_name(
        f"{input_path.stem}_{percent}{input_path.suffix}"
    )

    with open(input_path, "r", encoding="utf-8") as f:
        lines = f.readlines()

    png_name = extract_png_name(lines)

    new_lines = [process_line(line, factor) for line in lines]

    if png_name:
        old_png = base_dir / png_name
        new_png_name = f"{Path(png_name).stem}_{percent}{Path(png_name).suffix}"
        new_png_path = base_dir / new_png_name

        img = scale_png(old_png, factor)
        img.save(new_png_path, optimize=True)

        new_lines = [
            line.replace(png_name, new_png_name)
            if "page id" in line else line
            for line in new_lines
        ]

        print(f"✔ PNG escalado: {new_png_path}")
    else:
        print("⚠ No se encontró referencia al PNG")

    with open(output_fnt, "w", encoding="utf-8") as f:
        f.writelines(new_lines)

    print(f"✔ FNT generado: {output_fnt}")

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Uso: python scale_fnt_full.py fuente.fnt porcentaje_reduccion")
        print("Ejemplo: python scale_fnt_full.py fuente.fnt 35")
        sys.exit(1)

    scale_fnt_and_png(sys.argv[1], float(sys.argv[2]))
