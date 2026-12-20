# AI TRADING PRO X

Dashboard web responsif untuk HP. Mengambil data publik melalui Yahoo Finance:
- GOLD: `GC=F` (kontrak futures emas, bukan harga broker HFM/XAUUSD persis)
- US100: `NQ=F` (Nasdaq 100 futures sebagai proksi, bukan CFD US100 broker)

## Jalankan di komputer
1. Install Python 3.10 atau lebih baru.
2. Ekstrak folder ini.
3. Buka terminal di folder project.
4. Jalankan:
   `pip install -r requirements.txt`
5. Jalankan:
   `python app.py`
6. Buka `http://127.0.0.1:5000`

## Agar bisa dibuka dari HP lewat internet (Render)
1. Buat repository GitHub baru dan upload tiga file: `app.py`, `requirements.txt`, `render.yaml`.
2. Di Render, pilih New > Blueprint, lalu hubungkan repository tersebut.
3. Tunggu proses deploy selesai; buka alamat `.onrender.com` dari HP.
4. Layanan gratis dapat tidur saat tidak dipakai dan perlu beberapa saat untuk aktif kembali.

## Batasan data
- Data Yahoo Finance adalah data publik dan dapat tertunda, dibatasi, atau tidak tersedia.
- Interval 1 menit memiliki riwayat sangat pendek; data bisa gagal sewaktu-waktu.
- H4 dibentuk dengan menggabungkan candle 1 jam.
- Ini dashboard edukasi, bukan sinyal yang dijamin benar, bukan nasihat keuangan, dan tidak mengirim order ke broker.
- Jangan gunakan output ini sebagai dasar transaksi uang sungguhan. Uji dengan simulasi terlebih dahulu.
