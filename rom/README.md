# BlackHole Launcher untuk ROM

File di folder ini memasang BlackHole Launcher sebagai **launcher bawaan** dan **pengurus Recents/QuickSwitch** di ROM berbasis LineageOS (LineageOS, crDroid, Evolution X) maupun GSI. Hasilnya: gestur geser dan animasi Recents dipegang langsung oleh BlackHole, menggantikan Trebuchet/Launcher3.

## Isi folder

| File | Fungsi |
|---|---|
| `Android.bp` | Modul build: launcher sebagai priv-app, daftar izin, dan overlay Recents |
| `blackhole.mk` | Satu baris untuk memasukkan semuanya ke ROM |
| `permissions/privapp-permissions-app.blackhole.xml` | Daftar izin sistem yang dibutuhkan launcher |
| `overlay/` | Mengisi `config_recentsComponentName` supaya Android memakai BlackHole untuk Recents |
| `prebuilt/` | Tempat menaruh `BlackHoleLauncher.apk` (tidak ikut di-commit) |

## Cara pakai

### 1. Build APK launcher

Pakai varian **Github** dengan Quickstep, karena nama package-nya `app.blackhole`:

```bash
./gradlew assembleLawnWithQuickstepGithubRelease
```

Salin APK hasilnya ke `rom/prebuilt/BlackHoleLauncher.apk`. Bisa juga diunduh dari Artifacts di GitHub Actions.

### 2. Salin ke source ROM

```bash
cp -r rom/ ~/crdroid/vendor/blackhole
```

### 3. Masukkan ke makefile device/produk

Di makefile device (misalnya `device/xiaomi/<codename>/lineage_<codename>.mk`) atau makefile GSI, tambahkan:

```make
$(call inherit-product, vendor/blackhole/blackhole.mk)
```

### 4. Build ROM seperti biasa

```bash
source build/envsetup.sh
breakfast <codename>     # atau lunch sesuai ROM-mu
m bacon
```

## Cek setelah flash

```bash
# Harus menampilkan app.blackhole/com.android.quickstep.RecentsActivity
adb shell cmd overlay lookup android android:string/config_recentsComponentName

# Pastikan launcher terpasang sebagai priv-app
adb shell pm path app.blackhole
```

Di dalam launcher, menu Pengaturan > Quickstep tidak boleh menampilkan peringatan "tidak kompatibel".

## Kalau bootloop karena izin

LineageOS memakai `ro.control_privapp_permissions=enforce`. Kalau ada izin privileged yang belum terdaftar, HP tidak mau boot. Saat uji coba, ubah ke mode log di makefile:

```make
PRODUCT_SYSTEM_PROPERTIES += ro.control_privapp_permissions=log
```

Lalu cari izin yang kurang:

```bash
adb logcat | grep -i "privapp"
```

Tambahkan nama izin yang muncul ke `permissions/privapp-permissions-app.blackhole.xml`. Setelah lengkap, kembalikan ke `enforce`.

## Catatan

- `certificate: "platform"` menandatangani ulang APK dengan kunci platform ROM, sehingga izin level signature otomatis didapat. Akibatnya update launcher **harus lewat update ROM**, tidak bisa lewat APK biasa yang ditandatangani kunci lain.
- Kalau memakai varian lain (`play` = `app.blackhole.play`, `nightly` = `app.blackhole.nightly`), ubah nama package di `overlay/res/values/config.xml` dan `permissions/privapp-permissions-app.blackhole.xml`.
- File-file ini belum diuji pada build ROM sungguhan. Anggap sebagai titik awal.
