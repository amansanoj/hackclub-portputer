import json

STATE_FILE = "pet_state.json"


def _clamp(value, lo=0, hi=100):
    return max(lo, min(hi, value))


class PetState:
    def __init__(self):
        self.happiness = 70
        self.energy = 70
        self.name = "Pixel"
        self._load()

    # persistence

    def _load(self):
        try:
            with open(STATE_FILE, "r") as f:
                data = json.load(f)
                self.happiness = _clamp(data.get("happiness", self.happiness))
                self.energy = _clamp(data.get("energy", self.energy))
                self.name = data.get("name", self.name)
        except (OSError, ValueError):
            pass

    def save(self):
        try:
            with open(STATE_FILE, "w") as f:
                json.dump(
                    {
                        "happiness": self.happiness,
                        "energy": self.energy,
                        "name": self.name,
                    },
                    f,
                )
        except OSError:
            pass

    # stat mutation helpers

    def adjust_happiness(self, amount):
        self.happiness = _clamp(self.happiness + amount)

    def adjust_energy(self, amount):
        self.energy = _clamp(self.energy + amount)

    def tick_decay(self, happiness_decay=1, energy_decay=1):
        self.adjust_happiness(-happiness_decay)
        self.adjust_energy(-energy_decay)

    def mood(self):
        avg = (self.happiness + self.energy) / 2
        if avg >= 80:
            return "ecstatic"
        elif avg >= 60:
            return "happy"
        elif avg >= 40:
            return "neutral"
        elif avg >= 20:
            return "sad"
        else:
            return "critical"

    # rendering

    FACES = {
        "ecstatic": "(^o^)",
        "happy": "(^_^)",
        "neutral": "(-_-)",
        "sad": "(;_;)",
        "critical": "(x_x)",
    }

    def face(self):
        return self.FACES[self.mood()]

    def draw(self, display, x, y, scale=3):
        mood = self.mood()
        face_str = self.FACES[mood]

        mood_colors = {
            "ecstatic": 0x00FF00,
            "happy": 0x7CFC00,
            "neutral": 0xFFFF00,
            "sad": 0xFFA500,
            "critical": 0xFF0000,
        }
        color = mood_colors[mood]

        display.setTextColor(color, 0x000000)
        display.setTextSize(scale)
        display.setCursor(x, y)
        display.print(face_str)

        display.setTextSize(1)
        display.setTextColor(0xFFFFFF, 0x000000)
        display.setCursor(x, y + (10 * scale) + 4)
        display.print("H:{}".format(self.happiness))
        display.setCursor(x, y + (10 * scale) + 14)
        display.print("E:{}".format(self.energy))
