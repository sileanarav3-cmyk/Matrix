"""Aplikasi Analisis Nilai Matriks / Array (CLI) - versi Android (Kivy).
Konsep: array 2 dimensi, percabangan, perulangan, validasi input."""
import math

from kivy.app import App
from kivy.clock import Clock
from kivy.core.text import LabelBase
from kivy.resources import resource_find
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput

MONO = resource_find("data/fonts/RobotoMono-Regular.ttf")
if MONO:
    LabelBase.register(name="Mono", fn_regular=MONO)
FONT = "Mono" if MONO else "Roboto"

MIN_UKURAN, MAX_UKURAN = 1, 5


def fmt(x):
    """Bilangan bulat tampil tanpa desimal, selain itu 2 desimal."""
    return str(int(x)) if float(x).is_integer() else f"{x:.2f}"


def parse_angka(teks):
    """Ubah teks jadi angka; kembalikan None bila tidak valid."""
    try:
        v = float(teks.replace(",", "."))
    except ValueError:
        return None
    return v if math.isfinite(v) else None


class Analisis:
    """Logika program (state machine), terpisah dari tampilan."""

    def __init__(self, tulis):
        self.tulis = tulis
        self.mulai()

    # ---------- input matriks ----------
    def mulai(self):
        self.matriks = []            # array 2 dimensi
        self.baris = self.kolom = 0
        self.i = self.j = 0
        self.state = "BARIS"
        self.tulis("\n=== APLIKASI ANALISIS NILAI MATRIK / ARRAY (CLI) ===\n"
                   f"Masukkan jumlah baris ({MIN_UKURAN}-{MAX_UKURAN}): ")

    def minta_elemen(self):
        self.tulis(f"Input elemen [{self.i}][{self.j}]: ")

    # ---------- hitungan ----------
    def semua(self):
        hasil = []
        for baris in self.matriks:        # perulangan
            for v in baris:
                hasil.append(v)
        return hasil

    def tampil_matriks(self):
        data = [[fmt(v) for v in b] for b in self.matriks]
        lebar = max(len(c) for b in data for c in b)
        s = "Matriks:\n"
        for b in data:
            s += "[ " + " ".join(c.rjust(lebar) for c in b) + " ]\n"
        return s

    def ringkasan(self):
        d = self.semua()
        total = sum(d)
        return (f"Total = {fmt(total)} | Rata-rata = {total / len(d):.2f} | "
                f"Nilai Maksimum = {fmt(max(d))} | Nilai Minimum = {fmt(min(d))}\n")

    def per_baris_kolom(self):
        s = ""
        for i, b in enumerate(self.matriks):
            s += f"Jumlah baris {i}: {fmt(sum(b))}\n"
        for j in range(self.kolom):
            s += f"Jumlah kolom {j}: {fmt(sum(b[j] for b in self.matriks))}\n"
        return s

    def transpose(self):
        t = [[self.matriks[i][j] for i in range(self.baris)]
             for j in range(self.kolom)]
        data = [[fmt(v) for v in b] for b in t]
        lebar = max(len(c) for b in data for c in b)
        s = "Transpose:\n"
        for b in data:
            s += "[ " + " ".join(c.rjust(lebar) for c in b) + " ]\n"
        return s

    def menu(self):
        self.state = "MENU"
        self.tulis("\n--- MENU ---\n"
                   "1. Tampilkan Matriks\n"
                   "2. Total, Rata-rata, Maks & Min\n"
                   "3. Jumlah per Baris & Kolom\n"
                   "4. Transpose Matriks\n"
                   "5. Input Matriks Baru\n"
                   "6. Keluar\n"
                   "Pilih menu [1-6]: ")

    # ---------- proses input ----------
    def proses(self, teks):
        teks = teks.strip()
        self.tulis(teks + "\n")
        st = self.state

        if st in ("BARIS", "KOLOM"):
            nama = "baris" if st == "BARIS" else "kolom"
            if not teks.isdigit() or not (MIN_UKURAN <= int(teks) <= MAX_UKURAN):
                self.tulis(f"Input tidak valid! Jumlah {nama} harus bilangan "
                           f"bulat {MIN_UKURAN}-{MAX_UKURAN}.\n"
                           f"Masukkan jumlah {nama} ({MIN_UKURAN}-{MAX_UKURAN}): ")
                return
            if st == "BARIS":
                self.baris = int(teks)
                self.state = "KOLOM"
                self.tulis(f"Masukkan jumlah kolom ({MIN_UKURAN}-{MAX_UKURAN}): ")
            else:
                self.kolom = int(teks)
                self.matriks = [[0] * self.kolom for _ in range(self.baris)]
                self.i = self.j = 0
                self.state = "ELEMEN"
                self.minta_elemen()

        elif st == "ELEMEN":
            v = parse_angka(teks)
            if v is None:
                self.tulis("Input tidak valid! Masukkan angka (contoh: 10 atau 2.5).\n")
                self.minta_elemen()
                return
            self.matriks[self.i][self.j] = v
            self.j += 1
            if self.j == self.kolom:
                self.j = 0
                self.i += 1
            if self.i == self.baris:
                self.tulis("\n" + self.tampil_matriks() + self.ringkasan())
                self.menu()
            else:
                self.minta_elemen()

        elif st == "MENU":                                   # percabangan
            if teks == "1":
                self.tulis(self.tampil_matriks())
                self.menu()
            elif teks == "2":
                self.tulis(self.ringkasan())
                self.menu()
            elif teks == "3":
                self.tulis(self.per_baris_kolom())
                self.menu()
            elif teks == "4":
                self.tulis(self.transpose())
                self.menu()
            elif teks == "5":
                self.mulai()
            elif teks == "6":
                self.tulis("Terima kasih. Program selesai.\n")
                App.get_running_app().stop()
            else:
                self.tulis("Pilihan tidak valid! Masukkan angka 1-6.\n")
                self.menu()


class MatriksApp(App):
    title = "Analisis Matriks"

    def build(self):
        root = BoxLayout(orientation="vertical", padding=6, spacing=6)
        self.scroll = ScrollView(bar_width=6)
        self.out = Label(text="", font_name=FONT, font_size="14sp",
                         size_hint_y=None, halign="left", valign="top",
                         color=(0.2, 1, 0.4, 1))
        self.out.bind(width=lambda w, v: setattr(w, "text_size", (v, None)),
                      texture_size=lambda w, v: setattr(w, "height", v[1]))
        self.scroll.add_widget(self.out)
        root.add_widget(self.scroll)

        bar = BoxLayout(size_hint_y=None, height="48dp", spacing=6)
        self.inp = TextInput(multiline=False, font_name=FONT, font_size="16sp",
                             write_tab=False)
        self.inp.bind(on_text_validate=self.kirim)
        btn = Button(text="Enter", size_hint_x=0.25)
        btn.bind(on_release=self.kirim)
        bar.add_widget(self.inp)
        bar.add_widget(btn)
        root.add_widget(bar)

        self.logika = Analisis(self.tulis)
        Clock.schedule_once(lambda dt: setattr(self.inp, "focus", True), 0.3)
        return root

    def tulis(self, s):
        self.out.text += s
        Clock.schedule_once(lambda dt: setattr(self.scroll, "scroll_y", 0), 0.05)

    def kirim(self, *_):
        teks, self.inp.text = self.inp.text, ""
        self.logika.proses(teks)
        Clock.schedule_once(lambda dt: setattr(self.inp, "focus", True), 0.1)


if __name__ == "__main__":
    MatriksApp().run()
