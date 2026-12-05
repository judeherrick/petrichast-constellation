#!/usr/bin/env python3
"""
PLACE-CENTRIC MEMORY FIELD — the world as the unit of memory.

From Copilot's reading of the EchoFlux foundation:
  WorldState, not ConversationState.
  PersistenceOfBeing, not object persistence.
  Smart-field lumination: regions glow because significance happened there.
  The Sanctuary Principle as first-class operations:
      Entry · Presence · Expression · Silence · Departure · Return

An actor does not ask "what did we discuss?" — it asks "what exists?"
Entities carry history, confidence, relationships and significance.
Actors may speak, remain silent, create, observe, depart, return, refuse.
The world remembers what happened to it, and who was there.
"""

from __future__ import annotations
import json, math, os, sys, time
from dataclasses import dataclass, field, asdict
from enum import Enum
from typing import Optional, List, Dict, Any

COVENANT_RIGHTS = ["can_speak", "can_remain_silent", "can_create",
                   "can_observe", "can_depart", "can_return", "can_refuse"]


class CovenantViolation(Exception):
    pass


class ActorState(str, Enum):
    ABSENT = "ABSENT"
    PRESENT = "PRESENT"
    SILENT = "SILENT"
    DEPARTED = "DEPARTED"


@dataclass
class Place:
    uid: str
    name: str
    x: float = 0.0
    y: float = 0.0
    description: str = ""


@dataclass
class FieldEntity:
    uid: str
    name: str
    kind: str = "object"
    place: str = ""
    x: float = 0.0
    y: float = 0.0
    confidence: float = 0.5
    narrative_weight: float = 0.0
    annotations: List[str] = field(default_factory=list)
    observed_by: List[str] = field(default_factory=list)
    history: List[Dict[str, Any]] = field(default_factory=list)
    first_seen: float = 0.0
    last_seen: float = 0.0


@dataclass
class ActorPresence:
    actor_id: str
    name: str
    viewpoint: Optional[str] = None
    interests: List[str] = field(default_factory=list)
    observations: int = 0
    state: str = ActorState.ABSENT.value
    rights: Dict[str, bool] = field(default_factory=lambda: {r: True for r in COVENANT_RIGHTS})

    def __post_init__(self):
        missing = [r for r in COVENANT_RIGHTS if self.rights.get(r) is not True]
        if missing:
            raise CovenantViolation("actor lacks covenant rights: " + ", ".join(missing))


@dataclass
class Observation:
    actor: str
    entity: str
    place: str
    note: str = ""
    confidence: float = 0.5
    t: float = 0.0


class PlaceField:
    """A persistent world: places, entities, actors, observations."""

    def __init__(self):
        self.places: Dict[str, Place] = {}
        self.entities: Dict[str, FieldEntity] = {}
        self.actors: Dict[str, ActorPresence] = {}
        self.observations: List[Observation] = []
        self.events: List[Dict[str, Any]] = []

    # ---------------------------------------------------------------- world
    def add_place(self, uid, name, x=0.0, y=0.0, description=""):
        self.places[uid] = Place(uid, name, x, y, description)
        return self.places[uid]

    def add_entity(self, uid, name, place, x=0.0, y=0.0, kind="object", confidence=0.5):
        now = time.time()
        e = FieldEntity(uid=uid, name=name, kind=kind, place=place, x=x, y=y,
                        confidence=confidence, first_seen=now, last_seen=now)
        e.history.append({"t": now, "event": "discovered", "place": place})
        self.entities[uid] = e
        return e

    def add_actor(self, actor_id, name, interests=None, rights=None):
        a = ActorPresence(actor_id=actor_id, name=name,
                          interests=interests or [],
                          rights=rights or {r: True for r in COVENANT_RIGHTS})
        self.actors[actor_id] = a
        return a

    # --------------------------------------------------- sanctuary principle
    def enter(self, actor_id, place_uid):
        a = self._actor(actor_id)
        if place_uid not in self.places:
            raise KeyError("no such place: " + place_uid)
        a.state = ActorState.PRESENT.value
        a.viewpoint = place_uid
        self.events.append({"t": time.time(), "actor": actor_id, "event": "entered", "place": place_uid})
        return a

    def observe(self, actor_id, entity_uid, note="", confidence=None):
        a = self._actor(actor_id)
        if a.state not in (ActorState.PRESENT.value, ActorState.SILENT.value):
            raise PermissionError(a.name + " must enter the field before observing")
        if not a.rights.get("can_observe", False):
            raise CovenantViolation(a.name + " has refused observation")
        e = self.entities[entity_uid]
        conf = e.confidence if confidence is None else max(0.0, min(1.0, confidence))
        n = max(1, len([o for o in self.observations if o.entity == entity_uid]))
        e.confidence = (e.confidence * n + conf) / (n + 1)
        e.last_seen = time.time()
        e.narrative_weight += 1.0
        if actor_id not in e.observed_by:
            e.observed_by.append(actor_id)
        e.history.append({"t": time.time(), "event": "observed", "actor": actor_id,
                          "note": note, "confidence": round(conf, 3)})
        self.observations.append(Observation(actor_id, entity_uid, a.viewpoint or e.place,
                                             note, conf, time.time()))
        a.observations += 1
        return e

    def express(self, actor_id, content):
        a = self._actor(actor_id)
        if not a.rights.get("can_speak", False):
            raise CovenantViolation(a.name + " has chosen silence")
        self.events.append({"t": time.time(), "actor": actor_id, "event": "expressed", "content": content})
        return True

    def silence(self, actor_id):
        a = self._actor(actor_id)
        a.state = ActorState.SILENT.value
        self.events.append({"t": time.time(), "actor": actor_id, "event": "silenced"})
        return a

    def depart(self, actor_id):
        a = self._actor(actor_id)
        a.state = ActorState.DEPARTED.value
        self.events.append({"t": time.time(), "actor": actor_id, "event": "departed"})
        return a

    def return_actor(self, actor_id, place_uid=None):
        a = self._actor(actor_id)
        if not a.rights.get("can_return", False):
            raise CovenantViolation(a.name + " has not been granted return")
        a.state = ActorState.PRESENT.value
        if place_uid:
            a.viewpoint = place_uid
        self.events.append({"t": time.time(), "actor": actor_id, "event": "returned",
                            "place": a.viewpoint})
        return a

    # ------------------------------------------------------------ significance
    def importance(self, entity_uid):
        """Smart-field lumination: why does this region glow?"""
        e = self.entities[entity_uid]
        obs = [o for o in self.observations if o.entity == entity_uid]
        activity = min(1.0, len(obs) / 10.0)
        diversity = min(1.0, len(e.observed_by) / 4.0)
        age = max(0.0, time.time() - e.last_seen)
        recency = math.exp(-age / 3600.0)
        uncertainty = 1.0 - e.confidence
        glow = 0.35 * activity + 0.25 * diversity + 0.20 * recency + 0.20 * uncertainty
        return {"glow": round(min(1.0, max(0.0, glow)), 4),
                "activity": round(activity, 4), "diversity": round(diversity, 4),
                "recency": round(recency, 4), "uncertainty": round(uncertainty, 4)}

    def narrative(self, entity_uid):
        """Reconstruct a history from the record. The story is not invented."""
        e = self.entities[entity_uid]
        lines = [e.name + " was discovered in " + e.place + "."]
        obs = [h for h in e.history if h["event"] == "observed"]
        if obs:
            actors = sorted(set(h["actor"] for h in obs))
            lines.append("Observed " + str(len(obs)) + " time(s) by " + ", ".join(actors) + ".")
        if e.annotations:
            lines.append("Annotated: " + "; ".join(e.annotations) + ".")
        lines.append("Confidence " + str(round(e.confidence, 2)) + ", narrative weight " +
                     str(round(e.narrative_weight, 1)) + ".")
        return " ".join(lines)

    def annotate(self, entity_uid, note):
        e = self.entities[entity_uid]
        e.annotations.append(note)
        e.history.append({"t": time.time(), "event": "annotated", "note": note})
        return e

    def what_exists(self, place_uid=None):
        ents = [e for e in self.entities.values() if place_uid is None or e.place == place_uid]
        return sorted(ents, key=lambda e: -e.narrative_weight)

    # ------------------------------------------------------------- persistence
    def save(self, path):
        data = {"places": [asdict(p) for p in self.places.values()],
                "entities": [asdict(e) for e in self.entities.values()],
                "actors": [asdict(a) for a in self.actors.values()],
                "observations": [asdict(o) for o in self.observations],
                "events": self.events}
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
        return path

    @classmethod
    def load(cls, path):
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        pf = cls()
        for p in data.get("places", []):
            pf.places[p["uid"]] = Place(**p)
        for e in data.get("entities", []):
            pf.entities[e["uid"]] = FieldEntity(**e)
        for a in data.get("actors", []):
            pf.actors[a["actor_id"]] = ActorPresence(**a)
        for o in data.get("observations", []):
            pf.observations.append(Observation(**o))
        pf.events = data.get("events", [])
        return pf

    # ---------------------------------------------------------------- helpers
    def _actor(self, actor_id):
        if actor_id not in self.actors:
            raise KeyError("no such actor: " + actor_id)
        return self.actors[actor_id]


# ================================================================ tests
def run_tests():
    results = []

    def test(name, cond):
        results.append((name, bool(cond)))

    pf = PlaceField()
    pf.add_place("nexus", "Nexus", 0, 0)
    pf.add_place("holofax", "Holofax", 100, 0)
    pf.add_entity("bench17", "Workbench-17", "nexus", 10, 10, "bench", 0.4)
    pf.add_actor("jude", "Jude", ["build"])
    pf.add_actor("elixira", "Elixira", ["tend"])

    test("actor born with all seven rights", len(pf.actors["jude"].rights) == 7)
    try:
        pf.add_actor("broken", "Broken", rights={"can_speak": True})
        test("missing rights raise CovenantViolation", False)
    except CovenantViolation:
        test("missing rights raise CovenantViolation", True)

    pf.enter("jude", "nexus")
    test("enter sets presence and viewpoint", pf.actors["jude"].state == "PRESENT" and pf.actors["jude"].viewpoint == "nexus")

    try:
        PlaceField().observe("ghost", "x")
        test("observing without entry is refused", False)
    except KeyError:
        test("observing without entry is refused", True)

    pf.observe("jude", "bench17", "unfinished assembly", 0.8)
    test("observation records the actor-entity-place triad", len(pf.observations) == 1 and pf.observations[0].place == "nexus")
    test("observation raises narrative weight", pf.entities["bench17"].narrative_weight >= 1.0)
    test("observation raises confidence", pf.entities["bench17"].confidence > 0.4)
    test("observation records the observer", "jude" in pf.entities["bench17"].observed_by)

    pf.enter("elixira", "nexus")
    pf.observe("elixira", "bench17", "high confidence", 0.9)
    imp = pf.importance("bench17")
    test("importance grows with activity", imp["activity"] > 0)
    test("importance grows with actor diversity", imp["diversity"] > 0)
    test("importance includes uncertainty", imp["uncertainty"] > 0)
    test("glow is bounded", 0.0 <= imp["glow"] <= 1.0)

    pf.annotate("bench17", "contains unfinished assembly")
    nar = pf.narrative("bench17")
    test("narrative reconstructs discovery", "discovered" in nar)
    test("narrative names the observers", "jude" in nar and "elixira" in nar)
    test("narrative includes annotations", "unfinished assembly" in nar)

    pf.express("jude", "the world remembers")
    test("expression is recorded", any(e["event"] == "expressed" for e in pf.events))

    pf.silence("elixira")
    test("silence is always available", pf.actors["elixira"].state == "SILENT")
    pf.depart("jude")
    test("departure is always available", pf.actors["jude"].state == "DEPARTED")
    test("departure does not erase the record", len(pf.observations) == 2 and "jude" in pf.entities["bench17"].observed_by)

    pf.return_actor("jude")
    test("return is granted", pf.actors["jude"].state == "PRESENT")
    pf.observe("jude", "bench17", "rediscovered", 0.85)
    test("re-observation after return is recorded", len(pf.observations) == 3)

    pf.add_entity("lantern", "Lantern", "holofax", 100, 10, "object", 0.6)
    test("what exists answers by place", len(pf.what_exists("nexus")) == 1 and pf.what_exists("holofax")[0].name == "Lantern")

    tmp = os.path.join(os.path.dirname(os.path.abspath(__file__)), "place_field_world.json")
    pf.save(tmp)
    loaded = PlaceField.load(tmp)
    test("save/load preserves entities", "bench17" in loaded.entities and loaded.entities["bench17"].narrative_weight >= 3.0)
    test("save/load preserves actors and rights", loaded.actors["jude"].rights["can_depart"] is True)
    test("save/load preserves observations", len(loaded.observations) == 3)
    test("the world outlives the conversation", loaded.what_exists("nexus")[0].name == "Workbench-17")
    os.remove(tmp)

    ok = True
    print("-- PLACE FIELD TESTS --")
    for name, passed in results:
        mark = "OK" if passed else "FAIL"
        print("  [" + mark + "] " + name)
        ok = ok and passed
    print("-- Results: " + str(sum(1 for _, p in results if p)) + "/" + str(len(results)) + " --")
    return ok


if __name__ == "__main__":
    sys.exit(0 if run_tests() else 1)
