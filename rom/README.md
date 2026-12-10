# BlackHole Launcher in a ROM

The files in this folder ship BlackHole Launcher as the **default launcher** and the **Recents/QuickSwitch provider** in LineageOS-based ROMs (LineageOS, crDroid, Evolution X) and GSIs. Gesture navigation and Recents animations are then handled by BlackHole directly, replacing Trebuchet/Launcher3.

## What's in this folder

| File | Purpose |
|---|---|
| `Android.bp` | Build modules: the launcher as a priv-app, its permission allowlist, and the Recents overlay |
| `blackhole.mk` | One line to add everything to a ROM |
| `permissions/privapp-permissions-app.blackhole.xml` | System permissions the launcher needs |
| `overlay/` | Sets `config_recentsComponentName` so Android uses BlackHole for Recents |
| `prebuilt/` | Where `BlackHoleLauncher.apk` goes (not committed) |

## How to use

### 1. Build the launcher APK

Use the **Github** flavor with Quickstep, whose package name is `app.blackhole`:

```bash
./gradlew assembleLawnWithQuickstepGithubRelease
```

Copy the resulting APK to `rom/prebuilt/BlackHoleLauncher.apk`. You can also download it from the Artifacts of a GitHub Actions run.

### 2. Copy into your ROM source

```bash
cp -r rom/ ~/crdroid/vendor/blackhole
```

### 3. Add it to your device or product makefile

In your device makefile (for example `device/xiaomi/<codename>/lineage_<codename>.mk`) or your GSI makefile, add:

```make
$(call inherit-product, vendor/blackhole/blackhole.mk)
```

### 4. Build the ROM as usual

```bash
source build/envsetup.sh
breakfast <codename>     # or lunch, depending on your ROM
m bacon
```

## Checks after flashing

```bash
# Should print app.blackhole/com.android.quickstep.RecentsActivity
adb shell cmd overlay lookup android android:string/config_recentsComponentName

# The launcher should be installed as a priv-app
adb shell pm path app.blackhole
```

Inside the launcher, Settings > Quickstep should not show an "incompatible" warning.

## Bootloop caused by permissions

LineageOS uses `ro.control_privapp_permissions=enforce`. If a privileged permission is missing from the allowlist, the device won't boot. While testing, switch to log mode in your makefile:

```make
PRODUCT_SYSTEM_PROPERTIES += ro.control_privapp_permissions=log
```

Then look for the missing permissions:

```bash
adb logcat | grep -i "privapp"
```

Add each permission it reports to `permissions/privapp-permissions-app.blackhole.xml`. Once the list is complete, switch back to `enforce`.

## Notes

- `certificate: "platform"` re-signs the APK with the ROM's platform key, so signature-level permissions are granted automatically. As a result, launcher updates **must ship as ROM updates**; an APK signed with a different key can't update it.
- If you ship another flavor (`play` = `app.blackhole.play`, `nightly` = `app.blackhole.nightly`), change the package name in `overlay/res/values/config.xml` and `permissions/privapp-permissions-app.blackhole.xml`.
- These files haven't been tested in a real ROM build yet. Treat them as a starting point.
