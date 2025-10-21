# AI Emotion‑Reactive Music Player — Concept Art Prompt Pack

This pack gives you production‑ready prompts and parameters to generate a cinematic, cyberpunk‑realism/semi‑anime concept image that visualizes an AI music player reacting to human emotion. It emphasizes neon holograms, moody lighting, and the central theme: technology translating feelings into color and rhythm.

---

## Creative intent

- A young person wearing headphones in a dark cyberpunk room
- Transparent AI HUD scans their face and shows mood chips: “Happy,” “Focused,” “Sad”
- Environment color and rhythm reacts to emotion (happy vs sad/tired)
- Tagline on the HUD: “Mood Synced – Feel the Music You Are.”
- Style: cinematic, futuristic, emotional; cyberpunk realism or semi‑anime, smooth gradients, vibrant holographic effects, reflective surfaces, volumetric glow

---

## Master prompt (universal)

A young person with over‑ear headphones sits in a dark cyberpunk loft, surrounded by glowing neon lights, holographic music visualizers, and translucent UI panels. In front of them floats a transparent AI interface that scans their face in soft beams, displaying mood indicators like “Happy,” “Focused,” and “Sad.” The room reacts to their emotion: when happy, the space blooms with bright orange, pink, and gold, upbeat music bars pulsing in sync; when sad or tired, the lighting shifts to deep blue and purple with softer, slower waveforms. The HUD reads: “Mood Synced – Feel the Music You Are.” The look is cinematic and futuristic with semi‑anime realism: smooth lighting gradients, volumetric fog, subtle bloom, glossy reflections on metal surfaces, vibrant holographic diffraction, and delicate caustic reflections. Composition: subject framed 1/3 from left, interface 1/3 from right, parallax layers of holograms, shallow depth of field (35mm, f/1.8), rim lights and screen‑space reflections, crisp details.

Include: intricate holographic UI glyphs, wireframe waveforms, spectral audio bars, facial scan mesh, bokeh neon city hints outside the window, cables and compact synth gear on desk, brushed metal, smoked glass, iridescent highlights. Mood is intimate yet high‑tech, emphasizing the emotional bond between human and AI‑generated sound.

---

## Composition breakdown (cheat sheet)

- Subject: young person in profile or 3/4 view, soft rim light on headphones, relaxed posture
- Environment: dark loft/small studio; neon signage, micro‑LED strips, reflective desk, window with distant city lights
- Foreground: floating holograms (music bars, waveform ribbons, spectrogram veil)
- Midground: transparent AI HUD panel aligned with face scan
- Background: reactive color wash + volumetric shafts; faint city skyline
- Camera/optics: 35mm, f/1.8, cinematic DOF, anamorphic hints, light bloom
- Materials: glass, polished metal, matte rubber, fabric, iridescent films

---

## Reactive color and rhythm palettes

- Happy palette: #FFB300 (gold), #FF6EC7 (neon pink), #FF7A00 (orange), accents #FFD166, #FFCA80
- Sad/tired palette: #476DFF (cobalt), #7A42FF (violet), #3F2B96 (deep indigo), accents #B0A8FF, #6EC1FF
- Rhythm: happy = faster/punchier bar animation; sad = slower/smoother waveform ribbons

---

## Model‑specific prompts and settings

### Stable Diffusion / SDXL (Automatic1111/Invoke/Kohya)

Prompt:
“Cinematic cyberpunk loft, young person wearing over‑ear headphones at desk, transparent AI HUD scanning their face, mood chips visible: Happy, Focused, Sad; holographic music visualizers surround them. Environment reacts to mood: HAPPY = bright orange, pink, gold; upbeat audio bars pulse; SAD = blue and purple, soft slow waveform ribbons. Tagline on HUD: ‘Mood Synced – Feel the Music You Are.’ Semi‑anime realism, smooth lighting gradients, volumetric neon glow, holographic diffraction, glass reflections, brushed metal desk, city lights bokeh outside window, shallow depth of field, 35mm, f/1.8, crisp details, screen‑space reflections, rim lighting.”

Negative prompt:
“low‑res, blurry, noisy, overexposed, underexposed, jpeg artifacts, dull, flat lighting, malformed face, extra limbs, disfigured hands, text artifacts, watermark, signature, frame, oversaturated glow, plastic skin, low detail, cartoonish unless stylized, duplicated subject.”

Recommended settings:
- Sampler: DPM++ 2M Karras (or DPM++ SDE Karras)
- Steps: 28–40
- CFG: 5.5–7.5
- Resolution: 1344×768 (16:9) or 1216×832 (widescreen SDXL‑friendly)
- Refiner (optional): SDXL Refiner 0.4–0.6 denoise
- LoRAs (optional): cyberpunk‑neon‑lighting; anime‑realism crossover at 0.6–0.8
- ControlNets (optional):
  - Face mesh/detector to stabilize scan alignment
  - Depth or normal map for layered holograms

Mood variations (prompt swap hints):
- HAPPY boost: “vibrant warm glow, gold/pink/orange, energetic pulsing bars, upbeat rhythm”
- SAD/TIRED boost: “deep blue/purple ambiance, gentle slow waveforms, introspective calm, soft diffusion”

Seeds: start with 123456789 for happy; 987654321 for sad, then iterate.

---

### Midjourney v6/v6.1

Prompt:
“AI emotion‑reactive music player | young person wearing over‑ear headphones in a dark cyberpunk loft, transparent AI HUD scanning face with mood chips (Happy, Focused, Sad), holographic music visualizers. Room reacts to mood: HAPPY = bright orange, pink, gold with upbeat pulsing bars; SAD/TIRED = deep blue, purple with soft slow waveforms. Tagline on HUD: ‘Mood Synced – Feel the Music You Are.’ Cinematic, semi‑anime realism, smooth lighting gradients, volumetric neon glow, reflective glass and metal, bokeh city lights, 35mm, shallow DOF, rim lighting, holographic diffraction, crisp details.”

Parameters:
- --ar 16:9
- --style raw (try without if too literal)
- --chaos 5–15 for exploration
- --weird 0–100 optional for stylization

Two runs: add “HAPPY warm gold/pink/orange glow, upbeat rhythm” vs “SAD/TIRED blue/purple glow, soft slow rhythm”.

---

### DALL·E / OpenAI Images

Instructional prompt:
“Create a cinematic cyberpunk‑realism concept image of a young person wearing headphones in a dark neon room. A transparent AI interface floats before them, scanning their face and showing mood indicators labeled Happy, Focused, and Sad. The environment reacts to emotion: for a HAPPY version use bright orange, pink, and gold with upbeat rhythmic music bars; for a SAD/TIRED version use blue and purple with a soft, slow waveform ribbon. Include the on‑screen line: Mood Synced – Feel the Music You Are. Emphasize smooth lighting gradients, glowing holograms, subtle reflections on glass and metal, and a semi‑anime aesthetic with shallow depth of field.”

Sizes: 1792×1024 (wide) or 1024×1024 (square). Generate two variants for happy and sad.

---

### Adobe Firefly / Leonardo / etc.

Use the master prompt text; enable:
- Photo/Art style: Cinematic / Cyberpunk
- Lighting: Neon, Volumetric, Glow/Bloom
- Materials: Glass, Metal, Holographic
- Depth of field: On
- Text overlay: Ensure exact tagline text is readable

---

## Quick toggles (copy/paste)

- HAPPY add‑on: “warm vibrant orange‑pink‑gold glow, upbeat pulsing audio bars, energetic rhythm, joyful focus”
- SAD/TIRED add‑on: “deep cobalt blue and violet ambiance, soft slow waveform ribbons, reflective quiet mood, gentle diffusion”

---

## Post‑processing tips

- Subtle bloom and halation on neon edges
- Add chromatic aberration and a faint film grain (5–10%)
- Dodge/burn to push rim light and HUD legibility
- If the tagline is soft, comp a vector overlay for crispness

---

## Usage

- Paste the model‑specific prompt into your generator with the associated settings.
- Produce at least two finals: one HAPPY, one SAD/TIRED.
- Ensure the tagline reads exactly: “Mood Synced – Feel the Music You Are.”