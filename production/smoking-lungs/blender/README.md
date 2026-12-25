# Blender scripts: Scenes 3–8
**Dr of 3D Animation – How Cigarette Smoking Damages the Lungs**

These Python scripts build Scenes 3 to 8 procedurally in Blender. They create the geometry, materials, animation, cameras and lights, then save a `.blend` file and, optionally, render it. You don't need to download any models.

Requirements: a desktop or laptop with **Blender 4.2 LTS or newer** (tested on 4.5 LTS). The scripts can't run on a phone.

## Files

| File | Scene | Timeline | Frames |
|---|---|---|---|
| `dr3d_common.py` | Shared helpers (keep it in the same folder) | – | – |
| `scene3_smoke_enters.py` | 3 – Smoke enters the body | 8.90–17.76 s | 267–532 |
| `scene4_cilia.py` | 4 – Lining and cilia damage | 17.76–30.12 s | 533–903 |
| `scene5_mucus.py` | 5 – Mucus accumulation | 30.12–36.34 s | 904–1089 |
| `scene6_alveoli.py` | 6 – Inflammation and alveoli | 36.34–44.72 s | 1090–1341 |
| `scene7_copd_cancer.py` | 7 – COPD and cancer (three plinths) | 44.72–51.72 s | 1342–1551 |
| `scene8_final_warning.py` | 8A–8C – Split screen and particle dissolve | 51.72–62.40 s | 1552–1871 |
| `render_all.sh` / `render_all.bat` | Render everything in order | – | – |

Frame numbers are **absolute** (seconds × 30), so every clip lines up with the voiceover timeline. Each MP4 starts exactly at its scene's start time.

Not made in Blender: Scenes 1 and 2, and the host outro 8D (62.40–64.76 s). Those are the AI-generated shots from the production plan.

## How to run

Open a terminal in this folder and run:

```bash
# 1. Build only (creates blend/<scene>.blend so you can open and tweak it)
blender -b -P scene4_cilia.py

# 2. Quick preview render (half resolution, 16 samples)
blender -b -P scene4_cilia.py -- --preview --render

# 3. Final render (1080x1920, 30 fps, MP4) using the GPU
blender -b -P scene4_cilia.py -- --render --gpu

# Scene 8 needs two renders (for the split screen)
blender -b -P scene8_final_warning.py -- --variant healthy --render --gpu
blender -b -P scene8_final_warning.py -- --variant damaged --render --gpu
```

On Windows, use the full path to Blender, for example
`"C:\Program Files\Blender Foundation\Blender 4.5\blender.exe" -b -P scene4_cilia.py -- --render --gpu`

Or just run `render_all.sh` (Mac/Linux) or `render_all.bat` (Windows). If Blender isn't on your PATH, edit the path at the top of the file first.

### Options (after the lone `--`)

| Option | Meaning |
|---|---|
| `--render` | Render the animation after building |
| `--preview` | Half resolution and 16 samples, for checking timing and framing |
| `--gpu` | Use the GPU for Cycles (OptiX, CUDA, HIP, Metal or oneAPI, whichever works) |
| `--engine eevee` | Use Eevee instead of Cycles (much faster, see notes) |
| `--samples N` | Cycles samples (default 128) |
| `--png` | Write a PNG sequence instead of an MP4 |
| `--frames A-B` | Render only part, for example `--frames 600-660` |
| `--still F` | Render one frame to PNG (good for checking a look) |
| `--out DIR` | Output folder (default `renders/`) |

Outputs:
- `renders/<scene>.mp4` (H.264, no audio)
- `blend/<scene>.blend`, which you can open to adjust anything by hand

## Render time (be realistic)

I measured preview quality (half resolution, 16 samples) on a 4-core CPU at **10–40 seconds per frame**. Full quality is about 30 times more work. There are about 1,800 frames in total.

| Hardware | Full quality (Cycles, 128 samples) | Total for Scenes 3–8 |
|---|---|---|
| 4–8 core CPU only | 5–20 min per frame | **days** (not practical) |
| Mid-range NVIDIA RTX GPU (`--gpu`) | ~15–60 s per frame | roughly 8–25 hours |
| Eevee (`--engine eevee`) | a few seconds per frame | 1–3 hours |

Suggestions:
- Always run `--preview` first and check the MP4 against the voiceover.
- To save time, try `--samples 64` with `--gpu`. The denoiser cleans up most of the noise.
- Eevee is the fastest option. I could only test with Cycles, so check an Eevee preview before committing to it. Volumes (Scene 3 smoke) and glass look different in Eevee.

## What each scene builds

- **Scene 3:** A glass body with a continuous airway tube: lips, mouth with a tongue bulge, throat, vocal folds, then a trachea with C-shaped cartilage rings (smooth back wall) into the right main bronchus. A volumetric smoke stream follows a moving "smoke front". About 1,800 amber particles flare at 14.1–14.6 s. A second camera pulls out through the wall to the full torso while grey haze spreads down the bronchial tree and into the lungs. The cameras switch automatically using timeline markers.
- **Scene 4:** Macro airway lining where amber particles land and the tissue becomes irritated. Then a powers-of-ten plunge to a carpet of about 30,000 cilia, animated with Geometry Nodes: coordinated metachronal waves with an asymmetric stroke carry the mucus film and trapped debris. In 4C the same cilia lose rhythm, slow down, bend, shorten and partly lie flat, and the mucus stops. Everything is deterministic, so there's nothing to bake.
- **Scene 5:** A bronchus tunnel. Yellow-grey mucus pools grow on the walls using animated metaballs, tar specks appear trapped in them, and the airway narrows using a shape key. The camera's lane stays clear.
- **Scene 6:** A bronchiole whose walls turn deep red and swell, with dilated vessels and crawling immune cells. It opens into a cluster of about 40 alveoli with a capillary net and a blue-to-red gas-exchange glow, all breathing. One region then merges into larger floppy spaces (emphysema, using metaballs), loses its capillary glow and sags instead of recoiling.
- **Scene 7:** A dark gallery with three plinths: healthy lungs; emphysema lungs that are over-inflated, pale, blotchy and covered in bullae, with shallow breathing; and lungs with a tumour in the right upper lobe, where a cut-away window opens onto abnormal cells dividing. From 50.4 s an amber "risk" light rises behind all three plinths.
- **Scene 8:** A full glass body with softly glowing lungs. It is rendered twice, with healthy and tar-stained lungs, for the split screen. The healthy lungs brighten on "bachaaiye" and the damaged render fades to black. The body then dissolves from the bottom up into particles that turn brand orange and sweep toward the lens as the wipe into the host shot.

## Honest limitations

- **The anatomy is procedural:** the body, lungs and airways are generated from maths, not sculpted. They're anatomically sensible (lobes, fissures, cardiac notch, bronchial branching, cartilage rings), but they won't match a hand-sculpted medical model up close. The glass body is a smooth mannequin on purpose, so the organs stay the focus.
- **For hero quality,** you can import a detailed open anatomy model and give it the materials these scripts create. Two options: **Z-Anatomy** (a free Blender anatomy atlas, CC BY-SA) or **BodyParts3D** (CC BY-SA). Check the licence terms (attribution) before publishing.
- **The smoke is a shader volume,** not a fluid simulation. It renders reliably and quickly, but it won't swirl like Mantaflow smoke.
- **Speeds are slowed for the eye:** the cilia beat about 2 times per second (real cilia beat 10–15 times), and breathing is slow.
- **Testing:** every scene was built and test-rendered with Cycles at preview quality in Blender 4.5. I haven't rendered full-quality frames, and I haven't run Eevee.
- **No text anywhere,** as the brief requires.

## Putting it together in CapCut

1. Import the MP4s in order. Each starts exactly at its scene's time (Scene 4 at 17.76 s, and so on).
2. **Scene 3, start:** cross-dissolve the AI smoker close-up into the start of Scene 3 over about 0.4 s.
3. **Scene 8 split screen:**
   - Put `scene8_final_warning_healthy.mp4` on the main track at 51.72 s.
   - Put `scene8_final_warning_damaged.mp4` as an overlay at 53.80 s.
   - Mask the overlay: Mask → Split, keep the right half, feather about 3%.
   - Fade the overlay out at 59.5 s.
4. Lay the AI host shot (8D) from 62.40 s. The orange particle sweep works as the transition.
