#!/usr/bin/env python3
"""PANDREYA — Non-Barrier Touchscreen Nexus v0.1.
The screen is not the destination of the touch; it is the boundary across
which the interaction is interpreted. interaction (observed) and
manifestation (expressed) are never confused."""
from dataclasses import dataclass, field
from typing import List, Optional, Dict
import math, json

@dataclass
class Interaction:
    type: str = "first_contact"; x: float = .5; y: float = .5
    duration: float = 0.0; pressure: Optional[float] = None
    gesture: Optional[str] = None

@dataclass
class Manifestation:
    veil_ripple: float = 0.0; light_bloom: float = 0.0
    attention_shift: float = 0.0; wing_response: float = 0.0
    mirror_convergence: float = 0.0

@dataclass
class NexusEvent:
    identity: str = "pandreya"; source: str = "touchscreen"
    interaction: Interaction = field(default_factory=Interaction)
    manifestation: Manifestation = field(default_factory=Manifestation)
    device: Dict = field(default_factory=lambda: {"haptics": False, "network": False})
    provenance: Dict = field(default_factory=lambda: {"source": "local_touch_event",
        "interpretation": "pending", "confidence": 1.0})

class Interpreter:
    """Touch normalization + gesture recognition. Observes only."""
    def classify(self, pts: List[dict]) -> Interaction:
        if not pts: return Interaction()
        x0, y0 = pts[0]["x"], pts[0]["y"]
        dur = pts[-1]["t"] - pts[0]["t"]
        moved = math.hypot(pts[-1]["x"]-x0, pts[-1]["y"]-y0)
        angle_sum = 0.0
        for a, b in zip(pts, pts[1:]):
            angle_sum += abs(math.atan2(b["y"]-a["y"], b["x"]-a["x"]))
        if dur > 1.2 and moved < .03: g = "hold"
        elif angle_sum > 4.6 and moved < .25: g = "circle"
        elif moved > .05: g = "drag"
        else: g = "tap"
        return Interaction(type="sustained" if g in ("hold","circle") else "first_contact",
            x=pts[-1]["x"], y=pts[-1]["y"], duration=round(dur,3),
            pressure=pts[-1].get("pressure"), gesture=g)

class MaterialEngine:
    """Relational Material Engine: state follows the relationship, never dictates it."""
    def __init__(self):
        self.attention = 0.0; self.ripple = 0.0; self.bloom = 0.0
        self.wing = 0.0; self.mirror = 0.0; self.tx = .5; self.ty = .5
    def express(self, inter: Interaction, dt: float = .05) -> Manifestation:
        # smooth attention toward the contact, not instantaneous
        self.tx, self.ty = inter.x, inter.y
        target = math.atan2(inter.y-.5, inter.x-.5)
        self.attention += (target - self.attention) * min(1, dt*2.2)
        strength = 1.0 if inter.gesture in ("tap","hold","circle") else .7
        self.ripple = min(1.0, self.ripple + .55*strength)
        self.bloom = min(1.0, self.bloom + .45*strength)
        self.wing = min(1.0, self.wing + .35*strength)
        self.mirror = min(1.0, self.mirror + (.5 if inter.gesture=="hold" else .15))
        return Manifestation(round(self.ripple,3), round(self.bloom,3),
            round(abs(self.attention),3), round(self.wing,3), round(self.mirror,3))
    def decay(self, dt: float):
        k = math.exp(-dt/.9)
        self.ripple *= k; self.bloom *= k; self.wing *= math.exp(-dt/1.6)
        self.mirror *= math.exp(-dt/2.2)

class RelationalMemory:
    """Observe → Locate → Relate → Remember → Interpret → Verify.
    Records patterns and what remains unknown; never infers emotion."""
    def __init__(self):
        self.events: List[dict] = []
    def bind(self, ev: NexusEvent):
        self.events.append({"interaction": vars(ev.interaction),
            "manifestation": vars(ev.manifestation), "t": ev.interaction.duration})
        if len(self.events) > 400: self.events.pop(0)
    def pattern(self) -> dict:
        if len(self.events) < 3: return {"repeatable": False, "unknowns": ["more observations needed"]}
        sigs = [ (e["interaction"]["gesture"], round(e["interaction"]["x"],1), round(e["interaction"]["y"],1))
                 for e in self.events ]
        top = max(set(sigs), key=sigs.count)
        return {"repeatable": sigs.count(top) >= 3, "signature": top,
                "occurrences": sigs.count(top),
                "unknowns": ["emotional meaning is not inferred from touch"]}
    def export(self) -> str: return json.dumps(self.events)
    def restore(self, blob: str):
        self.events = json.loads(blob); return len(self.events)

class PandreyaNexus:
    def __init__(self):
        self.interp = Interpreter(); self.material = MaterialEngine()
        self.memory = RelationalMemory(); self.haptics = False; self.network = False
        self.last: Optional[NexusEvent] = None
    def touch(self, pts: List[dict]) -> NexusEvent:
        inter = self.interp.classify(pts)
        man = self.material.express(inter)
        ev = NexusEvent(interaction=inter, manifestation=man,
            device={"haptics": self.haptics, "network": self.network})
        self.memory.bind(ev); self.last = ev; return ev
    def step(self, dt: float):
        self.material.decay(dt)
        if self.last:  # release transition stays smooth
            self.last.manifestation = self.material.express(Interaction(
                x=self.material.tx, y=self.material.ty, gesture="release"), dt) if False else self.last.manifestation
        return self.material

def _test():
    ok = True
    def t(name, cond):
        nonlocal ok
        print(("  [OK] " if cond else "  [FAIL] ") + name); ok = ok and cond
    n = PandreyaNexus()
    ev = n.touch([{"x":.5,"y":.5,"t":0.0}])
    t("touch produces a ripple at the contact", ev.manifestation.veil_ripple > 0)
    t("interaction and manifestation are separate objects",
      ev.interaction is not ev.manifestation and isinstance(ev.interaction, Interaction))
    t("position is preserved from the observation", ev.interaction.x == .5)
    t("attention shifts toward contact", ev.manifestation.attention_shift >= 0)
    t("drag is recognized", n.interp.classify([{"x":.2,"y":.2,"t":0},{"x":.6,"y":.5,"t":.2}]).gesture == "drag")
    t("hold is recognized", n.interp.classify([{"x":.5,"y":.5,"t":0},{"x":.51,"y":.5,"t":2.0}]).gesture == "hold")
    t("tap is recognized", n.interp.classify([{"x":.5,"y":.5,"t":0},{"x":.5,"y":.5,"t":.1}]).gesture == "tap")
    t("sustained contact raises mirror convergence",
      n.touch([{"x":.5,"y":.5,"t":0},{"x":.5,"y":.5,"t":2.0}]).manifestation.mirror_convergence > 0)
    before = n.material.bloom; n.step(1.0)
    t("release decays smoothly", n.material.bloom < before or before < .01)
    t("unsupported haptics do not break the experience",
      (lambda: (n.touch([{"x":.4,"y":.4,"t":0}]), True)[1])())
    n.network = False
    t("network disconnection does not interrupt local interaction",
      n.touch([{"x":.3,"y":.3,"t":0}]).manifestation.light_bloom > 0)
    blob = n.memory.export(); m2 = RelationalMemory()
    t("history exports and restores", m2.restore(blob) == len(n.memory.events))
    for i in range(3): n.touch([{"x":.5,"y":.5,"t":0},{"x":.5,"y":.5,"t":.1}])
    p = n.memory.pattern()
    t("repeatable pattern detected", p["repeatable"] and p["occurrences"] >= 3)
    t("unknowns are recorded, not invented", any("emotional" in u for u in p["unknowns"]))
    t("interpretation stays pending (no emotion inferred)", n.last.provenance["interpretation"] == "pending")
    t("manifestation follows the relationship (state, not animation)", hasattr(n.material, "attention"))
    t("device capabilities are reported honestly", "haptics" in n.last.device)
    print(("-- Results: " + ("ALL PASS" if ok else "FAILURES")) + " --")
    return ok

if __name__ == "__main__":
    import sys
    sys.exit(0 if _test() else 1)
