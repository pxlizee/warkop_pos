from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify, send_file
import sqlite3

app = Flask(__name__)
app.secret_key = 'rahasia_warkop_pos' # Kunci wajib untuk menggunakan session

def get_db_connection():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    return conn

# Route Login Utama
@app.route('/', methods=['GET', 'POST'])
def login():
    # Jika user sudah login, langsung arahkan ke dashboard
    if 'user_id' in session:
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = get_db_connection()
        user = conn.execute('SELECT * FROM users WHERE username = ? AND password = ?', (username, password)).fetchone()
        conn.close()

        if user:
            # Simpan data user ke dalam session
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['role'] = user['role']
            return redirect(url_for('dashboard'))
        else:
            flash('Username atau password salah!', 'error')

    return render_template('login.html')

# Route Manajemen Menu (Hanya untuk Admin)
@app.route('/menu', methods=['GET', 'POST'])
def kelola_menu():
    # Proteksi: Pastikan yang akses sudah login dan rolenya 'admin'
    if 'user_id' not in session or session.get('role') != 'admin':
        flash('Anda tidak memiliki akses ke halaman ini.', 'error')
        return redirect(url_for('dashboard'))

    conn = get_db_connection()
    
    # Jika ada request POST (Admin menambahkan menu baru)
    if request.method == 'POST':
        nama = request.form['nama_menu']
        kategori = request.form['kategori']
        harga = request.form['harga']
        stok = request.form['stok']
        
        conn.execute('INSERT INTO menu (nama_menu, kategori, harga, stok) VALUES (?, ?, ?, ?)',
                     (nama, kategori, harga, stok))
        conn.commit()
        return redirect(url_for('kelola_menu'))

    # Jika request GET, ambil semua data menu untuk ditampilkan di tabel
    menus = conn.execute('SELECT * FROM menu').fetchall()
    conn.close()
    
    return render_template('menu.html', menus=menus)

# Route untuk Menghapus Menu
@app.route('/menu/hapus/<int:id>')
def hapus_menu(id):
    if 'user_id' not in session or session.get('role') != 'admin':
        return redirect(url_for('dashboard'))
        
    conn = get_db_connection()
    conn.execute('DELETE FROM menu WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('kelola_menu'))

# Route Halaman Kasir
@app.route('/transaksi')
def transaksi():
    # Cek login
    if 'user_id' not in session:
        return redirect(url_for('login'))
        
    conn = get_db_connection()
    # Hanya tampilkan menu yang stoknya masih ada
    menus = conn.execute('SELECT * FROM menu WHERE stok > 0').fetchall()
    conn.close()
    
    return render_template('kasir.html', menus=menus)

# Route untuk memproses data transaksi dari JavaScript
@app.route('/proses_transaksi', methods=['POST'])
def proses_transaksi():
    if 'user_id' not in session:
        return jsonify({"status": "error", "pesan": "Belum login"}), 401
        
    data = request.get_json()
    keranjang = data.get('keranjang')
    total_harga = data.get('total_harga')
    bayar = data.get('bayar')
    kembalian = bayar - total_harga
    kasir_id = session['user_id']
    
    if bayar < total_harga:
        return jsonify({"status": "error", "pesan": "Uang bayar kurang!"}), 400
        
    conn = get_db_connection()
    cur = conn.cursor()
    
    try:
        # 1. Simpan ke tabel transaksi utama
        cur.execute('INSERT INTO transaksi (kasir_id, total_harga, bayar, kembalian) VALUES (?, ?, ?, ?)', 
                    (kasir_id, total_harga, bayar, kembalian))
        transaksi_id = cur.lastrowid # Ambil ID transaksi yang baru saja dibuat
        
        # 2. Simpan detail pesanan dan kurangi stok
        for item in keranjang:
            menu_id = item['id']
            jumlah = int(item['jumlah'])
            subtotal = item['subtotal']
            
            cur.execute('INSERT INTO detail_transaksi (transaksi_id, menu_id, jumlah, subtotal) VALUES (?, ?, ?, ?)',
                        (transaksi_id, menu_id, jumlah, subtotal))
            
            # Kurangi stok menu
            cur.execute('UPDATE menu SET stok = stok - ? WHERE id = ?', (jumlah, menu_id))
            
        conn.commit()
        sukses = True
    except Exception as e:
        conn.rollback()
        sukses = False
        print("Error:", e)
    finally:
        conn.close()
        
    if sukses:
        return jsonify({"status": "sukses", "transaksi_id": transaksi_id, "kembalian": kembalian})
    else:
        return jsonify({"status": "error", "pesan": "Terjadi kesalahan pada database"}), 500

# Route Logout
@app.route('/logout')
def logout():
    session.clear() # Hapus semua data session
    return redirect(url_for('login'))

# Route Dashboard (Halaman setelah berhasil login)
@app.route('/dashboard')
def dashboard():
    # Cek apakah user sudah login
    if 'user_id' not in session:
        flash('Silakan login terlebih dahulu.', 'error')
        return redirect(url_for('login'))
    
    return render_template('dashboard.html', username=session['username'], role=session['role'])

# Route untuk Halaman Cetak Struk
@app.route('/struk/<int:transaksi_id>')
def cetak_struk(transaksi_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))

    conn = get_db_connection()
    
    # Ambil data transaksi utama
    transaksi = conn.execute('SELECT * FROM transaksi WHERE id = ?', (transaksi_id,)).fetchone()
    if not transaksi:
        return "Transaksi tidak ditemukan"

    # Ambil detail pesanan dengan join tabel menu untuk mendapatkan nama_menu
    detail = conn.execute('''
        SELECT m.nama_menu, d.jumlah, d.subtotal 
        FROM detail_transaksi d
        JOIN menu m ON d.menu_id = m.id
        WHERE d.transaksi_id = ?
    ''', (transaksi_id,)).fetchall()
    
    # Ambil nama kasir
    kasir = conn.execute('SELECT username FROM users WHERE id = ?', (transaksi['kasir_id'],)).fetchone()
    
    conn.close()

    return render_template('struk.html', transaksi=transaksi, detail=detail, kasir=kasir)

# Route Halaman Laporan (Hanya Admin)
@app.route('/laporan')
def laporan():
    if 'user_id' not in session or session.get('role') != 'admin':
        flash('Anda tidak memiliki akses ke halaman ini.', 'error')
        return redirect(url_for('dashboard'))

    conn = get_db_connection()
    
    # 1. Query Pendapatan Harian (7 hari terakhir)
    harian_db = conn.execute('''
        SELECT DATE(tanggal) as tgl, SUM(total_harga) as pendapatan 
        FROM transaksi 
        GROUP BY DATE(tanggal) 
        ORDER BY tgl DESC LIMIT 7
    ''').fetchall()
    
    # 2. Query Menu Paling Laris (Top 5)
    laris_db = conn.execute('''
        SELECT m.nama_menu, SUM(d.jumlah) as total_terjual 
        FROM detail_transaksi d
        JOIN menu m ON d.menu_id = m.id
        GROUP BY d.menu_id
        ORDER BY total_terjual DESC LIMIT 5
    ''').fetchall()
    
    conn.close()

    # Memproses data agar gampang dibaca oleh Chart.js (pisahkan label dan nilai)
    # Balik urutan data harian agar di grafik tampil dari hari terlama ke terbaru
    harian_db = list(reversed(harian_db)) 
    label_harian = [row['tgl'] for row in harian_db]
    data_harian = [row['pendapatan'] for row in harian_db]

    label_laris = [row['nama_menu'] for row in laris_db]
    data_laris = [row['total_terjual'] for row in laris_db]
    total_pendapatan = sum(data_harian) # Menjumlahkan pendapatan 7 hari terakhir
    
    if laris_db:
        menu_juara = laris_db[0]['nama_menu']
        porsi_juara = laris_db[0]['total_terjual']
        
        # Format angka menjadi rupiah (misal: 1500000 jadi 1,500,000)
        teks_kesimpulan = f"Dalam 7 hari terakhir, total pendapatan mencapai Rp {total_pendapatan:,}. Menu yang paling disukai pelanggan adalah {menu_juara} dengan total penjualan sebanyak {porsi_juara} porsi."
    else:
        teks_kesimpulan = "Belum ada data transaksi yang cukup untuk membuat kesimpulan."
    return render_template('laporan.html', 
                           label_harian=label_harian, data_harian=data_harian,
                           label_laris=label_laris, data_laris=data_laris,
                           laris_db=laris_db, teks_kesimpulan=teks_kesimpulan)


# Route untuk Backup/Download Database (Hanya Admin)
@app.route('/backup')
def backup_db():
    if 'user_id' not in session or session.get('role') != 'admin':
        flash('Anda tidak memiliki akses ke fitur ini.', 'error')
        return redirect(url_for('dashboard'))

    try:
        # Mengirim file database.db agar terdownload otomatis di browser
        return send_file('database.db', as_attachment=True, download_name='backup_pos_warkop.db')
    except Exception as e:
        return f"Gagal melakukan backup: {e}"
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)