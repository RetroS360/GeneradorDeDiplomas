"""
app_diplomas.py
Versión inicial (v1.0) - Generador automático de diplomas (Interfaz Tkinter + ReportLab)

Cómo usar:
1) python app_diplomas.py
2) En la ventana: (opcional) Cargar plantilla (imagen PNG/JPG).
3) Rellenar Nombre, Evento, Fecha y Carrera (opcional).
4) Presionar 'Generar Diploma' -> se creará output/Diploma_<Nombre>.pdf
"""

import os
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import ImageReader
from PIL import Image

# Carpeta de salida
OUTPUT_DIR = "output"
os.makedirs(OUTPUT_DIR, exist_ok=True)

class DiplomaApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Generador Automático de Diplomas - v1.0")
        self.geometry("640x420")
        self.resizable(False, False)

        self.template_path = None  # ruta a imagen de plantilla si el usuario la carga

        self._build_ui()

    def _build_ui(self):
        pad = 12
        header = ttk.Label(self, text="Generador Automático de Diplomas", font=("Segoe UI", 16, "bold"))
        header.pack(pady=(10, 6))

        frame = ttk.Frame(self, padding=pad)
        frame.pack(fill="both", expand=True)

        # Nombre
        ttk.Label(frame, text="Nombre completo:").grid(row=0, column=0, sticky="w")
        self.entry_nombre = ttk.Entry(frame, width=50)
        self.entry_nombre.grid(row=0, column=1, pady=6, sticky="w")

        # Evento / Título
        ttk.Label(frame, text="Evento / Título de la conferencia:").grid(row=1, column=0, sticky="w")
        self.entry_evento = ttk.Entry(frame, width=50)
        self.entry_evento.grid(row=1, column=1, pady=6, sticky="w")

        # Fecha
        ttk.Label(frame, text="Fecha (ej: 12/10/2025):").grid(row=2, column=0, sticky="w")
        self.entry_fecha = ttk.Entry(frame, width=50)
        self.entry_fecha.grid(row=2, column=1, pady=6, sticky="w")

        # Carrera (opcional)
        ttk.Label(frame, text="Carrera / Departamento (opcional):").grid(row=3, column=0, sticky="w")
        self.entry_carrera = ttk.Entry(frame, width=50)
        self.entry_carrera.grid(row=3, column=1, pady=6, sticky="w")

        # Template load
        self.template_label = ttk.Label(frame, text="Plantilla: (ninguna cargada)")
        self.template_label.grid(row=4, column=0, columnspan=2, sticky="w", pady=(10, 0))

        btn_frame = ttk.Frame(frame)
        btn_frame.grid(row=5, column=0, columnspan=2, pady=(6,0))

        btn_load = ttk.Button(btn_frame, text="Cargar plantilla (PNG/JPG)  ", command=self.load_template)
        btn_load.grid(row=0, column=0, padx=6)

        btn_generate = ttk.Button(btn_frame, text="Generar Diploma", command=self.generate_diploma)
        btn_generate.grid(row=0, column=1, padx=6)

        btn_example = ttk.Button(btn_frame, text="Generar ejemplo (demo)", command=self.generate_demo)
        btn_example.grid(row=0, column=2, padx=6)

        # Info / footer
        footer = ttk.Label(self, text="Plantilla opcional. Si no hay plantilla, se genera un diseño básico.", font=("Segoe UI", 9))
        footer.pack(side="bottom", pady=10)

    def load_template(self):
        path = filedialog.askopenfilename(title="Seleccionar plantilla (PNG o JPG)",
                                          filetypes=[("Images", "*.png *.jpg *.jpeg"), ("All files", "*.*")])
        if path:
            try:
                # verificar que Pillow pueda abrirla
                Image.open(path)
                self.template_path = path
                name = os.path.basename(path)
                self.template_label.config(text=f"Plantilla: {name}")
                messagebox.showinfo("Plantilla cargada", f"Plantilla cargada: {name}")
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo cargar la plantilla: {e}")

    def sanitize_filename(self, name):
        # crear nombre de archivo seguro
        valid = "".join(c for c in name if c.isalnum() or c in (" ", "_", "-")).rstrip()
        valid = valid.replace(" ", "_")
        return valid if valid else "SinNombre"

    def generate_diploma(self):
        nombre = self.entry_nombre.get().strip()
        evento = self.entry_evento.get().strip()
        fecha = self.entry_fecha.get().strip()
        carrera = self.entry_carrera.get().strip()

        if not nombre:
            messagebox.showwarning("Faltan datos", "Por favor escribe al menos el nombre completo.")
            return

        filename = f"Diploma_{self.sanitize_filename(nombre)}.pdf"
        out_path = os.path.join(OUTPUT_DIR, filename)

        try:
            self._create_pdf(out_path, nombre, evento, fecha, carrera, self.template_path)
            messagebox.showinfo("Listo", f"Diploma generado:\n{out_path}")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo generar el diploma:\n{e}")

    def generate_demo(self):
        # genera un diploma de ejemplo con valores predefinidos
        self.entry_nombre.delete(0, tk.END); self.entry_nombre.insert(0, "Dr. Juan Pérez")
        self.entry_evento.delete(0, tk.END); self.entry_evento.insert(0, "Ponencia: Innovación")
        self.entry_fecha.delete(0, tk.END); self.entry_fecha.insert(0, "12/10/2025")
        self.entry_carrera.delete(0, tk.END); self.entry_carrera.insert(0, "Ingeniería en Sistemas")
        self.generate_diploma()

    def _create_pdf(self, out_path, nombre, evento, fecha, carrera, template_path=None):
        # Página A4 en puntos (ReportLab): 595 x 842
        c = canvas.Canvas(out_path, pagesize=A4)
        width, height = A4

        # Si hay plantilla (imagen), dibujarla como fondo escalada a A4
        if template_path:
            try:
                img = Image.open(template_path)
                # Escalar manteniendo proporciones para llenar la página (centrado)
                img_w, img_h = img.size
                ratio = min(width / img_w, height / img_h)
                new_w = img_w * ratio
                new_h = img_h * ratio
                x = (width - new_w) / 2
                y = (height - new_h) / 2
                c.drawImage(ImageReader(img), x, y, new_w, new_h)
            except Exception as e:
                print("Error al dibujar plantilla:", e)

        # Coordenadas: ReportLab usa origen (0,0) en esquina inferior izquierda
        # Escribimos el texto en posiciones razonables (ajusta si pones plantilla real)
        # Nombre grande, centrado
        c.setFont("Helvetica-Bold", 30)
        c.drawCentredString(width / 2, height * 0.55, nombre)

        # Texto de reconocimiento
        c.setFont("Helvetica", 14)
        if evento:
            c.drawCentredString(width / 2, height * 0.48, evento)
        if carrera:
            c.setFont("Helvetica-Oblique", 12)
            c.drawCentredString(width / 2, height * 0.42, f"Carrera / Departamento: {carrera}")

        # Fecha y firma (colocar abajo)
        c.setFont("Helvetica", 12)
        c.drawString(width * 0.12, height * 0.18, f"Fecha: {fecha if fecha else '----/--/----'}")

        # Línea de firma (simulada)
        c.line(width * 0.6, height * 0.22, width * 0.9, height * 0.22)
        c.setFont("Helvetica", 10)
        c.drawString(width * 0.6, height * 0.18, "Firma del Coordinador")

        c.showPage()
        c.save()

if __name__ == "__main__":
    app = DiplomaApp()
    app.mainloop()
