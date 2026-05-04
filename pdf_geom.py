import fitz
import json
import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk


class PDFGeomViewer:

    def __init__(self, root):
        self.root = root
        self.root.title("PDF ↔ JSON Viewer (occurrences)")

        self.doc = None
        self.output_json = None
        self.scale = 2.0
        self.current_doc_type = "courrier"

        # navigation occurrences
        self.current_param = None
        self.current_coords = []
        self.current_index = 0

        # ---------------- Layout ----------------
        left = tk.Frame(root, width=300)
        left.pack(side="left", fill="y")

        center = tk.Frame(root)
        center.pack(side="left", fill="both", expand=True)

        right = tk.Frame(root, width=350)
        right.pack(side="right", fill="y")

        # ---------------- Buttons ----------------
        tk.Button(left, text="Load PDF", command=self.load_pdf).pack(fill="x")
        tk.Button(left, text="Load output JSON", command=self.load_output_json).pack(fill="x")

        # ---------------- Listbox ----------------
        self.listbox = tk.Listbox(left)
        self.listbox.pack(fill="both", expand=True)
        self.listbox.bind("<<ListboxSelect>>", self.on_select_param)

        # ---------------- Navigation buttons ----------------
        nav = tk.Frame(center)
        nav.pack(side="top", fill="x")

        self.prev_btn = tk.Button(nav, text="◀ Précédent", command=self.prev_occurrence)
        self.prev_btn.pack(side="left")

        self.next_btn = tk.Button(nav, text="▶ Suivant", command=self.next_occurrence)
        self.next_btn.pack(side="left")

        self.counter_label = tk.Label(nav, text="")
        self.counter_label.pack(side="left", padx=10)

        # ---------------- Canvas ----------------
        self.canvas = tk.Canvas(center, bg="gray")
        self.v_scroll = tk.Scrollbar(center, orient="vertical", command=self.canvas.yview)
        self.h_scroll = tk.Scrollbar(center, orient="horizontal", command=self.canvas.xview)

        self.canvas.configure(
            yscrollcommand=self.v_scroll.set,
            xscrollcommand=self.h_scroll.set
        )

        self.canvas.pack(side="left", fill="both", expand=True)
        self.v_scroll.pack(side="right", fill="y")
        self.h_scroll.pack(side="bottom", fill="x")

        # ---------------- Details ----------------
        self.details = tk.Text(right, wrap="word")
        self.details.pack(fill="both", expand=True)

    # =====================================================
    def load_pdf(self):
        path = filedialog.askopenfilename(filetypes=[("PDF", "*.pdf")])
        if path:
            self.doc = fitz.open(path)
            self.show_page(0)

    def load_output_json(self):
        path = filedialog.askopenfilename(filetypes=[("JSON", "*.json")])
        if not path:
            return

        with open(path, "r", encoding="utf-8") as f:
            self.output_json = json.load(f)

        infos = self.output_json["documents"][self.current_doc_type]["informations"]

        self.listbox.delete(0, tk.END)
        for key, param in infos.items():
            if param["presence"]:
                self.listbox.insert(tk.END, key)

        messagebox.showinfo("OK", "JSON chargé")

    # =====================================================
    def show_page(self, index):
        page = self.doc[index]
        pix = page.get_pixmap(matrix=fitz.Matrix(self.scale, self.scale))
        img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
        self.tk_img = ImageTk.PhotoImage(img)

        self.canvas.delete("all")
        self.canvas.create_image(0, 0, anchor="nw", image=self.tk_img)
        self.canvas.config(scrollregion=(0, 0, pix.width, pix.height))

    # =====================================================
    def highlight_current(self):
        if not self.current_coords:
            return

        coord = self.current_coords[self.current_index]

        self.show_page(coord["page"] - 1)

        self.canvas.create_rectangle(
            coord["x0"] * self.scale,
            coord["y0"] * self.scale,
            coord["x1"] * self.scale,
            coord["y1"] * self.scale,
            outline="red",
            width=3
        )

        self.counter_label.config(
            text=f"Occurrence {self.current_index + 1} / {len(self.current_coords)}"
        )

    # =====================================================
    def on_select_param(self, _):
        if not self.listbox.curselection():
            return

        name = self.listbox.get(self.listbox.curselection())
        param = self.output_json["documents"][self.current_doc_type]["informations"][name]

        self.details.delete("1.0", tk.END)
        self.details.insert(tk.END, json.dumps(param, indent=2, ensure_ascii=False))

        self.current_param = name
        self.current_coords = param.get("coordonnees", {}).get(self.current_doc_type, [])
        self.current_index = 0

        self.highlight_current()

    # =====================================================
    def next_occurrence(self):
        if not self.current_coords:
            return
        self.current_index = (self.current_index + 1) % len(self.current_coords)
        self.highlight_current()

    def prev_occurrence(self):
        if not self.current_coords:
            return
        self.current_index = (self.current_index - 1) % len(self.current_coords)
        self.highlight_current()


# =========================================================
if __name__ == "__main__":
    root = tk.Tk()
    app = PDFGeomViewer(root)
    root.mainloop()
