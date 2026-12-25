# Dr of 3D Animation: How Cigarette Smoking Damages the Lungs
## Production Bible, Part 3: Host Outro (Scene 8D), AI Video Prompts

Slot: **62.40–64.76 s** (frames 1872–1943), **2.36 s**
Narration in this slot: *"…Dr of 3D Animation ke saath!"*
It comes in from: the Blender orange-particle sweep (end of Scene 8C, 62.40 s).
It ends: with a fade to black at 64.50–64.76 s.

---

## 1. Beat sheet (frame-accurate)

| Time (s) | Frame | Word | Host | Camera | FX |
|---|---|---|---|---|---|
| 62.40 | 1872 | — | Already in position, centre frame, waist-up, hands in hoodie pockets, standing still | Medium shot, 35mm, starts a slow push-in | Orange particles still sweeping across the lens and drifting away |
| 62.50 | 1875 | "Dr…" | Small settle. His chin lifts slightly toward the lens | Push continues (about 3% per second) | The particles clear from the centre outward and reveal his face first |
| 63.50 | 1905 | "…Animation…" | Fully still and confident, looking straight into the lens | — | The orange rim light makes the hoodie piping glow |
| 64.30 | 1929 | "…saath!" | **One confident nod** (down about 8°, back up, about 8 frames) | Push settles | Soft "boom" sound on the nod, the same as in Scene 2 |
| 64.50–64.76 | 1935–1943 | — | Holds the pose | Holds | Fade to black (CapCut) |

**Keep the action to one nod.** In 2.36 s anything more, such as a wave, a point or a walk, looks rushed and makes the AI more likely to distort hands. Hands stay in his pockets, which matches your reference front pose and avoids finger problems.

---

## 2. Host lock block (paste into every prompt, unchanged)

```
HOST (locked design): black hoodie with hood up over a black baseball cap, black wraparound sunglasses, black fabric face mask covering nose and mouth, warm tan skin visible only around the cheekbones and hands, black hoodie with thin orange piping along the shoulders and sleeves, orange drawstrings, small orange and white "Dr of 3D Animation" chest logo on the left chest, black tapered cargo joggers with side cargo pockets and orange buckle straps, black wristwatch on left wrist, black-white-orange high-top sneakers. Slim athletic build, normal human proportions. Calm, confident, friendly body language.
```

Always upload your **character reference sheet** (the image with Front / 3/4 / Side / Back views) as the character or reference image. If the app allows only one image, crop the **Front** view and use that.

---

## 3. Step 1: Keyframe image (generate this first)

Make the still first, check it, then animate it. That gives far better consistency than text-to-video.

**Image prompt (start frame):**
```
Photorealistic cinematic still, vertical 9:16, 1080x1920. Dark infinite studio, deep charcoal-black background with faint atmospheric haze. Centre frame, waist-up medium shot: [paste HOST lock block]. He stands facing the camera squarely, relaxed and confident, both hands in the front pocket of the hoodie, head level, looking directly into the lens. Lighting: soft cool key light from camera-left at 45 degrees, subtle warm orange rim light from behind-right making the orange piping and drawstrings glow, deep soft shadows, no fill. Scattered glowing orange particles drift across the foreground, out of focus, mostly at the frame edges, clearing in the centre. 35mm lens, shallow depth of field, host tack-sharp. Premium medical documentary look, realistic fabric texture and stitching. No text other than the small chest logo, no subtitles, no watermark.
```

**Negative prompt (if the app has one):**
```
face visible, mask removed, sunglasses removed, different person, different clothing colours, extra fingers, distorted hands, hands out of pockets, extra logo, large text, random letters, watermark, subtitles, cartoon, anime, plastic skin, blurry face, deformed body, extra limbs, bright background, daylight, smiling teeth
```

**Check the still before animating:**
- [ ] Mask and sunglasses on, and no face showing
- [ ] Hood up over the cap
- [ ] Orange piping on the shoulders and sleeves, and orange drawstrings
- [ ] Logo small, on the left chest (if the text is garbled, see §7)
- [ ] Hands hidden in the hoodie pocket
- [ ] Dark background matching Scene 2

Generate 4–6 stills and keep the best one.

---

## 4. Step 2: Image-to-video prompts

Use the approved still as the **start frame**. Most apps make 5-second clips. Generate 5 s and trim to 2.36 s in CapCut (§6).

### 4.1 Main prompt (works in Kling, Veo, Runway, Hailuo or Pika)
```
Vertical 9:16, photorealistic, cinematic. The host from the reference image stands centre frame, waist-up, in a dark studio, hands in his hoodie pocket. Glowing orange particles drift past the lens and clear away from the centre. He stands still and confident, chin lifting very slightly, looking straight into the camera, then gives ONE slow, confident nod (head dips slightly and returns), then holds still. The camera pushes in very slowly. Cool key light from the left, warm orange rim light from behind making the orange piping glow. Subtle natural breathing and slight fabric movement only. Sunglasses and face mask stay on the whole time. Clothing, logo and proportions exactly as in the reference. No hand movement, no talking mouth movement, no text, no subtitles.
```

### 4.2 Short prompt (for apps with a small text limit)
```
Same host as reference, dark studio, waist-up, hands in hoodie pocket. Orange particles drift past and clear. He looks into the camera and gives one confident nod, then holds. Slow push-in, orange rim light. Mask and sunglasses stay on. No text.
```

### 4.3 Motion and settings advice
- **Motion strength:** low to medium. High motion makes the AI invent extra gestures.
- **Camera control** (if offered): "push in / dolly in", slow.
- **Duration:** 5 s.
- **Aspect ratio:** 9:16.
- **End frame** (if the app supports start and end frames): use the same still. It keeps him locked in place, and the nod happens in between.
- Generate **3–5 takes.** Pick the one where the nod is clean and single, the mask, glasses and hands stay correct, and the logo doesn't flicker.

---

## 5. Optional variants

### 5A. Full-circle ending: the smoker quits (background)
Narration isn't needed, because the action is silent and in the background.
```
Vertical 9:16, photorealistic, dark studio. Foreground centre, waist-up and sharp: [HOST lock block], hands in hoodie pocket, looking into the camera; he gives one confident nod. Far background, out of focus, left side: an ordinary South Asian man around 30 in a charcoal t-shirt (the same smoker from earlier) looks at his cigarette, then stubs it out and lets it drop. Orange particles drift past the lens. Slow push-in on the host, shallow depth of field, cool key light, orange rim light. Mask and sunglasses always on. No text.
```
This is harder for the AI (two people, two actions). Use it only if a take comes out clean. Otherwise, use the main prompt.

### 5B. Hood-and-cap hero angle (3/4 view)
If a front view feels flat, use your **3/4 Front** reference pose:
```
Same as main prompt, but the host stands at a three-quarter angle to the camera (body turned about 30 degrees to his left), head turned to look straight into the lens; one confident nod. Orange rim light along the hood edge and shoulder piping.
```

### 5C. End-card hold (only if you later extend the video)
If you ever add a few seconds of music after the voiceover, generate a 5 s "hold" clip with the host completely still and the camera locked off. You can place a subscribe end screen over it on YouTube (YouTube end screens are added in YouTube Studio, not baked into the video).

---

## 6. Putting it in CapCut

1. Place the outro clip on the main track at **62.40 s**.
2. **Trim to 2.36 s.** Choose the 2.36 s window where the **nod lands on 64.30 s** ("saath"):
   - Find the frame where his head is lowest in the nod.
   - Slide the clip until that frame sits on the 64.30 s marker.
   - Trim the rest.
3. **Transition in:** keep the end of Blender Scene 8C (the orange particle sweep) on the track above as an **Overlay** for about 0.3 s, blend mode **Screen**. The particles then flow over the host's first frames and the cut disappears.
4. **Speed:** if the nod is too slow or late, use Speed → Normal 1.1–1.2× on the clip. Don't go below 0.9×.
5. **Logo fix** (if needed): overlay your clean logo PNG on the chest, then **Tracking → Motion tracking**, as in Scene 2.
6. **Colour:** apply the same Adjust settings as the rest of the film (Part 2, §12), with the orange tones up slightly (HSL → Orange → Saturation +10).
7. **Sound:** brand **"boom"** on 64.30 s at about −12 dB (the same sound as Scene 2's nod, to make a sound logo). The music resolves under it.
8. **Fade out:** fade video to black over **64.50–64.76 s** (CapCut: Animation → Out → Fade out, about 0.26 s, or use a keyframed opacity).

---

## 7. Troubleshooting

| Problem | Fix |
|---|---|
| The host takes off his mask or glasses, or a face appears | Reject the take. Add "sunglasses and face mask stay on the whole time" at the start of the prompt, lower motion strength, and use an end frame |
| Different person or clothing | Use the reference sheet as the character reference (Kling Elements, Runway References, Veo ingredients or similar), and paste the lock block word for word |
| Logo text garbled | Keep it small. In CapCut, cover it with your clean logo PNG plus motion tracking |
| Extra gestures (waving, talking) | Add "no hand movement, no talking", lower motion strength, keep his hands in the pocket |
| The nod is double or jittery | Generate more takes, or speed-ramp so only one nod is in the 2.36 s window |
| Hands come out of the pocket with distorted fingers | Trim before they come out, or regenerate with "hands stay in hoodie pocket" |
| Background too bright | Add "deep charcoal-black background, low-key lighting", or darken the shadows in CapCut |
| The app refuses or flags the prompt | The outro has no smoking content, so this is rare. Remove variant 5A's cigarette line if it does |
