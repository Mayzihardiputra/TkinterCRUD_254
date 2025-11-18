import tkinter as tk
from tkinter import messagebox
from tkinter import ttk  # Import ttk untuk Treeview
import sqlite3

# --- KONFIGURASI DATABASE ---
DB_NAME = 'data_siswa.db'

def setup_db():
    """Menginisialisasi koneksi database dan membuat tabel nilai_siswa."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS nilai_siswa (
            id INTEGER PRIMARY KEY,
            nama_siswa TEXT NOT NULL,
            biologi INTEGER,
            fisika INTEGER,
            inggris INTEGER,
            prediksi_fakultas TEXT
        )
    ''')
    conn.commit()
    conn.close()

# --- LOGIKA PREDIKSI ---
def prediksi_fakultas(biologi, fisika, inggris):
    """Menentukan prediksi fakultas berdasarkan nilai tertinggi."""
    nilai = {
        "Kedokteran": biologi,
        "Teknik": fisika,
        "Bahasa": inggris
    }
    
    nilai_tertinggi = max(nilai.values())
    
    for fakultas, nilai_prodi in nilai.items():
        if nilai_prodi == nilai_tertinggi:
            return fakultas
    return "Tidak Diketahui"

# --- FUNGSI LOAD DATA KE TABEL ---
def load_data_to_table():
    """Mengambil semua data dari database dan menampilkannya di Treeview."""
    # 1. Bersihkan data lama di tabel
    for item in tree.get_children():
        tree.delete(item)
        
    # 2. Ambil data baru dari database
    try:
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        # Ambil semua kolom yang relevan
        cursor.execute("SELECT id, nama_siswa, biologi, fisika, inggris, prediksi_fakultas FROM nilai_siswa ORDER BY id DESC")
        data = cursor.fetchall()
        
        # 3. Masukkan data ke Treeview
        for row in data:
            # Format data sebelum dimasukkan (tidak perlu prediksi_fakultas di sini,
            # kita hanya menampilkan yang sudah ada)
            tree.insert('', 'end', values=row) 
            
    except sqlite3.Error as e:
        messagebox.showerror("Error Database", f"Gagal memuat data: {e}")
    finally:
        conn.close()

# --- FUNGSI SUBMIT ---
def submit_nilai():
    """Mengambil data, memprediksi, menyimpan, dan me-refresh tabel."""
    try:
        nama = entry_nama.get()
        biologi = int(entry_biologi.get())
        fisika = int(entry_fisika.get())
        inggris = int(entry_inggris.get())
        
        if not nama or biologi < 0 or fisika < 0 or inggris < 0 or biologi > 100 or fisika > 100 or inggris > 100:
            messagebox.showwarning("Input Tidak Valid", "Pastikan nama terisi dan nilai (0-100) valid.")
            return

    except ValueError:
        messagebox.showerror("Error Input", "Nilai harus berupa angka.")
        return

    hasil_prediksi = prediksi_fakultas(biologi, fisika, inggris)

    # Simpan data ke SQLite
    try:
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO nilai_siswa (nama_siswa, biologi, fisika, inggris, prediksi_fakultas)
            VALUES (?, ?, ?, ?, ?)
        ''', (nama, biologi, fisika, inggris, hasil_prediksi))
        conn.commit()
        
        messagebox.showinfo("Sukses", 
                            f"Data *{nama}* berhasil disimpan.\nPrediksi Fakultas: *{hasil_prediksi}*")
        
        # Bersihkan input setelah berhasil
        entry_nama.delete(0, tk.END)
        entry_biologi.delete(0, tk.END)
        entry_fisika.delete(0, tk.END)
        entry_inggris.delete(0, tk.END)
        
        # Panggil fungsi untuk me-refresh tabel
        load_data_to_table() 

    except sqlite3.Error as e:
        messagebox.showerror("Error Database", f"Terjadi kesalahan saat menyimpan data: {e}")
    finally:
        conn.close()

# --- FUNGSI CLEAR INPUT ---
def clear_input():
    """Membersihkan semua entry fields."""
    entry_nama.delete(0, tk.END)
    entry_biologi.delete(0, tk.END)
    entry_fisika.delete(0, tk.END)
    entry_inggris.delete(0, tk.END)

# ====================================================================
# --- TKINTER GUI SETUP ---
# ====================================================================

# Inisialisasi database
setup_db() 

root = tk.Tk()
root.title("Input Nilai Siswa - SQLite")
# root.geometry("800x450") # Sesuaikan ukuran window

# Membuat Frame Utama (untuk menampung Form Input dan Data Tersimpan)
main_frame = tk.Frame(root)
main_frame.pack(padx=10, pady=10, fill='both', expand=True)

# Membuat 2 Frame di dalam main_frame: kiri (Form Input) dan kanan (Data Tersimpan)
frame_input = tk.LabelFrame(main_frame, text="Form Input", padx=15, pady=15)
frame_input.pack(side='left', fill='y', padx=10, pady=5)

frame_data = tk.LabelFrame(main_frame, text="Data Tersimpan", padx=5, pady=5)
frame_data.pack(side='left', fill='both', expand=True, padx=10, pady=5)

# ----------------- BAGIAN FORM INPUT (KIRI) -----------------

# Nama Siswa
tk.Label(frame_input, text="Nama Siswa:", anchor='w').grid(row=0, column=0, sticky='w', pady=5)
entry_nama = tk.Entry(frame_input, width=25)
entry_nama.grid(row=0, column=1, padx=10, pady=5)

# Label Nilai
tk.Label(frame_input, text="Nilai (0-100):", font=('Arial', 9, 'bold')).grid(row=1, column=0, columnspan=2, sticky='w', pady=(10, 0))

# Nilai Biologi
tk.Label(frame_input, text="Biologi:").grid(row=2, column=0, sticky='w', pady=2)
entry_biologi = tk.Entry(frame_input, width=10)
entry_biologi.grid(row=2, column=1, sticky='w', padx=10, pady=2)

# Nilai Fisika
tk.Label(frame_input, text="Fisika:").grid(row=3, column=0, sticky='w', pady=2)
entry_fisika = tk.Entry(frame_input, width=10)
entry_fisika.grid(row=3, column=1, sticky='w', padx=10, pady=2)

# Nilai Inggris
tk.Label(frame_input, text="Inggris:").grid(row=4, column=0, sticky='w', pady=2)
entry_inggris = tk.Entry(frame_input, width=10)
entry_inggris.grid(row=4, column=1, sticky='w', padx=10, pady=2)

# Tombol Submit dan Clear
submit_button = tk.Button(frame_input, text="Submit", command=submit_nilai, width=8, bg="green", fg="white")
submit_button.grid(row=5, column=0, sticky='w', pady=15, padx=(0, 5))

clear_button = tk.Button(frame_input, text="Clear", command=clear_input, width=8, bg="red", fg="white")
clear_button.grid(row=5, column=1, sticky='w', pady=15, padx=(5, 0))


# ----------------- BAGIAN DATA TERSIMPAN (KANAN) -----------------

# Membuat Treeview (Tabel)
# Definisikan kolom
kolom = ('id', 'nama', 'biologi', 'fisika', 'inggris', 'prediksi')
tree = ttk.Treeview(frame_data, columns=kolom, show='headings')

# Mengatur heading (judul kolom)
tree.heading('id', text='ID', anchor='center')
tree.heading('nama', text='Nama', anchor='w')
tree.heading('biologi', text='Biologi', anchor='center')
tree.heading('fisika', text='Fisika', anchor='center')
tree.heading('inggris', text='Inggris', anchor='center')
tree.heading('prediksi', text='Prediksi', anchor='center')

# Mengatur lebar kolom
tree.column('id', width=30, anchor='center')
tree.column('nama', width=120, anchor='w')
tree.column('biologi', width=60, anchor='center')
tree.column('fisika', width=60, anchor='center')
tree.column('inggris', width=60, anchor='center')
tree.column('prediksi', width=90, anchor='center')

# Tambahkan Scrollbar (jika data terlalu banyak)
scrollbar = ttk.Scrollbar(frame_data, orient=tk.VERTICAL, command=tree.yview)
tree.configure(yscrollcommand=scrollbar.set)
scrollbar.pack(side='right', fill='y')

tree.pack(fill='both', expand=True)

# Muat data saat aplikasi pertama kali dijalankan
load_data_to_table()

# Jalankan loop utama Tkinter
root.mainloop()