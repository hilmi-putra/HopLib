# HopLib • Catatan akhir

## Komputer Hilmi

Di folder HopLib asli, klik dua kali **Mulai.cmd** sekali. Berkas ini memakai Python lokal dalam .venv serta Erlang dan RabbitMQ portabel. Biarkan terminal terbuka. Saat broker baru dimulai, tunggu sekitar 20–60 detik. Buka http://127.0.0.1:8000 dan pastikan dua worker menampilkan READY. Bila browser terbuka terlalu cepat, muat ulang. Untuk menghentikan, tekan Ctrl+C pada terminal web dan kedua worker. Klik dua kali StopBroker.cmd setelah antrean kosong untuk menghentikan broker portabel.

## Komputer lain atau salinan Source_Code

Gunakan Windows dengan Python 3.12, Docker Desktop yang sudah aktif, dan koneksi internet untuk instalasi. Buka PowerShell di Source_Code. Pilihan Docker ini menggantikan broker portabel. Pakai satu broker saja.

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
docker compose up -d
docker compose logs -f rabbitmq
```

Tunggu sampai muncul completed with 3 plugins atau Server startup complete, lalu Ctrl+C untuk keluar dari log. Buka tiga terminal di Source_Code dan jalankan satu per terminal.

```powershell
.\.venv\Scripts\python app.py web
.\.venv\Scripts\python app.py validate
.\.venv\Scripts\python app.py notify
```

Pada komputer Hilmi dari dalam Source_Code gunakan ..\.venv\Scripts\python untuk ketiga perintah. Untuk menjalankan broker portabel secara terpisah, jalankan ..\Broker.cmd di terminal keempat. Setelah selesai memakai Docker, hentikan aplikasi dengan Ctrl+C lalu jalankan docker compose down.

## Frontend Next.js

Flask menyajikan hasil ekspor Next.js dari frontend/out pada port 8000. Berkas hasil build sudah disertakan. Untuk menjalankan aplikasi cukup ikuti langkah di atas. Gunakan filter Semua, Menunggu, Disetujui dan Ditolak pada panel aktivitas.

Untuk mengubah desain, edit frontend/app/page.js dan frontend/app/style.css. Dengan Node.js dan npm terpasang, jalankan dari Source_Code lalu muat ulang browser setelah build selesai.

```powershell
cd frontend
npm.cmd ci
npm.cmd run build
```

## Demo antrean

1. Buka http://127.0.0.1:15672 dengan akun demo lokal guest dan kata sandi guest. Pilih Queues and Streams. Angka bisa terlambat beberapa detik.
2. Biarkan web aktif, matikan validate dan notify dengan Ctrl+C. Ajukan Sistem Terdistribusi untuk 260631001. Lihat Menunggu dan Ready pada hoplib.validate.
3. Nyalakan validate. Status menjadi Disetujui dan hoplib.notify menunggu. Nyalakan notify untuk menampilkan pesan Buku siap dibaca. Cocokkan ID di log SEND dan RECV.
4. Ulangi buku yang sama, coba 260631003 (nonaktif), 260631009 (tidak terdaftar), atau 260631002 dengan Algoritma (stok nol). Anggota aktif 260631001 dan 260631002 masing-masing boleh meminjam dua judul.
5. Data demo menetap. Untuk memulai dari awal, kosongkan pekerjaan dengan menjalankan kedua worker sampai Ready dan Unacked nol. Hentikan ketiga proses Python lalu ganti nama hop.db menjadi hop-cadangan.db yang belum ada. Mulai kembali.

## Uji otomatis

Biarkan broker aktif dan hentikan aplikasi agar port 8000 bebas. Di Source_Code jalankan ..\.venv\Scripts\python test_flow.py pada komputer Hilmi atau .\.venv\Scripts\python test_flow.py pada instalasi baru. Harapkan PASS 01 hingga 12. Uji menjalankan proses sementara, menggunakan database sementara dan antrean unik, serta menulis web.log, validate.log, notify.log. Bila gagal, cek port, log, lokasi Python, dan kesiapan broker. Jangan gunakan mode python -O karena menonaktifkan assert.

## Batas demo dan pengumpulan

Dashboard lokal memperlihatkan 50 pengajuan terakhir semua anggota. Gunakan data contoh. Notifikasi muncul di aplikasi. Belum ada autentikasi, pengembalian buku atau pengiriman surel. Jika konfirmasi broker gagal, periksa riwayat sebelum mengajukan lagi.

Rekam tutorial praktik terpisah dari presentasi. Tutorial mencakup kasus, alasan RabbitMQ, instalasi, konfigurasi, struktur kode, producer, consumer, demonstrasi pesan, pengujian dan hasil. Presentasi mencakup identitas, masalah, manfaat, arsitektur, demo, analisis dan kesimpulan dengan penjelasan sendiri. Pastikan kasus berbeda dari teman sekelas. Lengkapi kelas, dosen dan tautan di Word, ekspor ulang PDF, perbarui dua file tautan, periksa akses dosen dan unggah folder sesuai format LMS.
