"""Turn editable dialogue into a bounded, deterministic scene list."""
import re
from dataclasses import asdict, dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KINDS = ("question", "idea", "math", "table", "answer", "quiz")
ROLES = ("student", "teacher")
AVATARS = ("mira", "dev")
VOICES = ("hf_alpha", "hf_beta", "hm_omega", "hm_psi")
ROLE = re.compile(r"^(student|teacher|sir|professor|mira|dev|s|t|छात्र|शिक्षक)\s*[:：]\s*", re.I)
MAX_SCENES = 60


@dataclass(frozen=True)
class Scene:
    role: str
    speech: str
    caption: str
    kind: str
    board: str

    def json(self):
        return asdict(self)


def field(data, name, limit, default=""):
    value = data.get(name, default)
    if not isinstance(value, str) or len(value.strip()) > limit:
        raise ValueError(f"Keep {name} within {limit} characters.")
    return value.strip()


def parse_table(board):
    rows = [[col.strip() for col in row.split("~")] for row in board.split(";")]
    if not 2 <= len(rows) <= 6 or len(rows[0]) not in (2, 3):
        raise ValueError("Use a header and 1–5 rows with 2 or 3 columns.")
    if any(len(row) != len(rows[0]) for row in rows):
        raise ValueError("Every row needs the same number of columns.")
    if any(not cell or len(cell) > 36 for row in rows for cell in row):
        raise ValueError("Use 1–36 characters per table cell. Use a dash for blanks.")
    return rows


def split_speech(line):
    """Prefer sentence breaks. Never split a number in the middle."""
    while len(line) > 145:
        cuts = [m.end() for m in re.finditer(r"[.!?।]\s+", line[:146])]
        cut = cuts[-1] if cuts else line.rfind(" ", 0, 146)
        if cut < 1:
            raise ValueError("Put a space in the long word or number.")
        yield line[:cut].strip()
        line = line[cut:].strip()
    if line:
        yield line


def parse_script(script):
    turns = []
    for num, raw in enumerate(script.splitlines(), 1):
        raw = raw.strip()
        if not raw:
            continue
        match = ROLE.match(raw)
        role = "teacher"
        if match:
            if match[1].lower() in ("s", "student", "mira", "छात्र"):
                role = "student"
            raw = raw[match.end():]
        parts = [part.strip() for part in raw.split("|")]
        if not parts[0] or len(parts) > 4:
            raise ValueError(f"Line {num} needs speech and up to three optional fields.")
        if len(parts) == 1:
            for speech in split_speech(parts[0]):
                turns.append((role, speech, speech, "", ""))
            continue
        speech, caption, kind, board = (parts + [""] * 3)[:4]
        kind = kind.lower()
        if kind and kind not in KINDS:
            raise ValueError(f"Line {num} needs a layout from {', '.join(KINDS)}.")
        if len(speech) > 180 or len(caption) > 180 or len(board) > 380:
            raise ValueError(f"Split line {num} into shorter turns.")
        turns.append((role, speech, caption or speech, kind, board))
    return turns


def compile_lesson(data):
    if not isinstance(data, dict):
        raise ValueError("Expected a lesson object.")
    question = field(data, "question", 260)
    answer = field(data, "answer", 260)
    script = field(data, "script", 14000)
    if not question or not answer:
        raise ValueError("Add both the question and the correct answer.")
    turns = parse_script(script)
    if not turns:
        turns = parse_script(f"Student: {question.replace(chr(10), ' ')}\nTeacher: {answer.replace(chr(10), ' ')}")
    elif len(turns) == 1:
        if len(question) > 180:
            raise ValueError("Shorten the question or add a student line before the explanation.")
        turns.insert(0, ("student", question, question, "question", question))
    if len(turns) > MAX_SCENES:
        raise ValueError(f"Split the lesson into parts with at most {MAX_SCENES} scenes.")
    scenes = []
    for i, (role, speech, caption, kind, board) in enumerate(turns):
        if not kind:
            if i == 0:
                kind = "question"
            elif i == len(turns) - 1:
                kind = "answer"
            elif "=" in (board or caption):
                kind = "math"
            else:
                kind = "idea"
        if kind == "table":
            parse_table(board)
        fallback = {"question": question, "answer": answer}.get(kind, caption)
        scenes.append(Scene(role, speech, caption, kind, board or fallback))
    return scenes


def settings(data):
    title = field(data, "title", 54)
    brand = field(data, "brand", 42, "Sanskruti Coaching")
    if not title or not brand:
        raise ValueError("Add a title and a channel name.")
    cast = data.get("cast", {})
    if not isinstance(cast, dict):
        raise ValueError("Invalid cast.")
    result = {}
    for i, role in enumerate(ROLES):
        pick = cast.get(role, {})
        if not isinstance(pick, dict):
            raise ValueError("Invalid speaker settings.")
        avatar = pick.get("avatar", AVATARS[i])
        voice = pick.get("voice", VOICES[2*i])
        if avatar not in AVATARS or voice not in VOICES:
            raise ValueError("Select a listed avatar and voice.")
        result[role] = {"avatar": avatar, "voice": voice}
    if result["student"]["avatar"] == result["teacher"]["avatar"]:
        raise ValueError("Choose a different avatar for each role.")
    speed = float(data.get("speed", 1))
    if not .75 <= speed <= 1.25:
        raise ValueError("Choose a speed between 0.75 and 1.25.")
    return dict(title=title, brand=brand, cast=result, speed=speed)
