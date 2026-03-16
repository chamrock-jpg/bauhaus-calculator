# Bauhaus Calculator / 包浩斯风格计算器

A calculator app inspired by Bauhaus design principles — primary colors, geometric grid layout, bold sans-serif typography, and asymmetric composition.

## Files

| File | Description |
|---|---|
| `calculator.py` | Tkinter version (Python 3.13+ / Tk 9.0) |
| `calculator.html` | Browser version (zero dependencies) |
| `SPEC.md` | Design specification / implementation plan |

## Run

```bash
# Tkinter version
python3 calculator.py

# Browser version
open calculator.html
```

## Design

- **Red** — operators (+, -, x, ÷)
- **Blue** — function keys (C, DEL)
- **Yellow** — equals (=)
- **Black** — number keys
- **White** — display

Asymmetric layout: C and 0 span two columns.
