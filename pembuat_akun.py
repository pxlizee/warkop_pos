import sqlite3
import tkinter as tk
from tkinter import messagebox

# Fungsi untuk menyimpan data ke SQLite
def simpan_akun():
    username = entry_user.get()
    password = entry_pass.get()
    role = var_role.get()

    if not username or not password or not role:
        messagebox.showwarning("Peringatan", "Semua kolom wajib diisi, bos!")
        return

    try:
        # Koneksi langsung ke database Web POS kita
        conn = sqlite3.connect('database.db')
        cur = conn.cursor()
        cur.execute('INSERT INTO users (username, password, role) VALUES (?, ?, ?)', 
                    (username, password, role))
        conn.commit()
        conn.close()

        messagebox.showinfo("Sukses!", f"Akun '{username}' dengan akses '{role}' berhasil dibuat!")
        
        # Kosongkan form setelah sukses
        entry_user.delete(0, tk.END)
        entry_pass.delete(0, tk.END)
        
    except sqlite3.IntegrityError:
        messagebox.showerror("Gagal", f"Username '{username}' sudah ada! Pakai nama lain.")
    except Exception as e:
        messagebox.showerror("Error Database", f"Terjadi kesalahan: {e}")

# --- MEMBUAT TAMPILAN JENDELA APLIKASI (GUI) ---
root = tk.Tk()
root.title("Tool Pembuat Akun POS")
root.geometry("300x300")
root.configure(padx=20, pady=20)

tk.Label(root, text="Tambah Akun Baru", font=("Arial", 14, "bold")).pack(pady=10)

# Input Username
tk.Label(root, text="Username:").pack(anchor="w")
entry_user = tk.Entry(root, width=30)
entry_user.pack(pady=5)

# Input Password
tk.Label(root, text="Password:").pack(anchor="w")
entry_pass = tk.Entry(root, width=30)
entry_pass.pack(pady=5)

# Dropdown Pilihan Role
tk.Label(root, text="Hak Akses (Role):").pack(anchor="w")
var_role = tk.StringVar(root)
var_role.set("kasir") # Default pilihan
dropdown = tk.OptionMenu(root, var_role, "kasir", "admin", "super_admin")
dropdown.pack(fill="x", pady=5)

# Tombol Simpan
btn_simpan = tk.Button(root, text="Simpan Akun", bg="#28a745", fg="white", font=("Arial", 10, "bold"), command=simpan_akun)
btn_simpan.pack(pady=20, fill="x")

# Menjalankan aplikasi
root.mainloop()