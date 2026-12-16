# Exercise images from real photo references (2026-12-16)

Text-only prompts drew wrong machines and poses (r033). Method that worked:

1. Real start/end photos: github.com/yuhonas/free-exercise-db, `exercises/<Name>/0.jpg` (start) and `1.jpg` (end),
   e.g. Reverse_Machine_Flyes, Leverage_Shoulder_Press, Leg_Press, Leg_Extensions, Hack_Squat, Lying_Leg_Curls,
   Seated_Cable_Rows, Full_Range-Of-Motion_Lat_Pulldown. Used only as an internal pose reference, never published
   (the photos look like bodybuilding.com originals; their rights are unclear).
2. Character reference: a plain sheet with no machine (`assets/characters/blanket/reference_front.png`). A scene
   image as reference makes the model copy that scene's machine and pose (failed test with r033_press_start_b).
3. Magnific images_generate (free, 20 a day), references [photo, character sheet], prompt says: copy machine, pose
   and camera from image 1; only the look from image 2; describe the arm position in words; "No text".
4. Editing a finished picture to move the arms did not work (the arms stayed where they were).
   If a start frame fails, use the good frame with movement arrows drawn on it.
5. Check every result by eye before use: machine, pose, number of arms and hands, the right side of the body shown.
6. Magnific's CDN is blocked from the workspace: fetch results through the Fetch Audio workflow (`audio_queue/`).

Update (same day, owner's check): the machine itself must match too. Best result so far: ONE reference only, the real
photo, with the prompt "Turn this gym photo into a cartoon illustration... keep the same machine, seat and chest pad,
handles and machine arms in the same positions, the same camera angle and body pose; change only the man (Blanket's
look described in words) and the colors". Start from photo 0, end from photo 1: both come out as the same scene
(r033_rfly2_start / r033_rfly2_end). Always make both frames: before the movement and after it.
