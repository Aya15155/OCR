Here is a **short, clean, copy-paste-ready README.md** version, without extra explanations, exactly matching your pipeline.

---

# OCR Data Project

This project prepares and annotates OCR data using **LabelMe**, with user-based dataset splits and pre-converted training annotations.

---

## Requirements

* onnxruntime
* imgviz
* PyQt5
* loguru
* natsort
* osam
* scikit-image

All dependencies are listed in `requirements.txt`.

---

## Installation

```bash
cd labelme
```

**Windows**

```bash
venv\Scripts\activate
```

**Linux / macOS**

```bash
source venv/bin/activate
```

```bash
pip install -r requirements.txt
```

---

## Usage (Recommended)

Run the annotation launcher:

```bash
python start_annotation.py
```

The script:

1. Lets you select a user
2. Detects all image folders (`train / valid / test`)
3. Supports `documents`, `handwritten`, and direct `images`
4. Opens LabelMe folder-by-folder
5. Saves annotations automatically to the correct folder

---

## Annotation Notes

* Original annotations were **not LabelMe format**
* Training annotations were converted to **LabelMe JSON**
* Validation and test sets start empty

| Split | Annotation Folder     |
| ----- | --------------------- |
| train | `annotation_labelme/` |
| valid | `annotation/`         |
| test  | `annotation/`         |

---

## Manual LabelMe (Optional)

```bash
python -m labelme "<path-to-images>"
```

Example:

```bash
python -m labelme "split/Aaya/test/ar/documents/images"
```

---

## Dataset Structure

```
split/<User>/
├── train/<lang>/images + annotation_labelme/
├── valid/<lang>/(documents|handwritten)/images + annotation/
└── test/<lang>/(documents|handwritten)/images + annotation/
```

---

## Dataset Summary

Each user has:

* ~1160 training images (pre-annotated)
* ~150 validation images
* ~310 test images

---

## Safety

* `original_data/` is never modified
* All processing is done in `work_data/`
* `split/` contains final annotation data only

---

If you want a **one-page annotator guide** or **troubleshooting section**, tell me and I’ll add it.
