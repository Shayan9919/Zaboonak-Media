# Zaboonak: everyday situations reel (about 58 seconds, 1080×1920)

**Look:** a handmade stop-motion world. Felt and clay puppets in tiny lamp-lit sets, like a crafted animated short film.
**Idea:** four people, four moments where language gets in the way, and the app quietly fixes each one. In the last shot the camera pulls back and all four rooms turn out to be in one little house.
**Music:** new score. Felt piano and solo cello from the first second, growing to full strings and horns at the house reveal.
**Text:** captions in Farsi, app screens in English, no web address on the end card.

| Time | Scene | Feature | What is said | Farsi on screen |
|---|---|---|---|---|
| 0:00 to 0:05 | Doctor talks, patient is lost | hook | Doctor: "Your tests look good. It's only a small infection." | «دکتر حرف می زند، شما متوجه نمی شوید؟» |
| 0:05 to 0:10 | Patient lifts the phone, worry melts | Two-way conversation | Patient: «کی خوب می شوم؟» App: "When will I get better?" | «جواب آزمایش هایتان خوب است. فقط یک عفونت ساده است.» |
| 0:10 to 0:14 | Doctor answers, both smile | Two-way conversation | Doctor: "In about a week." | «حدود یک هفته دیگر.» |
| 0:14 to 0:19 | Lecture hall, professor and a model of the planets | Speech mode | "Every star you see tonight is light from the past." | «هر ستاره ای که امشب می بینید، نوری از گذشته است.» |
| 0:19 to 0:25 | The student reads along, paper stars come down around them | Speech mode | | «درس را همان لحظه به فارسی بخوانید» |
| 0:25 to 0:35 | Grandparents watch an old love film | Live subtitles | Actress: "I waited for you all these years." | «همه این سال ها منتظرت بودم.» |
| 0:35 to 0:47 | Father and daughter bake along with a chef's video | Video dubbing | Chef: "Now fold the dough gently, like a blanket." Then the same line in Farsi voice | «حالا خمیر را آرام تا کنید، مثل پتو.» |
| 0:47 to 0:53 | Camera pulls back: all four rooms are one small house at night | all four | | «هر جای زندگی، به زبان خودتان» |
| 0:53 to 0:58 | End card | | | زبونک، دانلود رایگان، App Store, Google Play |

---

# Making it: exact settings and prompts

Every picture prompt starts with STYLE; every video prompt ends with MOTION.

**STYLE:** Handcrafted stop-motion animation still: needle-felted wool and matte clay puppets with visible fibres and fingerprints, simple expressive faces with small black bead eyes and separate eyebrows, knitted and stitched fabric clothes, miniature handmade set with real paper, wood and cloth textures, shallow macro depth of field, warm practical lamp light against soft teal shadows, turquoise and golden-yellow accents, tender cinematic mood. No text, letters, numbers or logos anywhere.

**MOTION:** Handmade stop-motion animation feel, puppets animated on twos, subtle natural acting, blinking, real-time motion, single continuous shot, no cuts. No text, no subtitles.

## Step 1. Cast sheet: gpt-image-2.6-sunburst, 16:9, 2k, one image, no references (24 credits)
STYLE + Character line-up sheet on a plain warm grey background, eight full-body puppets standing side by side, evenly spaced, front view, same scale: 1) woman doctor, about 50, silver-streaked bun, round glasses, white felt coat, stethoscope; 2) woman patient, about 35, dark wavy wool hair, turquoise knitted cardigan, mustard scarf; 3) professor, about 60, bald on top, grey beard, brown tweed jacket; 4) student, about 20, curly black hair, yellow hoodie, headphones round the neck; 5) grandfather, about 78, white moustache, olive cardigan; 6) grandmother, about 75, white hair, loose floral headscarf, plum cardigan; 7) father, about 38, short dark beard, rolled-up denim shirt, apron; 8) daughter, about 7, two dark braids, yellow dress, small apron.

## Step 2. Ten opening pictures: nano-banana-3, 9:16, 2k, reference_image = the cast sheet (13 credits each, 130)
Each is STYLE + "Use the exact puppets from the cast sheet." + the scene. Upper fifth kept calm and dark for the caption; lower quarter kept uncluttered for the app panel.
- **1a** Small doctor's office, seen over the patient's shoulder. The doctor (1) sits behind a wooden desk with papers, mid-explanation, one hand raised. The patient (2) is in the near foreground, shoulders tense. Rain on a tiny window, green desk lamp.
- **1b** Same office, front medium close-up of the patient (2) holding a small phone up in front of her, its back to the camera, screen light on her face, worried eyebrows, looking at the screen.
- **1c** Same office, side view of doctor (1) and patient (2) leaning toward each other across the desk, the phone lying flat between them with a soft turquoise glow.
- **2a** Miniature wooden lecture hall seen from the back rows. The professor (3) stands beside a brass model of the planets under a spotlight; rows of felt students from behind; the student (4) in the near foreground.
- **2b** Front medium shot of the student (4) at a wooden lecture desk, phone propped on a stack of books with its back to the camera, face lit by the screen, folded paper stars hanging on threads above in a dark blue hall.
- **3a** Cosy evening living room. Grandfather (5) and grandmother (6) side by side on a small sofa under a crocheted blanket, facing camera, lit by the glow of a tablet on a low table seen from behind. Patterned rug, glass tea cups, floor lamp.
- **3b** Over the grandparents' shoulders toward the tablet on its stand, tablet straight on and large in the middle. On its screen, an old black-and-white film with two puppet lovers in 1940s coats on a rainy train platform.
- **4a** Warm home kitchen seen over the shoulders of the father (7) and daughter (8) at a floury counter, a tablet straight on in the middle. On its screen, a cheerful puppet chef in a white hat holds dough.
- **4b** Front view of the father (7) and daughter (8) at the counter, small hands and big hands together on a sheet of dough, flour in the air, copper pans behind.
- **5** Front view of a tall handmade wooden dolls' house at night, front open, four lit rooms: doctor's office with (1) and (2), lecture room with (3) and (4), living room with (5) and (6), kitchen with (7) and (8). Paper trees, felt snow, deep blue sky with paper stars.

## Step 3. Ten shots: happywan, 1080p, no sound, first_frame = the matching picture (37 credits a second, 57 seconds, 2,109)
Each is the action + MOTION.
- **1a, 6s** The doctor talks and gestures with one hand, mouth opening and closing as she speaks. The patient shrugs slightly and tilts her head, not understanding. Rain runs down the window. Very slow push in.
- **1b, 5s** The patient reads the phone; her raised eyebrows drop, she breathes out and smiles, then speaks a short question toward the phone. Camera locked.
- **1c, 5s** The doctor looks at the phone, nods and answers with a few words. The patient puts a hand on her heart and laughs with relief. Very slow push in.
- **2a, 5s** The professor talks and turns the brass planets with one hand; the planets circle. Students shift slightly. Slow glide forward.
- **2b, 6s** The student looks from the phone up to the ceiling in wonder as the paper stars drift down on their threads and begin to glow. Slow push in.
- **3a, 6s** The glow of the film flickers on their faces. The grandmother rests her head on the grandfather's shoulder; he dabs one eye with a handkerchief. Very slow push in.
- **3b, 5s** On the screen the woman in the film speaks to the man and he takes her hand in the rain. The grandparents stay still. Camera completely locked, tablet does not move.
- **4a, 6s** On the screen the chef talks and folds a sheet of dough. The daughter bounces on her toes and points at the screen. Camera completely locked, tablet does not move.
- **4b, 6s** Father and daughter fold the dough over gently together, flour puffs up, the daughter gets flour on her nose and they laugh. Slow push in.
- **5, 7s** The camera pulls back slowly and smoothly to show the whole house in the snow. Tiny movements in every lit room, paper snow falls.

## Step 4. Sound
- **Music, suno-v6** (custom, instrumental, 70 seconds, one task, two versions): Emotional cinematic orchestral score, 72 BPM, starts immediately with intimate felt piano and solo cello, tender and hopeful, warm string section joins, steady build, French horns and full soaring strings at the climax, gentle resolved piano ending, rich film mix. Avoid: playful, whistling, ukulele, pop, electronic beat, comedy, vocals.
- **Voices, gemini-3.8-flash-tts** (nine short lines, the "What is said" column): doctor Sulafat (2 lines), patient Vindemiatrix (Farsi), app Iapetus (1 English, 1 Farsi reading of the doctor's first answer), professor Rasalgethi, actress Achernar, chef Achird, dubbed Farsi chef Iapetus.
- **Room sounds, eleven-sfx-v2** (four, 6s each): soft rain on a window in a small office; quiet lecture hall room tone; old film projector whirr with distant rain; dough being folded on a floury wooden board.

Captions, app panels, end card, editing and mixing are made by code here and use no credits.
