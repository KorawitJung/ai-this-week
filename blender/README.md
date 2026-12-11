# 3D renders

Photoreal but abstract 3D stills and short videos, rendered headless with Blender. This is kept apart from the news clip on purpose: `pipeline/make_clip.py` doesn't use these files yet. Nothing here goes into a clip until the owner decides it should.

```bash
# still, 1080x1920
blender -b -P blender/layers.py -- blender/out/layers.png 100 96
# 4 s video at half size (Cycles, about 30 s a frame on CPU), then to MP4
blender -b -P blender/layers.py -- blender/out/frames/f_####.png 50 24 0 96
ffmpeg -framerate 24 -i blender/out/frames/f_%04d.png -vf "scale=1080:1920:flags=lanczos,format=yuv420p" -c:v libx264 -crf 18 blender/out/layers.mp4
```

What makes it read as real, learned from the obsidiandiffusion reel: a warm key light and a cool rim light (never flat light), volumetric fog, roughness varied with noise, then AgX tone. Blender renders 9:16 directly, so nothing is cropped the way a Gemini video has to be.

Rules carried over from the clip: show an abstract idea from the news, never the event, a place, a product, a logo or a person. If a render is ever added to a clip, it needs the `สร้างด้วย AI` label like every AI-made picture.

`out/` is ignored by git.
