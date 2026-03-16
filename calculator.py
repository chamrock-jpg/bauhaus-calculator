#!/usr/bin/env python3
"""Bauhaus-style Calculator — 包浩斯风格计算器"""

import tkinter as tk
import re

# === Bauhaus Color Palette ===
COLOR_BG = "#1a1a1a"
COLOR_DISPLAY_BG = "#FFFFFF"
COLOR_DISPLAY_FG = "#1a1a1a"
COLOR_NUM = "#2d2d2d"
COLOR_NUM_FG = "#FFFFFF"
COLOR_OP = "#D32F2F"
COLOR_OP_FG = "#FFFFFF"
COLOR_FUNC = "#1565C0"
COLOR_FUNC_FG = "#FFFFFF"
COLOR_EQ = "#F9A825"
COLOR_EQ_FG = "#1a1a1a"
COLOR_ACCENT_LINE = "#D32F2F"

FONT_DISPLAY = ("Helvetica", 36, "bold")
FONT_EXPR = ("Helvetica", 14)
FONT_BTN = ("Helvetica", 22, "bold")

SAFE_PATTERN = re.compile(r'^[\d\+\-\*\/\.\(\)\seE]+$')


def safe_eval(expr):
    """Evaluate a four-arithmetic expression using a recursive-descent parser.
    Only supports +, -, *, /, decimal numbers, and parentheses.
    Raises ValueError for invalid input, ZeroDivisionError for division by zero.
    """
    pos = [0]

    def peek():
        while pos[0] < len(expr) and expr[pos[0]] == ' ':
            pos[0] += 1
        return expr[pos[0]] if pos[0] < len(expr) else None

    def consume(ch=None):
        c = peek()
        if ch is not None and c != ch:
            raise ValueError(f"Expected '{ch}', got '{c}'")
        pos[0] += 1
        return c

    def parse_number():
        start = pos[0]
        if pos[0] < len(expr) and expr[pos[0]] in '+-':
            pos[0] += 1
        has_digit = False
        while pos[0] < len(expr) and expr[pos[0]].isdigit():
            pos[0] += 1
            has_digit = True
        if pos[0] < len(expr) and expr[pos[0]] == '.':
            pos[0] += 1
            while pos[0] < len(expr) and expr[pos[0]].isdigit():
                pos[0] += 1
                has_digit = True
        if pos[0] < len(expr) and expr[pos[0]] in 'eE':
            pos[0] += 1
            if pos[0] < len(expr) and expr[pos[0]] in '+-':
                pos[0] += 1
            while pos[0] < len(expr) and expr[pos[0]].isdigit():
                pos[0] += 1
        if not has_digit:
            raise ValueError(f"Invalid number at position {start}")
        return float(expr[start:pos[0]])

    def parse_atom():
        c = peek()
        if c == '(':
            consume('(')
            val = parse_expr()
            consume(')')
            return val
        return parse_number()

    def parse_unary():
        c = peek()
        if c == '-':
            consume('-')
            return -parse_unary()
        if c == '+':
            consume('+')
            return parse_unary()
        return parse_atom()

    def parse_term():
        val = parse_unary()
        while True:
            c = peek()
            if c == '*':
                consume('*')
                val *= parse_unary()
            elif c == '/':
                consume('/')
                divisor = parse_unary()
                if divisor == 0:
                    raise ZeroDivisionError("division by zero")
                val /= divisor
            else:
                break
        return val

    def parse_expr():
        val = parse_term()
        while True:
            c = peek()
            if c == '+':
                consume('+')
                val += parse_term()
            elif c == '-':
                consume('-')
                val -= parse_term()
            else:
                break
        return val

    result = parse_expr()
    if peek() is not None:
        raise ValueError(f"Unexpected character: {peek()}")
    return result


def format_result(result):
    """Format numeric result for display. Returns (display_str, internal_str).
    display_str: shown to user (may use scientific notation).
    internal_str: stored for continued calculation (always parseable).
    """
    if isinstance(result, float) and result == int(result) and abs(result) < 1e15:
        result = int(result)

    if isinstance(result, int):
        s = str(result)
        if len(s) > 16:
            return f"{result:.8e}", str(result)
        return s, s

    result = round(result, 10)
    s = str(result)
    if len(s) > 16:
        display = f"{result:.8e}"
        return display, repr(result)
    return s, s


class BauhausCalculator:
    def __init__(self, root):
        self.root = root
        self.root.title("BAUHAUS CALC")
        self.root.configure(bg=COLOR_BG)
        self.root.resizable(False, False)

        self.expression = ""
        self.display_text = tk.StringVar(value="0")
        self.expr_text = tk.StringVar(value="")

        self._build_ui()
        self._bind_keys()

    def _build_ui(self):
        pad = 3
        btn_w = 90
        btn_h = 72
        total_w = btn_w * 4 + pad * 5
        display_h = 110

        main = tk.Frame(self.root, bg=COLOR_BG, padx=pad, pady=pad)
        main.pack()

        # --- Display area ---
        display_frame = tk.Frame(main, bg=COLOR_DISPLAY_BG, height=display_h,
                                 width=total_w - pad * 2)
        display_frame.grid(row=0, column=0, columnspan=4, sticky="nsew",
                           padx=pad, pady=(pad, 0))
        display_frame.grid_propagate(False)

        expr_label = tk.Label(display_frame, textvariable=self.expr_text,
                              font=FONT_EXPR, bg=COLOR_DISPLAY_BG,
                              fg="#888888", anchor="e")
        expr_label.pack(fill="x", padx=12, pady=(10, 0))

        result_label = tk.Label(display_frame, textvariable=self.display_text,
                                font=FONT_DISPLAY, bg=COLOR_DISPLAY_BG,
                                fg=COLOR_DISPLAY_FG, anchor="e")
        result_label.pack(fill="x", padx=12, pady=(0, 8))

        # --- Red accent line ---
        accent = tk.Frame(main, bg=COLOR_ACCENT_LINE, height=4)
        accent.grid(row=1, column=0, columnspan=4, sticky="ew",
                    padx=pad, pady=(0, pad))

        # --- Button layout ---
        buttons = [
            ("C",   2, 0, 2, COLOR_FUNC, COLOR_FUNC_FG),
            ("DEL", 2, 2, 1, COLOR_FUNC, COLOR_FUNC_FG),
            ("\u00f7", 2, 3, 1, COLOR_OP, COLOR_OP_FG),
            ("7", 3, 0, 1, COLOR_NUM, COLOR_NUM_FG),
            ("8", 3, 1, 1, COLOR_NUM, COLOR_NUM_FG),
            ("9", 3, 2, 1, COLOR_NUM, COLOR_NUM_FG),
            ("\u00d7", 3, 3, 1, COLOR_OP, COLOR_OP_FG),
            ("4", 4, 0, 1, COLOR_NUM, COLOR_NUM_FG),
            ("5", 4, 1, 1, COLOR_NUM, COLOR_NUM_FG),
            ("6", 4, 2, 1, COLOR_NUM, COLOR_NUM_FG),
            ("\u2212", 4, 3, 1, COLOR_OP, COLOR_OP_FG),
            ("1", 5, 0, 1, COLOR_NUM, COLOR_NUM_FG),
            ("2", 5, 1, 1, COLOR_NUM, COLOR_NUM_FG),
            ("3", 5, 2, 1, COLOR_NUM, COLOR_NUM_FG),
            ("+", 5, 3, 1, COLOR_OP, COLOR_OP_FG),
            ("0", 6, 0, 2, COLOR_NUM, COLOR_NUM_FG),
            (".", 6, 2, 1, COLOR_NUM, COLOR_NUM_FG),
            ("=", 6, 3, 1, COLOR_EQ, COLOR_EQ_FG),
        ]

        for text, row, col, colspan, bg, fg in buttons:
            w = btn_w * colspan + pad * (colspan - 1)
            self._make_button(main, text, row, col, colspan, w, btn_h,
                              bg, fg, pad)

    def _make_button(self, parent, text, row, col, colspan, w, h, bg, fg, pad):
        frame = tk.Frame(parent, bg=bg, width=w, height=h)
        frame.grid(row=row, column=col, columnspan=colspan, sticky="nsew",
                   padx=pad, pady=pad)
        frame.grid_propagate(False)

        label = tk.Label(frame, text=text, font=FONT_BTN, bg=bg, fg=fg,
                         cursor="hand2")
        label.place(relx=0.5, rely=0.5, anchor="center")

        for widget in (frame, label):
            widget.bind("<Button-1>", lambda e, t=text: self._on_click(t))
            widget.bind("<Enter>", lambda e, f=frame, l=label, b=bg:
                        self._hover_in(f, l, b))
            widget.bind("<Leave>", lambda e, f=frame, l=label, b=bg:
                        self._hover_out(f, l, b))

    def _hover_in(self, frame, label, base_bg):
        r, g, b = frame.winfo_rgb(base_bg)
        r = min(r // 256 + 30, 255)
        g = min(g // 256 + 30, 255)
        b = min(b // 256 + 30, 255)
        hover = f"#{r:02x}{g:02x}{b:02x}"
        frame.configure(bg=hover)
        label.configure(bg=hover)

    def _hover_out(self, frame, label, base_bg):
        frame.configure(bg=base_bg)
        label.configure(bg=base_bg)

    def _bind_keys(self):
        self.root.bind("<Key>", self._on_key)

    def _on_key(self, event):
        key = event.keysym
        char = event.char

        if char in "0123456789":
            self._on_click(char)
        elif char == "+":
            self._on_click("+")
        elif char == "-":
            self._on_click("\u2212")
        elif char == "*":
            self._on_click("\u00d7")
        elif char == "/":
            self._on_click("\u00f7")
        elif char == ".":
            self._on_click(".")
        elif key in ("Return", "KP_Enter", "equal"):
            self._on_click("=")
        elif key == "Escape":
            self._on_click("C")
        elif key == "BackSpace":
            self._on_click("DEL")

    def _on_click(self, text):
        if text == "C":
            self.expression = ""
            self.display_text.set("0")
            self.expr_text.set("")
            return

        if text == "DEL":
            self.expression = self.expression[:-1]
            self._update_display()
            return

        if text == "=":
            self._evaluate()
            return

        ops = {"\u00f7", "\u00d7", "\u2212", "+"}
        op_map = {"\u00f7": "/", "\u00d7": "*", "\u2212": "-", "+": "+"}

        if text in ops:
            mapped = op_map[text]
            if not self.expression:
                if text == "\u2212":
                    self.expression = "-"
                    self._update_display()
                return
            last = self.expression[-1]
            # Fix #3: Allow negative after * or /  (e.g. 5*-2)
            if mapped == "-" and last in "*/":
                self.expression += "-"
                self._update_display()
                return
            # Replace trailing operator
            if last in "+-":
                self.expression = self.expression[:-1]
            elif last in "*/":
                self.expression = self.expression[:-1]
            self.expression += mapped
            self._update_display()
            return

        # Fix #2: Auto-prepend 0 for bare dot
        if text == ".":
            parts = re.split(r'(?<=[+\-*/])', self.expression)
            current = parts[-1] if parts else ""
            if "." in current:
                return
            if not current or current in "+-":
                self.expression += "0"

        self.expression += text
        self._update_display()

    def _update_display(self):
        if not self.expression:
            self.display_text.set("0")
            self.expr_text.set("")
            return

        display = self.expression
        display = display.replace("/", "\u00f7").replace("*", "\u00d7")
        # Only replace minus that isn't part of scientific notation
        display = re.sub(r'(?<![eE])-', '\u2212', display)

        if len(display) > 16:
            display = display[-16:]

        self.display_text.set(display)
        self.expr_text.set("")

    def _evaluate(self):
        if not self.expression:
            return

        expr = self.expression
        display_expr = expr.replace("/", "\u00f7").replace("*", "\u00d7")
        display_expr = re.sub(r'(?<![eE])-', '\u2212', display_expr)

        # Fix #1 & #4: Use safe recursive-descent parser instead of eval()
        if not SAFE_PATTERN.match(expr):
            self.display_text.set("Error")
            self.expr_text.set(display_expr)
            self.expression = ""
            return

        try:
            result = safe_eval(expr)
        except ZeroDivisionError:
            self.display_text.set("Error")
            self.expr_text.set(display_expr + " =")
            self.expression = ""
            return
        except Exception:
            self.display_text.set("Error")
            self.expr_text.set(display_expr)
            self.expression = ""
            return

        # Fix #1: Separate display string from internal value
        display_str, internal_str = format_result(result)

        self.expr_text.set(display_expr + " =")
        self.display_text.set(display_str)
        self.expression = internal_str


def main():
    root = tk.Tk()
    root.configure(bg=COLOR_BG)

    root.update_idletasks()
    w, h = 390, 580
    root.geometry(f"{w}x{h}")
    sx = (root.winfo_screenwidth() - w) // 2
    sy = (root.winfo_screenheight() - h) // 2
    root.geometry(f"+{sx}+{sy}")

    BauhausCalculator(root)
    root.mainloop()


if __name__ == "__main__":
    main()
