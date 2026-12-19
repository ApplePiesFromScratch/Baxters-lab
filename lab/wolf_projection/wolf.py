"""Wolf projection vs constraint mapping vs reification.
Exact-ish simulation, seeded; scores = survival + mean energy."""
import random

def run(strategy, regime_shift_at=100, latches=200, seed=0, map_cost=0.15,
        cue_noise=0.15, label_inertia=6, shuffle_cues=False):
    rng = random.Random(seed)
    energy = 10.0
    # regime A: deer-rich, tiger-rare. regime B (after shift): deer moved
    # (rare here), tiger present often. The place label stays "good valley".
    last_outcome = +1  # last encounter paid (deer caught, no tiger)
    stay_streak = 0
    label = +1         # reified property of the place: +1 safe/rich
    label_age = 0
    for t in range(latches):
        if t < regime_shift_at:
            p_deer, p_tiger = 0.7, 0.05
        else:
            p_deer, p_tiger = 0.15, 0.45
        deer = rng.random() < p_deer
        tiger = rng.random() < p_tiger
        # cues: noisy readings of current constraints
        cue_deer = deer if rng.random() > cue_noise else (not deer)
        cue_tiger = tiger if rng.random() > cue_noise else (not tiger)
        if shuffle_cues:
            cue_deer, cue_tiger = rng.random() < 0.5, rng.random() < 0.5
        if strategy == "WOLF":
            # project last experienced outcome; hunger overrides after 5 stays
            go = last_outcome > 0 or stay_streak >= 5
        elif strategy == "REIFY":
            go = label > 0
        elif strategy == "MAP":
            energy -= map_cost
            go = cue_deer and not cue_tiger
        else:
            raise ValueError(strategy)
        stay_streak = 0 if go else stay_streak + 1
        if go:
            if tiger:
                energy -= 6.0; last_outcome = -1
            elif deer:
                energy += 3.0; last_outcome = +1
            else:
                energy -= 0.5; last_outcome = -1
        else:
            energy -= 0.8  # hunger
            if deer and not tiger:
                last_outcome = -1  # missed deer: negative projection cost
        # label update: inertia — needs label_inertia consistent EXPERIENCED
        # outcomes (v1 leaked unexperienced outcomes into the label; restated)
        if strategy == "REIFY" and go:
            want = +1 if (deer and not tiger) else -1
            if want != label:
                label_age += 1
                if label_age >= label_inertia:
                    label = want; label_age = 0
            else:
                label_age = 0
        if energy <= 0:
            return 0.0, t
    return energy, latches

def score(strategy, **kw):
    seeds = range(200)
    finals, surv = [], 0
    for s in seeds:
        e, t = run(strategy, seed=s, **kw)
        finals.append(e); surv += (t == kw.get("latches", 200))
    return sum(finals)/len(finals), surv/len(finals)

if __name__ == "__main__":
    print("== shifting world (shift at 100) ==")
    for st in ["WOLF", "REIFY", "MAP"]:
        e, s = score(st)
        print(f"{st}: mean energy {e:.2f} survival {s:.2f}")
    print("== stable world (no shift) ==")
    for st in ["WOLF", "REIFY", "MAP"]:
        e, s = score(st, regime_shift_at=10**9)
        print(f"{st}: mean energy {e:.2f} survival {s:.2f}")
    print("== plant: MAP shuffled cues (shifting) ==")
    e, s = score("MAP", shuffle_cues=True)
    print(f"MAP-shuffled: mean energy {e:.2f} survival {s:.2f}")
