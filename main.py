import os

import pyttsx3
from pydub import AudioSegment
from pydub.generators import Sine, WhiteNoise

# =========================================================
# CONFIG
# =========================================================

MAX_REPS = 12
OUTPUT_MP3 = "kieser_workout.mp3"

SAMPLE_RATE = 44100
BEEP_DURATION_MS = 100
CLICK_DURATION_MS = 5

UP_FREQ = 1000
DOWN_FREQ = 500
INTRO_FREQ = 440

# EVENT LIST (12 seconds)
EVENTS = [
    "up",
    "up",
    "up",
    "say",
    "click",
    "click",
    "down",
    "down",
    "down",
    "say",
    "click",
    "click",
]

number_trim_amounts = {
    1: 150,
    2: 86,
    3: 87,
    4: 170,
    5: 145,
    6: 138,
    7: 104,
    8: 81,
    9: 62,
    10: 67,
    11: 47,
    12: 13,
}

# =========================================================
# SOUND GENERATORS
# =========================================================


def beep(freq):
    return Sine(freq).to_audio_segment(duration=BEEP_DURATION_MS)


def click():
    # short white noise burst for a "tick" sound
    seg = WhiteNoise().to_audio_segment(duration=CLICK_DURATION_MS)
    # normalize loudness a bit
    return seg - 10


# =========================================================
# GENERATE SPOKEN NUMBERS (pyttsx3)
# =========================================================


def generate_number_audio(n):
    filename = f"num_{n}.aiff"

    if not os.path.exists(filename):
        print(f"Generating {filename}")
        engine = pyttsx3.init(driverName="nsss")
        engine.setProperty("rate", 180)
        engine.save_to_file(str(n), filename)
        engine.runAndWait()

    # load with auto-detection (macOS saves AIFF)
    start = 0
    if n in number_trim_amounts:
        start = number_trim_amounts[n]
    return AudioSegment.from_file(filename)[start:]


spoken = {i: generate_number_audio(i) for i in range(1, MAX_REPS + 1)}


def intro():
    sounds = [
        spoken[5],
        spoken[4],
        spoken[3],
        spoken[2],
        spoken[1],
    ]

    padding = AudioSegment.silent(duration=1000)
    result = AudioSegment.silent(duration=0)

    for s in sounds:
        result += s + padding[len(s) :]

    return result


# =========================================================
# BUILD FULL TRACK
# =========================================================

full = AudioSegment.silent(duration=0)

full += intro()

full_padding = AudioSegment.silent(duration=1000)
for rep in range(1, MAX_REPS + 1):
    sec_index = 0
    for event in EVENTS:
        if event == "up":
            sound = beep(UP_FREQ)
        elif event == "down":
            sound = beep(DOWN_FREQ)
        elif event == "click":
            sound = click()
        elif event == "say":
            sound = spoken[rep][:1000]
        else:
            raise RuntimeError(f"Undefined command: {event}")

        print(f"Second {sec_index}: {event}")
        print(f"  Length of event sound: {len(sound)}")

        total_sound = sound + full_padding[len(sound) :]
        print(f"  Total sound length: {len(sound)}")

        full += total_sound
        sec_index += 1

# =========================================================
# EXPORT
# =========================================================

full.export(OUTPUT_MP3, format="mp3")
print("Generated:", OUTPUT_MP3)
