# Include from your device/product makefile:
#   $(call inherit-product, vendor/blackhole/blackhole.mk)

PRODUCT_PACKAGES += \
    BlackHoleLauncher \
    BlackHoleRecentsOverlay \
    privapp-permissions-app.blackhole.xml
