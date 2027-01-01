# Digital Day 4 — Static CMOS Logic

**Covers:** the MOSFET as a switch (nMOS and pMOS, strong and weak levels) · the CMOS inverter: transfer curve, the five regions, the switching threshold, the supply current · noise margins and the effect of the strength ratio · complementary gates: pull-up and pull-down duality, NAND, NOR, AOI, OAI, transistor counts, reading a circuit, broken gates, sizing and delay · pass transistors, transmission gates, tri-state outputs and bus contention · energy per transition, dynamic, short-circuit and static power, delay
**Matches:** D4 of `03_Study_Plans/Digital_Electronics_13_Day_Plan.md` (**not** in the Gate-O-Pedia notes: this note is the main source)
**Time:** about 5½ hours in total
**Companion:** `DE04_Conceptual_Questions.md`, 20 GATE-style conceptual questions with solutions
**Needs from earlier days:** D2 (De Morgan's laws, universal gates, XOR), D3 (minimal forms: they tell you which gate structure is cheap).

> **Why this day matters.** Nine questions sit on this material in the eight papers 2019–2026, **11 marks** in all (seven one-mark and two two-mark questions): 2019 Q13 (noise margins when the pMOS is widened), 2019 Q14 (a tri-state buffer), 2019 Q15 (a transistor circuit that turns out to be an XNOR), 2019 Q40 (the voltages at the end of two chains of pass transistors), 2019 Q53 (the width ratio that puts the switching threshold at half the supply), 2022 Q18 (the output voltage of an inverter whose gates are tied to its output), 2022 Q20 (the steady-state voltages when an nMOS and a pMOS each charge a capacitor), 2022 Q28 (true statements about a CMOS NOT gate) and 2026 Q20 (which gate a four-transistor circuit realises). Eight of the nine are "read a circuit, then apply two or three facts": which level an nMOS or a pMOS passes, how series and parallel networks combine, what the inverter curve looks like; 2019 Q53 is one formula, the switching threshold, solved backwards for a width ratio. The syllabus names "logic gates and their static CMOS implementations" explicitly, and the facts are few and mechanical, so this is one of the cheapest days to get right.

Every number in this note is recomputed by `tools/verify_de04.py`: the inverter numbers by solving the square-law current equation for the output voltage, every transistor network by a switch-level simulation (outputs 0, 1, high impedance Z, contention X and degraded levels), the duality on **all** 62 read-once series-parallel networks of two, three and four variables, and the energy and the pass-transistor levels by numerical integration. All nine past-year answers match the official keys in `02_Previous_Year_Papers/`.

## How to use this note

| Step | What | Time |
|---|---|---|
| 1 | Read §1 (the MOSFET as a switch). **Draw the nMOS and pMOS symbols from memory** and write which level each passes well | 25 min |
| 2 | Read §2–§3 (the inverter, `V_M`, noise margins). Re-derive `V_M` once with the page covered | 60 min |
| 3 | Read §4 (gates). Use the four-step reading method on Ex 1–Ex 3 with the solution covered | 60 min |
| 4 | Read §5 (pass logic and tri-state) and §6 (energy, power, delay) | 50 min |
| 5 | Do §7: the nine past-year questions. Try each one from the paper first | 50 min |
| 6 | Do §8 practice problems, then read §9 (mistakes) | 40 min |
| 7 | Take the **20 conceptual questions** (timed, then review the ones you missed) | 40 min |
| 8 | Copy §10 onto your Digital formula sheet | 10 min |

---

## 1. The MOSFET as a switch

Digital CMOS uses two complementary kinds of transistor and treats each as a **switch controlled by its gate**.

![The four MOSFET symbols](figures/de04_symbols.png)

| | nMOS (n-channel) | pMOS (p-channel) |
|---|---|---|
| Drawn with | no bubble on the gate (arrow style: the arrow on the source lead points **away** from the channel) | a **bubble** on the gate (arrow style: the arrow points **into** the channel) |
| Switch is ON when | gate = **1** (`V_GS > V_Tn`, with `V_Tn > 0`) | gate = **0** (`V_SG > \|V_Tp\|`, with `V_Tp < 0`) |
| Source is | the lower-voltage terminal | the higher-voltage terminal |
| Used in | the **pull-down network (PDN)**: connects the output to ground | the **pull-up network (PUN)**: connects the output to `V_DD` |
| Passes well | a **strong 0** | a **strong 1** |
| Passes badly | a **weak 1**: only up to `V_DD − V_Tn` | a **weak 0**: only down to `\|V_Tp\|` |

In the arrow style (2026 Q20 uses it) the arrow shows the direction of the conventional current at the source: **out of** an n-channel device and **into** a p-channel device. Check the arrows before you read a circuit: with the wrong polarity the circuit computes something else (§4.5).

**The square-law model** (what GATE questions use, with no channel-length modulation, body effect or velocity saturation):

| Region | Condition | Current |
|---|---|---|
| Cutoff | `V_GS ≤ V_T` | `I = 0` |
| Triode (linear) | `V_DS < V_GS − V_T` | `I = k[(V_GS − V_T)·V_DS − V_DS²/2]` |
| Saturation | `V_DS ≥ V_GS − V_T` | `I = (k/2)(V_GS − V_T)²` |

with `k = μ·C_ox·(W/L)`. Books differ on whether the factor ½ is inside `k`; here it is written outside, and **ratios such as `k_p/k_n` do not depend on the convention**. For a pMOS use the source-referred magnitudes `V_SG`, `V_SD` and `|V_Tp|`. The hole mobility is about a half to a third of the electron mobility, so for equal `W/L` the pMOS has roughly **twice the resistance** of the nMOS (this note takes `R_p = 2R_n`; 2022 Q18 gives the mobilities and you compute `k` from them).

**Why the levels are one-sided.** An nMOS is ON only while `V_GS = V_gate − V_source > V_Tn`. When it pulls its source *down* to 0 the gate stays `V_DD` above the source, so it stays strongly ON. When it pushes its source *up*, the source rises towards the gate voltage, `V_GS` shrinks, and the transistor switches itself off at `V_source = V_DD − V_Tn`. The output only **approaches** that value: with the gate at `V_DD`, drain at `V_DD` and the source charging a capacitor `C`, the transistor is always saturated and `dV/dt = (k/2C)(V_DD − V_Tn − V)²`, so `V(t) = (V_DD − V_Tn) − 1 / (1/(V_DD − V_Tn) + (k/2C)·t)`. For `V_DD = 5 V`, `V_T = 1 V` the voltage after `(k/2C)·t = 100` is 3.990 V, and it never reaches 4 V (I integrated this numerically and it agrees). The pMOS is the mirror image. Section 5 puts the two together in a **transmission gate**.

**Four rules for reading any switch network** (used all day):

1. An nMOS is a closed switch when its gate is 1; a pMOS when its gate is 0.
2. **Series = AND** of the conditions, **parallel = OR**.
3. A node can be connected to `V_DD` (output 1), to ground (output 0), to both (**contention X**, an undefined voltage and a large current) or to neither (**high impedance Z**, "floating").
4. A 0 that reaches the node only through nMOS devices is full; a 1 that reaches it only through nMOS devices is **weak** (`V_DD − V_Tn`). For pMOS it is the other way round.

---

## 2. The CMOS inverter

A pMOS (source at `V_DD`) and an nMOS (source at ground) share one gate (the input) and one drain (the output).

- `V_in = 0`: the pMOS is ON and the nMOS OFF, so the output is connected to `V_DD`: `V_OH = V_DD`.
- `V_in = V_DD`: the nMOS is ON and the pMOS OFF, so the output is connected to ground: `V_OL = 0`.

The output is always tied to a rail through an ON transistor, never through a resistive divider, so the logic levels do **not** depend on the transistor sizes (the inverter is **ratioless**), and in either steady state one device is OFF, so **no static current flows**. Both facts are used in 2022 Q28.

### 2.1 The transfer curve and its five regions

![Transfer curve and supply current](figures/de04_vtc.png)

For `V_DD = 5 V`, `V_Tn = 1 V`, `V_Tp = −1 V`, `k_n = k_p` (the curve of the figure; the boundaries are `V_Tn`, `V_M` and `V_DD − |V_Tp|`):

| Region | `V_in` | nMOS | pMOS | Output |
|---|---|---|---|---|
| **A** | 0 to 1 V | cutoff | triode (with `V_SD = 0`) | `V_DD` |
| **B** | 1 to 2.5 V | **saturation** | **triode** | falls from `V_DD`, slowly at first |
| **C** | `V_in = V_M = 2.5 V` | saturation | saturation | drops almost vertically (exactly vertical in the ideal model: from 3.5 V to 1.5 V) |
| **D** | 2.5 to 4 V | **triode** | **saturation** | falls to 0 |
| **E** | 4 to 5 V | triode (with `V_DS = 0`) | cutoff | 0 |

Memory aid: in the first half (B) the output is still high, so the pMOS has a small `V_SD` and is in the triode region while the nMOS, with a large `V_DS`, is saturated. In the second half (D) it is the other way round. I checked the sequence of regions by program along the whole sweep.

### 2.2 The switching threshold `V_M`

`V_M` is the input at which `V_out = V_in`. There both devices are saturated (a device with `V_DS = V_GS` is always saturated), and the currents are equal:

```
(k_n/2)(V_M − V_Tn)² = (k_p/2)(V_DD − V_M − |V_Tp|)²
 →  √k_n (V_M − V_Tn) = √k_p (V_DD − V_M − |V_Tp|)
 →  V_M = ( V_Tn + r (V_DD − |V_Tp|) ) / (1 + r),      r = √(k_p / k_n)
```

If `k_n = k_p` and `V_Tn = |V_Tp|` this is `V_DD/2`. In general `V_M` moves **towards the rail of the stronger device**:

| `V_DD` | `k_p/k_n` | `V_Tn` | `\|V_Tp\|` | `V_M` |
|---|---|---|---|---|
| 5 V | 1 | 1 V | 1 V | 2.500 V |
| 5 V | 4 | 1 V | 1 V | 3.000 V |
| 5 V | 1/4 | 1 V | 1 V | 2.000 V |
| 5 V | 1/9 | 1 V | 1 V | 1.750 V |
| 3.3 V | 1 | 0.6 V | 0.9 V | 1.500 V |
| 3.3 V | 4 | 0.6 V | 0.9 V | 1.800 V |
| 4 V | 2/3 | 1 V | 1 V | 1.899 V |

Four directions to remember: a **stronger pMOS** (wider, or higher mobility) raises `V_M`; a **stronger nMOS** lowers it; a larger `|V_Tp|` lowers it; a larger `V_Tn` raises it. The derivative of `V_M` with respect to `r` is `(V_DD − |V_Tp| − V_Tn)/(1 + r)²`, positive for any sensible design. To centre `V_M` at `V_DD/2` when `μ_n ≈ 2μ_p` the pMOS must be about twice as wide: this is the **reference inverter** (nMOS `W/L = 1`, pMOS `W/L = 2`).

### 2.3 Gates tied to the output (2022 Q18)

A transistor whose gate is connected to its own drain has `V_DS = V_GS`, so it is always **saturated** (`V_DS > V_GS − V_T`). If the gates of both devices are connected to the output, the circuit sits at `V_in = V_out`, which is exactly the switching threshold: **`V_out = V_M`**. For 2022 Q18 (`V_DD = 4 V`, both thresholds ±1 V, `k_n ∝ 300 × 1`, `k_p ∝ 40 × 5`, so `k_n : k_p = 3 : 2`) this gives `V_O = (3 + √1.5)/(1 + √1.5) = 1.899 V`. A symmetric inverter would give exactly 2 V: that is the trap.

### 2.4 The supply current

Current flows from `V_DD` to ground only while **both** devices conduct, that is for `V_Tn < V_in < V_DD − |V_Tp|`. It peaks at `V_M`, where both are saturated, at `(k_n/2)(V_M − V_Tn)² = 1.125 k` for the symmetric example (right panel of the figure). This is the **short-circuit (crowbar) current** of §6; it is the reason a slow input edge wastes power.

---

## 3. Noise margins and the effect of the strength ratio

A gate must read a slightly corrupted input as the right logic value. Define four voltages:

- `V_OH` and `V_OL`: the output levels, `V_DD` and 0 for the CMOS inverter;
- `V_IH` and `V_IL`: the input limits, the two points of the transfer curve where the **slope is −1** (the "unity-gain points"). Between them the gate amplifies, and outside them it attenuates.

```
NM_L = V_IL − V_OL            NM_H = V_OH − V_IH
```

The slope −1 definition is the standard one (Wikipedia, Cornell and Waterloo all write `NM_L = V_IL − V_OL` and `NM_H = V_OH − V_IH`). A gate with a gain above 1 in the transition region and below 1 outside it is **regenerative**: noise is cleaned up at every stage, which is why static CMOS gates can be cascaded.

### 3.1 The symmetric inverter, in closed form

In region B the nMOS is saturated and the pMOS is in the triode region. Put `u = V_DD − V_out`, equate the currents, differentiate with respect to `V_in` and set `dV_out/dV_in = −1` (so `du/dV_in = 1`). This gives `u = V_DD/2 − V_in`, and then

```
V_IL = (3 V_DD + 2 V_T) / 8        V_IH = (5 V_DD − 2 V_T) / 8        NM_L = NM_H = (3 V_DD + 2 V_T) / 8
```

For `V_DD = 5 V`, `V_T = 1 V`: `V_IL = 2.125 V`, `V_IH = 2.875 V`, `NM_L = NM_H = 2.125 V` (the output at `V_IL` is `V_IL + V_DD/2 = 4.625 V`). I checked the closed forms against the numerical unity-gain points for four pairs `(V_DD, V_T)`. Note that `V_IL` is **not** `V_Tn` and **not** `V_M`: the common wrong answers are 1 V and 2.5 V.

### 3.2 What changes when the ratio changes (2019 Q13)

![Transfer curves for five strength ratios and the noise margins](figures/de04_vtc_beta.png)

For `V_DD = 5 V`, `V_T = ±1 V`, `k_n = 1` (computed by program):

| `k_p/k_n` | `V_M` | `V_IL` | `V_IH` | `NM_L` | `NM_H` |
|---|---|---|---|---|---|
| 0.25 | 2.000 | 1.512 | 2.219 | 1.512 | 2.781 |
| 0.5 | 2.243 | 1.795 | 2.536 | 1.795 | 2.464 |
| **1** | **2.500** | **2.125** | **2.875** | **2.125** | **2.125** |
| 2 | 2.757 | 2.464 | 3.205 | 2.464 | 1.795 |
| 4 | 3.000 | 2.781 | 3.488 | 2.781 | 1.512 |

A **wider pMOS** shifts the whole transition to the right: `V_M`, `V_IL` and `V_IH` all rise, so `NM_L = V_IL − V_OL` **increases** and `NM_H = V_OH − V_IH` **decreases**. A wider nMOS does the opposite. The margins are equal only for the symmetric inverter, and the table is mirror-symmetric (`k_p/k_n = r` and `1/r` swap the two margins). **Doubling both widths** changes neither `r` nor the curve; the **load capacitance** is not in the DC equation at all (it changes only the speed); a different `V_DD` or a different threshold does change the curve.

---

## 4. Static CMOS gates

### 4.1 The structure

A static complementary gate has two networks between the output `F` and the two rails:

- the **pull-down network (PDN)**, nMOS transistors from `F` to ground, which conducts when the gate must output **0**;
- the **pull-up network (PUN)**, pMOS transistors from `V_DD` to `F`, which conducts when the gate must output **1**.

Describe the PDN by the function `G` it conducts for (**series = AND, parallel = OR**). The PUN is the **dual network**: wherever the PDN has a series connection the PUN has a parallel one, and vice versa. Because a pMOS conducts on 0, De Morgan's law then makes the PUN conduct exactly when `G = 0`. So **for every input exactly one network conducts**: the output is always a strong 0 or a strong 1, and

```
F = G'        (the output is the complement of the PDN function)
```

I checked this on twelve named gates and on all 62 read-once networks of 2, 3 and 4 variables (2 + 8 + 52): in every case exactly one network conducts and the output is a full level.

![NAND2, NOR2 and AOI21](figures/de04_gates.png)

| Gate | `F` | PDN (nMOS) | PUN (pMOS) | Transistors |
|---|---|---|---|---|
| Inverter | `A'` | `A` | `A` | 2 |
| NAND2 | `(AB)'` | `A` series `B` | `A` parallel `B` | 4 |
| NOR2 | `(A + B)'` | `A` parallel `B` | `A` series `B` | 4 |
| NAND3, NOR3 | `(ABC)'`, `(A + B + C)'` | 3 in series, 3 in parallel | 3 in parallel, 3 in series | 6 |
| AOI21 | `(AB + C)'` | (`A` series `B`) parallel `C` | (`A` parallel `B`) series `C` | 6 |
| OAI21 | `((A + B)C)'` | (`A` parallel `B`) series `C` | (`A` series `B`) parallel `C` | 6 |
| AOI22 | `(AB + CD)'` | (`A·B`) parallel (`C·D`) | (`A`∥`B`) series (`C`∥`D`) | 8 |
| OAI22 | `((A + B)(C + D))'` | (`A`∥`B`) series (`C`∥`D`) | (`A·B`) parallel (`C·D`) | 8 |

**Transistor count = 2 × (number of literals)**: one nMOS and one pMOS per input of the expression, counting repeated inputs separately. `(AB + CD + E)'` has 5 literals, so 10 transistors.

### 4.2 Why a single CMOS stage always inverts

Raising an input turns an nMOS **on** and a pMOS **off**. So raising any input can only add conduction to the PDN and remove it from the PUN: the output can only **fall**. A single stage is therefore **negative unate** in every input (checked on all 62 networks). Consequences:

- `AND = NAND + inverter` = 6 transistors; `OR = NOR + inverter` = 6; `AB + CD = AOI22 + inverter` = 10.
- A function that rises with some input (positive unate) or both rises and falls with it (binate, like the XOR) **cannot** be a single stage built from true inputs. The XOR as `(AB + A'B')'` is one 8-transistor stage but needs `A'` and `B'`, so **12** transistors in all (the transmission-gate version of §5 needs 8).
- A static CMOS 2:1 multiplexer `Y = S'A + SB` is an AOI22 plus an inverter for `S'` plus an output inverter: **12** transistors (the transmission-gate version needs 6).

### 4.3 Reading a circuit: the four steps

1. **Mark each transistor** n or p (bubble, or the direction of the arrow).
2. **Write the PDN function** `G`: series = AND, parallel = OR, between the output and ground.
3. **Check the PUN is the dual** of the PDN. If it is, the gate is complementary and `F = G'`.
4. If it is not the dual, build the truth table by looking, for each input combination, at which networks conduct: **both** (contention X), **neither** (floating Z) or one (a 0 or a 1, weak if it passed only through the wrong kind of device). Pass devices in the signal path (§5) can give weak levels.

**Ex 1 (read).** The PDN has `A` in series with the parallel pair `B, C`. Then `G = A(B + C)` and `F = (A(B + C))'`, an OAI21. The PUN is `A` in parallel with the series pair `B, C`: 6 transistors in all.

**Ex 2 (design).** Realise `F = (AB + CD + E)'` as one gate. The PDN is the parallel combination of `A·B`, `C·D` and `E`; the PUN is the dual, [(`A`∥`B`) series (`C`∥`D`)] series `E`. 5 literals: **10** transistors.

### 4.4 When the pull-up network is *not* the dual

Two typical mistakes, each checked by the switch-level simulator:

- **The topology is copied instead of dualised.** A NOR2 pull-down (`A` parallel `B`) with a pull-up that is also parallel: the output is 1 at `AB = 00`, 0 at `11`, and **X (contention)** at `01` and `10`, where both networks conduct.
- **The pull-up is more series than the dual.** Take the PDN `A(B + C)` and three pMOS in series: the output is 1 only at `ABC = 000`, 0 at `101, 110, 111`, and **floats (Z)** at `001, 010, 011, 100`, where neither network conducts.

A floating output is **not a 0**: it holds its previous value on the node capacitance for a short time and picks up noise. This is the pattern behind 2019 Q14 (§5.3) and the "Hi-Z" option in the questions.

### 4.5 The arrows matter (2026 Q20)

If the symbols of 2026 Q20 are read with the wrong polarity (the top two devices as nMOS), the same wires give a circuit that **floats at 00 and fights at 11** (checked). So read the arrow before you read the topology.

### 4.6 Sizing and delay patterns

The delay is proportional to the **resistance of the conducting path**, so a gate is sized so that its **worst-case** path has the same resistance as the **reference inverter** (nMOS `W/L = 1`, pMOS `W/L = 2`; `R_p = 2R_n` per unit width). The textbook rule: give each transistor the reference `W/L` of its type, **multiplied by the number of transistors in the longest series path that contains it**.

| `n` | NAND`n`: nMOS, pMOS each | total | NOR`n`: nMOS, pMOS each | total |
|---|---|---|---|---|
| 2 | 2, 2 | 8 | 1, 4 | 10 |
| 3 | 3, 2 | 15 | 1, 6 | 21 |
| 4 | 4, 2 | 24 | 1, 8 | 36 |

The NOR needs far more width (the weak pMOS are in series), so with equal-drive sizing it is **larger** than the NAND, and with the **same** `W/L` everywhere it is **slower**: with all `W/L = 1` and `R_p = 2R_n`, NAND3 has a worst-case resistance of `max(3R_n, 2R_n) = 3R_n` and NOR3 of `max(R_n, 6R_n) = 6R_n`, a delay ratio of **2**. That is why static CMOS designs prefer NAND gates and keep NOR fan-in small.

**A complex gate.** For `F = (D + A(B + C))'` the rule gives nMOS `D = 1`, `A = B = C = 2` (7 in all) and pMOS `D = 6`, `A = 4`, `B = C = 6` (22 in all), total **29**. The widths are **not unique**: the sizing on the UNM lecture slide (pMOS `A = D = 4`, `B = C = 8`; nMOS `D = 1`, `A = B = C = 2`; total 31) makes every path exactly equal, and both meet the requirement "no path is weaker than the reference". So a question that asks for a total must state the rule (the conceptual-question set does).

**The delay depends on which inputs switch.** For the NAND2 (all devices `W/L = 1`): output rising with **both** inputs going low, the two pMOS charge `C_L` in parallel, `0.69·(R_p/2)·C_L`; with **one** input going low, `0.69·R_p·C_L`; output falling, both nMOS in series, `0.69·2R_n·C_L`. For the NOR2 the roles are swapped: the pull-down resistance is `R_n/2` with both inputs high and `R_n` with one, and the pull-up always has two pMOS in series.

---

## 5. Pass transistors, transmission gates and tri-state outputs

### 5.1 Pass-transistor logic

Instead of connecting every transistor to a supply rail, **pass-transistor logic (PTL)** uses transistors as switches in the signal path. It needs fewer transistors, but a pass device does not restore the signal level: an nMOS delivers only `V_DD − V_Tn` for a 1. The next stage then sees a poor 1, and in the next inverter the pMOS is not fully off, so static current flows (and in real devices the body effect lowers the weak 1 further). The usual cure is a **level restorer**: a weak pMOS from `V_DD` to the node whose gate is driven by the output of the following inverter, so that once the inverter output falls, the pMOS pulls the weak 1 up to `V_DD`.

![A pass device delivering to a capacitor, and the transmission gate](figures/de04_pass.png)

| Device as a switch | passes a 0 | passes a 1 |
|---|---|---|
| nMOS | **strong**: 0 V | **weak**: `V_DD − V_Tn` = 4 V (for `V_DD = 5 V`, `V_T = 1 V`) |
| pMOS | **weak**: `\|V_Tp\|` = 1 V | **strong**: 5 V |
| transmission gate | **strong** | **strong** |

### 5.2 The transmission gate

A **transmission gate (TG)** puts an nMOS and a pMOS **in parallel** with complementary gate signals `S` and `S'`. When `S = 1` both are on and the nMOS finishes the job of passing a 0 while the pMOS finishes the job of passing a 1, so both levels pass without loss; when `S = 0` both are off and the path is open. It is bidirectional.

Counts (all checked at switch level): a **TG 2:1 multiplexer** `Y = S'A + SB` takes 2 TG = 4 transistors, plus 2 for the inverter of `S`: **6** (against 12 in static CMOS); an **nMOS-only** multiplexer takes 2 + 2 = **4**, but every logic 1 it delivers is degraded; a **TG XOR** (a TG multiplexer in which `A` selects `B` or `B'`) takes 4 + 2 (inverter for `A'`) + 2 (inverter for `B'`) = **8**; a **pass-transistor AND** (`Y = A` when `B = 1`, `Y = 0` when `B = 0`) takes 2 nMOS + the inverter of `B` = 4, with a weak 1 at `AB = 11`.

### 5.3 Tri-state outputs and buses

A **tri-state** output has three states: 0, 1 and **Z (high impedance)**, in which neither the pull-up nor the pull-down path is on. A tri-state buffer passes `D` when `EN = 1` and floats when `EN = 0`.

![The 2019 Q14 tri-state buffer and a tri-state inverter](figures/de04_tristate.png)

2019 Q14 builds it from one pMOS and one nMOS driven by separate gates: the pMOS gate is `P = (EN·D)'` (a NAND) and the nMOS gate is `N = (EN' + D)'` (a NOR of `D` with the inverted enable):

| `EN` | `D` | `P` | `N` | pMOS | nMOS | `F` |
|---|---|---|---|---|---|---|
| 0 | 0 | 1 | 0 | off | off | **Hi-Z** |
| 0 | 1 | 1 | 0 | off | off | **Hi-Z** |
| 1 | 0 | 1 | 1 | off | on | 0 |
| 1 | 1 | 0 | 0 | on | off | 1 |

So `F` is Hi-Z for `EN = 0` and `D` for `EN = 1`. The **tri-state inverter** (right panel) has two pMOS and two nMOS in series (`A` and `EN'` on the pull-up side, `EN` and `A` on the pull-down side), 4 transistors plus the inverter of `EN`: `OUT = A'` when `EN = 1`, floating when `EN = 0`.

**Buses.** Several tri-state drivers can share one wire only if **at most one** is enabled at a time. If two enabled drivers output opposite values there is a direct path from `V_DD` to ground (**contention X**: an undefined voltage and a large current); if none is enabled the wire **floats**. For three drivers with their own enables and data (64 cases) I counted **8 floating**, **18 contention** and **38 driven cleanly**; by the number enabled, 0 gives 8 floating cases, 1 gives 24 clean, 2 gives 12 clean and 12 contention, 3 gives 2 clean and 6 contention. Two drivers that happen to agree do not fight, but the design rule is still one driver at a time.

---

## 6. Energy, power and delay

### 6.1 Energy per transition

![Energy balance while the output charges](figures/de04_energy.png)

Charging the load `C_L` from 0 to `V_DD` through the pull-up network, the supply delivers the charge `Q = C_L·V_DD` at the constant voltage `V_DD`:

```
E_supply = C_L V_DD²        E_stored = ½ C_L V_DD²        E_dissipated in the pMOS = ½ C_L V_DD²
```

The split **does not depend on the size or the characteristic of the pMOS**: I integrated it for three different pMOS strengths and got `½C_LV_DD²` every time. When the output falls the supply gives nothing, and the stored `½C_LV_DD²` is dissipated in the nMOS. So one full cycle takes `C_L V_DD²` from the supply. For `C_L = 100 fF` and `V_DD = 1.8 V`: 324 fJ from the supply, **162 fJ** dissipated in the pull-up per 0 → 1 transition.

### 6.2 Dynamic power and the activity factor

```
P_dyn = α · C_L · V_DD² · f
```

with `f` the clock frequency and `α` the **activity factor**: the probability that the node makes a **0 → 1 transition** in a given cycle. A clock has `α = 1`; the Wikipedia article on CMOS quotes about 0.1 for typical data. (That page also writes the first form as `P = 0.5·C·V²·f`; the factor ½ depends on whether `f` counts both edges, and the two statements are consistent with the energy split above only if the definitions are kept straight. I use `α` = 0 → 1 transitions per cycle, which is what the integral supports.)

For independent random inputs redrawn every cycle, `α = P(output was 0) × P(output is 1)`. I counted the (previous, next) input pairs by program:

| Gate | `P(out = 0)` | `α` | pairs (of all) |
|---|---|---|---|
| Inverter | 1/2 | 1/4 | 1 of 4 |
| NAND2, NOR2 | 1/4, 3/4 | 3/16 | 3 of 16 |
| XOR2 | 1/2 | 1/4 | 4 of 16 |
| NAND3 | 1/8 | 7/64 | 7 of 64 |

For a NAND2 with `C = 100 fF`, `V_DD = 1 V`, `f = 1 GHz`: `P = (3/16)(100 fF)(1 V)²(1 GHz) = 18.75 µW`.

### 6.3 Short-circuit and static power

- **Short-circuit (crowbar) power.** During an input transition both devices conduct for a short time and a current flows straight from `V_DD` to ground (the peak of the supply-current curve at `V_M`). It **grows with the rise and fall time** of the input.
- **Static power.** In the ideal static CMOS gate it is **zero**, because one transistor of the pair is always off (real devices leak, but GATE questions treat it as zero). It does not depend on `C_L`.
- **Dynamic power is not zero**: `α C V² f` is dissipated every time the output switches (2022 Q28(B) is false).

### 6.4 Delay

A first-order RC node reaches 50 % of its final value after **0.69 RC** (`ln 2 = 0.693`), so `t_pHL = 0.69·R_n·C_L` and `t_pLH = 0.69·R_p·C_L`, with `R` the resistance of the whole conducting path. The exact square-law result for the nMOS discharging `C_L` from `V_DD` after a step (valid for `V_Tn < V_DD/2`) is

```
t_pHL = C_L / ( k_n (V_DD − V_Tn) ) · [ 2V_Tn/(V_DD − V_Tn) + ln( 4(V_DD − V_Tn)/V_DD − 1 ) ]       →   ln 3 · C_L / (k_n V_DD) as V_Tn → 0
```

I checked it against a numerical integration for three cases. The point to remember is that **`t_p ∝ C_L / k_n ∝ C_L / (μ_n W/L)`**: a larger mobility, a wider transistor or a smaller load make the gate faster (2022 Q28(D) is false). A series stack of `m` transistors has `m` times the resistance, which is why the NOR3 pull-up (3 pMOS in series) is the slowest path of §4.6.

---

## 7. Past-year questions (all solved, all match the official keys)

Papers and keys: `02_Previous_Year_Papers/<year>/`. **Try each question from the paper first.**

| # | Question | Marks | Official answer | Concept it tests |
|---|---|---|---|---|
| 1 | 2019 Q13 (MCQ) | 1 | A | Noise margins when the pMOS is widened |
| 2 | 2019 Q14 (MCQ) | 1 | B | A tri-state buffer from a NAND, an inverter and a NOR |
| 3 | 2019 Q15 (MCQ) | 1 | B | A circuit with pass nMOS devices: XNOR |
| 4 | 2019 Q40 (MCQ) | 2 | C | Threshold drops along two chains of pass nMOS devices |
| 5 | 2019 Q53 (NAT) | 2 | 0.210 to 0.230 | The width ratio that puts `V_M` at `V_DD/2` |
| 6 | 2022 Q18 (MCQ) | 1 | C | An inverter with its gates tied to its output |
| 7 | 2022 Q20 (MCQ) | 1 | C | Steady state of an nMOS and a pMOS charging capacitors |
| 8 | 2022 Q28 (MSQ) | 1 | C | True statements about a CMOS NOT gate |
| 9 | 2026 Q20 (MCQ) | 1 | A | Which gate the circuit realises (arrow symbols) |

### 2019 Q13: noise margins when the pMOS is widened

A standard CMOS inverter is designed with equal rise and fall times (`β_n = β_p`). If the width of the pMOS transistor is increased, what is the effect on the low noise margin `NM_L` and the high noise margin `NM_H`? (A) `NM_L` increases and `NM_H` decreases. (B) `NM_L` decreases and `NM_H` increases. (C) Both increase. (D) No change.

`β_n = β_p` is the symmetric inverter, with `NM_L = NM_H`. A wider pMOS raises `k_p/k_n`, which moves the whole curve to the right (§3.2): `V_IL` and `V_IH` both rise, so `NM_L = V_IL − V_OL` rises and `NM_H = V_OH − V_IH` falls. For `k_p = 2k_n` (`V_DD = 5 V`) the margins go from `2.125 / 2.125` to `NM_L = 2.464 V` and `NM_H = 1.795 V`. **Option (A).** (B) is what widening the **nMOS** does; (C) and (D) forget that `V_IL` and `V_IH` move together.

### 2019 Q14: the tri-state buffer

In the circuit shown (a NAND of `EN` and `D` driving the pMOS gate, an inverter on `EN`, and a NOR of `D` and `EN'` driving the nMOS gate), what are the values of `F` for `EN = 0` and `EN = 1`? (A) 0 and `D` (B) Hi-Z and `D` (C) 0 and 1 (D) Hi-Z and `D'`.

The table of §5.3 gives `F` = Hi-Z for `EN = 0` (both devices off, whatever `D` is) and `F = D` for `EN = 1`. **Option (B)**, a tri-state buffer. (A) and (C) treat the floating output as a 0. (D) would be a tri-state inverter.

### 2019 Q15: the circuit with two pass nMOS devices

![2019 Q15 and 2026 Q20, redrawn](figures/de04_pyq_circuits.png)

In the circuit shown, `A` and `B` are the inputs and `F` is the output. What is the functionality? (A) Latch (B) XNOR (C) SRAM cell (D) XOR.

Two pMOS in series (gates `A` and `B`) connect `V_DD` to `F`. Two nMOS connect `F` to the inputs: one passes `A` to `F` when `B = 1`, the other passes `B` to `F` when `A = 1`. At `AB = 00` both pMOS conduct and both nMOS are off, so `F = 1`. At `01` the nMOS with gate `B` passes `A = 0`, so `F = 0`; at `10` the other one passes `B = 0`, so `F = 0`. At `11` both pMOS are off and both nMOS pass a 1, so `F = 1` (a **weak** 1, `V_DD − V_Tn`, but still a 1). The output is 1, 0, 0, 1: an **XNOR, option (B)**. There is no feedback loop and `F` is never floating, which rules out the latch and the SRAM cell; the XOR would need `F = 1` at `01`.

### 2019 Q40: two chains of pass transistors

![2019 Q40, redrawn](figures/de04_pyq_2019q40.png)

In the circuits shown, the threshold voltage of each nMOS transistor is 0.6 V. Ignoring channel-length modulation and body bias, the values of `Vout1` and `Vout2`, respectively, in volts, are: (A) 1.8 and 1.2 (B) 2.4 and 2.4 (C) 1.8 and 2.4 (D) 2.4 and 1.2.

Use the pass-device rule of §5.1 in its exact form: **an nMOS can raise its source only up to `V_G − V_T`** (beyond that `V_GS < V_T` and it turns off), and never above the level it is passing. Each node therefore ends at `min(level passed, V_G − V_T)`.

- **Circuit 1.** The first device has its gate and its drain at 3 V, so its source `X` rises to `3 − 0.6 = 2.4 V`. That node is the **gate** of the second device, whose drain is at 3 V. Its source can reach only `V_G − V_T = 2.4 − 0.6`, so **`Vout1 = 1.8 V`**. Two devices, two drops, because the second device's gate is itself a degraded level.
- **Circuit 2.** All three gates are at 3 V, so every device has the same limit `3 − 0.6 = 2.4 V`. The first node rises to 2.4 V, the second device can pass that 2.4 V on (its own limit is also 2.4 V), and so can the third: **`Vout2 = 2.4 V`**. Three devices, one drop, because no gate is driven by a degraded level.

**Option (C).** The rule to keep: *threshold drops add only when a gate is driven by the degraded output of the previous device.* (B) takes a single drop in both circuits; (A) and (D) subtract a drop per device in circuit 2 (`3 − 3 × 0.6 = 1.2 V`), and (D) also takes a single drop in circuit 1. In the verifier the three devices are integrated numerically: the nodes approach 2.4 V, 1.8 V and 2.4 V from below (the last fraction of a volt takes very long, because the current dies away as `V_GS → V_T`).

### 2019 Q53: sizing an inverter for `V_M = V_DD/2`

![2019 Q53: transfer curves and V_M against the width ratio](figures/de04_pyq_2019q53.png)

A CMOS inverter is designed to have its mid-point voltage `V_I` equal to half of `V_dd`, with `V_dd = 3 V`, `μ_nC_ox = 100 µA/V²` and `V_tn = 0.7 V` for the nMOS, and `μ_pC_ox = 40 µA/V²` and `abs(V_tp) = 0.9 V` for the pMOS. The ratio of `(W/L)_n` to `(W/L)_p` is ____ (rounded off to 3 decimal places). The official answer is the range **0.210 to 0.230**.

Put `V_M = V_DD/2 = 1.5 V` into the formula of §2.2 and solve for `r`:

```
1.5 (1 + r) = 0.7 + r (3 − 0.9)    →    0.8 = 0.6 r    →    r = 4/3,    k_p/k_n = r² = 16/9
```

Now bring in the widths, with `k = μC_ox · W/L`:

```
k_p/k_n = 40 (W/L)_p / (100 (W/L)_n) = 16/9    →    (W/L)_n / (W/L)_p = (40/100)(9/16) = 0.225
```

**Answer: 0.225**, inside the key. The same result without the formula: at `V_M` the overdrives are `1.5 − 0.7 = 0.8 V` (nMOS) and `3 − 1.5 − 0.9 = 0.6 V` (pMOS), and equal currents need `k_n · 0.8² = k_p · 0.6²`, so `k_p/k_n = (0.8/0.6)² = 16/9`. The pMOS ends up about 4.4 times as wide as the nMOS: the mobility ratio accounts for 2.5 and the unequal overdrives for the rest. Three slips land outside the key: dropping the square root (`k_p/k_n = 4/3`) gives **0.300**, taking equal thresholds (`r = 1`) gives **0.400**, and inverting the ratio gives **4.444**. They would put `V_M` at 1.450 V, 1.400 V and 1.023 V instead of 1.5 V (right panel of the figure).

### 2022 Q18: gates tied to the output

![2022 Q18](figures/de04_pyq_q18.png)

In the CMOS circuit shown (`V_DD = 4 V`; pMOS `W/L = 5`, threshold −1 V, hole mobility 40 cm²/V·s; nMOS `W/L = 1`, threshold 1 V, electron mobility 300 cm²/V·s; the same oxide capacitance), the steady-state output voltage `V_O` is: (A) equal to 0 V (B) more than 2 V (C) less than 2 V (D) equal to 2 V.

Both gates are connected to the output, so both devices are saturated and `V_O = V_M`. The strengths are `k_n ∝ 300 × 1 = 300` and `k_p ∝ 40 × 5 = 200`, a ratio 3 : 2. Equal currents give `√300 (V_O − 1) = √200 (4 − V_O − 1)`, that is `√1.5 (V_O − 1) = 3 − V_O`, so

```
V_O = (3 + √1.5) / (1 + √1.5) = 1.899 V
```

**Option (C), less than 2 V.** With `k_n = k_p` the answer would be exactly 2 V (the trap, option D); the nMOS is the stronger device, so the output is pulled below 2 V. (A) is wrong because both transistors are on and the node is a divider, not a rail.

### 2022 Q20: an nMOS and a pMOS charging capacitors

![2022 Q20, redrawn](figures/de04_pyq_2022q20.png)

The ideal long-channel nMOSFET and pMOSFET devices shown have threshold voltages of 1 V and −1 V. The substrates are connected to their respective sources. Ignore leakage currents and assume that the capacitors are initially discharged. For the applied voltages shown (nMOS: gate 5 V, input 5 V; pMOS: gate −5 V, input 5 V), the steady-state voltages are: (A) `V_1 = 5 V`, `V_2 = 5 V` (B) `V_1 = 5 V`, `V_2 = 4 V` (C) `V_1 = 4 V`, `V_2 = 5 V` (D) `V_1 = 4 V`, `V_2 = −5 V`.

Each capacitor starts at 0 V, so the terminal that touches the capacitor is the **source** of the nMOS and the **drain** of the pMOS.

- **nMOS.** `V_GS = 5 − V_1`. The device conducts only while `V_GS > 1`, that is while `V_1 < 4 V`. At `V_1 = 4 V` it turns off and the capacitor stops: **`V_1 = 5 − 1 = 4 V`**, the weak 1 of §5.1. (In the square-law model the charging current `(k/2)(4 − V_1)²` dies away as `V_1 → 4 V`, so 4 V is reached only as `t → ∞`: `V_1(t) = 4 − 1/(1/4 + kt/2C)`.)
- **pMOS.** The 5 V terminal is the source, and `V_SG = 5 − (−5) = 10 V`, far above the 1 V threshold; it stays at 10 V however the capacitor charges. The channel is on until `V_SD = 0`: **`V_2 = 5 V`**, the strong 1.

**Option (C).** (A) forgets the threshold drop of the nMOS; (B) gives the drop to the wrong device; (D) reads the pMOS gate voltage as the capacitor voltage, but a gate only controls the channel, and the capacitor can reach only a level it is connected to.

### 2022 Q28: statements about the CMOS NOT gate

Select the correct statements: (A) `NM_H` is always equal to `NM_L`, irrespective of the sizing. (B) Dynamic power consumption during switching is zero. (C) For a logical high input under steady state, the nMOSFET is in the linear regime. (D) The mobility of electrons never influences the switching speed.

(A) is **false**: the margins are equal only for the symmetric inverter (`k_p = k_n`); `k_p = 3k_n` gives different margins (§3.2). (B) is **false**: each output transition dissipates `½C_LV_DD²`, so `α C V² f` is not zero. (C) is **true**: with the input high the output is 0 (`V_DS = 0`), so the nMOS has `V_DS < V_GS − V_T` and is in the linear (triode) region. (D) is **false**: `t_p ∝ 1/k_n ∝ 1/μ_n`. **Only (C).**

### 2026 Q20: which gate?

In the circuit shown (arrow symbols), `A` and `B` are the inputs and `Y` the output. Which logic operation is realised? (A) NOR (B) OR (C) XOR (D) AND.

The arrows into the channel mark the two upper devices as **p-channel** (in series, gates `A` and `B`, between `V_DD` and `Y`); the arrows out of the channel mark the two lower devices as **n-channel** (in parallel, gates `A` and `B`, between `Y` and ground). The pull-down network conducts for `A + B`, the pull-up network (series pMOS) for `A'B'`, the exact dual, so `Y = (A + B)'`: a **NOR, option (A)**. A single complementary stage cannot be an OR, an AND or an XOR (§4.2).

**Reading tips from all nine:** the two circuit questions with series pMOS (2019 Q15 and 2026 Q20) are solved by tabulating the four input combinations and asking, for each, which network conducts and through which kind of device. The two pass-device questions (2019 Q40 and 2022 Q20) are solved by finding the **source** of each device and stopping it at `V_G − V_T` (an nMOS passing a 1) or at the rail (a pMOS passing a 1). 2019 Q53 is the `V_M` formula of §2.2 with `r = √(k_p/k_n)`, solved for the width ratio.

---

## 8. Practice (answers at the end of this section)

**P1 · Read the gate.** The pull-down network is (`A` in parallel with `B`) in series with (`C` in parallel with `D`). Write `F`, describe the pull-up network and count the transistors.

**P2 · The switching threshold.** `V_DD = 3.3 V`, `V_Tn = 0.7 V`, `V_Tp = −0.7 V`. (a) For `k_n = k_p` find `V_M`, `V_IL`, `NM_L` and `NM_H`. (b) The pMOS is made four times stronger (`k_p = 4k_n`): find `V_M`, and say which margin gets smaller.

**P3 · Sizing.** (a) Size NAND4 and NOR4 for equal drive (reference nMOS 1, pMOS 2) and give the total `W/L` of each. (b) Size `F = (D + A(B + C))'` with the longest-series-path rule and give the total.

**P4 · The multiplexer.** Count the transistors of `Y = S'A + SB` built (a) in static complementary CMOS, (b) with transmission gates, (c) with nMOS pass transistors only; say which version degrades the logic 1.

**P5 · Power.** A NOR2 drives 50 fF at `V_DD = 1.2 V` and `f = 500 MHz`; its inputs are independent random bits redrawn every cycle. Find the dynamic power and the energy dissipated in the pull-up per 0 → 1 transition.

**P6 · What goes wrong?** A gate has the pull-down network `A(B + C)` and a pull-up network of **three pMOS in parallel** (gates `A`, `B`, `C`). For which inputs is the output wrong, and how?

<details>
<summary><b>Answers</b></summary>

- **P1:** the PDN conducts for `(A + B)(C + D)`, so **`F = ((A + B)(C + D))'`** (an OAI22). The PUN is the dual: (`A` in series with `B`) in parallel with (`C` in series with `D`). Total **8** transistors (4 nMOS + 4 pMOS).
- **P2:** (a) `V_M = V_DD/2 = 1.65 V`; `V_IL = (3 × 3.3 + 2 × 0.7)/8 = 1.4125 V`, `V_IH = (5 × 3.3 − 1.4)/8 = 1.8875 V`; `NM_L = 1.4125 V` and `NM_H = 3.3 − 1.8875 = 1.4125 V`. (b) `r = √4 = 2`, so `V_M = (0.7 + 2 × 2.6)/3 =` **1.967 V**; the margins become `NM_L = 1.828 V` (larger) and `NM_H = 1.024 V` (**smaller**), as in §3.2.
- **P3:** (a) NAND4: nMOS 4 each, pMOS 2 each: `16 + 8 =` **24**; NOR4: nMOS 1 each, pMOS 8 each: `4 + 32 =` **36**. (b) nMOS: `D = 1`, `A = B = C = 2` (7). pMOS (dual `D` series [`A` parallel (`B` series `C`)]): the longest path through `D`, `B`, `C` is `{D, B, C}`, so each gets `2 × 3 = 6`; `A` is on `{D, A}`, so `4`: total 22. Sum **29** (the lecture-slide assignment totals 31; both are valid).
- **P4:** (a) AOI22 (8) + inverter for `S'` (2) + output inverter (2) = **12**; (b) 4 + 2 = **6**; (c) 2 + 2 = **4**, with every logic 1 degraded to `V_DD − V_Tn`.
- **P5:** `α = 3/16`. `C V² f = 50 fF × 1.44 V² × 500 MHz = 36 µW`, so **`P = (3/16) × 36 µW = 6.75 µW`**. The energy dissipated in the pull-up per 0 → 1 transition is `½ × 50 fF × 1.44 =` **36 fJ**.
- **P6:** the PDN conducts for `A(B + C)`, the PUN whenever **any** input is 0. Both conduct for `ABC = 101` and `110`: **contention (X)**. Elsewhere the output is the correct `(A(B + C))'`: it is 0 at `111` and 1 at `000, 001, 010, 011, 100`. (The PUN copied the shape of the parallel part instead of being the dual `A` parallel (`B` series `C`).)
</details>

---

## 9. The mistakes that cost marks (checklist)

1. **The polarity rule backwards:** an nMOS is ON at **1**, a pMOS at **0**. Check the bubble or the arrow before reading the topology.
2. **Series = OR, parallel = AND.** It is series = **AND**, parallel = **OR** (in the PDN; the PUN is the dual).
3. **Forgetting the inversion.** A single stage gives `F = (PDN function)'`. `AB + C` as a PDN means `F = (AB + C)'`, never `AB + C`.
4. **Copying the PDN into the PUN** instead of dualising it: some inputs then give contention (X) or a floating output (Z).
5. **Counting transistors of one network** only. A gate has `2 ×` the number of literals; add the inverters for complemented inputs.
6. **A single stage as AND, OR or XOR.** Those are not negative unate: they need an extra inverter (or both polarities of the inputs).
7. **Passing the wrong level:** an nMOS does **not** pass a good 1 (`V_DD − V_Tn`), a pMOS does **not** pass a good 0 (`|V_Tp|`). Only the transmission gate passes both.
8. **Hi-Z is not 0.** A floating output has no defined value; a bus with no enabled driver floats.
9. **`V_M = V_DD/2` for every inverter.** It holds only if `k_n = k_p` and `V_Tn = |V_Tp|`. And in `r = √(k_p/k_n)` do not drop the square root.
10. **The regions of the curve swapped:** in region B the **nMOS is saturated and the pMOS is in triode**; in region D it is the reverse.
11. **Noise margins:** using `V_Tn` or `V_M` for `V_IL`; forgetting that a wider pMOS raises `NM_L` and **lowers** `NM_H`; thinking that doubling both widths or the load changes the DC curve.
12. **Power:** `½CV²` is the energy **dissipated** per transition, `CV²` the energy **taken from the supply** per 0 → 1; `α` counts 0 → 1 transitions per cycle, not both edges; dynamic power is **not** zero and static power is (ideally) zero.
13. **Sizing:** the NOR needs the wide pMOS, so it is larger and slower than the NAND; the sizing rule uses the **longest series path through each device**, and the total is not unique unless the rule is stated.
14. **Trusting a symbol without checking the figure:** in 2026 Q20 the arrows decide which devices are p-channel.

---

## 10. One-page formula sheet (copy this)

```
SWITCH       nMOS ON when gate = 1, pMOS ON when gate = 0.   nMOS: strong 0, weak 1 (V_DD - V_Tn).   pMOS: strong 1, weak 0 (|V_Tp|).
             Transmission gate (nMOS || pMOS, gates S and S'): strong 0 and strong 1.   Series = AND, parallel = OR.
SQUARE LAW   cutoff V_GS <= V_T: I = 0.   triode V_DS < V_GS - V_T: I = k[(V_GS - V_T) V_DS - V_DS^2/2].   saturation: I = (k/2)(V_GS - V_T)^2.   k = mu C_ox W/L.   (pMOS: V_SG, V_SD, |V_Tp|)
INVERTER     V_OH = V_DD, V_OL = 0 for any sizes; one device always off, no static current.   Regions (nMOS/pMOS): A cutoff/triode, B sat/triode, C sat/sat at V_M, D triode/sat, E triode/cutoff.
V_M          V_M = (V_Tn + r (V_DD - |V_Tp|)) / (1 + r),   r = sqrt(k_p/k_n).   Symmetric (k_n = k_p, V_Tn = |V_Tp|): V_DD/2.
             Solve for the widths: k_p/k_n = r^2 = (V_M - V_Tn)^2 / (V_DD - V_M - |V_Tp|)^2, then (W/L)_n/(W/L)_p = (mu_p C_ox / mu_n C_ox)(k_n/k_p).
             wider pMOS or larger V_Tn: V_M up.   wider nMOS or larger |V_Tp|: V_M down.   Gates tied to the output (diode-connected): V_out = V_M.   Peak supply current (k_n/2)(V_M - V_Tn)^2 at V_M.
NOISE        V_IL, V_IH = points where dV_out/dV_in = -1.   NM_L = V_IL - V_OL,  NM_H = V_OH - V_IH.   Symmetric: V_IL = (3V_DD + 2V_T)/8, V_IH = (5V_DD - 2V_T)/8, NM_L = NM_H = (3V_DD + 2V_T)/8  (V_DD = 5, V_T = 1: 2.125 V).
             wider pMOS: V_M, NM_L up, NM_H down.   doubling both widths, or C_L: no change in the DC curve.
GATES        PDN (nMOS): series = AND, parallel = OR, conducts when F = 0.   PUN (pMOS) = DUAL network (swap series and parallel), conducts when F = 1.   F = (PDN function)'.
             transistors = 2 x literals: INV 2, NAND2 4, NOR2 4, NAND3/NOR3/AOI21/OAI21 6, AOI22/OAI22 8.   One stage is negative unate: AND/OR = 6, AB + CD = 10, static XOR from true inputs = 12, static MUX = 12.
             Broken gate (PUN not the dual): both networks on -> X; neither -> Z.   Z is not 0.
SIZING       reference inverter nMOS 1, pMOS 2 (R_p = 2R_n).   W/L = reference x (longest series path through the device).   NAND_n: nMOS n, pMOS 2.   NOR_n: nMOS 1, pMOS 2n.
             totals n = 2, 3, 4:  NAND 8, 15, 24;  NOR 10, 21, 36.   all W/L = 1: worst R of NAND3 = 3R_n, NOR3 = 6R_n.
PASS LOGIC   TG mux 6 transistors (static 12, nMOS-only 4 with weak 1s), TG XOR 8.   Level restorer = weak pMOS from V_DD controlled by the next inverter.
             nMOS source stops at min(V_in, V_G - V_T); drops add only when a gate is driven by a degraded level (3 V gates: 3 devices in series still give 2.4 V, but a device gated by a 2.4 V node gives 1.8 V).   pMOS passing a 1 reaches V_DD.
TRI-STATE    EN = 1: F = D;  EN = 0: F = Z.   Bus: one driver enabled at a time; two enabled and different -> X; none -> Z.   Three drivers (64 cases): 8 Z, 18 X, 38 clean.
ENERGY       0 -> 1: E_supply = C V_DD^2, E_stored = C V_DD^2 / 2, E_dissipated (pull-up) = C V_DD^2 / 2 for any pMOS.   1 -> 0: C V_DD^2 / 2 dissipated in the nMOS.
POWER        P_dyn = alpha C V_DD^2 f;  alpha = probability of a 0 -> 1 transition per cycle (clock 1; random inputs: NAND2 and NOR2 3/16, XOR2 1/4, INV 1/4).   Short-circuit power grows with the rise time.   Static power ~ 0.
DELAY        t_p = 0.69 R C (R of the ON path).   t_p ~ C_L / k_n ~ C_L / (mu_n W/L).   NAND2 rising: 0.69 (R_p/2) C both inputs low, 0.69 R_p C one; falling: 0.69 (2 R_n) C.
```

---

## 11. Self-test before you move to D5

You are ready if you can, **without looking**:

- [ ] draw the nMOS and pMOS symbols (bubble and arrow styles) and say which level each passes well
- [ ] sketch the inverter transfer curve, name the five regions and the state of both devices in each
- [ ] write `V_M` for any `k_n`, `k_p`, `V_Tn`, `V_Tp`, and say which way it moves when a width or a threshold changes (2019 Q13, 2019 Q53, 2022 Q18)
- [ ] define `V_IL`, `V_IH`, `NM_L`, `NM_H` and give the effect of a wider pMOS on each
- [ ] build the PUN from a PDN (dual), write `F`, and count the transistors
- [ ] use the four-step method on a circuit with series and parallel pMOS and nMOS (2019 Q15, 2026 Q20), including broken gates (Z and X)
- [ ] find the final voltage of a chain of pass transistors and count the threshold drops correctly (2019 Q40, 2022 Q20)
- [ ] say which functions can be a single CMOS stage and which need an extra inverter
- [ ] size NAND and NOR gates for equal drive and explain why the NOR is slower
- [ ] explain the weak 1 of an nMOS, the weak 0 of a pMOS, and why a transmission gate passes both (2019 Q14 and the tri-state buffer)
- [ ] state `E_supply`, `E_stored` and `E_dissipated` for a charging transition, and compute `P = α C V² f` (2022 Q28)
- [ ] score at least 17/20 on `DE04_Conceptual_Questions.md`

**D5 preview:** arithmetic circuits and code converters. The half and full adder and subtractor, built from the gates of D2–D4 (the XOR costs transistors, as you saw in §4.2 and §5.2), ripple-carry and carry-lookahead adders, the adder-subtractor and its overflow detection, comparators, the BCD adder, multipliers, binary–Gray converters and parity generators. One past-year question (2025 Q24) sits there, and the carry chain of a ripple adder is the first example of the **critical path** that D8 analyses.

---

## 12. Sources and further reading

**Pages read for this note.** Slides and web pages were downloaded and read as text; several are slide decks whose figures are not in the extracted text, so I mark what was read and what was not. Every statement that matters was also checked in this repository.

- [Wikipedia: CMOS](https://en.wikipedia.org/wiki/CMOS). **Read in part:** the power sections, verbatim: the switching power `P = 0.5CV²f`, the activity factor `α` with `P = αCV²f`, "a clock has `α = 1`", "most data has an activity factor of 0.1", short-circuit ("crowbar") power that increases with the rise and fall time, and static power. **The page writes the two switching-power laws with different factors (½ and none); I used `P = αCV²f` with `α` = 0 → 1 transitions per cycle because that is what the energy integral done here gives (`C V_DD²` from the supply per 0 → 1 transition).**
- [Wikipedia: Noise margin](https://en.wikipedia.org/wiki/Noise_margin). **Read in full** (a short page): `NM_H ≡ V_OH − V_IH` and `NM_L ≡ V_IL − V_OL`, with `V_IH` and `V_IL` defined as the points where the slope of the voltage transfer characteristic is −1.
- [Wikipedia: Pass transistor logic](https://en.wikipedia.org/wiki/Pass_transistor_logic). **Read in full:** fewer transistors, no level restoration, the weakening of the levels along a chain, and the remark that the XOR has the worst-case Karnaugh map.
- [Wikipedia: Transmission gate](https://en.wikipedia.org/wiki/Transmission_gate). **Read in part** (about 60 %: the introduction, the structure and the function sections): a pMOS passes a strong 1 and a poor 0, an nMOS a strong 0 and a poor 1, and the two work together.
- [Wikipedia: Three-state logic](https://en.wikipedia.org/wiki/Three-state_logic). **Not read directly:** the page request was rate-limited, so I have only a subagent's summary of its definitions (the Hi-Z state and the use on buses). It has no transistor-level detail; my tri-state circuits come from 2019 Q14 and were derived and simulated here.
- [Cornell ECE 4740, lecture 4 (the CMOS inverter)](https://ocw.ece.cornell.edu/files/2019/06/4740_lecture04-CMOS-inverter.pdf) and [lecture 14 (pass transistors)](https://ocw.ece.cornell.edu/files/2019/06/4740_lecture14-pass-transistors.pdf). **Read as extracted slide text:** the noise-margin definitions (`NM_H = V_OH − V_IH`, `NM_L = V_IL − V_OL`) and the regenerative property in lecture 4; "NMOS passes a strong 0 but a weak 1", `V_out = V_DD − V_Tn`, the need for a buffer or a weak restorer, and `t_pLH = 0.69 R_L C_L` in lecture 14.
- [UNM ECE 520, lecture 11 (static CMOS logic)](https://www.unm.edu/~pzarkesh/ECE520/lectures/lecture11.pdf). **Read as extracted text:** the NAND2 delay patterns (`0.69·R_p/2·C_L`, `0.69·R_p·C_L`, `0.69·2R_n·C_L`) and the sizing slide for `OUT = D + A(B + C)` (pMOS `A = 4`, `B = C = 8`, `D = 4`; nMOS `D = 1`, `A = B = C = 2`, "sized to have the same delay as an inverter with `(W/L)_P = 2` and `(W/L)_N = 1`"). The gate drawings on the slides are figures, so the numbers come from their labels.
- [UNM ECE 520, lecture 14 (pass-transistor logic)](https://www.unm.edu/~pzarkesh/ECE520/lectures/lecture14.pdf). **Read as extracted text:** the warning that pass-transistor gates cannot be cascaded because the output only reaches `V_DD − V_TN`, and the level restorer.
- [Waterloo E&CE 437/637, "Integrated VLSI Systems", inverter slides (M. Sachdev)](https://ece.uwaterloo.ca/~msachdev/ECE637/OH_inv.pdf). **Read as extracted text,** with the key page (the switching-threshold formula with `r = √(k_p/k_n)`) re-read on the **page image** because the extraction garbles it: the regions of the transfer curve, `V_M`, the noise margins and the regenerative property.
- [UMD ENEE 359a, static CMOS slides (Bruce Jacob)](https://ece.umd.edu/class/enee359a.S2007/enee359a-CMOS.pdf). **Read as extracted text:** complementary design and the dual-network construction ("transistors in parallel are in series in the dual, and vice versa").
- [All About Circuits: "Restoring Digital Signals in Pass-Transistor Logic" (Robert Keim)](https://www.allaboutcircuits.com/technical-articles/restoring-digital-signals-in-pass-transistor-logic/). **Read in full:** the nMOS passes a strong 0 and a weak 1, a plain inverter after a weak 1 may conduct from supply to ground, and the one-pMOS signal restorer.
- **The nine past-year questions:** the papers 2019 (scanned: **read from page images**), 2022 and 2026 (text, with the circuits read from the **page images**) and the official answer keys in `02_Previous_Year_Papers/` (the 2019 key is a scanned page, **read from its image**; the 2022 and 2026 keys have a text layer). **Three of the nine (2019 Q40, 2019 Q53 and 2022 Q20) were not in the first version of this note.** My first pass over the papers missed them, and a later completeness sweep of all eight papers (keywords and question openings, with OCR for the scanned 2019 to 2021 papers) found them.

**Sources that did not work:** two UCSB ECE 122 slide PDFs and the UNM ECE 321 lecture PDFs were unavailable (empty or 404); a Southampton lecture returned a login page. None of them is used. The Gate-O-Pedia notes do not cover static CMOS (the plan says so), so they are not used on this day.

**Not on those pages, so derived here and verified in this repository** (`tools/verify_de04.py`): the closed forms `V_IL = (3V_DD + 2V_T)/8` and `V_IH = (5V_DD − 2V_T)/8` and the general `V_IL` formula, with the table of margins against `k_p/k_n`; the five-region sequence and the vertical segment of the ideal curve; the duality test on all 62 read-once networks of up to four variables and the "negative unate" argument; the transistor and `W/L` totals; the rule-based sizing totals; the exact `t_pHL` formula and its `ln 3` limit; the 64-case bus count and the tri-state inverter; the switch-level truth tables of 2019 Q14, Q15 and 2026 Q20 (and the wrong-polarity variant); the transmission-gate multiplexer, XOR and pass-AND counts; the pass-device voltages by numerical integration; the energy split; the switching-activity counts; and the solutions of all nine past-year questions with their official answers (2019 Q40 and 2022 Q20 by integrating the pass devices, 2019 Q53 by solving the inverter equation numerically as well as in closed form).

**Limits.** The square-law model without channel-length modulation, body effect or velocity saturation is the one GATE uses; real inverters have a finite gain at `V_M` and different margins. The pass-transistor levels also ignore the body effect (it makes the weak 1 weaker still).

**Recommended practice:** a lecture or a textbook chapter on the CMOS inverter and static gates (for example Rabaey, *Digital Integrated Circuits*, or Sedra and Smith's chapter on CMOS logic), and an NPTEL digital-circuits or VLSI course. I did **not** read those textbooks or courses for this note.
