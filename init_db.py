import sqlite3

def init_db():
    # Membuat koneksi ke database (file akan otomatis dibuat jika belum ada)
    connection = sqlite3.connect('database.db')

    # Membaca dan mengeksekusi file schema.sql
    with open('schema.sql') as f:
        connection.executescript(f.read())

    cur = connection.cursor()

    # Menambahkan akun Admin default (password: admin123)
    # Catatan: Untuk produksi nyata, password wajib di-hash!
    cur.execute("INSERT OR IGNORE INTO users (username, password, role) VALUES (?, ?, ?)",
                ('admin', 'admin123', 'admin'))
    
    # Menambahkan data menu awal sebagai contoh
    cur.execute("INSERT INTO menu (nama_menu, kategori, harga, stok) VALUES (?, ?, ?, ?)",
                ('Kopi Hitam', 'Minuman', 5000, 50))
    cur.execute("INSERT INTO menu (nama_menu, kategori, harga, stok) VALUES (?, ?, ?, ?)",
                ('Indomie Telur', 'Makanan', 10000, 30))

    connection.commit()
    connection.close()
    print("Database berhasil diinisialisasi dan data awal telah ditambahkan!")

if __name__ == '__main__':
    init_db()