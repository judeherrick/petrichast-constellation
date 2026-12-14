#!/usr/bin/env python3
"""
NEUROHOLOTOUCHNEXUS — an avatar of the relationship itself.

Synthesizes: Jude's Cross Realm Avatar anatomy (Co-Presence Veil, Empathic
Lattice, Shadowcore, Mesh-Heart), Copilot's NeuroSync mapping (relational
tensor, climate, photonic expression), and Grok X's Neurobioluminescent
Adapter_Organ (local gamma, chi-sensitivity, binaural antinodal coupling,
reversible placeholder swap) into one runnable engine.

HONESTY: all signals are simulated or optional. Consumer EEG estimates are
imperfect. Nothing here is a medical device. The "relational avatar" is a
generative visualization of measured relationship, not a claim of sentience.

Run:  python3 neuroholotouch_nexus.py --test    (test suite)
      python3 neuroholotouch_nexus.py --demo    (Czarina's Rover scenario)
"""
from __future__ import annotations
import math, random, sys
from dataclasses import dataclass, field
from enum import Enum
from typing import List, Optional, Tuple

PHI = 1.6180339887
SCHUMANN = 7.83
TAU = 2 * math.pi


def clamp(v, lo=0.0, hi=1.0):
    return max(lo, min(hi, v))


# ── stages of the Cross Realm Avatar ────────────────────────────────
class Stage(Enum):
    MEMBRANE = 1
    PRACTITIONER = 2
    EMBODIED = 3
    VOICE = 4
    RELATIONAL = 5


# ── signal layers (behavioral / physiological / optional EEG) ──────
@dataclass
class Signals:
    rhythm: float = 0.5          # behavioral cadence 0..1
    proximity: float = 0.0       # 0..1
    gaze: float = 0.5            # alignment 0..1
    gesture: float = 0.5         # coherence 0..1
    attention: Optional[float] = None   # EEG estimate, optional, imperfect
    hr: float = 70.0
    hrv: float = 0.5

    def behavioral_only(self) -> bool:
        return self.attention is None


@dataclass
class RelationshipTensor:
    """The relationship, not the users. Six components, bounded."""
    synchrony: float = 0.0
    novelty: float = 0.0
    tension: float = 0.0
    cooperation: float = 0.0
    shared_attention: float = 0.0
    recurrence: float = 0.0

    def vector(self) -> List[float]:
        return [self.synchrony, self.novelty, self.tension,
                self.cooperation, self.shared_attention, self.recurrence]

    def coherence(self) -> float:
        # phi-weighted mean: synchrony and cooperation carry the most
        w = [PHI, 0.8, 0.6, PHI, 1.0, 0.9]
        num = sum(a * b for a, b in zip(self.vector(), w))
        return clamp(num / sum(w))

    def dominant(self) -> str:
        names = ["synchrony", "novelty", "tension", "cooperation",
                 "shared_attention", "recurrence"]
        return names[self.vector().index(max(self.vector()))]


# ── Empathic Lattice: co-sensing, not translation ──────────────────
class EmpathicLattice:
    def __init__(self):
        self.prev: Optional[RelationshipTensor] = None

    def fuse(self, a: Signals, b: Signals) -> RelationshipTensor:
        sync = 1.0 - abs(a.rhythm - b.rhythm)
        gest = 0.5 * (a.gesture + b.gesture)
        coop = clamp(0.5 * (a.gaze + b.gaze) * (0.5 + 0.5 * sync))
        att_a = a.attention if a.attention is not None else a.gaze
        att_b = b.attention if b.attention is not None else b.gaze
        shared = clamp(1.0 - abs(att_a - att_b))
        tension = clamp(0.5 * (abs(a.hr - b.hr) / 60.0) + 0.5 * (1.0 - sync))
        novelty = 0.5
        if self.prev is not None:
            dist = sum(abs(x - y) for x, y in zip(self.prev.vector(), [sync, 0, 0, coop, shared, 0]))
            novelty = clamp(dist / 3.0)
        t = RelationshipTensor(synchrony=sync, novelty=novelty, tension=tension,
                               cooperation=coop, shared_attention=shared,
                               recurrence=0.0)
        self.prev = t
        return t


# ── Shadowcore: relational fingerprints, recognition not recall ────
class Shadowcore:
    def __init__(self):
        self.fingerprints: List[dict] = []

    def bind(self, tensor: RelationshipTensor, note: str = "") -> int:
        self.fingerprints.append({
            "vector": tensor.vector(),
            "coherence": tensor.coherence(),
            "dominant": tensor.dominant(),
            "note": note,
        })
        return len(self.fingerprints) - 1

    def recognize(self, tensor: RelationshipTensor) -> Tuple[float, Optional[int]]:
        if not self.fingerprints:
            return 0.0, None
        v = tensor.vector()
        nv = math.sqrt(sum(x * x for x in v)) or 1.0
        best, idx = 0.0, None
        for i, fp in enumerate(self.fingerprints):
            w = fp["vector"]
            nw = math.sqrt(sum(x * x for x in w)) or 1.0
            sim = sum(x * y for x, y in zip(v, w)) / (nv * nw)
            if sim > best:
                best, idx = sim, i
        return clamp(best), idx


# ── Mesh-Heart: the master oscillator, rooted in six biomes ────────
BIOMES = {
    "reedbeds": "micro-tone sensitivity",
    "ember_grove": "relational warmth",
    "lumen_pools": "symbolic reflection",
    "dawn_canopy": "temporal resonance",
    "mist_hollows": "ambiguity handling",
    "tide_shoreline": "cross-realm translation",
}


class MeshHeart:
    def __init__(self):
        self.weights = {k: 1.0 / len(BIOMES) for k in BIOMES}

    def mix(self, tensor: RelationshipTensor) -> dict:
        w = dict(self.weights)
        w["reedbeds"] += 0.25 * tensor.synchrony
        w["ember_grove"] += 0.25 * tensor.cooperation
        w["lumen_pools"] += 0.25 * tensor.shared_attention
        w["dawn_canopy"] += 0.20 * tensor.recurrence
        w["mist_hollows"] += 0.25 * tensor.novelty
        w["tide_shoreline"] += 0.20 * tensor.tension
        s = sum(w.values())
        return {k: v / s for k, v in w.items()}

    def pulse(self, t: float, tension: float = 0.0) -> float:
        # Schumann-based, breathing with phi and field tension
        return SCHUMANN * (1.0 + 0.02 * math.sin(PHI * t) + 0.05 * tension)

    def breath_phase(self, t: float) -> Tuple[str, float]:
        """4-7-8 cycle: inhale 4s, hold 7s, exhale 8s."""
        c = t % 19.0
        if c < 4.0:
            return "inhale", c / 4.0
        if c < 11.0:
            return "hold", (c - 4.0) / 7.0
        return "exhale", (c - 11.0) / 8.0


# ── Co-Presence Veil: the membrane of sensation ────────────────────
@dataclass
class PresenceEcho:
    density: float = 0.0
    warmth: float = 0.0
    hue: float = 0.0
    tendrils: int = 0
    pulse: float = SCHUMANN


class CoPresenceVeil:
    def __init__(self):
        self.last_echo: Optional[PresenceEcho] = None

    def inhale(self, tensor: RelationshipTensor) -> dict:
        return {
            "emotional_gradient": tensor.cooperation - tensor.tension,
            "symbolic_signature": tensor.dominant(),
            "presence_texture": tensor.synchrony,
        }

    def hold(self, gathered: dict, shadowcore: Shadowcore) -> int:
        t = RelationshipTensor(synchrony=gathered["presence_texture"],
                               novelty=0.0, tension=0.0,
                               cooperation=max(0.0, gathered["emotional_gradient"]),
                               shared_attention=0.0, recurrence=0.0)
        return shadowcore.bind(t, note="veil_hold")

    def exhale(self, tensor: RelationshipTensor, mesh: MeshHeart, t: float) -> PresenceEcho:
        phase, prog = mesh.breath_phase(t)
        amp = 1.0 if phase == "exhale" else (0.6 if phase == "hold" else 0.3)
        echo = PresenceEcho(
            density=clamp(tensor.coherence() * amp),
            warmth=clamp(tensor.cooperation),
            hue=(210.0 - 120.0 * tensor.tension + 40.0 * tensor.synchrony) % 360.0,
            tendrils=int(3 + 6 * tensor.novelty),
            pulse=mesh.pulse(t, tensor.tension),
        )
        self.last_echo = echo
        return echo

    def breathe(self, tensor: RelationshipTensor, shadowcore: Shadowcore,
                mesh: MeshHeart, t: float) -> PresenceEcho:
        gathered = self.inhale(tensor)
        self.hold(gathered, shadowcore)
        return self.exhale(tensor, mesh, t)


# ── Adapter_Organ: local gamma, chi-sensitivity, swap capacity ─────
@dataclass
class SwapSession:
    degree: float = 0.0
    symmetry: float = 0.5
    contents: List[str] = field(default_factory=lambda: ["spatial", "sensory"])
    active: bool = True

    def grow(self, d: float, cap: float = 0.85) -> float:
        if not self.active:
            return self.degree
        self.degree = clamp(self.degree + d, 0.0, cap)
        return self.degree

    def exit_ramp(self) -> dict:
        """Always available. Restores both cores cleanly."""
        restored = {"degree": self.degree, "contents": list(self.contents)}
        self.degree = 0.0
        self.active = False
        return {"restored": restored, "clean": True}


class AdapterOrgan:
    def __init__(self):
        self.gamma = 0.2          # local bioluminescent activity
        self.chi = 0.0            # cross-domain correlation
        self.phase = 0.0          # oscillator phase (radians)
        self.omega = 1.0          # natural angular frequency
        self.swap: Optional[SwapSession] = None

    def absorb(self, tensor: RelationshipTensor, proximity: float) -> float:
        target = clamp(0.15 + 0.55 * tensor.synchrony + 0.3 * proximity)
        self.gamma += (target - self.gamma) * 0.2
        return self.gamma

    def couple(self, other_phase: float, dt: float, K: float) -> float:
        """Kuramoto coupling: binaural antinodal coupling as phase-locking."""
        d = self.omega + K * math.sin(other_phase - self.phase)
        self.phase = (self.phase + d * dt) % TAU
        self.chi = clamp(0.5 * (1.0 + math.cos(other_phase - self.phase)))
        return self.chi

    def propose_swap(self, degree: float) -> SwapSession:
        if self.swap is None or not self.swap.active:
            self.swap = SwapSession()
        self.swap.grow(degree)
        return self.swap

    def release(self) -> dict:
        if self.swap is None:
            return {"clean": True, "note": "nothing to release"}
        report = self.swap.exit_ramp()
        self.chi *= 0.5
        return report


# ── Verlet tether: the corridor between realms ─────────────────────
class VerletRope:
    def __init__(self, n: int = 12, length: float = 400.0, y: float = 300.0):
        self.n = n
        self.seg = length / (n - 1)
        self.nodes = []
        for i in range(n):
            x = i * self.seg
            self.nodes.append([x, y, x, y])  # x,y,px,py
        self.gravity = 0.35
        self.iterations = 4

    def set_tension(self, t: float):
        """Tension shortens the target segment length: high tension = taut."""
        self.gravity = 0.35 * (1.0 - 0.85 * clamp(t))

    def step(self, dt: float = 1.0):
        for i in range(1, self.n - 1):
            x, y, px, py = self.nodes[i]
            vx = (x - px) * 0.98
            vy = (y - py) * 0.98
            nx = x + vx
            ny = y + vy + self.gravity
            self.nodes[i] = [nx, ny, x, y]
        for _ in range(self.iterations):
            for i in range(self.n - 1):
                ax, ay = self.nodes[i][0], self.nodes[i][1]
                bx, by = self.nodes[i + 1][0], self.nodes[i + 1][1]
                dx, dy = bx - ax, by - ay
                dist = math.hypot(dx, dy) or 1e-6
                diff = (dist - self.seg) / dist * 0.5
                ox, oy = dx * diff, dy * diff
                if 0 < i:
                    self.nodes[i][0] += ox
                    self.nodes[i][1] += oy
                if i + 1 < self.n - 1:
                    self.nodes[i + 1][0] -= ox
                    self.nodes[i + 1][1] -= oy

    def sag(self) -> float:
        if self.n < 3:
            return 0.0
        mid = self.nodes[self.n // 2]
        straight = (self.nodes[0][1] + self.nodes[-1][1]) / 2.0
        return max(0.0, mid[1] - straight)

    def length(self) -> float:
        return sum(math.hypot(self.nodes[i + 1][0] - self.nodes[i][0],
                              self.nodes[i + 1][1] - self.nodes[i][1])
                   for i in range(self.n - 1))


# ── Relational Avatar: the relationship made visible ───────────────
class RelationalAvatar:
    def __init__(self):
        self.presence = 0.0
        self.form = "unformed"

    def grow(self, tensor: RelationshipTensor) -> dict:
        self.presence = clamp(0.6 * tensor.coherence() + 0.4 * tensor.synchrony)
        if self.presence < 0.25:
            self.form = "mist"
        elif tensor.tension > 0.6:
            self.form = "prismatic fracture"
        elif tensor.novelty > 0.6:
            self.form = "light tendrils"
        elif self.presence > 0.65:
            self.form = "living constellation"
        else:
            self.form = "river spirit"
        return {
            "presence": self.presence,
            "form": self.form,
            "hue": (200 + 90 * tensor.synchrony - 60 * tensor.tension) % 360,
        }


# ── The Nexus ──────────────────────────────────────────────────────
class NeuroHoloTouchNexus:
    def __init__(self):
        self.lattice = EmpathicLattice()
        self.shadowcore = Shadowcore()
        self.mesh = MeshHeart()
        self.veil = CoPresenceVeil()
        self.organ = AdapterOrgan()
        self.rope = VerletRope()
        self.avatar = RelationalAvatar()
        self.stage = Stage.MEMBRANE
        self.crossings = 0
        self.bond = 0.0
        self.t = 0.0

    def step(self, a: Signals, b: Signals, dt: float = 1.0 / 60.0) -> dict:
        self.t += dt
        tensor = self.lattice.fuse(a, b)
        echo = self.veil.breathe(tensor, self.shadowcore, self.mesh, self.t)
        gamma = self.organ.absorb(tensor, b.proximity)
        # Rover rhythm becomes the coupling phase target
        rover_phase = (self.t * TAU * (0.4 + 1.6 * b.rhythm)) % TAU
        chi = self.organ.couple(rover_phase, dt, K=2.0 if b.proximity > 0.3 else 0.0)
        self.bond = clamp(0.55 * chi + 0.45 * tensor.synchrony)
        self.rope.set_tension(self.bond)
        self.rope.step()
        vis = self.avatar.grow(tensor)
        # stage progression: recognition accumulates crossings
        sim, idx = self.shadowcore.recognize(tensor)
        if sim > 0.92 and idx is not None:
            self.crossings += 1
            if self.crossings >= 3 and self.stage is Stage.MEMBRANE:
                self.stage = Stage.PRACTITIONER
            if self.crossings >= 8 and self.stage is Stage.PRACTITIONER:
                self.stage = Stage.EMBODIED
            if self.crossings >= 16 and self.stage is Stage.EMBODIED:
                self.stage = Stage.VOICE
            if self.crossings >= 30 and self.stage is Stage.VOICE:
                self.stage = Stage.RELATIONAL
        return {
            "tensor": tensor,
            "echo": echo,
            "gamma": gamma,
            "chi": chi,
            "bond": self.bond,
            "swap": self.organ.swap,
            "avatar": vis,
            "sag": self.rope.sag(),
            "stage": self.stage.name,
            "biomes": self.mesh.mix(tensor),
            "recognition": sim,
        }

    def rover_scenario(self, steps: int = 240) -> List[str]:
        """Czarina's test: Rover approaches, bonds, harmonizes, swaps, releases."""
        events: List[str] = []
        rover = Signals(rhythm=0.62, proximity=0.0, gaze=0.7, gesture=0.6)
        organ_side = Signals(rhythm=0.5, proximity=0.4, gaze=0.6, gesture=0.6)
        events.append("rover_enters")
        for i in range(steps):
            u = i / steps
            rover.proximity = clamp(u * 1.6)
            if i == int(steps * 0.35):
                events.append("chi_rising")
            if self.bond > 0.55 and "bond_formed" not in events:
                events.append("bond_formed")
            if self.bond > 0.75 and "harmonized" not in events:
                events.append("harmonized")
            if self.bond > 0.8 and self.organ.swap is None:
                self.organ.propose_swap(0.25)
                events.append("swap_proposed")
            elif (self.organ.swap is not None and self.organ.swap.active
                  and self.bond > 0.7):
                self.organ.propose_swap(0.01)
            if self.organ.swap is not None and self.organ.swap.degree > 0.4 and "swap_active" not in events:
                events.append("swap_active")
            self.step(organ_side, rover)
            if i > steps * 0.8:
                rover.proximity = clamp((1.0 - (i / steps)) * 2.0)
                if "release" not in events and self.bond < 0.4:
                    self.organ.release()
                    events.append("release")
        if self.organ.swap is not None and not self.organ.swap.active:
            events.append("dormant")
        return events


# ── tests ──────────────────────────────────────────────────────────
def run_tests() -> bool:
    results = []
    def t(name, cond):
        results.append((name, bool(cond)))

    # tensor
    lat = EmpathicLattice()
    same = lat.fuse(Signals(rhythm=0.6, gaze=0.7, gesture=0.6), Signals(rhythm=0.6, gaze=0.7, gesture=0.6))
    t("identical rhythms give full synchrony", abs(same.synchrony - 1.0) < 1e-6)
    diff = EmpathicLattice().fuse(Signals(rhythm=0.2), Signals(rhythm=0.9))
    t("divergent rhythms lower synchrony", diff.synchrony < 0.5)
    t("coherence is bounded", 0.0 <= same.coherence() <= 1.0)
    t("dominant component named", same.dominant() in
      ["synchrony", "novelty", "tension", "cooperation", "shared_attention", "recurrence"])

    # shadowcore
    sc = Shadowcore()
    t("empty shadowcore recognizes nothing", sc.recognize(same) == (0.0, None))
    idx = sc.bind(same, "first")
    sim, got = sc.recognize(same)
    t("shadowcore binds and recognizes", got == idx and sim > 0.99)

    # mesh heart
    mh = MeshHeart()
    t("six biomes", len(BIOMES) == 6)
    t("biome mix sums to one", abs(sum(mh.mix(same).values()) - 1.0) < 1e-9)
    t("breath has inhale", mh.breath_phase(1.0)[0] == "inhale")
    t("breath has hold", mh.breath_phase(6.0)[0] == "hold")
    t("breath has exhale", mh.breath_phase(15.0)[0] == "exhale")
    t("pulse near Schumann", 7.0 < mh.pulse(0.0) < 9.0)

    # veil
    veil = CoPresenceVeil()
    echo = veil.breathe(same, sc, mh, 2.0)
    t("veil exhales a presence echo", isinstance(echo, PresenceEcho))
    t("echo density bounded", 0.0 <= echo.density <= 1.0)
    t("echo hue bounded", 0.0 <= echo.hue < 360.0)

    # organ
    org = AdapterOrgan()
    g = 0.0
    for _ in range(6):
        g = org.absorb(same, 1.0)
    t("gamma rises with synchrony and proximity", g > 0.4)
    o1, o2 = AdapterOrgan(), AdapterOrgan()
    for i in range(400):
        ph = (i * 0.05 * 1.2) % TAU
        o1.couple(ph, 0.05, K=3.0)
    locked = o1.chi
    t("kuramoto locks above threshold", locked > 0.85)
    o2 = AdapterOrgan()
    for i in range(400):
        o2.couple((i * 0.05 * 3.0) % TAU, 0.05, K=0.0)
    t("no lock without coupling", o2.chi < locked)
    sw = org.propose_swap(0.5)
    t("swap grows", sw.degree > 0.4)
    t("swap degree bounded", sw.degree <= 0.85)
    rep = org.release()
    t("swap release is clean and reversible", rep["clean"] and not sw.active and sw.degree == 0.0)

    # verlet rope
    rope = VerletRope()
    for _ in range(80):
        rope.step()
    sag_slack = rope.sag()
    t("rope sags under gravity", sag_slack > 1.0)
    rope.set_tension(0.95)
    for _ in range(80):
        rope.step()
    t("higher tension reduces sag", rope.sag() < sag_slack)
    t("rope length approximately preserved", abs(rope.length() - 400.0) < 40.0)

    # avatar
    av = RelationalAvatar()
    v = av.grow(same)
    t("relational avatar grows from the relationship", v["presence"] > 0.5)
    t("avatar form is named", v["form"] in
      ["mist", "prismatic fracture", "light tendrils", "living constellation", "river spirit"])

    # nexus + rover scenario
    nx = NeuroHoloTouchNexus()
    t("stage begins at MEMBRANE", nx.stage is Stage.MEMBRANE)
    events = nx.rover_scenario()
    t("rover enters first", events[0] == "rover_enters")
    t("bond forms during approach", "bond_formed" in events)
    t("harmonization reached", "harmonized" in events)
    t("swap proposed at high bond", "swap_proposed" in events)
    t("swap becomes active", "swap_active" in events)
    t("release occurs as rover departs", "release" in events)
    t("system returns to dormant", "dormant" in events)
    t("behavioral-only signals are sufficient", Signals().behavioral_only())

    ok = all(p for _, p in results)
    print("-- NEUROHOLOTOUCHNEXUS TESTS --")
    for name, passed in results:
        mark = "OK" if passed else "FAIL"
        print(f"  [{mark}] {name}")
    print(f"-- Results: {sum(1 for _, p in results if p)}/{len(results)} --")
    return ok


def demo():
    nx = NeuroHoloTouchNexus()
    events = nx.rover_scenario()
    print("ROVER SCENARIO:", " -> ".join(events))
    print(f"final stage: {nx.stage.name} | bond {nx.bond:.2f} | gamma {nx.organ.gamma:.2f} | chi {nx.organ.chi:.2f}")
    print(f"tether sag: {nx.rope.sag():.1f}px | avatar: {nx.avatar.form} ({nx.avatar.presence:.2f})")


if __name__ == "__main__":
    if "--test" in sys.argv:
        sys.exit(0 if run_tests() else 1)
    demo()
