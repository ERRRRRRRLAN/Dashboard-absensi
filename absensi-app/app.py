from flask import Flask, render_template, request, redirect, url_for, flash, session
import os
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'your_secret_key_here'
CSV_FILE = 'students.csv'

# Define class order for sorting
CLASS_ORDER = [
    'X RPL 1', 'X RPL 2', 'X TKJ 1', 'X TKJ 2', 'X BC 1', 'X BC 2',
    'XI RPL 1', 'XI RPL 2', 'XI TKJ 1', 'XI TKJ 2', 'XI BC 1', 'XI BC 2',
    'XII RPL 1', 'XII RPL 2', 'XII TKJ 1', 'XII TKJ 2', 'XII BC 1', 'XII BC 2'
]

# Route untuk update status kehadiran absensi (berdasarkan NIS, tanggal, jam)
@app.route('/edit_status', methods=['POST'])
def edit_status():
    nis = request.form.get('nis')
    tanggal = request.form.get('tanggal')
    jam = request.form.get('jam')
    new_status = request.form.get('status')
    updated = False
    import csv
    attendance_file = 'attendance.csv'
    rows = []
    try:
        # Baca semua data
        with open(attendance_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            fieldnames = reader.fieldnames
            for row in reader:
                if row['NIS'] == nis and row['Tanggal'] == tanggal and row['Jam'] == jam:
                    row['Status'] = new_status
                    updated = True
                rows.append(row)
        # Tulis ulang file
        with open(attendance_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)
        if updated:
            flash(f"Status absensi untuk {nis} pada {tanggal} {jam} berhasil diubah menjadi {new_status}.", "success")
        else:
            flash(f"Tidak ditemukan data absensi untuk {nis} pada {tanggal} {jam}.", "warning")
    except Exception as e:
        flash(f"Gagal mengubah status absensi: {str(e)}", "danger")
    # Redirect kembali ke riwayat siswa
    return redirect(url_for('riwayat_absen', nis=nis))

# Route untuk update keterangan absensi (berdasarkan NIS, tanggal, jam)
@app.route('/edit_keterangan', methods=['POST'])
def edit_keterangan():
    nis = request.form.get('nis')
    tanggal = request.form.get('tanggal')
    jam = request.form.get('jam')
    new_keterangan = request.form.get('keterangan')
    hapus_gambar = request.form.get('hapus_gambar')
    new_gambar = request.files.get('bukti_gambar')
    updated = False
    import csv
    attendance_file = 'attendance.csv'
    rows = []
    gambar_filename = ''
    try:
        # Baca semua data
        with open(attendance_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            fieldnames = reader.fieldnames
            for row in reader:
                if row['NIS'] == nis and row['Tanggal'] == tanggal and row['Jam'] == jam:
                    row['Keterangan'] = new_keterangan
                    # Hapus gambar jika diminta
                    if hapus_gambar == '1' and row.get('BuktiGambar'):
                        try:
                            os.remove(os.path.join('static', 'uploads', row['BuktiGambar']))
                        except Exception:
                            pass
                        row['BuktiGambar'] = ''
                    # Upload gambar baru jika ada
                    if new_gambar and new_gambar.filename:
                        ext = os.path.splitext(new_gambar.filename)[1]
                        gambar_filename = f"{nis}_{tanggal.replace('-','')}_{jam.replace(':','')}{ext}"
                        upload_path = os.path.join('static', 'uploads', gambar_filename)
                        new_gambar.save(upload_path)
                        row['BuktiGambar'] = gambar_filename
                    updated = True
                rows.append(row)
        # Tulis ulang file
        with open(attendance_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)
        if updated:
            flash(f"Keterangan absensi untuk {nis} pada {tanggal} {jam} berhasil diubah.", "success")
        else:
            flash(f"Tidak ditemukan data absensi untuk {nis} pada {tanggal} {jam}.", "warning")
    except Exception as e:
        flash(f"Gagal mengubah keterangan absensi: {str(e)}", "danger")
    # Redirect kembali ke riwayat siswa
    return redirect(url_for('riwayat_absen', nis=nis))

# Route untuk hapus absensi (berdasarkan NIS, tanggal, jam)
@app.route('/delete_absensi', methods=['POST'])
def delete_absensi():
    nis = request.form.get('nis')
    tanggal = request.form.get('tanggal')
    jam = request.form.get('jam')
    redirect_url = request.form.get('redirect_url', url_for('laporan'))
    deleted = False
    import csv
    attendance_file = 'attendance.csv'
    rows = []
    try:
        # Baca semua data
        with open(attendance_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            fieldnames = reader.fieldnames
            for row in reader:
                if row['NIS'] == nis and row['Tanggal'] == tanggal and row['Jam'] == jam:
                    # Hapus gambar jika ada
                    if row.get('BuktiGambar'):
                        try:
                            os.remove(os.path.join('static', 'uploads', row['BuktiGambar']))
                        except Exception as e:
                            print(f"Error deleting image file: {e}")
                    deleted = True
                else:
                    rows.append(row)
        # Tulis ulang file
        with open(attendance_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)
        if deleted:
            flash(f"Absensi untuk {nis} pada {tanggal} {jam} berhasil dihapus.", "success")
        else:
            flash(f"Tidak ditemukan data absensi untuk {nis} pada {tanggal} {jam}.", "warning")
        print(f"Deleted attendance record for NIS={nis}, tanggal={tanggal}, jam={jam}")
    except FileNotFoundError:
        flash(f"File absensi tidak ditemukan.", "warning")
        print(f"Attendance file {attendance_file} not found.")
    except Exception as e:
        flash(f"Gagal menghapus absensi: {str(e)}", "danger")
        print(f"Error deleting attendance record: {e}")
    # Redirect kembali
    return redirect(redirect_url)

# Route untuk menampilkan riwayat absensi siswa
@app.route('/absen/<nis>')
def riwayat_absen(nis):
    students = load_students()
    siswa = next((s for s in students if s['NIS'] == nis), None)
    riwayat = []
    import csv
    from datetime import datetime
    attendance_file = 'attendance.csv'
    selected_date = session.get('selected_date', datetime.now().strftime('%Y-%m-%d'))
    try:
        with open(attendance_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row['NIS'] == nis and row['Tanggal'] == selected_date:
                    riwayat.append(row)
    except FileNotFoundError:
        pass
    # Urutkan riwayat terbaru ke atas
    riwayat = sorted(riwayat, key=lambda x: (x['Tanggal'], x['Jam']), reverse=True)
    return render_template('riwayat_absen.html', siswa=siswa, riwayat=riwayat, selected_date=selected_date)

# Fungsi untuk memuat data dari CSV
def load_students():
    try:
        # Baca data CSV menggunakan csv module instead of pandas
        import csv
        students = []
        with open(CSV_FILE, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                students.append(row)
        return students
    except FileNotFoundError:
        # Jika file tidak ada, kembalikan list kosong
        return []

# Fungsi untuk menyimpan data siswa ke CSV
def save_students(students_list):
    import csv
    try:
        with open(CSV_FILE, 'w', newline='', encoding='utf-8') as f:
            if students_list:
                fieldnames = students_list[0].keys()
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(students_list)
    except Exception as e:
        print(f"Error saving students: {e}")
        raise

# Fungsi untuk update NIS atau Kelas di attendance.csv jika siswa diedit
def update_student_in_attendance(old_nis, new_nis=None, new_kelas=None):
    import csv
    attendance_file = 'attendance.csv'
    rows = []
    updated = False
    try:
        with open(attendance_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            fieldnames = reader.fieldnames
            for row in reader:
                if row['NIS'] == old_nis:
                    if new_nis:
                        row['NIS'] = new_nis
                    if new_kelas:
                        row['Kelas'] = new_kelas
                    updated = True
                rows.append(row)
        if updated:
            with open(attendance_file, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(rows)
    except FileNotFoundError:
        pass  # Attendance file belum ada, skip
    except Exception as e:
        print(f"Error updating attendance: {e}")
        raise

# Halaman Utama - Menampilkan Daftar Siswa (Gaya Admin Panel Dashboard)
@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        if request.form.get('set_hari_ini') == '1':
            today = datetime.now().strftime('%Y-%m-%d')
            session['selected_date'] = today
            flash(f"Tanggal diset ke hari ini: {today}", "success")
        else:
            tanggal = request.form.get('tanggal')
            if tanggal:
                session['selected_date'] = tanggal
                flash(f"Tanggal dipilih: {tanggal}", "success")
        return redirect(url_for('index'))

    search_query = request.args.get('q', '').strip().lower()
    selected_class = request.args.get('kelas', session.get('selected_class', 'All'))
    session['selected_class'] = selected_class
    students = load_students()
    # Compute unique classes
    unique_classes = sorted(set(s.get('Kelas', '') for s in students if s.get('Kelas')))
    no_results = False
    if search_query:
        students = [s for s in students if
                    search_query in s.get('Nama', '').lower() or
                    search_query in s.get('NIS', '').lower() or
                    search_query in s.get('Kelas', '').lower()]
        if not students:
            no_results = True
    # Filter by selected class
    if selected_class != 'All':
        students = [s for s in students if s.get('Kelas') == selected_class]
        if not students:
            no_results = True
    # Sort students by class order then by name alphabetically
    def sort_key(s):
        kelas = s.get('Kelas', '')
        nama = s.get('Nama', '').lower()
        class_index = CLASS_ORDER.index(kelas) if kelas in CLASS_ORDER else len(CLASS_ORDER)
        return (class_index, nama)
    students = sorted(students, key=sort_key)
    # Hitung hadir hari ini dari attendance.csv
    import csv
    attendance_file = 'attendance.csv'
    selected_date = session.get('selected_date', datetime.now().strftime('%Y-%m-%d'))
    hadir_hari_ini = set()
    sakit_hari_ini = set()
    dispensasi_hari_ini = set()
    alpha_hari_ini = set()
    try:
        with open(attendance_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row['Tanggal'] == selected_date and (selected_class == 'All' or row['Kelas'] == selected_class):
                    if row['Status'] == 'Hadir':
                        hadir_hari_ini.add(row['NIS'])
                    elif row['Status'] == 'Sakit':
                        sakit_hari_ini.add(row['NIS'])
                    elif row['Status'] == 'Dispensasi':
                        dispensasi_hari_ini.add(row['NIS'])
                    elif row['Status'] == 'Alpha':
                        alpha_hari_ini.add(row['NIS'])
    except FileNotFoundError:
        pass
    total_siswa = len(students)
    belum_absen = total_siswa - len(hadir_hari_ini) - len(sakit_hari_ini) - len(dispensasi_hari_ini) - len(alpha_hari_ini)
    attendance_data = {
        'total_siswa': total_siswa,
        'hadir_hari_ini': len(hadir_hari_ini),
        'sakit_hari_ini': len(sakit_hari_ini),
        'dispensasi_hari_ini': len(dispensasi_hari_ini),
        'alpha_hari_ini': len(alpha_hari_ini),
        'belum_absen': belum_absen
    }
    # Buat dict status hari ini untuk setiap siswa
    status_hari_ini = {}
    siswa_punya_riwayat_hari_ini = {}
    try:
        with open(attendance_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row['Tanggal'] == selected_date and (selected_class == 'All' or row['Kelas'] == selected_class):
                    status_hari_ini[row['NIS']] = row['Status']
                    siswa_punya_riwayat_hari_ini[row['NIS']] = True
    except FileNotFoundError:
        pass
    return render_template('index.html', students=students, data=attendance_data, status_hari_ini=status_hari_ini, siswa_punya_riwayat_hari_ini=siswa_punya_riwayat_hari_ini, search_query=search_query, no_results=no_results, selected_date=selected_date, unique_classes=unique_classes, selected_class=selected_class)

@app.route('/daftar/<status>')
def daftar_status(status):
    from datetime import datetime
    import csv
    selected_date = session.get('selected_date', datetime.now().strftime('%Y-%m-%d'))
    selected_class = session.get('selected_class', 'All')
    students = load_students()
    if selected_class != 'All':
        students = [s for s in students if s.get('Kelas') == selected_class]
    attendance_file = 'attendance.csv'
    display_students = []
    try:
        with open(attendance_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row['Tanggal'] == selected_date and (selected_class == 'All' or row['Kelas'] == selected_class):
                    if status == 'hadir' and row['Status'] == 'Hadir':
                        lp = next((s['L/P'] for s in students if s['NIS'] == row['NIS']), '-')
                        row['L/P'] = lp
                        display_students.append(row)
                    elif status == 'sakit' and row['Status'] == 'Sakit':
                        lp = next((s['L/P'] for s in students if s['NIS'] == row['NIS']), '-')
                        row['L/P'] = lp
                        display_students.append(row)
                    elif status == 'dispensasi' and row['Status'] == 'Dispensasi':
                        lp = next((s['L/P'] for s in students if s['NIS'] == row['NIS']), '-')
                        row['L/P'] = lp
                        display_students.append(row)
                    elif status == 'alpha' and row['Status'] == 'Alpha':
                        lp = next((s['L/P'] for s in students if s['NIS'] == row['NIS']), '-')
                        row['L/P'] = lp
                        display_students.append(row)
    except FileNotFoundError:
        pass

    if status == 'belum_absen':
        attended_nis = set()
        try:
            with open(attendance_file, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    if row['Tanggal'] == selected_date and (selected_class == 'All' or row['Kelas'] == selected_class):
                        attended_nis.add(row['NIS'])
        except FileNotFoundError:
            pass

        for s in students:
            if s['NIS'] not in attended_nis:
                display_students.append(s)

    # Sort by class order then name
    def sort_key(row):
        kelas = row.get('Kelas', '')
        nama = row.get('Nama', '').lower()
        class_index = CLASS_ORDER.index(kelas) if kelas in CLASS_ORDER else len(CLASS_ORDER)
        return (class_index, nama)
    display_students = sorted(display_students, key=sort_key)

    return render_template('daftar_siswa.html', students=display_students, status=status, tanggal=selected_date)

# Halaman Absensi - Mencatat Kehadiran

@app.route('/absen', methods=['GET', 'POST'])
def absen():
    students = load_students()
    selected_class = session.get('selected_class', 'All')
    if selected_class != 'All':
        students = [s for s in students if s.get('Kelas') == selected_class]
    success_message = None
    error_message = None
    selected_nis = request.args.get('nis', '')
    from datetime import datetime
    today = datetime.now().strftime('%Y-%m-%d')
    selected_date = session.get('selected_date', today)

    if request.method == 'POST':
        nis = request.form.get('nis')
        tanggal = request.form.get('tanggal') or selected_date
        status = request.form.get('status')
        keterangan = request.form.get('keterangan')
        bukti_gambar = request.files.get('bukti_gambar')

        # Validasi input wajib
        if not nis or not status or not tanggal:
            error_message = "NIS, Tanggal, dan Status Kehadiran harus diisi."
            flash(error_message, "danger")
            return render_template('form.html', students=students, error_message=error_message, selected_nis=nis, today=today, selected_date=selected_date)

        # Cek duplikat absensi untuk nis dan tanggal yang dipilih
        import csv
        attendance_file = 'attendance.csv'
        jam = datetime.now().strftime('%H:%M:%S')
        duplicate = False
        try:
            with open(attendance_file, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    if row['NIS'] == nis and row['Tanggal'] == tanggal:
                        duplicate = True
                        break
        except FileNotFoundError:
            pass

        if duplicate:
            error_message = f"Absensi untuk siswa dengan NIS {nis} pada tanggal {tanggal} sudah ada."
            flash(error_message, "warning")
            return render_template('form.html', students=students, error_message=error_message, selected_nis=nis, today=today, selected_date=selected_date)

        # Cari nama siswa berdasarkan NIS
        student_name = next((s['Nama'] for s in students if s['NIS'] == nis), 'Siswa Tidak Ditemukan')
        kelas = next((s['Kelas'] for s in students if s['NIS'] == nis), '-')

        # Simpan file gambar jika ada
        gambar_filename = ''
        if bukti_gambar and bukti_gambar.filename:
            ext = os.path.splitext(bukti_gambar.filename)[1]
            gambar_filename = f"{nis}_{datetime.now().strftime('%Y%m%d%H%M%S')}{ext}"
            upload_folder = os.path.join('static', 'uploads')
            if not os.path.exists(upload_folder):
                os.makedirs(upload_folder)
            upload_path = os.path.join(upload_folder, gambar_filename)
            try:
                bukti_gambar.save(upload_path)
            except Exception as e:
                error_message = f"Gagal menyimpan gambar: {e}"
                flash(error_message, "danger")
            return render_template('form.html', students=students, error_message=error_message, selected_nis=nis, today=today, selected_date=selected_date)

        # Simpan data absensi ke file attendance.csv
        fieldnames = ['Tanggal', 'Jam', 'NIS', 'Nama', 'Kelas', 'Status', 'Keterangan', 'BuktiGambar']
        row = {
            'Tanggal': tanggal,
            'Jam': jam,
            'NIS': nis,
            'Nama': student_name,
            'Kelas': kelas,
            'Status': status,
            'Keterangan': keterangan,
            'BuktiGambar': gambar_filename
        }
        try:
            # Cek apakah file sudah ada dan header sudah sesuai
            file_exists = os.path.exists(attendance_file)
            with open(attendance_file, 'a', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                if not file_exists or os.stat(attendance_file).st_size == 0:
                    writer.writeheader()
                writer.writerow(row)
            success_message = f"Absensi untuk {student_name} ({nis}) berhasil disimpan."
            flash(success_message, "success")
        except Exception as e:
            error_message = f"Gagal menyimpan absensi: {e}"
            flash(error_message, "danger")
            success_message = None
        selected_nis = nis  # agar tetap terisi setelah submit

    return render_template('form.html', students=students, success_message=success_message, error_message=error_message, selected_nis=selected_nis, today=today, selected_date=selected_date)

# Halaman Laporan Absensi
@app.route('/laporan', methods=['GET', 'POST'])
def laporan():
    import csv
    from collections import defaultdict
    from datetime import datetime
    attendance_file = 'attendance.csv'
    start_date = session.get('start_date')
    end_date = session.get('end_date')

    if request.method == 'POST':
        start_date_input = request.form.get('start_date')
        end_date_input = request.form.get('end_date')
        if start_date_input and end_date_input:
            try:
                start_dt = datetime.strptime(start_date_input, '%Y-%m-%d')
                end_dt = datetime.strptime(end_date_input, '%Y-%m-%d')
                if start_dt > end_dt:
                    flash("Tanggal mulai tidak boleh lebih besar dari tanggal akhir.", "warning")
                    start_date = None
                    end_date = None
                else:
                    start_date = start_date_input
                    end_date = end_date_input
                    session['start_date'] = start_date
                    session['end_date'] = end_date
            except ValueError:
                flash("Format tanggal tidak valid. Gunakan YYYY-MM-DD.", "warning")
                start_date = None
                end_date = None
        else:
            # Show all if no dates selected
            session.pop('start_date', None)
            session.pop('end_date', None)
            start_date = None
            end_date = None
        return redirect(url_for('laporan'))

    selected_class = session.get('selected_class', 'All')
    laporan_harian = defaultdict(list)
    available_dates = set()
    try:
        with open(attendance_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                available_dates.add(row['Tanggal'])
                if (not start_date or row['Tanggal'] >= start_date) and (not end_date or row['Tanggal'] <= end_date) and (selected_class == 'All' or row['Kelas'] == selected_class):
                    laporan_harian[row['Tanggal']].append(row)
    except FileNotFoundError:
        pass
    # Sort records within each date by class order then by name
    for tanggal, records in laporan_harian.items():
        def sort_key(r):
            kelas = r.get('Kelas', '')
            nama = r.get('Nama', '').lower()
            class_index = CLASS_ORDER.index(kelas) if kelas in CLASS_ORDER else len(CLASS_ORDER)
            return (class_index, nama)
        laporan_harian[tanggal] = sorted(records, key=sort_key)
    # Urutkan tanggal terbaru ke atas
    laporan_harian = dict(sorted(laporan_harian.items(), reverse=True))
    available_dates = sorted(available_dates, reverse=True)
    if start_date and end_date:
        display_date = f"dari {start_date} hingga {end_date}"
    else:
        display_date = "Semua Tanggal"
    return render_template('laporan.html', laporan=laporan_harian, start_date=start_date, end_date=end_date, available_dates=available_dates, display_date=display_date, selected_class=selected_class)

# Halaman Tambah Siswa
@app.route('/tambah_siswa', methods=['GET', 'POST'])
def tambah_siswa():
    error_message = None
    success_message = None
    if request.method == 'POST':
        nis = request.form.get('nis')
        nama = request.form.get('nama')
        kelas = request.form.get('kelas')
        jenis_kelamin = request.form.get('jenis_kelamin')

        # Validasi input kosong
        if not nis or not nama or not kelas or not jenis_kelamin:
            error_message = "Semua field harus diisi, termasuk jenis kelamin."
            return render_template('tambah_siswa.html', error_message=error_message)

        # Cek duplikat NIS
        students = load_students()
        if any(s['NIS'] == nis for s in students):
            error_message = f"NIS {nis} sudah terdaftar."
            return render_template('tambah_siswa.html', error_message=error_message)

        # Tambahkan ke students.csv
        import csv
        fieldnames = ['NIS', 'Nama', 'Kelas', 'L/P']
        try:
            with open(CSV_FILE, 'a', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                # Tulis header jika file baru
                if f.tell() == 0:
                    writer.writeheader()
                writer.writerow({'NIS': nis, 'Nama': nama, 'Kelas': kelas, 'L/P': jenis_kelamin})
            success_message = f"Siswa {nama} dengan NIS {nis} berhasil ditambahkan."
        except Exception as e:
            error_message = f"Gagal menambah siswa: {e}"
            return render_template('tambah_siswa.html', error_message=error_message)

    return render_template('tambah_siswa.html', error_message=error_message, success_message=success_message)

@app.route('/hapus_siswa/<nis>', methods=['GET'])
def hapus_siswa(nis):
    import csv
    students = []
    found = False
    try:
        print(f"Attempting to delete student with NIS: {nis}")
        with open(CSV_FILE, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            fieldnames = reader.fieldnames
            for row in reader:
                if row['NIS'] != nis:
                    students.append(row)
                else:
                    found = True
        if found:
            with open(CSV_FILE, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(students)
            print(f"Student with NIS {nis} deleted successfully.")
            flash(f"Siswa dengan NIS {nis} berhasil dihapus.", "success")
        else:
            print(f"Student with NIS {nis} not found.")
            flash(f"Siswa dengan NIS {nis} tidak ditemukan.", "warning")
    except Exception as e:
        print(f"Error deleting student with NIS {nis}: {e}")
        flash(f"Gagal menghapus siswa: {e}", "danger")
    return redirect(url_for('index'))

# Halaman Edit Siswa - Tampilkan siswa per kelas dengan pagination
@app.route('/edit_siswa', methods=['GET'])
def edit_siswa():
    page = int(request.args.get('page', 1))
    if page < 1 or page > len(CLASS_ORDER):
        page = 1
    current_class = CLASS_ORDER[page - 1]
    students = load_students()
    students_in_class = [s for s in students if s.get('Kelas') == current_class]
    # Sort by name
    students_in_class = sorted(students_in_class, key=lambda s: s.get('Nama', '').lower())
    total_pages = len(CLASS_ORDER)
    return render_template('edit_siswa.html', students=students_in_class, current_class=current_class, current_page=page, total_pages=total_pages, class_order=CLASS_ORDER)

# Route untuk update data siswa
@app.route('/update_siswa', methods=['POST'])
def update_siswa():
    old_nis = request.form.get('old_nis')
    new_nis = request.form.get('nis')
    new_nama = request.form.get('nama')
    new_kelas = request.form.get('kelas')
    new_lp = request.form.get('lp')
    current_page = int(request.form.get('current_page', 1))

    # Validasi input
    if not old_nis or not new_nis or not new_nama or not new_kelas or not new_lp:
        flash("Semua field harus diisi.", "danger")
        return redirect(url_for('edit_siswa', page=current_page))

    if new_kelas not in CLASS_ORDER:
        flash("Kelas tidak valid.", "danger")
        return redirect(url_for('edit_siswa', page=current_page))

    students = load_students()
    # Cek duplikat NIS jika NIS berubah
    if new_nis != old_nis and any(s['NIS'] == new_nis for s in students):
        flash(f"NIS {new_nis} sudah terdaftar.", "danger")
        return redirect(url_for('edit_siswa', page=current_page))

    # Update students list
    updated = False
    for s in students:
        if s['NIS'] == old_nis:
            s['NIS'] = new_nis
            s['Nama'] = new_nama
            s['Kelas'] = new_kelas
            s['L/P'] = new_lp
            updated = True
            break

    if not updated:
        flash("Siswa tidak ditemukan.", "danger")
        return redirect(url_for('edit_siswa', page=current_page))

    # Save to CSV
    save_students(students)

    # Update attendance if NIS or Kelas changed
    if new_nis != old_nis or new_kelas != next((s['Kelas'] for s in students if s['NIS'] == new_nis), None):
        update_student_in_attendance(old_nis, new_nis=new_nis if new_nis != old_nis else None, new_kelas=new_kelas if new_kelas != next((s['Kelas'] for s in students if s['NIS'] == new_nis), None) else None)

    flash(f"Data siswa {new_nama} berhasil diupdate.", "success")
    return redirect(url_for('edit_siswa', page=current_page))

# Jalankan server Flask jika file ini dijalankan langsung
if __name__ == '__main__':
    app.run(debug=True)

