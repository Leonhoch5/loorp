# How the pictures are made

Everything runs on a normal computer without a graphics card. Work folder: `/tmp/loorp/r`.

1. Board models: `kicad-cli pcb export glb hardware/band/loorp_wired_band.kicad_pcb -o /tmp/loorp/r/band_full.glb --force --subst-models --include-tracks --include-pads --include-zones --include-silkscreen --include-soldermask --no-dnp`
2. Pod and head from the CAD: `python export_mesh.py /tmp/loorp/r/mesh` (Python with cadquery)
3. Programs: `g++ -O3 -march=native -ffast-math -std=c++17 -pthread tracer.cpp -o /tmp/loorp/r/tracer`, the same for `denoise.cpp`
4. One view: `python3 views.py hero 2400 44 _f` (view, width, samples, ending). Views: hero, three_quarter, top, side, underside, charging, complete, exploded
5. Last step: `python3 finish.py /tmp/loorp/r ../renders` calms the paper background and writes the note "Not a photo" into the corner

`tracer.cpp` path tracer, `denoise.cpp` noise filter, `scene.py` materials and light, `strap.py` the woven strap, `views.py` cameras.
