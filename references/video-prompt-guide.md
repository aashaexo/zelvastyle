# Video Prompt Guide (8 second clips)

The video generator makes one 8 second clip per prompt. The final Short is 7 to 9 clips joined together (50 to 70 seconds). Each clip contains several shots with hard cuts and a new camera move in every shot, exactly like the reference videos (a new shot about every 1.5 seconds, every shot moving).

## 1. Output format for each clip

Header lines (outside the code block, short):
```
CLIP 4 of 8 | 24 to 32 s | EXTEND from clip 3
Narration: "..."   (the words spoken during this clip, for the user's reference only)
Ends on: one sentence describing the last frame
```
Then the prompt inside its own code block. Use this template:

```
Vertical 9:16, 24 fps, 8 seconds, multi shot hand drawn 2D animated film.
[Clips 2 and up only] CONTINUE directly from the last frame of the previous clip: <what carries over, one sentence>. Same characters, same art style, same color palette, same lighting.

STYLE: <style lock, see section 2>
CHARACTERS: <character locks, only the ones in this clip, see section 3>
SCENE: <location, time of day, dominant color palette, light source>

SHOT 1 (0.0 to 1.5s): <framing>. <one clear action or expression>. CAMERA: <move>.
SHOT 2 (1.5 to 3.0s): ...
SHOT 3 (3.0 to 4.2s): ...
SHOT 4 (4.2 to 6.0s): ...
SHOT 5 (6.0 to 8.0s): ...
Hard cuts between shots. Every shot has its own smooth camera movement. Nothing is ever a still image.

AUDIO: <timed sound effects>. No speech, no narration, no singing, no music.
NEGATIVE: no text, letters, subtitles, captions, logos or watermarks anywhere. No 3D render, no photorealism, no anime, no smooth plastic skin, no extra fingers, no morphing or melting faces, no flicker.
```
Rules:
- Shot times add up to exactly 8.0 seconds. Shot lengths vary between 0.5 and 3.2 seconds, average 1.5 to 2.0 (checked on the reference videos: about 7 shots in an 8 second window, from a quick 0.3 second flash cut to one 3 second continuous action shot where a character runs out of a door while the camera pushes in). A clip has 4 to 7 shots. Mix at least one longer shot (2.5 to 3.2 s) with real character action inside it and two or three quick shots of 0.8 to 1.2 s.
- Cuts land on the spoken clause boundaries inside this clip. Use `plan.json` from `scripts/plan_clips.py`: its "boundaries" and suggested "cuts" are already relative to the clip start. When a line is abstract, show a reaction face or a symbolic object.
- One subject and one action per shot. Complex crowd action and fast multi character fights make generators melt faces. Prefer clean framing and cut often.
- Prompts for clips 2 and up always describe the starting situation so the extension stays consistent. If the previous clip's last frame is a close up on the hero, the first shot of this clip can continue on him or hard cut to the next beat, but the same hero design, location palette and lighting must continue.
- Keep each prompt under about 350 words so the generator reads all of it. Shorten character descriptions rather than dropping the style lock.
- Last clip: the voiceover ends before 8 seconds are used. Make the last shot a slow held closing image with a gentle camera move so the extra seconds can be trimmed.

## 2. Style lock (put in every prompt, never shorten below this)
"STYLE: hand drawn 2D animated film, indie graphic novel look. Thick wobbly black ink outlines, grainy gouache texture, flat painted shapes with soft shading, painterly atmospheric backgrounds with haze and dust. Stylized pink, salmon, red and orange skin tones, exaggerated proportions with big heads, big noses and ears, expressive faces and hands. One dominant color palette per scene, warm characters against cool backgrounds. Strong rim light, god rays, big graphic cast shadows. Smooth slow cinematic camera. Not 3D, not photorealistic, not anime."

## 3. Character lock (one fixed paragraph per character, copied word for word every time)
Write them once during planning, before the first prompt. Include: age, build, face shape, skin tone, hair, facial hair, outfit with colors, one signature item, usual expression. Example:
"HERO (con man): slim man in his 40s, long angular face, salmon pink skin, slicked back black hair, thin mustache, charcoal three piece suit, white shirt, dark red tie, black bowler hat, smug half smile."
Keep 1 hero and at most 2 or 3 recurring side characters per video. Minor characters can be archetypes ("heavy bearded guard in grey armor"). Villains and authority are heavier and bolder in color.
Optional: if the generator can take reference images, generate one clean image per main character first and attach it to every clip. Not required.

## 4. Palette per scene
Choose a palette for each location during planning and name it in SCENE every time. Examples: night court in cobalt blue with a pale moon and pink and orange accents; wild west in peach and orange sunset with navy interiors; red ochre desert with pale blue sky, near black underground and teal underwater. Faces stay the warmest color in frame.

## 5. Camera move bank (use a different one in each shot, vary the sequence)
- slow push in (tension, decision), slow pull back (reveal, scale)
- slow pan left to right or right to left (following movement, scanning a crowd)
- slow tilt up from the ground to a face or tower (power), tilt down (defeat)
- low angle looking up (power, fear), high angle or top down (helpless, irony)
- tracking shot sliding sideways with a walking character
- slow crane up over a crowd or arena (scale)
- over the shoulder with a blurred head in the foreground (who watches whom)
- extreme close up with a slight push (eyes, mustache, a hand, a gun barrel, coins, a tapping fist, a bottle)
- POV down a barrel, tunnel or corridor with a slow push
- silhouette against a sunset or doorway with a slow drift
- fast whip pan with motion blur into the next shot (action beats only, 1 per clip at most)
- snap zoom into a face with radial speed lines and motion streaks (shock line only, 1 or 2 per video)
- slow orbit around a character (moments of realization)
Camera words in the prompt: always write them as "CAMERA: slow push in", "CAMERA: whip pan right", and so on.

## 6. Sound effects bank (generators add the sound with the clip)
Write 2 to 5 timed sound effects per clip: "0.0s distant wind and crowd murmur, 1.5s heavy boot steps on wood, 3.0s metal clink of coins, 4.2s sharp gunshot echo then silence, 6.0s water splash, 7.0s low rumble". Use concrete material sounds: rock taps, pipe knocks, hooves, paper rustle, fire crackle, rain, chains, door creak, crowd gasp, crowd cheer, dog growl, water drips, train steam, thunder. Add a low rumble or a quiet hit on big reveals. Always end the AUDIO line with: "No speech, no narration, no singing, no music." (Music is added later by the assembly step, and speech would clash with the voiceover.)

## 7. Filter safe wording
Video generators block violence and some subjects. Describe it the way the reference videos show it: implied.
- Gunfire: "muzzle flash and a cloud of smoke", "a hat spins through the air", "a figure falls out of frame". Never "shoots him dead", "blood", "corpse", "kills".
- Death: show a fallen silhouette, a still hand, a hat on the ground, or a coffin from far away.
- A child with a weapon: avoid showing the child holding or aiming a weapon. Show the old neighbor's hands, the gun on a table, or a shadow on the wall, or the child's determined face with the weapon out of frame.
- Real named people: do not use their names (generators often block real public figures). Describe them as characters: "a tall slick haired mining engineer in a dark suit". Never use a real person's face description that makes a recognizable likeness. Keep everything stylized and respectful.
- No gore, injuries shown only as a small red stain or a bandage, no suffering held in close up.
- If a clip is rejected, rewrite the same beat with a different, softer image and keep the camera and timing.

## 8. Writing the clip plan (do this silently before writing prompts)
1. List clips, with narration and exact timing for each (from `plan.json`).
2. For each clip choose 4 to 6 shots that visualize the narration in order, the cut times on clause boundaries, and a different camera move per shot.
3. Make sure the first clip opens on the single most dramatic image of the story (the hook), then a wide establishing shot.
4. Plan one or two big wide scale shots per video (crowd, arena, desert, stadium). Repeat hero close ups through the video so the audience always sees how he feels.
5. Decide the final image: it mirrors or flips the hook, ideally with a playful or ironic touch.
6. Write the Character Locks and the palette per location, then write every prompt using them.

## 9. Worked example (format only, shows the level of detail expected)
Story used: a con man who sold a famous tower. Fictional narration excerpt for illustration.

CLIP 1 of 8 | 0 to 8 s | NEW VIDEO
Narration: "He sold the Eiffel Tower. Twice. It is 1925 and Paris is quietly broke. The government has a secret problem, and he knows how to use it."
Ends on: close up of the con man's sly face turned to the camera, tower glowing behind him.
```
Vertical 9:16, 24 fps, 8 seconds, multi shot hand drawn 2D animated film.

STYLE: hand drawn 2D animated film, indie graphic novel look. Thick wobbly black ink outlines, grainy gouache texture, flat painted shapes with soft shading, painterly atmospheric backgrounds with haze and dust. Stylized pink, salmon, red and orange skin tones, exaggerated proportions with big heads, big noses and ears, expressive faces and hands. One dominant color palette per scene, warm characters against cool backgrounds. Strong rim light, god rays, big graphic cast shadows. Smooth slow cinematic camera. Not 3D, not photorealistic, not anime.
CHARACTERS: HERO (con man): slim man in his 40s, long angular face, salmon pink skin, slicked back black hair, thin mustache, charcoal three piece suit, white shirt, dark red tie, black bowler hat, smug half smile. DEALERS: five rumpled scrap metal buyers, heavy faces, brown coats, flat caps, hungry eyes.
SCENE: Paris at sunrise 1925, peach and pink sky with deep blue shadows, hazy golden light, hotel interior with warm amber lamps.

SHOT 1 (0.0 to 1.4s): Extreme wide low angle of the iron tower against the glowing peach sunrise, the HERO a tiny silhouette on a hotel balcony in the foreground. CAMERA: slow push in toward the tower.
SHOT 2 (1.4 to 2.7s): Close up of the HERO's smug half smile and one raised eyebrow, sunrise rim light on his cheek. CAMERA: slow push in.
SHOT 3 (2.7 to 4.0s): Extreme close up of a gloved hand sliding a thick envelope of banknotes across a polished desk. CAMERA: slow slide left to right following the envelope.
SHOT 4 (4.0 to 5.8s): Medium shot, the five DEALERS lean eagerly over a hotel table, cigar smoke drifting through amber light. CAMERA: slow pull back.
SHOT 5 (5.8 to 8.0s): Over the shoulder from behind the HERO, the DEALERS gasp with huge eyes and open mouths, the tower glowing in the window behind them. CAMERA: slow tilt up from the table to the window, then a gentle push in on the HERO's face turning to camera with a sly smile.
Hard cuts between shots. Every shot has its own smooth camera movement. Nothing is ever a still image.

AUDIO: 0.0s distant city waking up, birds and a far bell; 2.7s paper rustle and a soft thud of banknotes on wood; 4.0s low murmur of men and a chair creak; 6.2s a collective gasp, then a quiet rumble. No speech, no narration, no singing, no music.
NEGATIVE: no text, letters, subtitles, captions, logos or watermarks anywhere. No 3D render, no photorealism, no anime, no smooth plastic skin, no extra fingers, no morphing or melting faces, no flicker.
```

CLIP 2 of 8 | 8 to 16 s | EXTEND from clip 1
Narration: "He invites them to a luxury hotel and says the tower is too expensive to keep. The government wants to sell it for scrap."
Ends on: wide of the hotel lobby with the DEALERS bowing to the HERO.
```
Vertical 9:16, 24 fps, 8 seconds, multi shot hand drawn 2D animated film.
CONTINUE directly from the last frame of the previous clip: the HERO's sly face in the hotel with the tower glowing behind him. Same characters, same art style, same color palette, same lighting.

STYLE: hand drawn 2D animated film, indie graphic novel look. Thick wobbly black ink outlines, grainy gouache texture, flat painted shapes with soft shading, painterly atmospheric backgrounds with haze and dust. Stylized pink, salmon, red and orange skin tones, exaggerated proportions with big heads, big noses and ears, expressive faces and hands. One dominant color palette per scene, warm characters against cool backgrounds. Strong rim light, god rays, big graphic cast shadows. Smooth slow cinematic camera. Not 3D, not photorealistic, not anime.
CHARACTERS: HERO (con man): slim man in his 40s, long angular face, salmon pink skin, slicked back black hair, thin mustache, charcoal three piece suit, white shirt, dark red tie, black bowler hat, smug half smile. DEALERS: five rumpled scrap metal buyers, heavy faces, brown coats, flat caps, hungry eyes.
SCENE: grand hotel lobby, warm amber and gold with deep red carpet and blue evening windows, chandelier light.

SHOT 1 (0.0 to 1.3s): Close up of the HERO leaning in, one finger raised, whispering. CAMERA: slow orbit a few degrees around his face.
SHOT 2 (1.3 to 2.8s): Wide high angle of the lobby, the HERO leading the DEALERS across a red carpet under a huge chandelier. CAMERA: slow crane up.
SHOT 3 (2.8 to 4.0s): Extreme close up of a gold key with a heavy tassel swinging from the HERO's fingers. CAMERA: slow push in.
SHOT 4 (4.0 to 5.9s): Low angle on the HERO standing tall, the DEALERS small in front of him, nodding fast. CAMERA: slow tilt up the HERO's body to his smiling face.
SHOT 5 (5.9 to 8.0s): Wide shot, the DEALERS bowing to the HERO in the lobby, the glowing tower visible through the tall window. CAMERA: slow pull back.
Hard cuts between shots. Every shot has its own smooth camera movement. Nothing is ever a still image.

AUDIO: 0.0s hushed whisper room tone (no words); 1.3s soft footsteps on carpet and jingling keys; 4.0s a small excited murmur; 6.0s polished shoes clicking as they bow. No speech, no narration, no singing, no music.
NEGATIVE: no text, letters, subtitles, captions, logos or watermarks anywhere. No 3D render, no photorealism, no anime, no smooth plastic skin, no extra fingers, no morphing or melting faces, no flicker.
```
(The example story is only a format illustration. Choose topics through the normal workflow.)

## 10. Self check before delivering the prompts
- Shot times add to 8.0 in every clip, every shot has a camera move
- The same hero lock appears word for word in every clip where he appears
- The style lock is complete in every prompt
- Every prompt says no text and no speech or music
- Clips 2 and up begin with a continuation line that matches the previous clip's end frame
- No banned violence wording
- The first clip opens on the hook image and the last clip ends on the closing image
