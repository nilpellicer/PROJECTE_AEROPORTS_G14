import tkinter as tk
from tkinter import filedialog, messagebox
from airport import LoadAirports, SetSchengen, PlotAirports, MapAirports, AddAirport, RemoveAirport, Airport, PrintAirport

class InterficieAeroports:
    def __init__(self, root):
        self.root = root
        self.root.title("Gestor d'Aeroports")
        self.aeroports = []


        frame_top = tk.Frame(root)
        frame_top.pack(padx=10, pady=8)

        btn_carregar = tk.Button(frame_top, text="Carregar aeroports", width=20, command=self.carregar)
        btn_carregar.grid(row=0, column=0, padx=5, pady=5)

        btn_grafic = tk.Button(frame_top, text="Mostrar gràfic", width=20, command=self.mostrar_grafic)
        btn_grafic.grid(row=0, column=1, padx=5, pady=5)

        btn_mapa = tk.Button(frame_top, text="Mostrar a Google Earth", width=20, command=self.mostrar_mapa)
        btn_mapa.grid(row=0, column=2, padx=5, pady=5)


        frame_add = tk.LabelFrame(root, text="Afegir aeroport", padx=10, pady=8)
        frame_add.pack(fill="x", padx=10, pady=6)

        tk.Label(frame_add, text="Codi ICAO:").grid(row=0, column=0, sticky="e")
        self.entry_codi = tk.Entry(frame_add, width=12)
        self.entry_codi.grid(row=0, column=1, padx=5, pady=2)

        tk.Label(frame_add, text="Latitud:").grid(row=1, column=0, sticky="e")
        self.entry_lat = tk.Entry(frame_add, width=12)
        self.entry_lat.grid(row=1, column=1, padx=5, pady=2)

        tk.Label(frame_add, text="Longitud:").grid(row=2, column=0, sticky="e")
        self.entry_lon = tk.Entry(frame_add, width=12)
        self.entry_lon.grid(row=2, column=1, padx=5, pady=2)

        btn_afegir = tk.Button(frame_add, text="Afegir", command=self.afegir)
        btn_afegir.grid(row=3, column=0, columnspan=2, pady=6)


        frame_rem = tk.LabelFrame(root, text="Eliminar aeroport", padx=10, pady=8)
        frame_rem.pack(fill="x", padx=10, pady=6)

        tk.Label(frame_rem, text="Codi ICAO:").grid(row=0, column=0, sticky="e")
        self.entry_elim = tk.Entry(frame_rem, width=12)
        self.entry_elim.grid(row=0, column=1, padx=5, pady=2)

        btn_elim = tk.Button(frame_rem, text="Eliminar", command=self.eliminar)
        btn_elim.grid(row=1, column=0, columnspan=2, pady=6)


        frame_list = tk.LabelFrame(root, text="Llista d'aeroports (primeres 20)", padx=10, pady=8)
        frame_list.pack(fill="both", expand=True, padx=10, pady=6)

        self.text_list = tk.Text(frame_list, height=12)
        self.text_list.pack(fill="both", expand=True)


        self.label_estat = tk.Label(root, text="Cap fitxer carregat")
        self.label_estat.pack(pady=4)

    def carregar(self):
        nom = filedialog.askopenfilename(title="Selecciona fitxer d'aeroports")
        if not nom:
            return
        self.aeroports = LoadAirports(nom)

        i = 0
        while i < len(self.aeroports):
            SetSchengen(self.aeroports[i])
            i += 1
        self.label_estat.config(text="Carregats {} aeroports".format(len(self.aeroports)))
        self._actualitzar_llista()

    def mostrar_grafic(self):
        if not self.aeroports:
            messagebox.showerror("Error", "No hi ha aeroports carregats")
            return
        PlotAirports(self.aeroports)

    def mostrar_mapa(self):
        if not self.aeroports:
            messagebox.showerror("Error", "No hi ha aeroports carregats")
            return
        nom = filedialog.asksaveasfilename(defaultextension=".kml", filetypes=[("KML files","*.kml")], title="Guardar KML com...")
        if not nom:
            return
        MapAirports(self.aeroports, nom_fitxer=nom)
        messagebox.showinfo("Mapa", "Fitxer KML generat: {}".format(nom))

    def afegir(self):
        codi = self.entry_codi.get().strip().upper()
        lat_s = self.entry_lat.get().strip()
        lon_s = self.entry_lon.get().strip()
        if codi == "" or lat_s == "" or lon_s == "":
            messagebox.showerror("Error", "Introdueix codi, latitud i longitud")
            return
        try:
            lat = float(lat_s)
            lon = float(lon_s)
        except Exception:
            messagebox.showerror("Error", "Latitud o longitud no vàlides")
            return
        nou = Airport(codi, lat, lon)
        SetSchengen(nou)
        res = AddAirport(self.aeroports, nou)
        if res == 0:
            messagebox.showinfo("Afegit", "Aeroport {} afegit".format(codi))
            self._actualitzar_llista()
        elif res == 1:
            messagebox.showwarning("Ja existeix", "Aeroport ja existeix")
        else:
            messagebox.showerror("Error", "No s'ha pogut afegir")

    def eliminar(self):
        codi = self.entry_elim.get().strip().upper()
        if codi == "":
            messagebox.showerror("Error", "Introdueix codi ICAO")
            return
        res = RemoveAirport(self.aeroports, codi)
        if res == 0:
            messagebox.showinfo("Eliminat", "Aeroport {} eliminat".format(codi))
            self._actualitzar_llista()
        else:
            messagebox.showerror("No trobat", "Aeroport no trobat")

    def _actualitzar_llista(self):
        self.text_list.delete("1.0", tk.END)
        i = 0
        while i < len(self.aeroports) and i < 20:
            a = self.aeroports[i]
            linia = "{}  lat:{:.6f} lon:{:.6f} Schengen:{}\n".format(a.code, a.lat, a.lon, a.Schengen)
            self.text_list.insert(tk.END, linia)
            i += 1
        self.label_estat.config(text="Mostrant {} aeroports (primeres 20)".format(len(self.aeroports)))

if __name__ == "__main__":
    root = tk.Tk()
    app = InterficieAeroports(root)
    root.mainloop()