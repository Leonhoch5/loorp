The private key that signs wireless updates is not in this project. Never commit one.

Make your own: `imgtool keygen -t ecdsa-p256 -k firmware/keys/my_key.pem`

Then build with it: add `-DSB_CONFIG_BOOT_SIGNATURE_KEY_FILE=\"/full/path/my_key.pem\"` to the sysbuild build, and flash the band once by wire with the new `band_with_update.hex`.
