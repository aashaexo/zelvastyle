# Style Bible

Derived from frame by frame study of three reference Shorts (Pistol Pete, the dog pit advisor, the desert mine diver). Facts here were observed in the frames. Items marked (assumed) are inferred.

## 1. Technical format
- Vertical 9:16. Output is always 1080x1920 (the references are 720x1280; never go below that)
- 24 fps
- Duration 50 to 70 seconds (the references run 90 to 105; ours are shorter, same pace)
- Average shot about 1.5 to 2.2 seconds (measured 1.85, 1.96 and 2.24 s on the three references by automatic cut detection, which can miss soft cuts). Roughly 25 to 40 shots per video at 50 to 70 seconds. Shot range 0.3 to 3.2 seconds.
- Mostly hard cuts. No fancy transitions. Occasional whiteout flash for a storm or explosion.

## 2. Overall look
Hand drawn 2D animated film, like an indie graphic novel brought to life. NOT Pixar, NOT anime, NOT photoreal.
- Thick, slightly wobbly black ink outlines (hand traced feel)
- Grainy, gouache or risograph like texture on shapes
- Flat shapes with soft painted shading, not hard cel shading
- Painterly backgrounds with some depth and atmosphere (haze, dust, smoke, fog)
- Big graphic cast shadows on the ground
- Strong rim light on characters, glowing windows, god rays, sun flare, lamp glow

## 3. Color system
- Skin is stylized: pink, salmon, red or orange faces. Never natural beige skin. Faces are always the warmest thing in frame.
- Each scene has one dominant palette, with warm characters against cool backgrounds (or the reverse for night scenes with fire).
- Palette examples from the references:
  - Night court (dog pit video): deep cobalt blue sky and stone, pink and orange accents, big pale moon, gold and red for the ruler
  - Wild West (Pistol Pete): peach and orange sunset skies, warm sand, navy and brown interiors, blue shirt on the hero, amber saloon light
  - Desert mine: red ochre desert, pale blue sky, teal green underwater, near black navy underground, brass and orange diver helmets
- Palette changes with mood: underwater or underground is cool teal or navy, danger and fire are red and orange, safety and relief is golden sunlight.
- Pick the palette per location during planning and keep it for every shot at that location.

## 4. Characters
- Exaggerated proportions: large heads, big noses and ears, strong jaws, thin or heavy bodies, expressive hands.
- Emotion is read from the face and is extreme: huge shocked eyes, open mouths, furious squints, soft relieved smiles, tears. No subtle acting.
- Heroes: leaner, angular, clean readable silhouette, one signature item (hat, helmet, coat, turban).
- Villains and authority: heavier, bigger shoulders, beards, mustaches, bold costume colors (red plaid, orange robe, black coat).
- Crowds: dense, many small distinct characters, colorful clothing, readable even at wide shots.
- Age changes are drawn as the same character with a younger or older design that keeps the same hair color, face shape and signature colors (example: Pistol Pete as a barefoot boy in orange patched pants, then as a teen in blue shirt and tan hat, then as a rugged adult in a brown coat).
- Optional playful twist at the very end (example: a cute mascot version of the hero in a stadium). Use only when the story ends with irony.
- Real historical people can appear in stylized form, but keep them respectful and never mocking.

### Character Lock sheet (write one per video before any shot)
For the hero and each recurring character write one fixed paragraph: age, build, face shape, skin tone, hair, facial hair, outfit with colors, signature item, usual expression. Paste it into every shot prompt where that character appears. Example format:
"HERO: 15 year old lean cowboy, long angular face, pink salmon skin with red cheeks, messy blond hair, blue eyes, light blue button shirt, brown leather belt and holster, tan wide brim hat, calm hard stare."

## 5. Camera and shot grammar
Camera is always smooth and slow, a gentle push in, pull back or slow pan, even inside a 1.5 second shot. Never shaky handheld.
- Every new location starts with a wide establishing shot, then 2 to 3 medium or close shots, then back to wide when the scene changes.
- Tension or decision: slow push in to a close up of the face.
- Reveal or scale: pull back or pan across a wide shot (big crowd, arena, desert, mine).
- Power or fear: low angle looking up at the ruler or villain.
- Helplessness or irony: high angle or top down on the victim or the action.
- Extreme close ups on the key objects and body parts: eyes, mustache, hands, gun barrel, coins in a bag, a tapping fist, a bottle, helmet glass.
- Over the shoulder shots with a blurred head in foreground to show who is watching whom.
- POV shots down a gun barrel or a tunnel for danger.
- Silhouettes against sunsets and doors for travel and menace.
- Action beats (celebrating, pumping, running, shooting) use fast movement with motion blur, then cut to a held close up of the reaction.
- Shock beat: a fast snap zoom into the hero's face with radial speed lines and motion streaks (seen in the desert mine video at "in one afternoon"). Use at most once or twice per video.
- Shots should have one clear subject and a clear read in about one second.

Typical sequence for a scene (about 8 to 10 seconds): wide establish, medium on hero, close on face, extreme close on object, over shoulder on opponent, reaction close up, wide payoff.

## 6. Lighting and mood
- One strong light source per interior (lamp, window, chandelier, fire) and deep darkness around it.
- Moonlit blue nights with torch fire for tension.
- Golden hour for the hero's growth and peaceful moments.
- Harsh midday sun and heat haze for desert and hard labor.
- Fog, dust and smoke are used to separate foreground from background and to hide violence.

## 7. Subtitles (burned in, always on)
- Heavy rounded geometric sans serif, like Futura Bold or Montserrat ExtraBold
- Mustard yellow (#F2C230), with a dark outline and slight shadow so it reads on every background
- Bottom center, in the lower third but above the bottom UI zone (measured on the desert mine frames: text sits about 78 to 81 percent down the frame)
- About 9 percent of the frame width in font size (about 97 px on 1080 wide), matched side by side against the desert mine frames
- Only 2 to 4 words on screen at a time, each chunk appearing exactly with the spoken words, then replaced. Never show a full sentence.
- No other on screen text, titles, logos or lower thirds except the credit line. Numbers like "Day 6" appear only as subtitle words.

### Credit line (mandatory)
- Text: "Skill provided by Warden AI", small (about 3.6 percent of the frame width), white at about 72 percent opacity with a thin dark outline
- Top center, about 6 percent down from the top, visible for the whole video
- Added automatically by `scripts/assemble.py`. Never remove it.

## 8. Audio
- The clip sound effects come from the video generator (taps, gunshots, wind, water, crowds, footsteps). They are mixed under the voice.
- The narrator voiceover (ElevenLabs) is the main track and always clearly audible.
- Quiet cinematic music under the voice (the transcripts of the references include [music] markers at key moments). Music swells on the twist and the final line and fades at the end. Use the user's music track if given, otherwise the generated ambient bed.
- The generator must never add speech, singing or its own music to a clip.

## 9. Motion quality notes
- Within a shot, keep motion simple: one main movement. Complex multi character action morphs and melts in AI video, so favor clean framing and cut often.
- Faces in close up must hold their shape for the whole shot.
- Do not reuse the exact same shot twice in a row. Vary framing every cut.

## 10. Do not do
- No 3D render look, no photorealism, no Pixar style, no anime style, no clean vector corporate flat style
- No natural skin tones
- No captions burned into the generated image itself
- No gore. Blood only as a small red stain at most, shown realistically sparse.
- No changing hero design between shots
- No lingering on the same frame for more than 3 seconds without camera motion

## 11. Quality gate checklist (all must pass before delivery)
- [ ] Vertical 9:16, 1080x1920, 24 fps, 50 to 70 seconds
- [ ] Duration matches the voiceover exactly, no drift
- [ ] Average shot length between 1.3 and 2.3 seconds
- [ ] Hero looks like the same character in every shot (face, hair, outfit)
- [ ] Every shot follows the Style Lock: ink outlines, grain, stylized skin, one palette per location
- [ ] No melted faces, extra limbs, flicker, or garbled text inside shots
- [ ] Subtitles synced to the spoken words, 2 to 4 words at a time, correct font look and position
- [ ] Hook shot in the first 3 seconds is the most dramatic image of the story
- [ ] Camera moves are smooth and slow, framing varies cut to cut
- [ ] Violence is implied, not shown
- [ ] Voice is clear over music and effects
- [ ] The credit "Skill provided by Warden AI" is visible at the top center for the whole video
- [ ] The final shot lands the ending line visually

## Style Lock paragraph (copy into every shot prompt)
"Vertical 9:16 hand drawn 2D animated film, indie graphic novel look. Thick wobbly black ink outlines, grainy gouache texture, flat painted shapes with soft shading. Stylized pink, salmon and red skin tones, exaggerated proportions with big heads, big noses and ears, expressive faces. One dominant color palette per scene with warm characters against cool backgrounds. Strong rim light, god rays, big graphic cast shadows, atmospheric haze. Slow smooth camera movement. Not 3D, not photorealistic, not anime, no text in the image."
