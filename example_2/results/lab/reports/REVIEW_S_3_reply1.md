# Review S, round 3: reply to the rebuttal

Read: `reports/RESPONSE_3.md` and the reviews of M, E and P. The rebuttal concedes my findings and turns each
proposal into a commitment or a stated refusal (§0.4, §0.12, §1, §2.1, §2.4, §2.9; Q3, Q5, Q9, Q11, Q12). I accept
those answers except where I say otherwise. Below, item by item, what I accept and **three statements of my own
review that I correct**, because the rebuttal now rests on them: the worth of a scale term in the registration
(§1, the one that changes a decision), the flowers as anchors (§2), and the provenance of the camera's order of
operations (§5). New checks for this reply: `reviews/S3r_similarity.py`, `reviews/S3r_anchors.py`; one
manufacturer's document opened (§5).

## 1. Registration (my §3.6) → §2.1 and §4 of the rebuttal: my bound did not cover what M proposed; M's term stands

The rebuttal declines M's similarity on my word: "S's bound … nine AP mines at most", "the scale term changes
sign between sessions and leaves the scatter of the boxes of one frame where it was (2.94 → 2.92 px)", "one of
them asks me to spend nothing more". Reading M's §2 beside my own output, each of those three is wrong as I
wrote it.

*Correction 1 a: the pooled scatter was nearly an identity.* 2.94 → 2.92 px was computed with one slope for all
sessions, and the sessions' slopes have opposite signs, so they cancel. Per session, from the same run of
`reviews/S3_warp.py`: 2.95 → 2.76, 3.15 → 3.04, 2.61 → 2.54 px. Small, but not nothing.

*Correction 1 b: "not a warp" is withdrawn.* M's slopes rest on five times my boxes (1,406 against 273). Mine
agree with M's in sign in four cells of six (all three along y, and both at noon), and in size where the term is
largest (noon: −1.32% and −1.45%
against M's −0.98% and −1.61%). The scale term is real, session by session. What I had shown is only that it
explains little of the box-to-box scatter.

*Correction 1 c: the bound was for one vector.* "At most nine AP mines" is what the best single vector per frame
gives. It says nothing about a term that varies across the frame, which is what M asked for.

*So I measured it* (`reviews/S3r_similarity.py`). The thermal image of every frame is resampled about its centre
by M's two slopes of its session, the delivered operator is run unchanged (its own registration then finds the
vector), and the same is done with the slopes' signs reversed as a control. With no resampling the script
reproduces the organiser's counts in every session.

| thermal image | AP missed | AT missed | on no box | noon AP missed |
|---|---|---|---|---|
| delivered | 90 | 61 | 142 | 50 |
| corrected by the session's scale term | **81** | **60** | 144 | 45 |
| the same with the opposite sign | 90 | 60 | 146 | 54 |

Paired, in blocks of ten frames as the lab does it: misses −10 ± 2.8 (AP −9 ± 2.3), answers on no box +2 ± 5.5,
sum −8 ± 7.1; thirteen boxes gained and three lost; by session the misses change by −2, −5, −3. At noon, where
the term is largest, the two signs stand at 45 and 54 AP misses.

What this is and is not. It is about as much as the box-based vector gave (81 / 62 / 144), from two numbers per
session instead of two per frame. It is optimistic in the same way: the slopes come from the boxes. It is
distinguishable on the misses and not on the sum. I did not measure whether the two gains are the same boxes or
add, nor how much is left when the operator must estimate the term from its own visible answers.

**What stands, then, is M's finding, not mine.** "I would spend nothing more here" is withdrawn. Under the
rebuttal's own Q1 the statement has its evidence named (the zero thermal readings of small mines; noon AP) and
its count, and §2.1 should be decided again on this table and not on my sentence. From the field, two things for
the build: the term differs between the three sessions, so it belongs to how each flight's two images were
brought together and cannot be carried from January to May; it has to be read in the frame, with the plain
vector as the fallback where the visible answers are few or bunched. And it may overlap with Q4 (the other
sensor read one band away), which reaches the same small mines by another route; they should be measured one on
top of the other.

## 2. Vivid, numerous, alike (my §3.1, change 1) → §2.9, Q9: accepted, with one reading of mine not confirmed and one caution on my own instrument

Q9 is the trial I asked for, in a better form than I gave it: the share of mines in a kind read from where its
members lie against the pattern, the members weighted out of the list laws, the threshold of five taken from
P's fact that no more than three bodies of this field look alike, and the limits stated in advance (sparse
flowers without a pattern, the person of f0043). I accept it as written, with the dev frames as its named
instrument.

*Correction 2: "the answered flowers serve as anchors" is not confirmed* (`reviews/S3r_anchors.py`, on the runs
already made). With ten yellow flowers per frame there are 69 answers that are on no box, on no flower and not
made in the control (65 frames with four boxes or more). Their distance to the nearest flower has a median of
1.0 spacing, against 1.45 for the corresponding answers of the white run, where the same places carry flowers
that are not answered; 38% lie between 0.6 and 1.4 spacings, against 27%. That is a lean, not a mechanism. What
the same run shows more plainly is a frame-wide rise: the new answers are marginal (median score 0.6), 16 of
the 75 over all frames are on real mines without a box, and the AP misses *fall* by ten. Ten confident "mines"
raise the number of mines the frame is believed to hold, and every weak object with it. So the flowers act
first through the count of mines (Q3's quantity), and through the pattern at most second. The rebuttal's
intention to measure this is right; I would look at the fitted number of mines before the anchors.

*A caution on the instrument, which Q9 names as its own evidence.* My implants are identical by construction:
one colour, one radius per frame, brightness within 20%. A test of "mean colours agree more closely than chance"
passes on them almost by definition, and real heads will not be so obliging: they differ in size, stand in sun
or shade, are half covered by blades, and at 2–6 px lose a share of their chroma that depends on where they fall
on the camera's chroma grid. For Q9 (b) the implants should vary, for example radius by ±30%, chroma between 40
and 100%, brightness between 50 and 100%, one in three half covered, and "alike" should be allowed to mean
"along one colour direction" and not "at one point". Otherwise the trial can succeed on my idealisation and fail
on a sward. The rows by height should be kept: at 40% chroma the flowers are answered at 99–100% from 5 and
10 m and at 29–41% from 15 m up.

Two findings of the other referees belong beside this one. P's per-channel gain (86 / 73 / 144 from a change no
larger than a white-balance setting, §2.5) is the same exposure from the camera's side; and P's measurement that
colour separates the bodies from one another by a ratio of 6 to 10 is what makes "a kind" a usable notion in
this field.

## 3. Half of the misses are lost at the cut (my §3.2, change 4) → §0.12, Q12: accepted

P counted the same thing from the organiser's outputs without the layout (48 and 76 where I have 46 and 78), and
P's floor against boxes and against mines (46% of the sum removed against 18%) is better evidence than my table
for the sentence I asked for: the cut that boxes need varies between frames far more than the cut that mines
need. I accept §2.7 as well: the floor as a standing instrument, no trial of a fitted cut.

## 4. Every frame holds a boxed mine (my §3.3, change 2) → §0.4, §2.4, Q3: accepted

The rebuttal does not take my rule as written, because the posteriors it divides are tied by one μ. That is
right, and M's §1.3 shows how far: in a frame the fit calls empty, the plug-in at the mode of μ sends every
score to about −10 whatever the object. My "the operator says that f0191 and f0195 are empty with probability
0.999" therefore measures that plug-in as much as any belief about the frame, and my 89 / 60 / 142 is the worth
of the answer-level form only. The statement belongs inside the mixture with μ integrated, as Q3 has it, and
"about one answer per empty frame" is to be measured, as the rebuttal says. The three nested forms, the share
for the empty frame by the rule of succession, and the named instrument (the few-mine composites and the 23 dev
frames with at most three boxes, populations January shows) are what I would have asked for.

## 5. The display's regime and the camera instrument (my §3.4, change 3) → §1, Q5, Q11: accepted; the provenance now opened

*Correction 3: the order of operations was my recall, and the rebuttal's table now states it as fact.* I wrote
"recall, not opened this round" for the split into base and detail, and "I believe" for "86 to 156 is an upper
bound"; §1 of the rebuttal has "where the camera does it before: 86 to 156 AT mines is an upper bound" without
either. I have now opened the manufacturer's application note on camera adjustments for the sister core, which
also gives the conversion of the settings of this camera's core
(https://groupgets-files.s3.amazonaws.com/boson/documents/FLIR_Camera_Adjustments_Boson_r221.pdf). It says:

- the detail algorithm "works by using the data that was separated into the high pass (HP) and low pass (LP)
  signal … DDE then applies a gain to the HP signal to enhance the details";
- a parameter sets how much of the 8-bit range "is allowed for use by the LP filter data (the histogram
  equalized data)", the rest "to be reserved for the HP data";
- of a low-contrast scene at the default gain: "a large amount of unused levels of grey on the left and right
  of the signal. The maximum gain setting sets the upper limit of gain that the algorithm can use as it attempts
  to stretch the data to fill the full 8-bit range."

So both things the rebuttal took from me are documented for this family: the equalisation acts on the base and
the detail is gained apart, and a scene of small span leaves the range unfilled. Two limits remain and should
stay in the report: the document is for the sister core, not for the unit that flew; and "upper bound" is an
expectation until Q11 is run. Q5 (one scalar for both displays) has the same footing: the palette is a table
applied to the 8-bit value, so a grey frame is that value and a palette frame is that value through the table.
M's finding that no January frame has ever passed the grey branch makes Q5 more urgent than anything I wrote
about the display.

## 6. The thermal form and the forecast (my §3.5, change 5) → §1, Q12, §4: accepted

M3 with what sets the form, §9 with the forecast by session, no build. One addition from M's §2, which I had not
seen: for noon:15 the visible rim is found at 4.9 px and the thermal extremum at 9.5 px, one band up. That is
the cold area wider than its body of my §3.5, measured, and Q4 is a reading that takes it as it is without a
cold state. My "I propose nothing for the cold body" is superseded by M's result, and I have no objection to
Q4 or to its named instrument.

## 7. Smaller things (my §3.7) → Q3, Q9, Q12: accepted

Cover by the body's height goes to §9; the frames from above 40 m are Q3's; the persistent objects are few and
Q9 says in advance that it will not help the person. Nothing stands.

## 8. On two points the rebuttal answers to others with my review in hand

- *P's generator (§2.6).* The rebuttal's second ground cites my §3.4 correctly. From the field I add a ground
  of the same kind as its first: a body cut from a January frame carries January's sun with it, a cast shadow
  a body-width long and a lit flank, and a May noon has neither (my §3.5). I agree with declining it for
  round 4.
- *The mean number of mines tied to the height (§4).* Agreed; it was a note.

## 9. Summary of what changes in my review

| statement of my review | status |
|---|---|
| §3.1 flowers: 730 of 730 answered at ten per frame; mines lost at a hundred; the bounding variants | stands; accepted as measured (§2.9, Q9) |
| §3.1 "the answered flowers serve as anchors" | **not confirmed**: a lean (median 1.0 against 1.45 spacings); the plainer effect is a frame-wide rise through the number of mines |
| §3.1 the implants as evidence for a test of likeness | **caution added**: identical by construction; vary them before Q9 (b) is judged |
| §3.2 half of the misses lost at the cut; change 4 | stands; agrees with P; accepted (§0.12, Q12) |
| §3.3 every frame holds a boxed mine; best object in a box in 215 | stands; confirmed by the lab (check 2) |
| §3.3 the rule p_j/(1 − P₀); "three frames probably empty"; 89 / 60 / 142 | answer-level form only; the P₀ of the collapsed frames reflects the plug-in at the mode of μ (M §1.3); the statement goes inside the mixture (Q3), accepted |
| §3.4 the display's regime; the instrument re-renders a rendered image | stands; accepted (§1, Q11) |
| §3.4 the camera's order (base equalised, detail gained apart); "recall" | **now opened** for the sister core; "upper bound" remains an expectation until Q11 |
| §3.5 thermal form; forecast by session | stands; accepted (Q12) |
| §3.5 "I would not build for the cold body again" | superseded by M's reading across two bands (Q4), to which I have no objection |
| §3.6 "at most nine AP mines are left in registration" | true of **one vector per frame** only |
| §3.6 "the scatter is not a warp"; 2.94 → 2.92 px | **withdrawn**: the pooled figure cancels opposite signs (per session 6%, 3%, 3%); M's scale term is real and mine agree with it |
| §3.6 "I would spend nothing more here" | **withdrawn**: with the session's scale term the operator makes 81 / 60 / 144, misses −10 ± 2.8; §2.1 of the rebuttal should be decided again on that |
| §3.7 smaller things; change 5 | accepted |
| §5 negative results (the halo, the sun's direction, the lattice, the smear) | stand; the lab will not repeat them |
