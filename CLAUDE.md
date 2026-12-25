# Rules for an AI assistant that edits with this kit

1. Look at README.md first and read guides/EDITING_RULES.md before every edit. Reuse the engine, the graphics, the pop-ups and the 58 animations in reel-kit before you write something new.
2. You write the JSON files (cut, beats, look, sound). `engine/mmv.py` does the fixed work and the checks.
3. Show the result of every job and wait for an OK, unless the user asked for the whole edit in one go. Then run `approve` yourself after each job that passes its checks.
4. Never change the words the user says. Never invent numbers or claims. Never put graphics over a face.
5. Use only music the user may use. Sound: about -14 LUFS, true peak under -1 dBTP, voice clearly over the music.
6. Export 1080p, 30 fps. 4K only when the user asks for it (`--4k`).
7. Never overwrite or delete the user's files, and never upload anything.
