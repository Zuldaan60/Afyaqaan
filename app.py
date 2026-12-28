"""Afyaqaan: turjumaan offline ah."""
import queue
import threading
import tkinter as tk
from tkinter import ttk

from engine import LANGS, Translator, base_dir, load_glossary

BG, CARD, INK, BLUE = "#EAF2FB", "#FFFFFF", "#132A45", "#1C6DD0"
FONT = ("Segoe UI", 13)


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Afyaqaan")
        self.geometry("920x560")
        self.minsize(680, 440)
        self.configure(bg=BG, padx=20, pady=16)
        icon = base_dir() / "icon.ico"
        if self.tk.call("tk", "windowingsystem") == "win32" and icon.exists():
            self.iconbitmap(default=str(icon))
        self.translator = None
        self.jobs = queue.Queue()

        ttk.Style(self).theme_use("clam")
        top = tk.Frame(self, bg=BG)
        top.pack(fill="x")
        self.src = self._combo(top, "Ingiriis")
        self._button(top, "⇄", self.swap).pack(side="left", padx=10)
        self.tgt = self._combo(top, "Soomaali")

        bottom = tk.Frame(self, bg=BG)
        bottom.pack(side="bottom", fill="x")
        self.go = self._button(bottom, "Turjun", self.translate, primary=True)
        self.go.pack(side="left")
        self._button(bottom, "Koobiyee", self.copy).pack(side="left", padx=8)
        self._button(bottom, "Tirtir", self.clear).pack(side="left")
        self.status = tk.Label(bottom, text="Model-ka waa la furayaa…", bg=BG, fg=INK)
        self.status.pack(side="right")

        panes = tk.Frame(self, bg=BG)
        panes.pack(fill="both", expand=True, pady=14)
        panes.columnconfigure((0, 1), weight=1, uniform="p")
        panes.rowconfigure(0, weight=1)
        self.input = self._text(panes, 0)
        self.output = self._text(panes, 1)
        self.input.bind("<KeyRelease>", lambda e: self._align(self.input, self.src.get()))
        self.bind("<Control-Return>", lambda e: self.translate())

        self.go.config(state="disabled")
        threading.Thread(target=self._load, daemon=True).start()
        self.after(100, self._poll)

    def _combo(self, parent, value):
        box = ttk.Combobox(parent, values=list(LANGS), state="readonly", width=14, font=FONT)
        box.set(value)
        box.pack(side="left")
        return box

    def _button(self, parent, label, command, primary=False):
        return tk.Button(parent, text=label, command=command, font=FONT, relief="flat",
                         bg=BLUE if primary else CARD, fg=CARD if primary else INK,
                         padx=18, pady=4, cursor="hand2")

    def _text(self, parent, column):
        box = tk.Text(parent, wrap="word", font=("Segoe UI", 15), bg=CARD, fg=INK,
                      relief="flat", padx=12, pady=10, undo=True, width=1, height=1)
        box.grid(row=0, column=column, sticky="nsew", padx=(0, 8) if column == 0 else (8, 0))
        box.tag_configure("rtl", justify="right")
        box.tag_configure("ltr", justify="left")
        return box

    def _align(self, box, lang):
        box.tag_remove("rtl", "1.0", "end")
        box.tag_remove("ltr", "1.0", "end")
        box.tag_add("rtl" if lang == "Carabi" else "ltr", "1.0", "end")

    def _set(self, box, text, lang):
        box.delete("1.0", "end")
        box.insert("1.0", text)
        self._align(box, lang)

    def _load(self):
        try:
            glossary = load_glossary(base_dir() / "glossary.csv")
            self.jobs.put(("ready", Translator(glossary=glossary)))
        except Exception as error:
            self.jobs.put(("error", error))

    def _work(self, text, src, tgt):
        try:
            self.jobs.put(("done", (self.translator.translate(text, src, tgt), tgt)))
        except Exception as error:
            self.jobs.put(("error", error))

    def _poll(self):
        while not self.jobs.empty():
            kind, value = self.jobs.get()
            if kind == "ready":
                self.translator = value
                self.status.config(text="Diyaar (offline)")
            elif kind == "done":
                self._set(self.output, *value)
                self.status.config(text="Waa la turjumay")
            else:
                self.status.config(text=f"Khalad: {value}")
            if self.translator:
                self.go.config(state="normal")
        self.after(100, self._poll)

    def translate(self):
        text = self.input.get("1.0", "end").strip()
        if not self.translator or str(self.go["state"]) == "disabled":
            return
        if not text:
            self.status.config(text="Marka hore qoraal geli")
            return
        self.go.config(state="disabled")
        self.status.config(text="Waa la turjumayaa…")
        threading.Thread(target=self._work, daemon=True,
                         args=(text, self.src.get(), self.tgt.get())).start()

    def swap(self):
        src, tgt = self.src.get(), self.tgt.get()
        text = self.output.get("1.0", "end").strip()
        self.src.set(tgt)
        self.tgt.set(src)
        if text:
            self._set(self.input, text, tgt)
            self._set(self.output, "", src)

    def copy(self):
        self.clipboard_clear()
        self.clipboard_append(self.output.get("1.0", "end").strip())
        self.status.config(text="Waa la koobiyeeyay")

    def clear(self):
        self.input.delete("1.0", "end")
        self.output.delete("1.0", "end")


if __name__ == "__main__":
    App().mainloop()
