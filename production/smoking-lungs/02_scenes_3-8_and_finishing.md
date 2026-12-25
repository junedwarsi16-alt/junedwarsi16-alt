# Dr of 3D Animation: How Cigarette Smoking Damages the Lungs
## Production Bible, Part 2: Scenes 3–8, Sound, Transitions and Mobile Edit

Format: 9:16 vertical, 1080 × 1920, 30 fps. Master audio: 64.76 s.
Scenes 1–2: approved (see Part 1).
No video has been rendered. Everything below is a plan with prompts.

---

## 0. Rules that apply to every anatomy scene (3–8)

### 0.1 Look
- **World:** dark, deep teal-black void (#03080A), soft volumetric haze, no visible studio.
- **Anatomy:** a "glass body". The skin is a clear, faintly blue-tinted shell (10–15% opacity, fresnel-edge glow). The organs inside are realistic, not neon.
- **Colour code (keep it identical in every shot):**
  - Healthy tissue: natural moist pinks and reds
  - Smoke and toxins: dirty grey-yellow smoke, carrying **amber-brown particles** (tar)
  - Inflammation: deeper, angrier red, with swelling
  - Damage: pale grey, brown staining, thinning
  - Oxygen exchange: soft cool-blue to warm-red glow in capillaries
  - Orange is reserved for the host and the brand
- **Lighting:** a soft key from the top-left, a cool rim from behind, and subsurface scattering on all tissue so it looks wet and alive. Inside the airways, a "travelling light" moves with the camera (like an endoscope), plus a soft bounce.
- **Camera:** always moving slowly and continuously. No hard jumps. Macro shots use a very shallow depth of field.
- **No text, labels, arrows, subtitles or watermarks** on screen. The narration explains, and the visuals show.

### 0.2 Scientific accuracy guardrails
- Airway order: mouth → throat (pharynx) → voice box (larynx) → windpipe (trachea, C-shaped cartilage rings) → left and right main bronchi → smaller bronchi → bronchioles → alveoli.
- The airway lining has hair-like **cilia** covered by a thin **mucus layer**. Healthy cilia beat in coordinated waves that push mucus *upward*, toward the throat (the "mucociliary escalator").
- Smoking **slows and disorganises** cilia, reduces their number, and makes mucus glands produce **more, thicker mucus**.
- Inflammation brings immune cells (macrophages, neutrophils). Their enzymes break down the elastic walls of the alveoli. In **emphysema**, alveolar walls are destroyed, small sacs merge into large floppy spaces, elastic recoil is lost, and gas exchange falls.
- Damage is **gradual and patchy**. Never show the whole lung turning black at once.
- Cancer is shown as a **conceptual** mass and as cells dividing abnormally. It is a *risk*, not a certainty.

### 0.3 How to make these on a phone
1. **Generate a still keyframe first** with an image model (any app that does photoreal images). Check it against a real anatomy reference image before animating. Reject anything with wrong structures or garbled text.
2. **Animate it with image-to-video** (Kling, Veo/Flow, Runway, Hailuo). Use **low-to-medium motion** settings for anatomy, because high motion warps structures.
3. Generate **2–4 takes per shot** and keep the best one.
4. Append the negative prompt below to every anatomy prompt, if the app has a negative-prompt field:
```
text, labels, letters, watermark, logo, cartoon, low poly, plastic look, neon colours, gore, blood splatter, distorted anatomy, extra organs, flicker, morphing shapes, jump cut
```

**Blender alternative (for later on a desktop):** Scenes 3–8 are the best candidates for Blender. The airway fly-through, cilia field, mucus and alveoli can be built procedurally with Python and give fully controlled, accurate results. Say the word and I'll write those scripts scene by scene. They need a desktop to run and render.

---

## SCENE 3 – SMOKE ENTERS THE HUMAN BODY
**8.90–17.76 s (frames 267–533), 8.86 s**
Narration: *"Darasal, jab aap cigarette ka dhuaan andar kheenchte hain, toh usmein maujood hazaaron haanikaarak chemicals aapke shwasan tantra mein pravesh kar jaate hain."*

### Shot list
| Shot | Time | Frames | Words | Camera | Visual |
|---|---|---|---|---|---|
| 3A | 8.90–11.20 | 267–336 | "Darasal, jab aap cigarette ka dhuaan…" | Continues the whip-pan from Scene 2. Close side profile of the head, slow push toward the lips | The smoker's real face **dissolves into the glass-body version** (skin turns transparent from the mouth outward). Skull, tongue, nasal cavity, throat and windpipe become visible. At **11.0** ("dhuaan") a stream of smoke flows in through the lips |
| 3B | 11.20–13.50 | 336–405 | "…andar kheenchte hain, toh usmein…" | Camera **enters the mouth** and follows the smoke like a drone: over the tongue, down past the epiglottis, through the vocal cords | Smoke swirls realistically in the throat. Wet, glistening pink tissue lit by the travelling light |
| 3C | 13.50–15.80 | 405–474 | "…maujood hazaaron haanikaarak chemicals…" | Gliding down the **trachea**. The ribbed cartilage rings pass by like a tunnel | At **14.1–14.6** the camera racks focus into the smoke itself. It is full of countless tiny particles and droplets, which **glow toxic amber** for a moment (the "chemicals"), then settle back to dirty brown |
| 3D | 15.80–17.76 | 474–533 | "…aapke shwasan tantra mein pravesh kar jaate hain." | At **15.9** ("shwasan tantra") the camera **pulls out through the trachea wall** to an exterior chest view, then pushes back in toward one bronchus | Wide reveal: the whole respiratory tree inside the glass torso (trachea, both bronchi branching like an upside-down tree, both lungs). Grey haze **spreads branch by branch** into both lungs. The last frames push into the wall of a bronchus, which leads into Scene 4 |

### Prompts
**3A keyframe:**
```
Photorealistic medical visualization, vertical 9:16. Side profile of an adult man's head and neck rendered as a transparent glass-like body: faint blue-tinted clear skin with glowing fresnel edges, revealing realistic anatomy inside — skull, tongue, nasal cavity, pharynx, larynx and the top of the trachea in moist natural pink tones. A thin stream of grey smoke enters between the lips. Deep teal-black background, soft volumetric haze, soft top-left key light, subsurface scattering on tissue. Premium medical documentary, anatomically accurate.
```
**3A video:** `The real human face slowly turns transparent from the lips outward, revealing the anatomy beneath. Grey smoke flows in through the lips into the mouth. Very slow push-in. Smooth, no morphing of anatomy. No text.`

**3B video:** `First-person camera flying through the inside of a human mouth and throat, following a swirling stream of grey cigarette smoke over the tongue, past the epiglottis and between the vocal cords. Wet glistening pink tissue lit by a soft moving light like an endoscope. Smooth continuous motion, photorealistic medical visualization, vertical 9:16, no text.`

**3C video:** `Smooth fly-through down a realistic human trachea: ribbed C-shaped cartilage rings, moist pink lining. Grey smoke drifts ahead of the camera; focus shifts into the smoke revealing thousands of tiny particles and droplets that briefly glow amber, then dim to dirty brown. Endoscope-style travelling light, shallow depth of field, photorealistic, no text.`

**3D video:** `Camera pulls back out of the airway to reveal a transparent glass human torso with the full respiratory tree inside — trachea, left and right bronchi branching into both lungs, realistic pink tissue. Grey smoke haze spreads down the branches into both lungs. Then the camera slowly pushes in toward one bronchus. Dark teal-black background, cinematic, anatomically accurate, no text.`

### Lighting and sound
- Lighting: as in §0.1. Inside the trachea the travelling light is warm-white (4500K). The exterior reveal uses a cool rim to outline the torso.
- Sound: wet, airy inhale whoosh (9.0–11.5), a low "tunnel" rumble inside the trachea (12–15.8), a granular fizz on the amber glow (14.1), and a deep "reveal" swell on the pull-out (15.9).

---

## SCENE 4 – DAMAGE TO THE LINING AND CILIA
**17.76–30.12 s (frames 533–904), 12.36 s**
Narration: *"Ye chemicals phephdon ki suraksha karne waali parat ko nuksaan pahunchaate hain, aur unke andar maujood chhote-chhote baalon jaisi sanrachnaaon, jinhein cilia kehte hain, unki kaaryakshamta ko kamzor kar dete hain."*

### Shot list
| Shot | Time | Frames | Words | Camera | Visual |
|---|---|---|---|---|---|
| 4A | 17.76–22.00 | 533–660 | "Ye chemicals… suraksha karne waali parat ko nuksaan pahunchaate hain," | Macro, slow lateral glide over the airway surface | At **19.4–20.4** a healthy moist pink lining, glistening under a thin clear mucus film. Amber-brown smoke particles drift down and **land on it**. At **20.9** ("nuksaan") the surface reacts: patches turn dull and irritated, slightly darker, and the film becomes uneven |
| 4B | 22.00–26.90 | 660–807 | "…aur unke andar maujood chhote-chhote baalon jaisi sanrachnaaon, jinhein cilia kehte hain," | **Zoom down to cell scale** (a "powers of ten" style plunge into the surface), then a slow orbit | A dense **forest of healthy cilia** on column-shaped cells, beating in smooth coordinated **waves** (like wind across a wheat field), carrying the mucus layer and trapped dust *in one direction* (upward). Hero framing at **26.1** ("cilia") |
| 4C | 26.90–30.12 | 807–904 | "…unki kaaryakshamta ko kamzor kar dete hain." | **The same camera position as the end of 4B** (critical for comparison), then a very slow push | Smoke particles rain onto the cilia. The waves **lose rhythm**, beating becomes slow and out of sync, some cilia bend, shorten or lie flat, and there are bare patches. At **28.7** ("kamzor") the beating nearly **stalls** and the mucus layer stops moving |

**Tip:** make 4B and 4C from **one continuous generation**, or use the last frame of 4B as the first frame of 4C, so the viewer sees the *same* cilia go from healthy to impaired.

### Prompts
**4A video:** `Macro cinematic shot gliding over the inner lining of a human airway: moist pink tissue with a thin glistening clear mucus film. Amber-brown microscopic smoke particles slowly drift down and settle on the surface; the tissue gradually becomes dull, irritated and slightly darker in patches. Shallow depth of field, soft travelling light, photorealistic medical visualization, vertical 9:16, no text.`

**4B keyframe:**
```
Photorealistic microscopic 3D medical visualization, vertical 9:16. A dense field of healthy cilia — thin hair-like projections on the surface of tall columnar epithelial cells lining a human airway — covered by a thin translucent mucus layer with tiny trapped dust particles. Soft pink and cream tones, subsurface scattering, delicate volumetric light from above, very shallow depth of field, macro lens look. Scientifically accurate, premium documentary, no text.
```
**4B video:** `The camera plunges from the airway surface down to cellular scale and slowly orbits a forest of cilia. The cilia beat rapidly in smooth coordinated metachronal waves, like wind moving across a wheat field, pushing the translucent mucus layer and trapped particles steadily in one direction. Smooth, realistic, no text.`

**4C video:** `Same cilia field, same camera angle. Amber-brown smoke particles fall onto the cilia. Their coordinated waves break down: beating becomes slow, irregular and out of sync, some cilia bend, shorten and lie flat, leaving bare patches. The mucus layer slows and stops moving. Slow push-in, photorealistic microscopic medical visualization, no text.`

### Sound
- A soft wet surface texture (4A), a gentle granular "patter" as particles land (18.5–21), and a delicate, rhythmic soft "swish" pulse for the healthy cilia (22–26.9, synced to the visible waves).
- At 26.9 the rhythmic pulse **slows down and detunes** (pitch it down 1–2 semitones with a slight stutter). At 28.7 the pulse drops out, leaving a low drone.

---

## SCENE 5 – MUCUS ACCUMULATION
**30.12–36.34 s (frames 904–1090), 6.22 s**
Narration: *"Ab jab ye cilia theek se kaam nahin karte, toh phephdon mein balgam aur haanikaarak kan jama hone lagte hain."*

### Shot list
| Shot | Time | Frames | Words | Camera | Visual |
|---|---|---|---|---|---|
| 5A | 30.12–32.70 | 904–981 | "Ab jab ye cilia theek se kaam nahin karte," | Pull up from cell scale to airway scale, then begin a slow forward travel along a bronchus | The stalled, flattened cilia from 4C are seen from slightly higher up. The surface looks tired and disorganised |
| 5B | 32.70–36.34 | 981–1090 | "…toh phephdon mein balgam aur haanikaarak kan jama hone lagte hain." | Slow **forward dolly along the airway tunnel**, low angle near the floor of the airway | At **33.3** ("balgam") thick, cloudy, yellowish-grey **mucus oozes out** of small gland openings and pools along the airway walls. At **34.8** ("kan") brown tar particles and dust are visibly **trapped inside the mucus**, like specks in thick gel. The open space of the airway narrows. The camera keeps moving deeper toward smaller branches, which sets up Scene 6 |

### Prompts
**5B keyframe:**
```
Photorealistic macro view inside a human bronchus, vertical 9:16, low angle along the airway tunnel. Thick, cloudy yellowish-grey mucus pools along the moist pink airway walls, with brown tar particles and dust trapped inside the gel. Flattened, disorganised cilia visible beneath. The airway passage is partly narrowed. Soft travelling light, wet specular highlights, shallow depth of field, premium medical documentary, scientifically believable, no text.
```
**5B video:** `Slow forward camera travel along the inside of a human airway. Thick yellowish-grey mucus slowly oozes from tiny gland openings and accumulates along the walls; brown particles are trapped and suspended in it; the passage gradually narrows. Realistic viscous fluid motion, photorealistic, no gore, no text.`

### Sound
- Slow, thick, viscous "squelch" textures (soft, not disgusting) on "balgam" (33.3), and a muffled, congested low-frequency hum as the airway narrows.
- Optional: a very faint distant cough under 35.5–36.3 at −28 dB. It is a subtle real-world anchor, so skip it if it distracts.

---

## SCENE 6 – INFLAMMATION AND ALVEOLI DAMAGE
**36.34–44.72 s (frames 1090–1342), 8.38 s**
Narration: *"Dheere-dheere phephdon mein soojan badhne lagti hai, aur unki chhoti-chhoti vaayu thailiyaan, jinhein alveoli kehte hain, kshatigrast hone lagti hain."*

### Shot list
| Shot | Time | Frames | Words | Camera | Visual |
|---|---|---|---|---|---|
| 6A | 36.34–39.30 | 1090–1179 | "Dheere-dheere phephdon mein soojan badhne lagti hai," | Continue travelling down a narrowing bronchiole. The tunnel gets smaller | At **37.7** ("soojan") the walls turn **deeper red and swell inward**, and small blood vessels in the wall dilate. Immune cells (rounded, blob-like macrophages and neutrophils) squeeze out of the vessels and crawl over the surface |
| 6B | 39.30–42.60 | 1179–1278 | "…aur unki chhoti-chhoti vaayu thailiyaan, jinhein alveoli kehte hain," | The tunnel opens up. The camera **emerges into an alveolar cluster** and slowly orbits | **Healthy alveoli**: a cluster of tiny, thin-walled, balloon-like sacs (like a bunch of grapes) at the end of the bronchiole, wrapped in a fine net of capillaries with red blood cells flowing through. The sacs **gently inflate and recoil** with breathing. A soft blue-to-red glow passes across the capillary walls (oxygen in, CO₂ out). Hero framing at **41.7** ("alveoli") |
| 6C | 42.60–44.72 | 1278–1342 | "…kshatigrast hone lagti hain." | **The same orbit continues** (same cluster) | Damage begins **in one part of the cluster** (not all of it): thin walls between neighbouring sacs **thin out and break**, so several small sacs **merge into one large, irregular, floppy space**. The capillary net there thins and loses its glow. On the next exhale the damaged area **does not spring back** and stays sagging, while the healthy sacs nearby still recoil. Light brown staining on the damaged walls |

### Prompts
**6A video:** `Camera travels through a narrowing human bronchiole. The airway walls become deeper red and swollen, small blood vessels in the wall dilate, and rounded immune cells (macrophages) squeeze out and crawl across the inflamed surface. Photorealistic microscopic medical visualization, soft light, vertical 9:16, no gore, no text.`

**6B keyframe:**
```
Photorealistic 3D medical visualization of healthy human alveoli, vertical 9:16: a cluster of tiny thin-walled translucent air sacs like a bunch of grapes at the end of a bronchiole, wrapped in a delicate net of capillaries with red blood cells flowing through. Moist natural pink tones, subsurface scattering, soft volumetric light, deep teal-black background, shallow depth of field, scientifically accurate, premium documentary, no text.
```
**6B video:** `The camera emerges from a bronchiole into a cluster of healthy alveoli and slowly orbits. The air sacs gently inflate and recoil with each breath; red blood cells flow through the surrounding capillary net, and a soft blue-to-red glow passes across the capillaries showing gas exchange. Smooth, realistic, no text.`

**6C video:** `Same alveolar cluster and camera orbit. In one area the thin walls between neighbouring air sacs gradually thin and break apart, so several small sacs merge into one large irregular baggy space; the capillary net there thins and its glow fades; on exhale the damaged area stays sagging and does not spring back, while the healthy sacs nearby still recoil normally. Light brown staining on damaged walls. Gradual, scientifically accurate emphysema change, photorealistic, no text.`

### Sound
- A rising warm "pressure" tone and a soft pulsing heartbeat underneath (6A).
- Gentle, airy "breath" swells synced to the alveoli inflating and recoiling (6B), with a tiny sparkle on the gas-exchange glow.
- At 42.9 ("kshatigrast") a soft tearing or stretching membrane sound (subtle), and the breathing swell becomes **uneven and deflated**.

---

## SCENE 7 – COPD AND LUNG CANCER
**44.72–51.72 s (frames 1342–1552), 7.00 s**
Narration: *"Isi wajah se dhoomrapaan karne se COPD aur phephdon ke cancer jaisi gambhir beemaariyon ka khatra badh jaata hai."*

### Concept: "The Three Plinths"
Three full pairs of lungs stand in a dark gallery, each floating above its own subtle glowing plinth, one behind another. **One continuous lateral camera dolly** moves from plinth A to B to C. Because the move never cuts, the comparison feels calm and authoritative.

### Shot list
| Shot | Time | Frames | Words | Camera | Visual |
|---|---|---|---|---|---|
| 7A | 44.72–46.60 | 1342–1398 | "Isi wajah se dhoomrapaan karne se…" | Pull out from the alveoli through the lung tissue to an exterior view, landing on **Plinth A** | **Visual A: healthy lungs.** Pink, spongy and smooth, with the trachea and bronchi visible, breathing gently and evenly |
| 7B | 46.60–48.50 | 1398–1455 | "…COPD aur…" | Smooth lateral dolly to **Plinth B** | **Visual B: emphysema / COPD lungs.** Larger, over-inflated and paler, grey-brown patchy staining, a coarse surface with visible enlarged air spaces, and a few blister-like bubbles (bullae) on the upper surface. Breathing is shallow and laboured, and the lungs don't deflate fully |
| 7C | 48.50–51.72 | 1455–1552 | "…phephdon ke cancer jaisi gambhir beemaariyon ka khatra badh jaata hai." | Dolly to **Plinth C**, then a slow push into a semi-cutaway section of the upper lobe | **Visual C: tumour concept.** Mostly normal-looking lung, but in the upper lobe near a bronchus a **firm, irregular grey-white mass** with a rough edge. On the push-in, a close glimpse of **cells clustering and dividing out of control** (crowded, irregular shapes, unlike the orderly tissue around them). From **50.4–51.4** ("khatra badh jaata hai") the background light across all three plinths shifts to a **low amber warning pulse** that grows slightly brighter |

**Responsible messaging:** the amber "risk" pulse rises behind all three plinths, so it reads as *increased risk*. It doesn't show a smoker's lungs automatically turning into C. Keep the tumour non-gory and clinical.

### Prompts
**7 keyframe (wide, all three plinths):**
```
Photorealistic medical visualization, vertical 9:16, dark gallery void. Three full pairs of human lungs (with trachea and bronchi) float above three softly glowing plinths arranged in a diagonal line receding into depth. Front: healthy pink spongy lungs. Middle: enlarged pale lungs with grey-brown patchy staining, coarse enlarged air spaces and small blister-like bullae on the upper surface (emphysema). Back: mostly normal lungs with an irregular firm grey-white mass in the upper lobe near a bronchus (lung tumour concept). Soft top light, cool rim light, subsurface scattering, premium medical documentary, anatomically accurate, no text.
```
**7A–7B video:** `Lateral cinematic dolly from a pair of healthy pink lungs breathing evenly on a glowing plinth, to a second pair of enlarged, pale, grey-brown stained emphysema lungs breathing shallowly and not fully deflating. Dark gallery, smooth continuous motion, photorealistic medical visualization, no text.`

**7C video:** `Camera arrives at a third pair of lungs and slowly pushes into a semi-transparent cutaway of the upper lobe, revealing an irregular grey-white tumour mass beside a bronchus, then a close view of crowded, irregularly shaped cells dividing abnormally compared with orderly tissue around them. The background lighting slowly shifts to a soft amber warning glow. Clinical, non-gory, photorealistic, no text.`

### Sound
- Soft "gallery" reverb tail. A smooth, low dolly whoosh between plinths (46.6, 48.5).
- Healthy plinth: calm, even breathing. Plinth B: wheezy, laboured, shallow breathing (subtle, −24 dB).
- On the cancer push-in, a dark, low pulsing tone and a soft cellular "bubbling" texture.
- From 50.4 the music tension peaks (strings or a sub swell), then cuts to near-silence at 51.6 for the final message.

---

## SCENE 8 – FINAL WARNING + HOST OUTRO
**51.72–64.76 s (frames 1552–1943), 13.04 s**
Narration: *"Toh yaad rakhiye, cigarette ka har kash aapke phephdon ki sehat ko khatre mein daal sakta hai. Apne phephdon ko bachaaiye, aur aisi hi adbhut medical science ko samajhne ke liye jude rahiye Dr of 3D Animation ke saath!"*

### Shot list
| Shot | Time | Frames | Words | Camera | Visual |
|---|---|---|---|---|---|
| 8A | 51.72–53.80 | 1552–1614 | "Toh yaad rakhiye, cigarette ka…" | Wide, slow 20° orbit around the figure | A **full transparent glass human body**, standing upright in the void, arms relaxed. The **lungs glow softly** as the only lit organs and breathe slowly |
| 8B | 53.80–57.40 | 1614–1722 | "…har kash aapke phephdon ki sehat ko khatre mein daal sakta hai." | At **53.8** ("har kash") a clean vertical **split screen**. The camera on both halves **pulls back slowly** in sync | **Left half: healthy lungs**, pink and breathing fully. **Right half: smoking-damaged lungs** (the *same* body and angle, mirrored framing): grey-brown tar staining, patchy emphysema, shallow breathing. Both sides are visually identical except for the lungs, so the difference is obvious |
| 8C | 57.40–62.40 | 1722–1872 | "Apne phephdon ko bachaaiye, aur aisi hi adbhut medical science ko samajhne ke liye jude rahiye…" | Pull back continues to a wide view. At ~59.5 the split line dissolves | At **58.1** ("bachaaiye") the **healthy side brightens** with a warm, clean light. The damaged side dims and fades into darkness. The healthy body moves to the centre. From 60.0 its glass form **dissolves into glowing particles** that drift and swirl, shifting from soft white to **brand orange** |
| 8D | 62.40–64.76 | 1872–1943 | "…Dr of 3D Animation ke saath!" | The orange particles sweep across the frame and **reveal the host**. Medium shot, slow push-in. Same studio and lighting as Scene 2 | **Host returns**, centre frame, waist-up, in the same locked design. He stands as in your reference front pose (hands in hoodie pockets or relaxed). At **64.3** ("saath") he gives **one confident nod**. The orange rim light makes the piping glow. Fade to black **64.50–64.76** |

**Optional nice touch (no extra narration needed):** in 8D, the smoker stands far behind the host, out of focus, and **stubs out his cigarette and drops it**. It's a positive full-circle ending. If it complicates generation, leave it out.

### Prompts
**8A keyframe:**
```
Photorealistic medical visualization, vertical 9:16. A full-length adult human figure standing upright in a dark teal-black void, rendered as a transparent glass-like body with faint blue-tinted clear skin and glowing edges; inside, only the lungs are softly illuminated, realistic pink tissue, gently breathing. Soft volumetric haze, cool rim light, centred composition, premium medical documentary, no text.
```
**8B (make two clips with identical framing, then combine as a split screen in CapCut):**
- Left clip: `Transparent glass human torso, lungs illuminated: healthy pink lungs breathing fully and evenly. Camera slowly pulls back. Dark void, photorealistic medical visualization, vertical 9:16, no text.`
- Right clip: `Same transparent glass human torso, identical framing and camera pull-back, but the lungs are smoking-damaged: grey-brown tar staining, patchy enlarged emphysema areas, shallow laboured breathing. Dark void, photorealistic medical visualization, vertical 9:16, no text.`

**8C video:** `A transparent glass human body with healthy, softly glowing lungs stands in a dark void; warm light brightens it; then the whole glass body gently dissolves into glowing particles that swirl upward and shift from soft white to vivid orange. Slow camera pull-back, elegant, cinematic, no text.`

**8D keyframe and video:** use the **HOST locked design** block from Part 1 §5.3 and your reference sheet as the character reference:
```
Photorealistic cinematic shot, vertical 9:16, dark studio with lingering orange glowing particles drifting away. Centre frame, waist-up: [HOST locked design]. He stands facing the camera, relaxed and confident, hands in his hoodie pockets, then gives one confident nod. Cool key light from the left, subtle orange rim light from behind highlighting the orange piping. Slow push-in, shallow depth of field. Sunglasses and mask always on. No text other than the small chest logo, no subtitles.
```

### Sound
- 51.7: near-silence plus a single soft piano note. Let the line "Toh yaad rakhiye" breathe.
- 53.8: a soft, clean "split" whoosh (stereo, centre-out).
- 58.1: a warm, hopeful pad or major-chord lift as the healthy side brightens.
- 60.0–62.4: a sparkle or shimmer riser on the particle dissolve.
- 62.4: a warm brand **swoosh** as the host is revealed. 64.3: a soft **"boom" hit on the nod**, matching Scene 2's nod (this creates a sound logo).
- 64.5–64.76: the music resolves and fades out.

---

## 9. Transition map (whole film)

| Cut | Time (s) | Method |
|---|---|---|
| 1 → 2 | 5.58 | Smoke wall parts (in-camera, no cut) |
| 2 → 3 | 8.90 | Whip-pan to the smoker's face + 4-frame dissolve into the glass head |
| 3A → 3B | 11.20 | Camera physically enters the mouth (match-move or 6-frame dissolve) |
| 3 → 4 | 17.76 | Push into the bronchus wall, macro "zoom-through" (CapCut: Zoom In, 0.3 s) |
| 4A → 4B | 22.00 | "Powers of ten" plunge to cell scale (Zoom In + slight blur) |
| 4B → 4C | 26.90 | **No transition.** Same shot continues, or last frame equals first frame |
| 4 → 5 | 30.12 | Pull-up zoom-out (CapCut: Zoom Out, 0.3 s) |
| 5 → 6 | 36.34 | Continuous forward travel. Dissolve between two tunnel clips (0.3 s) |
| 6B → 6C | 42.60 | **No transition.** Same orbit continues |
| 6 → 7 | 44.72 | Pull-back out of tissue to exterior (Zoom Out + blur, 0.4 s) |
| 7 → 8 | 51.72 | Dip to black, 6 frames (in sync with the music drop) |
| 8B → 8C | 57.40 | Continuous pull-back. The split line fades out at ~59.5 |
| 8C → 8D | 62.40 | Orange particle wipe (overlay a particle clip, Screen blend) |
| End | 64.50–64.76 | Fade to black |

Rule: no transition longer than 0.4 s, and no flashy presets (spins, glitches, page turns).

---

## 10. Complete sound-effects cue sheet

| Time (s) | SFX | Level under VO |
|---|---|---|
| 0.0 | Sub-bass drone fades in | music bed |
| 2.7 | Ember crackle + close inhale | −18 dB |
| 4.4 | Exhale whoosh, smoke texture | −18 dB |
| 5.4 | Reverse riser | −16 dB |
| 5.58 | Smoke-part reveal whoosh | −16 dB |
| 5.7–6.6 | 2 sneaker footsteps | −20 dB |
| 6.9 | Cloth swish (point) | −22 dB |
| 8.7 | Brand "boom" on nod | −12 dB |
| 8.9 | Whip-pan whoosh | −14 dB |
| 9.0–11.5 | Wet airy inhale | −18 dB |
| 12–15.8 | Tunnel rumble | −22 dB |
| 14.1 | Granular fizz (toxins) | −20 dB |
| 15.9 | Reveal swell | −16 dB |
| 18.5–21 | Particle "patter" | −22 dB |
| 22–26.9 | Rhythmic cilia swish pulse | −22 dB |
| 26.9–28.7 | Pulse slows, detunes, stops | −22 dB |
| 33.3 | Soft viscous mucus texture | −22 dB |
| 35.5 | (Optional) faint distant cough | −28 dB |
| 36.3–39 | Pressure tone + heartbeat | −22 dB |
| 39.3–42.6 | Breath swells + glow sparkle | −22 dB |
| 42.9 | Membrane stretch/tear (subtle) | −22 dB |
| 46.6, 48.5 | Dolly whooshes | −20 dB |
| 47–48.5 | Wheezy laboured breath | −24 dB |
| 48.5–50.4 | Dark pulse + cell bubbling | −22 dB |
| 50.4–51.6 | Tension swell, then cut | music |
| 51.7 | Single piano note | music |
| 53.8 | Split whoosh | −18 dB |
| 58.1 | Warm hopeful lift | music |
| 60–62.4 | Particle shimmer riser | −18 dB |
| 62.4 | Brand swoosh | −14 dB |
| 64.3 | Brand "boom" on nod | −12 dB |

Free SFX sources on a phone: CapCut's built-in Sound Effects library (search "whoosh", "heartbeat", "breath", "riser", "boom", "sparkle"), or the YouTube Audio Library sound effects.

---

## 11. Music

**Style:** dark cinematic ambient / medical documentary, about 65 s, no vocals.

| Section | Time (s) | Feel |
|---|---|---|
| Intro | 0–8.9 | Low drone, sparse tension. Warm pad lift on the host reveal |
| Journey | 8.9–17.8 | Pulsing, curious, forward motion |
| Damage | 17.8–44.7 | Slowly building tension. Rhythmic elements falter as the cilia fail |
| Peak | 44.7–51.6 | Strongest tension (strings or sub swell), then a sudden drop |
| Resolve | 51.7–62.4 | Single piano, then a warm, hopeful lift on "bachaaiye" |
| Brand | 62.4–64.76 | Warm resolve plus a brand hit |

**Where to get it:**
- YouTube Audio Library (free, safe for monetised videos). Search "cinematic", "ambient", "documentary", "tension".
- CapCut music. Turn on the "commercial use" filter if you monetise.

If no single track fits, use two: a tension track until 51.6, then a soft piano or ambient track from 51.7, crossfaded under the dip to black.

---

## 12. Final mobile editing instructions (CapCut on Android)

### Setup
1. New project. **Ratio 9:16.**
2. Settings (gear icon or "1080p" button): **1080p, 30 fps.**
3. Import **your ElevenLabs MP3 first** and lock it at 0:00. It is the master timeline. Never move or stretch it.

### Mark the timeline
4. Tap the audio, then **Beats / Markers**. Add a manual marker at every scene start: **5.58, 8.90, 17.76, 30.12, 36.34, 44.72, 51.72, 62.40**, plus key hits **2.70, 6.90, 8.70, 26.10, 28.70, 41.70, 46.60, 48.50, 53.80, 58.10, 64.30**.
   - Tip: CapCut shows time to the frame when you zoom the timeline in. 1 frame = 0.033 s.

### Lay in the video
5. Add the generated clips in order on the main video track. **Trim each clip to its marker**, not to the clip's own length.
6. If a clip is too short, use **Speed → Normal** at 0.8–0.9× (not lower, or it looks choppy). If it's too long, trim it or speed it up to 1.1–1.2×.
7. Check the frame-accurate hits: the puff (2.70), the point (6.90), the nods (8.70, 64.30), "cilia" (26.10), "COPD" (46.60), "cancer" (48.50), the split (53.80).

### Split screen (Scene 8B)
8. Put the healthy clip on the main track and the damaged clip as an **Overlay**. Use **Mask → Split** (or Linear) on each so the left half shows healthy and the right half shows damaged. Add a thin feather (2–5%) so the line is clean.

### Logo fix (host shots)
9. If the AI scrambled the chest logo: add your clean logo PNG as an Overlay, scale it to the chest, then **Tracking → Motion tracking** on the chest area. Set its opacity to about 90% and blend Normal.

### Transitions
10. Apply the transitions from §9. Keep every one to **0.4 s or less**.

### Colour (make all clips match)
11. Select all clips, then **Adjust**:
   - Contrast +10, Highlights −10, Shadows −15, Saturation −10, Temperature slightly cool (−5), Sharpen +10, Vignette +15.
   - For host and smoker shots only, nudge the orange tones up slightly (HSL → Orange → Saturation +10).
12. Add a subtle **Film grain** effect (low) on an adjustment layer over the whole video to glue AI clips from different apps together.

### Audio
13. Add the music on a second track. Volume about **15–20%** under the VO (target −20 dB). Use **Keyframes** to duck it further during dense narration and lift it at 51.7 and 58.1.
14. Add SFX from §10 on separate tracks. VO should always be the loudest element.
15. VO track: volume 100%. Optionally **Enhance voice** if available (check that it doesn't change the voice's character).

### Final checks before export
16. Watch the whole video at full screen three times:
   - **Pass 1:** sync (lips and actions vs words).
   - **Pass 2:** host consistency (mask, glasses, hood, cap, orange piping, sneakers in every host shot) and hands (five fingers).
   - **Pass 3:** no stray text, letters, watermarks or flicker.
17. Make sure there are **no captions or auto-subtitles** (unless you decide to add your own later).

### Export
18. **Export → 1080p, 30 fps, high bitrate** ("Higher" or "Recommended" quality).
19. Upload to YouTube as a **Short** (vertical, under 3 minutes). Add a medical-education disclaimer in the description, for example: "For educational purposes. Talk to a doctor for help quitting smoking."

---

## 13. Generation order (saves time and credits)
1. Host shots first (Scene 2, Scene 8D). They're the hardest for consistency, so lock the look early.
2. Scene 1 smoker shots, keeping the same smoker for Scene 2's background.
3. Anatomy in story order (3 → 8), keeping the same glass-body look throughout. Reuse the 3A/8A keyframe style.
4. Rough-cut in CapCut against the audio **before** generating any re-takes. You'll often find a clip can be trimmed rather than regenerated.
