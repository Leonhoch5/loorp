The private key that signs updates over Bluetooth is not in this project. Never commit one.

Make your own: `imgtool keygen -t ecdsa-p256 -k firmware/keys/my_key.pem`

Then build with it: `sh firmware/build.sh firmware/keys/my_key.pem`, and flash the band once by wire with the new `band_with_update.hex`.
