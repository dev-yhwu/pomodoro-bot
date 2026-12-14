"""Core pomodoro logic, kept free of Discord so it can be tested offline."""

from dataclasses import dataclass, field

WORK, SHORT_BREAK, LONG_BREAK = "work", "short break", "long break"


@dataclass
class Session:
    user_id: int
    work_minutes: int = 25
    short_break_minutes: int = 5
    long_break_minutes: int = 15
    cycles_before_long_break: int = 4
    phase: str = WORK
    completed_work: int = 0
    running: bool = False
    # Seconds left in the current phase; set when a phase starts.
    remaining_seconds: int = field(default=0)

    def __post_init__(self):
        for name in ("work_minutes", "short_break_minutes", "long_break_minutes"):
            value = getattr(self, name)
            if not 1 <= value <= 180:
                raise ValueError(f"{name} must be between 1 and 180 minutes")
        if not 1 <= self.cycles_before_long_break <= 12:
            raise ValueError("cycles_before_long_break must be between 1 and 12")
        self.remaining_seconds = self.work_minutes * 60

    def phase_seconds(self, phase=None):
        phase = phase or self.phase
        return {
            WORK: self.work_minutes,
            SHORT_BREAK: self.short_break_minutes,
            LONG_BREAK: self.long_break_minutes,
        }[phase] * 60

    def start(self):
        self.running = True
        return self.phase

    def pause(self):
        self.running = False

    def reset(self):
        self.phase = WORK
        self.completed_work = 0
        self.running = False
        self.remaining_seconds = self.phase_seconds()

    def advance(self):
        """Move to the next phase; returns (finished_phase, next_phase)."""
        finished = self.phase
        if finished == WORK:
            self.completed_work += 1
            if self.completed_work % self.cycles_before_long_break == 0:
                self.phase = LONG_BREAK
            else:
                self.phase = SHORT_BREAK
        else:
            self.phase = WORK
        self.remaining_seconds = self.phase_seconds()
        return finished, self.phase

    def status(self):
        minutes, seconds = divmod(max(self.remaining_seconds, 0), 60)
        state = "running" if self.running else "paused"
        return (
            f"{self.phase}, {minutes:02d}:{seconds:02d} left, {state}, "
            f"{self.completed_work} work session(s) done"
        )


def parse_minutes(text, default):
    """Parse an optional minutes argument like '25' or '25m'."""
    if text is None or str(text).strip() == "":
        return default
    cleaned = str(text).strip().lower().removesuffix("m")
    try:
        value = int(cleaned)
    except ValueError:
        raise ValueError("minutes must be a whole number, e.g. 25") from None
    if not 1 <= value <= 180:
        raise ValueError("minutes must be between 1 and 180")
    return value
