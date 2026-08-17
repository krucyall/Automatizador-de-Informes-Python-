# -*- coding: utf-8 -*-
"""
Interfaz gráfica del Generador de Informes.

Uso: ejecutar este archivo. Se abre una ventana donde se pueden
seleccionar uno o varios PDF de notificaciones judiciales y generar
un informe Word agrupado por causa con un botón.
"""

import os
import threading
import tkinter as tk
from tkinter import filedialog, messagebox

from extractor import extraer_datos_documento
from generador_informe import crear_informe


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Generador de Informes Judiciales")
        self.geometry("560x440")
        self.resizable(False, False)
        self.archivos = []

        tk.Label(
            self, text="Generador de Informes Judiciales",
            font=("Arial", 14, "bold")
        ).pack(pady=12)

        self.lista = tk.Listbox(self, width=76, height=13)
        self.lista.pack(pady=5)

        frame_botones = tk.Frame(self)
        frame_botones.pack(pady=10)

        tk.Button(
            frame_botones, text="Seleccionar PDFs",
            command=self.seleccionar_archivos
        ).grid(row=0, column=0, padx=5)

        tk.Button(
            frame_botones, text="Quitar seleccionado",
            command=self.quitar_archivo
        ).grid(row=0, column=1, padx=5)

        tk.Button(
            frame_botones, text="Limpiar lista",
            command=self.limpiar_lista
        ).grid(row=0, column=2, padx=5)

        self.boton_generar = tk.Button(
            self, text="Generar Informe",
            bg="#2e7d32", fg="white",
            font=("Arial", 12, "bold"),
            command=self.generar_informe
        )
        self.boton_generar.pack(pady=18, ipadx=10, ipady=6)

        self.estado = tk.Label(self, text="", fg="gray")
        self.estado.pack()

    def seleccionar_archivos(self):
        rutas = filedialog.askopenfilenames(
            title="Selecciona las notificaciones (PDF)",
            filetypes=[("Archivos PDF", "*.pdf")]
        )
        for ruta in rutas:
            if ruta not in self.archivos:
                self.archivos.append(ruta)
                self.lista.insert(tk.END, os.path.basename(ruta))

    def quitar_archivo(self):
        seleccion = self.lista.curselection()
        if seleccion:
            idx = seleccion[0]
            self.lista.delete(idx)
            del self.archivos[idx]

    def limpiar_lista(self):
        self.lista.delete(0, tk.END)
        self.archivos = []

    def generar_informe(self):
        if not self.archivos:
            messagebox.showwarning(
                "Sin archivos", "Primero selecciona al menos un PDF."
            )
            return

        ruta_salida = filedialog.asksaveasfilename(
            title="Guardar informe como",
            defaultextension=".docx",
            filetypes=[("Documento Word", "*.docx")],
            initialfile="informe_causas.docx"
        )
        if not ruta_salida:
            return

        self.boton_generar.config(state="disabled")
        self.estado.config(text="Procesando...")
        threading.Thread(
            target=self._procesar, args=(ruta_salida,), daemon=True
        ).start()

    def _procesar(self, ruta_salida):
        try:
            datos = []
            for ruta_pdf in self.archivos:
                nombre = os.path.basename(ruta_pdf)
                datos.append(extraer_datos_documento(ruta_pdf, nombre))

            crear_informe(datos, ruta_salida)
            self.after(0, lambda: self._exito(ruta_salida))
        except Exception as e:
            self.after(0, lambda: self._error(str(e)))

    def _exito(self, ruta_salida):
        self.estado.config(text="Informe generado con éxito.")
        self.boton_generar.config(state="normal")
        messagebox.showinfo("Listo", f"Informe guardado en:\n{ruta_salida}")

    def _error(self, mensaje):
        self.estado.config(text="Ocurrió un error.")
        self.boton_generar.config(state="normal")
        messagebox.showerror("Error", mensaje)


if __name__ == "__main__":
    App().mainloop()
