students = [
    {'NIS': '001', 'Nama': 'Andi', 'Kelas': 'X RPL 1'},
    {'NIS': '002', 'Nama': 'Budi', 'Kelas': 'X RPL 2'},
    {'NIS': '003', 'Nama': 'Cici', 'Kelas': 'XI RPL 1'},
    {'NIS': '004', 'Nama': 'Dewi', 'Kelas': 'X RPL 1'},
]

def filter_students(students, query):
    query = query.strip().lower()
    if not query:
        return students
    return [s for s in students if
            query in s.get('Nama', '').lower() or
            query in s.get('NIS', '').lower() or
            query in s.get('Kelas', '').lower()]

# Test cases
queries = ['andi', '002', 'x rpl 1', 'xi', 'budi', '']

for q in queries:
    filtered = filter_students(students, q)
    print(f"Query: '{q}' -> {[s['Nama'] for s in filtered]}")
