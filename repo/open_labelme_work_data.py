#!/usr/bin/env python3
"""
LabelMe Annotation Launcher for work_data/ (interactive folder picker)

- Detects all image folders inside work_data/{test,train,valid}
- Lets you pick which folders to open (numbers / ranges / all)
- Uses the venv python located at: ./labelme/venv
- Opens LabelMe one folder at a time with the correct output folder

Your project structure (example):
OCR_data/
  labelme/venv/...
  work_data/
    train/
      eng/
        images/
        annotation_labelme/
      ar/
        main/images, main/annotation
        sub-tain/images, sub-tain/annotation
    valid/
      eng/documents/images, eng/documents/annotation
      ...
"""

import os
import sys
import subprocess
from pathlib import Path


# ---------------------------
# Helpers
# ---------------------------

def hr(char="=", n=90):
    print(char * n)

def parse_selection(sel: str, max_n: int):
    """
    Parse user selection like:
      "all"
      "1"
      "1,3,5"
      "2-6"
      "1,3-5,8"
    Returns sorted unique indices (0-based).
    """
    sel = sel.strip().lower()
    if sel in ("all", "a", "*"):
        return list(range(max_n))

    parts = [p.strip() for p in sel.split(",") if p.strip()]
    chosen = set()

    for p in parts:
        if "-" in p:
            a, b = p.split("-", 1)
            if not a.strip().isdigit() or not b.strip().isdigit():
                raise ValueError(f"Bad range: {p}")
            a = int(a.strip())
            b = int(b.strip())
            if a < 1 or b < 1 or a > max_n or b > max_n:
                raise ValueError(f"Range out of bounds: {p}")
            if a > b:
                a, b = b, a
            for i in range(a, b + 1):
                chosen.add(i - 1)
        else:
            if not p.isdigit():
                raise ValueError(f"Bad number: {p}")
            i = int(p)
            if i < 1 or i > max_n:
                raise ValueError(f"Index out of bounds: {p}")
            chosen.add(i - 1)

    return sorted(chosen)


def has_any_files(folder: Path) -> bool:
    try:
        return any(folder.iterdir())
    except Exception:
        return False


def build_image_folders_work_data(work_data_dir: Path):
    """
    Returns list of tuples:
      (ds_type, lang, kind, img_path, ann_path, display_img, display_ann)

    We handle multiple patterns:
    - test/valid:
        work_data/{test,valid}/{lang}/{documents|handwritten}/images -> annotation sibling
        work_data/{test,valid}/{lang}/images -> annotation in lang/annotation
    - train:
        work_data/train/{lang}/images -> annotation_labelme (for eng) or annotation/ (fallback)
        work_data/train/{lang}/{main|sub-tain|...}/images -> annotation sibling
    """
    dataset_types = ["test", "train", "valid"]
    image_folders = []

    for ds_type in dataset_types:
        ds_dir = work_data_dir / ds_type
        if not ds_dir.exists():
            continue

        for lang_dir in sorted([d for d in ds_dir.iterdir() if d.is_dir()]):
            lang = lang_dir.name

            # ----- Pattern A: documents/handwritten -----
            for kind in ("documents", "handwritten"):
                img_path = lang_dir / kind / "images"
                if img_path.exists() and has_any_files(img_path):
                    ann_path = lang_dir / kind / "annotation"
                    ann_path.mkdir(parents=True, exist_ok=True)

                    display_img = str(img_path).replace(str(work_data_dir) + os.sep, "")
                    display_ann = str(ann_path).replace(str(work_data_dir) + os.sep, "")

                    image_folders.append((ds_type, lang, kind, str(img_path), str(ann_path), display_img, display_ann))

            # ----- Pattern B: plain images at lang/images -----
            img_plain = lang_dir / "images"
            if img_plain.exists() and has_any_files(img_plain):
                # For TRAIN/ENG you said annotations are in annotation_labelme
                if ds_type == "train" and lang.lower() == "eng":
                    ann_plain = lang_dir / "annotation_labelme"
                else:
                    ann_plain = lang_dir / "annotation"

                ann_plain.mkdir(parents=True, exist_ok=True)

                display_img = str(img_plain).replace(str(work_data_dir) + os.sep, "")
                display_ann = str(ann_plain).replace(str(work_data_dir) + os.sep, "")

                image_folders.append((ds_type, lang, "plain", str(img_plain), str(ann_plain), display_img, display_ann))

            # ----- Pattern C: train subfolders like main/ sub-tain/ -----
            # Example: work_data/train/ar/main/images
            if ds_type == "train":
                for sub in sorted([d for d in lang_dir.iterdir() if d.is_dir()]):
                    img_sub = sub / "images"
                    ann_sub = sub / "annotation"
                    if img_sub.exists() and has_any_files(img_sub):
                        ann_sub.mkdir(parents=True, exist_ok=True)
                        display_img = str(img_sub).replace(str(work_data_dir) + os.sep, "")
                        display_ann = str(ann_sub).replace(str(work_data_dir) + os.sep, "")
                        image_folders.append((ds_type, lang, sub.name, str(img_sub), str(ann_sub), display_img, display_ann))

    # Deduplicate (in case something matches multiple patterns)
    seen = set()
    unique = []
    for item in image_folders:
        key = (item[0], item[3], item[4])
        if key in seen:
            continue
        seen.add(key)
        unique.append(item)
    return unique


# ---------------------------
# Main
# ---------------------------

def main():
    hr()
    print("🖌️  LABELME LAUNCHER (work_data) — Pick folders by number")
    hr()

    project_root = Path(__file__).parent.resolve()

    work_data_dir = project_root / "work_data"
    labelme_root = project_root / "labelme"

    if not work_data_dir.exists():
        print(f"❌ Error: work_data folder not found:\n   {work_data_dir}")
        sys.exit(1)

    # venv python inside ./labelme/venv
    if os.name == "nt":
        venv_python = labelme_root / "venv" / "Scripts" / "python.exe"
    else:
        venv_python = labelme_root / "venv" / "bin" / "python"

    if not venv_python.exists():
        print(f"❌ Error: LabelMe venv python not found at:\n   {venv_python}")
        print("   Make sure you created the venv inside the labelme folder.")
        sys.exit(1)

    # Build folders
    image_folders = build_image_folders_work_data(work_data_dir)
    if not image_folders:
        print("❌ Error: No image folders found inside work_data/")
        sys.exit(1)

    hr("-", 90)
    print(f"Found {len(image_folders)} image folders in work_data/:")
    for i, (ds_type, lang, kind, img_path, ann_path, display_img, display_ann) in enumerate(image_folders, 1):
        print(f"  {i:>2}. [{ds_type}/{lang}/{kind}] {display_img}  → annotations: {display_ann}")
    hr("-", 90)

    print("Choose folders to open:")
    print("  - One number:        5")
    print("  - Multiple:          1,3,5")
    print("  - Range:             2-6")
    print("  - Mixed:             1,3-5,8")
    print("  - All:               all")
    selection = input("\nYour choice: ").strip()

    try:
        indices = parse_selection(selection, len(image_folders))
    except ValueError as e:
        print(f"❌ Selection error: {e}")
        sys.exit(1)

    chosen_folders = [image_folders[i] for i in indices]
    print(f"\n✅ Will open {len(chosen_folders)} folder(s).")

    # Open each chosen folder in LabelMe
    for k, (ds_type, lang, kind, img_path, ann_path, display_img, display_ann) in enumerate(chosen_folders, 1):
        hr("=", 90)
        print(f"[{k}/{len(chosen_folders)}] Opening LabelMe")
        print(f"Split:       {ds_type}")
        print(f"Lang:        {lang}")
        print(f"Kind:        {kind}")
        print(f"Images:      {img_path}")
        print(f"Annotations: {ann_path}")
        hr("=", 90)

        cmd = [str(venv_python), "-m", "labelme", "--output", ann_path, "--nodata", img_path]

        try:
            subprocess.run(cmd, cwd=str(labelme_root), check=False)
        except KeyboardInterrupt:
            print("\n🛑 Stopped by user (Ctrl+C).")
            break

        if k < len(chosen_folders):
            cont = input("\nContinue to next selected folder? (y/n): ").strip().lower()
            if cont != "y":
                print("🛑 Stopped.")
                break

    hr()
    print("✅ Done.")
    hr()


if __name__ == "__main__":
    main()
