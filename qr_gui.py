#!/usr/bin/env python3
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from PIL import Image, ImageTk
import qrcode
from qrcode.constants import ERROR_CORRECT_L, ERROR_CORRECT_M, ERROR_CORRECT_Q, ERROR_CORRECT_H
import io
import os

EC_MAP = {"L": ERROR_CORRECT_L, "M": ERROR_CORRECT_M,
          "Q": ERROR_CORRECT_Q, "H": ERROR_CORRECT_H}


class QRGUI(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("QR Code Generator")
        self.minsize(640, 480)

        self.var_text = tk.StringVar()
        self.var_scale = tk.IntVar(value=10)
        self.var_border = tk.IntVar(value=4)
        self.var_ec = tk.StringVar(value="M")
        self.var_fg = tk.StringVar(value="#000000")
        self.var_bg = tk.StringVar(value="#FFFFFF")
        self.var_logo = tk.StringVar(value="")
        self.current_img = None
        self.render_img = None

        self._build_ui()
        self._bind_events()
        self._update_preview()

    def _build_ui(self):
        frm = ttk.Frame(self, padding=8)
        frm.pack(fill="both", expand=True)

        # Inputs
        inputf = ttk.LabelFrame(frm, text="Content", padding=8)
        inputf.grid(row=0, column=0, sticky="nsew")
        self.txt = tk.Text(inputf, height=5, wrap="word")
        self.txt.pack(fill="both", expand=True)
        self.txt.insert("1.0", "Enter text here...")

        opts = ttk.LabelFrame(frm, text="Options", padding=8)
        opts.grid(row=1, column=0, sticky="nsew", pady=(8, 0))

        g = ttk.Frame(opts)
        g.pack(fill="x", expand=True)
        ttk.Label(g, text="Scale").grid(row=0, column=0, sticky="w")
        ttk.Spinbox(g, from_=1, to=50, textvariable=self.var_scale,
                    width=6).grid(row=0, column=1, padx=(4, 12))
        ttk.Label(g, text="Border").grid(row=0, column=2, sticky="w")
        ttk.Spinbox(g, from_=0, to=20, textvariable=self.var_border,
                    width=6).grid(row=0, column=3, padx=(4, 12))
        ttk.Label(g, text="Error Correction").grid(row=0, column=4, sticky="w")
        ttk.Combobox(g, values=list(EC_MAP.keys()), textvariable=self.var_ec,
                     state="readonly", width=4).grid(row=0, column=5, padx=(4, 12))

        g2 = ttk.Frame(opts)
        g2.pack(fill="x", expand=True, pady=(6, 0))
        ttk.Label(g2, text="FG").grid(row=0, column=0, sticky="w")
        self.ent_fg = ttk.Entry(g2, textvariable=self.var_fg, width=10)
        self.ent_fg.grid(row=0, column=1, padx=(4, 12))
        ttk.Label(g2, text="BG").grid(row=0, column=2, sticky="w")
        self.ent_bg = ttk.Entry(g2, textvariable=self.var_bg, width=10)
        self.ent_bg.grid(row=0, column=3, padx=(4, 12))
        ttk.Label(g2, text="Logo").grid(row=0, column=4, sticky="w")
        logo_row = ttk.Frame(g2)
        logo_row.grid(row=0, column=5, sticky="ew")
        self.ent_logo = ttk.Entry(
            logo_row, textvariable=self.var_logo, width=28)
        self.ent_logo.pack(side="left", fill="x", expand=True)
        ttk.Button(logo_row, text="Browse", command=self._pick_logo).pack(
            side="left", padx=(6, 0))

        btns = ttk.Frame(opts)
        btns.pack(fill="x", pady=(8, 0))
        ttk.Button(btns, text="Generate",
                   command=self._update_preview).pack(side="left")
        ttk.Button(btns, text="Save PNG...", command=self._save).pack(
            side="left", padx=6)
        ttk.Button(btns, text="Copy PNG",
                   command=self._copy_png).pack(side="left")

        # Preview
        prev = ttk.LabelFrame(frm, text="Preview", padding=8)
        prev.grid(row=0, column=1, rowspan=2, sticky="nsew", padx=(8, 0))
        self.canvas = tk.Canvas(
            prev, width=320, height=320, highlightthickness=0, bg="#F5F5F5")
        self.canvas.pack(fill="both", expand=True)

        frm.columnconfigure(0, weight=1)
        frm.columnconfigure(1, weight=1)
        frm.rowconfigure(0, weight=1)
        frm.rowconfigure(1, weight=0)

    def _bind_events(self):
        def debounced_update(_=None):
            self.after_cancel(getattr(self, "_update_job", None)) if hasattr(
                self, "_update_job") else None
            self._update_job = self.after(250, self._update_preview)
        self.txt.bind("<<Modified>>", self._on_modified)
        for w in (self.ent_fg, self.ent_bg):
            w.bind("<KeyRelease>", debounced_update)
        for v in (self.var_scale, self.var_border, self.var_ec):
            if isinstance(v, tk.Variable):
                v.trace_add("write", lambda *_: debounced_update())

    def _on_modified(self, _evt):
        self.txt.edit_modified(False)
        self.after(300, self._update_preview)

    def _pick_logo(self):
        path = filedialog.askopenfilename(title="Select a logo", filetypes=[(
            "Images", "*.png;*.jpg;*.jpeg;*.webp;*.bmp;*.gif"), ("All files", "*.*")])
        if path:
            self.var_logo.set(path)
            self._update_preview()

    def _generate_image(self):
        data = self.txt.get("1.0", "end-1c")
        if not data.strip():
            raise ValueError("Empty content")

        qr = qrcode.QRCode(
            version=None,
            error_correction=EC_MAP[self.var_ec.get()],
            box_size=max(1, int(self.var_scale.get())),
            border=max(0, int(self.var_border.get())),
        )
        qr.add_data(data)
        qr.make(fit=True)
        img = qr.make_image(fill_color=self.var_fg.get(),
                            back_color=self.var_bg.get()).convert("RGBA")

        logo_path = self.var_logo.get().strip()
        if logo_path and os.path.isfile(logo_path):
            try:
                mark = Image.open(logo_path).convert("RGBA")
                side = img.size[0] // 5
                mark.thumbnail((side, side))
                x = (img.size[0] - mark.size[0]) // 2
                y = (img.size[1] - mark.size[1]) // 2
                img.paste(mark, (x, y), mark)
            except Exception as e:
                messagebox.showwarning("Logo", f"Failed to place logo: {e}")
        return img

    def _update_preview(self):
        try:
            self.current_img = self._generate_image()
        except Exception as e:
            self.current_img = Image.new(
                "RGBA", (320, 320), (255, 230, 230, 255))
            draw = Image.new("RGBA", (1, 1))
        w = self.canvas.winfo_width() or 320
        h = self.canvas.winfo_height() or 320
        if self.current_img:
            ratio = min(w / self.current_img.width,
                        h / self.current_img.height)
            disp = self.current_img.resize((max(1, int(self.current_img.width * ratio)), max(
                1, int(self.current_img.height * ratio))), Image.NEAREST)
            self.render_img = ImageTk.PhotoImage(disp)
            self.canvas.delete("all")
            self.canvas.create_image(w//2, h//2, image=self.render_img)

    def _save(self):
        if not self.current_img:
            self._update_preview()
        f = filedialog.asksaveasfilename(defaultextension=".png", filetypes=[
                                         ("PNG", "*.png")], title="Save PNG")
        if f:
            try:
                self.current_img.save(f)
                messagebox.showinfo("Saved", f"Saved to {f}")
            except Exception as e:
                messagebox.showerror("Error", str(e))

    def _copy_png(self):
        try:
            img = self.current_img or self._generate_image()
            with io.BytesIO() as buf:
                img.save(buf, format="PNG")
                data = buf.getvalue()

            self.clipboard_clear()
            tk_img = ImageTk.PhotoImage(img)
            self.clipboard_append("")
            self.image = tk_img
            self.tk.call("clipboard", "clear")
            self.tk.call("clipboard", "append", "--type", "image/png", data)
            messagebox.showinfo(
                "Clipboard", "Attempted to copy PNG to clipboard. If it fails, use Save PNG.")
        except Exception as e:
            messagebox.showwarning("Clipboard", f"Copy failed: {e}")


if __name__ == "__main__":
    app = QRGUI()
    app.mainloop()
