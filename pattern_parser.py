"""Parse metadata encoded in EMG dataset filenames."""

import re

# EP_2807_MADC_p6_kl_EMG_kon5kg.csv

def pattern_parser(filepath):
    """Extract participant, limb, session, and exercise metadata from a path.

    Args:
        filepath: Path or filename of an EMG CSV dataset.

    Returns:
        A dictionary containing parsed filename metadata.
    """

    name = filepath.split('/')[-1].replace('.csv', '')
    parts = name.split('_')

    # patient initials
    participant = parts[0]


    # ^-start of string
    # p - matches p letter
    # \d+ - one or more digits
    # $-end of string
    session = next((p for p in parts if re.match(r"^p\d+$", p)), "unknown")

    limb_meaning = {"kl": "left", "kp": "right"}
    limb_key = next((p for p in parts if p in limb_meaning), "unknown")
    limb = limb_meaning.get(limb_key, "unknown")

    signal_type = "EMG" if "EMG" in parts else "unknown"

    exercise_meaning = {
        "izo": "isometric contractions",
        "kon": "concentric contractions",
        "kon3kg": "concentric contractions with 3 kg load",
        "kon5kg": "concentric contractions with 5 kg load",
        "przysiadyprzed": "squat series performed before training",
        "przysiadypo": "squat series performed after training",
        "trening": "30-minute interval training session",
        "odmowa": "continuous contraction until failure (1–2 min)",
        "rower": "training session on a cycle ergometer",
        "wiosla": "training session on an ergometer",
        "bieznia": "training session on a treadmill"
    }

    # handle parts like "trening1" or "rower4" (key + trailing number)
    exercise = "unknown"
    exercise_key = None
    exercise_variant = None
    for p in parts:
        if p in exercise_meaning:
            exercise = exercise_meaning[p]
            exercise_key = p
            break
        # check for a known key followed by digits, e.g. trening1, rower4
        for key in exercise_meaning:
            if p.startswith(key):
                suffix = p[len(key):]
                if suffix.isdigit() and suffix != "":
                    exercise = exercise_meaning[key]
                    exercise_key = key
                    try:
                        exercise_variant = int(suffix)
                    except ValueError:
                        exercise_variant = None
                    break
        if exercise_key:
            break

    return {
        "filename": name,
        "participant": participant,
        "session": session,
        "limb": limb,
        "limb_key": limb_key,
        "signal_type": signal_type,
        "exercise": exercise,
        "exercise_key": exercise_key,
        "exercise_variant": exercise_variant,
    }
