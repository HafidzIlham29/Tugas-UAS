# Pre-Order Menu Kantin Kampus
Tugas Besar UAS Cloud Computing & Containerization

## Anggota
| Nama | NIM | Peran |
|---|---|---|
| Hafidz Ilham Wibowo | 101012330414 | Backend, Frontend, Docker, Nginx, k6, Jenkins |

## Arsitektur
```mermaid
flowchart LR
    U[Browser / k6] -->|port 8080| N[Nginx: UI + Load Balancer]
    subgraph app-net
        N --> B1[Backend 1]
        N --> B2[Backend N]
    end
    B1 --> V[(Volume canteen-orders-data)]
    B2 --> V
    G[GitHub] -->|Webhook via ngrok| J[Jenkins]
    J -->|Deploy| N
```

Alur status: Diterima → Dimasak → Siap Diambil

## Endpoint API
| Method | Endpoint | Fungsi |
|---|---|---|
| GET | /health | Cek aplikasi hidup |
| GET | /menu | Daftar menu |
| GET | /orders | Daftar pesanan |
| POST | /orders | Buat pesanan |
| PUT | /orders/{id}/status | Ubah status |
| DELETE | /orders/{id} | Hapus pesanan |

## Instalasi Lokal
```
git clone https://github.com/HafidzIlham29/Tugas-UAS.git
cd Tugas-UAS
docker compose up -d --build --scale backend=2
```
Buka http://localhost:8080

## Hasil Benchmark k6
Skenario: naik ke 50 VU (20 detik), naik ke 200 VU (30 detik), turun (10 detik).

| Metrik | 1 replika | 3 replika |
|---|---|---|
| Total permintaan | 70.058 | 184.530 |
| Throughput (RPS) | 1.167,7 | 3.075,6 |
| Latency p95 | 186,55 ms | 83,54 ms |
| Error rate | 8,57% | 0% |

Dengan 3 replika, throughput naik sekitar 2,6 kali dan tidak ada permintaan gagal. Pada 1 replika, target error di bawah 1% tidak tercapai pada beban ini.