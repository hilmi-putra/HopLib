# HopLib

Perpustakaan digital dengan antrean validasi dan notifikasi peminjaman buku menggunakan RabbitMQ.

![Katalog HopLib dengan data contoh](docs/Koleksi.png)

## Menjalankan setelah clone

Gunakan Python 3.12 dan Docker Desktop yang sudah aktif. Di PowerShell dari folder utama proyek jalankan

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r Source_Code\requirements.txt
docker compose -f Source_Code\compose.yaml up -d
docker compose -f Source_Code\compose.yaml logs -f rabbitmq
```

Setelah broker siap, tekan Ctrl+C untuk keluar dari log, lalu jalankan `.\Start.cmd`. Launcher mendeteksi broker pada port 5672 dan menjalankan web serta kedua worker. Hasil build Next.js sudah disertakan.

- [Dashboard HopLib](http://127.0.0.1:8000)
- [RabbitMQ Management](http://127.0.0.1:15672)
- [Panduan demo, pengujian dan build frontend](Source_Code/README.md)

Coba NPM demo 260631001 dan buku Sistem Terdistribusi. Gunakan data contoh karena dashboard lokal menampilkan riwayat semua anggota.

## Alur pesan

Web Flask menerbitkan JSON ke `hoplib.validate`. Validator memeriksa anggota, duplikasi, batas pinjaman dan ketersediaan buku di SQLite. Hasilnya diterbitkan ke `hoplib.notify` agar worker notifikasi dapat memperbarui dashboard.

## Pengujian dan penghentian

Hentikan ketiga proses Python dengan Ctrl+C. Biarkan broker aktif dan jalankan `.\.venv\Scripts\python Source_Code\test_flow.py` untuk uji integrasi. Port 8000 harus bebas. Untuk uji antarmuka gunakan Microsoft Edge, pasang Playwright dengan `.\.venv\Scripts\python -m pip install playwright` lalu jalankan `.\.venv\Scripts\python check_ui.py`.

Hentikan broker Docker dengan `docker compose -f Source_Code\compose.yaml down`. Skrip Broker.cmd dan StopBroker.cmd hanya untuk instalasi portabel dengan runtime Erlang dan RabbitMQ terpisah.
