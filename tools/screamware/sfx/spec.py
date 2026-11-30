"""What the generator (OpenRouter bytedance-seed/seed-audio-1-0) is asked for: SCREAMWARE's foley flavours.
Each entry: raw name -> (prompt, takes, kind). Every prompt is prefixed with PREFIX. The kind sets the cleaning
filters in analyze.py (foley / noisy / whoosh). The model bills by the second of audio it returns ($0.0025/s) and a
prompt that asks for repeats "with pauses" comes back 10 s long - so every prompt asks for ONE short event; the
numbered takes of a set are cut and varied from it in build.py.
Listed in the order they matter: what a player hears every spin and every win first, then features and bonuses."""

PREFIX = '[Sound effect only. No voice, no speech, no music.] '

S = {
    # ---- the board: landings, stops, a win leaving ----
    'key_press':    ('one big chunky mechanical keyboard key pressed down firmly, a single deep soft plastic thock, short, close up, quiet room', 2, 'foley'),
    'sticker_slap': ('a hand slapping a paper sticker flat onto a plastic laptop lid, a single soft dull pat, short, close up, quiet room', 1, 'foley'),
    'paper_thud':   ('a thick comic book dropped flat onto a wooden desk, a single soft low papery thud, short, close up, quiet room', 1, 'foley'),
    'floppy_clunk': ('a 3.5 inch floppy disk pushed into an old computer disk drive, a single soft low plastic clunk, short, close up, quiet room', 2, 'foley'),
    'sticker_peel': ('a vinyl sticker peeled quickly off a plastic surface, a single short soft sticky peel, close up, quiet room', 2, 'noisy'),
    'paper_tear':   ('a page of an old comic book torn in half quickly, a single short soft paper rip, close up, quiet room', 2, 'noisy'),
    # ---- the nine symbols' signatures ----
    'floppy_seek':  ('an old floppy disk drive reading a disk, the head seeking with soft low buzzing grunts and small clicks, short, close up, quiet room', 1, 'foley'),
    'bubbles':      ('thick liquid bubbling in a glass laboratory jar, a few soft round low bloops, short, close up, quiet room', 1, 'foley'),
    'teeth':        ('a plastic wind-up chattering teeth toy clattering quickly for one second, soft plastic clacks, close up, quiet room', 2, 'foley'),
    'scythe':       ('a long heavy blade swung once through the air, a single dark low soft swish, short, quiet room', 2, 'whoosh'),
    'gasp':         ('a single short startled cartoon gasp, one quick soft sharp intake of breath, close up, quiet room', 2, 'foley'),
    'bone_clack':   ('two hollow dry bones knocked together once, a single soft hollow woody clack, short, close up, quiet room', 1, 'foley'),
    'servo':        ('a small security camera turning, a short soft servo motor whirr followed by one soft low electronic beep, close up, quiet room', 1, 'foley'),
    'sand':         ('fine sand pouring softly inside a glass hourglass for a moment, a gentle short hiss, close up, quiet room', 1, 'noisy'),
    'ghost':        ('a soft hollow spooky whistle rising and falling once, like wind blown across the mouth of a bottle, a gentle cartoon ghost whoo, short', 1, 'whoosh'),
    # ---- features: Glitch Bomb, DEL / ALL keys, Upload Tower, scatters ----
    'fuse':         ('a cartoon bomb fuse being lit, a match strike then the fuse fizzing and sparkling softly for a moment, short, close up, quiet room', 2, 'noisy'),
    'blast':        ('a soft muffled cartoon explosion, a single low round boom with a puff of air, warm and distant, no debris, no crackle, short', 2, 'whoosh'),
    'modem':        ('an old dial-up modem connecting, soft warbling data chirps and a rising tone, lo-fi, quiet, short', 1, 'foley'),
    'crt_on':       ('an old CRT television switched on, a soft low thump, a short crackle of static electricity and a faint low hum, close up, quiet room, short', 1, 'foley'),
    'static':       ('a short soft burst of analog television static noise, crackly and lo-fi, half a second, then silence', 1, 'noisy'),
    'zap':          ('a small soft electric spark, a single short buzzing zap of electricity, close up, quiet room', 1, 'noisy'),
    'tape_rewind':  ('a cassette tape rewinding fast for one second, a rising whirr that stops with a soft click, close up, quiet room', 1, 'whoosh'),
    'typing':       ('one second of fast typing on an old mechanical computer keyboard, soft plastic clacks, close up, quiet room', 1, 'foley'),
    'windup':       ('a wind-up toy key turned once, four soft mechanical ratchet clicks, short, close up, quiet room', 1, 'foley'),
    'relay':        ('a small electrical relay switch clicking, one soft click, repeated four times slowly with pauses, close up, quiet room', 1, 'foley'),
    'jar_clink':    ('a glass jar set down gently on a wooden desk, a single soft low clink, short, close up, quiet room', 1, 'foley'),
    # servo_1 came back all but silent (peak -44 dBFS, nothing left after cleaning): asked again, as a motor only
    'servo_whirr':  ('a small electric servo motor turning for half a second, a single short soft low whirr, close up, quiet room', 1, 'foley'),
}


# What came back (2026-11-30, 36 calls, 124.6 s of audio, $0.3115) - read on the review sheets (review.py raw), not by ear:
#   REJECTED  modem_1   8.5 s of one plain held tone near 600 Hz, no data chatter at all -> the modem is synthesised (build.modem)
#             servo_1   all but silent (peak -44 dBFS; nothing left after cleaning)       -> asked again as servo_whirr
#   COSTLY    relay_1   asked for "four times slowly with pauses": 10 s ($0.025) for three 30 ms clicks (they are used)
#             floppy_seek_1 13.5 s, modem_1 8.5 s, sand_1 6.5 s, bubbles_1 6 s, crt_on_1 5.5 s: a prompt that describes
#             something going on "for a moment" runs long; "a single ..., short" comes back at 0.7 - 2.5 s
#   No take was rejected by analyze.py's rules (clipping, a noisy bed, speech-likeness over 0.08; the highest was
#   bubbles_1 at 0.058). gasp_1 / gasp_2 are a breathy gasp, as asked - the Screamer's signature.


def jobs():
    for name, (p, n, kind) in S.items():
        yield name, PREFIX + p, n, kind
