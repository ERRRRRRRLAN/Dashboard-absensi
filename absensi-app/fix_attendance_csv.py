import csv

csv_file = 'attendance.csv'

# Fieldnames yang benar
fieldnames = ['Tanggal', 'Jam', 'NIS', 'Nama', 'Kelas', 'Status', 'Keterangan', 'BuktiGambar']

# Baca semua data lama
rows = []
with open(csv_file, 'r', encoding='utf-8') as f:
    reader = csv.reader(f)
    all_rows = list(reader)

# Perbaiki header jika belum benar
header = all_rows[0]
if header != fieldnames:
    print('Header lama:', header)
    header = fieldnames
    print('Header diperbaiki:', header)

# Perbaiki setiap baris agar jumlah kolom sesuai fieldnames
for row in all_rows[1:]:
    # Tambah kolom kosong jika kurang
    while len(row) < len(fieldnames):
        row.append('')
    # Potong jika kelebihan kolom
    if len(row) > len(fieldnames):
        row = row[:len(fieldnames)]
    rows.append(row)

# Tulis ulang file dengan header dan kolom lengkap
with open(csv_file, 'w', newline='', encoding='utf-8') as f:
    writer = csv.writer(f)
    writer.writerow(header)
    writer.writerows(rows)

print('attendance.csv sudah diperbaiki!')
