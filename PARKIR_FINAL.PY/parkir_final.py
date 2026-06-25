"""
SISTEM PARKIR PINTAR
Struktur Data : Linked List, Stack, Hash Map, Queue
Algoritma     : Bubble Sort, Binary Search
Database      : parkir.csv
"""
import csv, os
from datetime import datetime
from collections import deque


FILE, TARIF, MINIMAL, KAP = "data/parkir.csv", 5000, 5000, 5
KOL = ["plat","masuk","keluar","menit","biaya"]


class Node:
    def __init__(self, d): self.d = d; self.n = None
class LinkedList: 
    def __init__(self): self.h = None
    def add(self, d):
        node = Node(d)
        if not self.h: self.h = node; return
        c = self.h
        while c.n: c = c.n
        c.n = node

class Stack:
    def __init__(self): self._d = []
    def push(self, x): self._d.append(x)
    def pop(self): return self._d.pop() if self._d else None
    def kosong(self): return not self._d

class HashMap:
    def __init__(self): self._d = {}
    def set(self,k,v): self._d[k.upper()]=v
    def get(self,k): return self._d.get(k.upper())
    def rm(self,k): self._d.pop(k.upper(),None)
    def ada(self,k): return k.upper() in self._d
    def all(self): return list(self._d.values())
    def n(self): return len(self._d)

class Queue:
    def __init__(self): self._q = deque()
    def add(self,x): self._q.append(x.upper())
    def get(self): return self._q.popleft() if self._q else None


def bsort(data, key, desc=False):
    a = data[:]
    for i in range(len(a)):
        for j in range(len(a)-i-1):
            x,y = a[j][key], a[j+1][key]
            try: x,y = float(x),float(y)
            except: x,y = str(x),str(y)
            if (x>y)!=desc: a[j],a[j+1]=a[j+1],a[j]
    return a

def bsearch(data, plat):
    lo,hi,t = 0,len(data)-1,plat.upper()
    while lo<=hi:
        mid=(lo+hi)//2; m=data[mid]["plat"].upper()
        if m==t: return mid
        lo,hi = (mid+1,hi) if m<t else (lo,mid-1)
    return -1


def init():
    os.makedirs(os.path.dirname(FILE), exist_ok=True)  
    if not os.path.exists(FILE):
        open(FILE,"w",newline="").write(",".join(KOL)+"\n")
def baca(): return list(csv.DictReader(open(FILE,newline="")))
def tulis(d):
    with open(FILE,"w",newline="") as f:
        w=csv.DictWriter(f,KOL); w.writeheader(); w.writerows(d)
def append(r):
    with open(FILE,"a",newline="") as f: csv.DictWriter(f,KOL).writerow(r)


def now(): return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
def hitung(masuk,keluar):
    m=int((datetime.strptime(keluar,"%Y-%m-%d %H:%M:%S")-datetime.strptime(masuk,"%Y-%m-%d %H:%M:%S")).total_seconds()/60)
    return m, max(MINIMAL,int(m/60*TARIF))
def rp(n): return f"Rp {int(n):,}".replace(",",".")
def dur(m): return f"{m//60}j {m%60}m"
def p(t): input(f"\n{t}\n[Enter]...")


hm,stk,q,ll = HashMap(),Stack(),Queue(),LinkedList()

def load():
    init()
    for r in baca(): ll.add(r); hm.set(r["plat"],r) if not r["keluar"] else None


def masuk():
    if hm.n()>=KAP: p("⛔ Penuh!"); return
    plat=input("Plat: ").upper().strip()
    if hm.ada(plat): p("⚠️ Sudah ada!"); return
    r={"plat":plat,"masuk":now(),"keluar":"","menit":"","biaya":""}
    hm.set(plat,r); ll.add(r); append(r); stk.push(("masuk",r.copy()))
    p(f"✅ {plat} masuk: {r['masuk']}")

def keluar():
    plat=input("Plat: ").upper().strip()
    r=hm.get(plat)
    if not r: p("❌ Tidak ada!"); return
    lama=r.copy(); k=now(); m,b=hitung(r["masuk"],k)
    r.update({"keluar":k,"menit":str(m),"biaya":str(b)}); hm.rm(plat)
    semua=baca()
    for x in semua:
        if x["plat"]==plat and not x["keluar"]: x.update(r); break
    tulis(semua); stk.push(("keluar",lama))
    p(f"✅ {plat} | {dur(m)} | {rp(b)}")

def lihat():
    data=bsort(hm.all(),"masuk")
    if not data: p("Kosong."); return
    print(f"{'No':<4}{'Plat':<12}{'Masuk':<22}{'Durasi'}")
    for i,r in enumerate(data,1):
        m=int((datetime.now()-datetime.strptime(r["masuk"],"%Y-%m-%d %H:%M:%S")).total_seconds()/60)
        print(f"{i:<4}{r['plat']:<12}{r['masuk']:<22}{dur(m)}")
    p(f"Total: {hm.n()}/{KAP}")

def riwayat():
    selesai=[r for r in baca() if r["keluar"]]
    if not selesai: p("Belum ada."); return
    data=bsort(selesai,"masuk",desc=True)
    print(f"{'No':<4}{'Plat':<12}{'Masuk':<20}{'Durasi':<10}{'Biaya'}")
    tot=0
    for i,r in enumerate(data,1):
        tot+=int(r["biaya"])
        print(f"{i:<4}{r['plat']:<12}{r['masuk']:<20}{dur(int(r['menit'])):<10}{rp(r['biaya'])}")
    p(f"Total: {rp(tot)}")

def cari():
    plat=input("Plat: ").upper().strip()
    if hm.ada(plat): r=hm.get(plat); m=int((datetime.now()-datetime.strptime(r["masuk"],"%Y-%m-%d %H:%M:%S")).total_seconds()/60); p(f"🟢 AKTIF | {dur(m)}"); return
    data=bsort(baca(),"plat"); idx=bsearch(data,plat)
    if idx==-1: p("❌ Tidak ditemukan!"); return
    matches=[r for r in data if r["plat"].upper()==plat]
    for r in matches: print(f"Masuk:{r['masuk']} | {rp(r['biaya'])}")
    p("")

def hapus():
    plat=input("Plat: ").upper().strip()
    semua=baca(); target=next((r for r in semua if r["plat"]==plat),None)
    if not target: p("❌ Tidak ada!"); return
    if input(f"Hapus {plat}? (y/n): ").lower()!="y": return
    semua.remove(target); tulis(semua); hm.rm(plat); stk.push(("hapus",target))
    p("🗑️ Terhapus!")

def undo():
    if stk.kosong(): p("Tidak ada operasi!"); return
    aksi,data=stk.pop(); semua=baca()
    if aksi=="masuk": semua=[r for r in semua if not(r["plat"]==data["plat"] and r["masuk"]==data["masuk"])]; hm.rm(data["plat"])
    elif aksi=="keluar":
        for r in semua:
            if r["plat"]==data["plat"] and r["masuk"]==data["masuk"]: r.update({"keluar":"","menit":"","biaya":""}); hm.set(data["plat"],r); break
    else: semua.append(data)
    tulis(semua); p(f"↩️ Undo [{aksi}] {data['plat']}")

def main():
    load()
    menu={"1":masuk,"2":keluar,"3":lihat,"4":riwayat,"5":cari,"6":hapus,"7":undo}
    while True:
        os.system("cls" if os.name=="nt" else "clear")
        print(f"=== PARKIR PINTAR | {hm.n()}/{KAP} ===")
        print("1.Masuk  2.Keluar  3.Aktif  4.Riwayat")
        print("5.Cari   6.Hapus   7.Undo   0.Keluar")
        p2=input("Pilih: ").strip()
        if p2=="0": break
        elif p2 in menu: menu[p2]()

if __name__=="__main__": main()
