from tkinter import *
from tkinter import messagebox, ttk
import os

class Aktivite:
    def __init__(self,sure):
        self.__sure = sure
    def get_sure(self): return self.__sure
    def raporForm(self): return f"{self.__sure}"
    def puanHesap(self): return 0

class Oyun(Aktivite):
    def __init__(self, sure):
        super().__init__(sure)
    def raporForm(self):
        return f"[OYUN] | Süre: {self.get_sure()} saat"
    def puanHesap(self): #ideal 1-2 saat
        sure = self.get_sure()
        if 0 <= sure <= 2: return 100
        elif sure > 2: return max(0, 100 + (2 - sure)*20)
        else: return 50
        
class Beslenme(Aktivite):
    def __init__(self, sure):
        super().__init__(sure)
    def raporForm(self):
        return f"[BESLENME] | Süre: {self.get_sure()} saat"
    def puanHesap(self): #ideal 2-3 saat
        sure = self.get_sure()
        if 2 <= sure <= 3: return 100
        elif sure < 2: return 60 + (sure*20)
        else: return max(0, 100 - (sure-3)*15)

class Uyku(Aktivite):
    def __init__(self, sure):
        super().__init__(sure)
    def raporForm(self):
        return f"[UYKU] | Süre: {self.get_sure()} saat"
    def puanHesap(self): #ideal 7-8 saat
        sure = self.get_sure()
        if 7 <= sure <= 8: return 100
        elif sure < 7: return max(0, 100 - (7 - sure)*20) #az uyku
        else: return max(0, 100 - (sure - 8)*10) #fazla uyku


class Program:
    def __init__(self):
        self.window = Tk()
        self.window.title("Proje Ödevi")
        self.window.geometry("500x550")
        self.window.config(background="#bfbfbf")
        self.raporListe = []
        self.puanlar = []

        Label(self.window,text="Gelişim Raporu Hazırlama Programı",font=("Arial",15,'bold'),bg="#bfbfbf").pack(pady=7)

        self.aktivitetur = ttk.Combobox(self.window, values=["Oyun", "Beslenme", "Uyku"],state='readonly')
        self.aktivitetur.current(0)
        self.aktivitetur.pack()

        self.sureYazi = Label(self.window, text="Süre (Saat):",bg="#bfbfbf")
        self.sureYazi.pack(pady=3)
        self.aktSure = Entry(self.window)
        self.aktSure.pack(pady=7)

        self.ekleButon = Button(self.window,text="Ekle",command=self.ekleFonk)
        self.ekleButon.pack()

        self.eklenenler = Listbox(self.window, width=35, height=4)
        self.eklenenler.pack(pady=5)

        self.raporButon = Button(self.window,text="Rapor hazırla",command=self.raporHazırla)
        self.raporButon.pack()

        self.sonYazi = Label(self.window, text="",bg="#bfbfbf")
        self.sonYazi.pack(pady=10)

        self.KarsilastirButon = Button(self.window,text="Önceki rapor ile karşılaştır",command=self.karsilastir)
        self.resetButon = Button(self.window,text="Resetle",command=self.reset)

        self.window.mainloop()
    
    def ekleFonk(self):
        try:
            tur = self.aktivitetur.get()
            values = list(self.aktivitetur['values'])
            sure = int(self.aktSure.get())
            if sure < 0:
                messagebox.showerror("Hata", "Süre negatif bir değer olamaz!")
                return
            
            if tur == 'Oyun':
                yeniKayit = Oyun(sure)
            elif tur == "Beslenme":
                yeniKayit = Beslenme(sure)
            elif tur == "Uyku":
                yeniKayit = Uyku(sure)
            
            rapor = yeniKayit.raporForm()

            puan = yeniKayit.puanHesap()
            self.puanlar.append(puan)

            self.eklenenler.insert(END, rapor)
            self.raporListe.append(f"{rapor} ({puan})")

            values.remove(tur)
            if(len(values)!=0):
                self.aktivitetur['values'] = values
                self.aktivitetur.current(0)
            else:
                self.aktivitetur.pack_forget()
                self.ekleButon.pack_forget()
            self.aktSure.delete(0, END)
        except ValueError as e:
            messagebox.showerror("Hata", f"Geçersiz veri girişi: {e}")
    
    def raporHazırla(self):
        if len(self.puanlar) > 0:
            ortPuan = sum(self.puanlar) / len(self.puanlar)
        else:
            ortPuan = 0
        
        if self.raporListe == []:
                messagebox.showerror("Hata", "Aktivite ekleyiniz!")
                return
        
        self.sonYazi["text"] = f"Kaydedildi! Genel Gelişim Puanınız: %{ortPuan:.1f}"   
        try:
            if os.path.exists("GelişimRaporu.txt"):
                if os.path.exists("EskiGelişimRaporu.txt"):
                    os.remove("EskiGelişimRaporu.txt")           
                os.rename("GelişimRaporu.txt", "EskiGelişimRaporu.txt")

            with open("GelişimRaporu.txt", "w", encoding="utf-8") as dosya:
                for k in self.raporListe:
                    dosya.write(k + "\n")
                dosya.write(f"\nGenel Ortalama Puan: %{ortPuan:.1f}")
            
            self.raporButon.pack_forget()
            self.aktivitetur.pack_forget()
            self.ekleButon.pack_forget()
            self.resetButon.pack(pady=5)
            if os.path.exists("EskiGelişimRaporu.txt"):
                self.KarsilastirButon.pack()
        except Exception as e:
            messagebox.showerror("Dosya Hatası", f"İşlem sırasında hata oluştu: {e}")

    def karsilastir(self):
        self.KarsilastirButon.pack_forget()
        if os.path.exists("GelişimRaporu.txt"):
            try:
                with open("GelişimRaporu.txt", "r", encoding="utf-8") as f:
                    yeni = f.readlines()
                    temiz = "".join(yeni)
                    self.yeniYazi = Label(self.window, text="Yenisi:\n" + temiz + "\n----------",bg="#bfbfbf",justify="center")
                    self.yeniYazi.pack()
            except Exception as e:
                print(f"Dosya okunurken hata: {e}")
        if os.path.exists("EskiGelişimRaporu.txt"):
            try:
                with open("EskiGelişimRaporu.txt", "r", encoding="utf-8") as f:
                    eski = f.readlines()
                    temiz = "".join(eski)
                    self.eskiYazi = Label(self.window, text="Eskisi:\n" + temiz,bg="#bfbfbf",justify="center")
                    self.eskiYazi.pack()
            except Exception as e:
                print(f"Dosya okunurken hata: {e}")
    
    def reset(self):
        self.raporListe = []
        self.puanlar = []
        self.sonYazi["text"] = ""
        self.resetButon.pack_forget()
        self.KarsilastirButon.pack_forget()
        self.aktivitetur.pack(before=self.sureYazi)
        self.aktivitetur['values'] = ["Oyun", "Beslenme", "Uyku"]
        self.aktivitetur.current(0)
        self.raporButon.pack(after=self.eklenenler)
        self.ekleButon.pack(after=self.aktSure)
        self.eklenenler.delete(0, END)
        if hasattr(self,'eskiYazi'): self.eskiYazi.destroy()
        if hasattr(self,'yeniYazi'): self.yeniYazi.destroy()

app = Program()