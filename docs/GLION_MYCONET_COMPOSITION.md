# Glion[MycoNet]: from a one-way composite to a coupled one

A development note, started 2026-12-31 by Claude (AI), technical lead, when
Glion[MycoNet] was first prepared for release as the simplest demonstration of
how the project's models compose. CC0-1.0.

The card's wording, "a one-way composite architecture, not yet a coupled one",
is the founder's choice: the technical lead proposed it, explaining that "The
coupled version is the one that could earn the name of a new architecture, if
it shows a measured ability neither part has alone", and the founder answered,
"Yes, use the one-way composite wording" (2026-12-31). He had written: "if this
model composition: Glion[MycoNet] does nothing to warrant being considered its
own unique architecture, we should say that. My thought was, theoretically,
the composite is a new architecture." A survey of other fields' terms the same
day (see Terms, below) found that "coupled" needs defining, since one-way
coupling is still coupling in cybernetics and physics; so here "coupled" means
two-way, and the tests use "two-way" for their controls. The survey also led
to a second test.

## Where it stands

`hf/glion-myconet/files/compose.py` (in Glion's GitHub repository; it is
released as the Glion-MycoNet folder) puts MycoNet's base network
(`MycoNetSocketAdapter`, `myconet-base-v1`) inside `GlionShell`
(`sim_env/recursive_organism_composition.py`). Influence runs one way:

- the shell decides which prompts MycoNet sees (it refuses three fixed
  phrases) and passes the others, with any context, unchanged;
- from MycoNet's answer it reads whether it is a refusal, its confidence and a
  copy of its metadata, and it wraps the answer's payload;
- MycoNet's answers change only the shell's own bookkeeping (its running
  average of their confidence, its count of refusals and its circadian
  phase); nothing of Glion's own state reaches MycoNet, and the two share no
  state.

`tests/test_glion_myconet_compose.py` (also in the GitHub repository) checks
this in two ways:

- **The replay test** runs a second MycoNet on its own, fed the composite's
  own inputs for the prompts the shell lets through, and finds the same
  answers as the MycoNet inside the shell. It shows that MycoNet answers as
  it would with its inputs unchanged, and that nothing reaches MycoNet's
  state except through its interface: a loop that changes inputs MycoNet
  reads, or a write straight into MycoNet's state, makes it fail once the
  change reaches an answer, as it does for all four such controls below. It
  misses a loop that changes only inputs MycoNet ignores, or one that closes
  through the gate alone. A fixed change to the inputs, such as a prompt
  template, makes it fail too without being a loop.
- **The feedback check** runs the shell over the same inputs three times:
  with MycoNet's own answers; with every answer that is not a refusal changed
  (new text, confidence 1 - c, no metadata); and with a seeded scramble that
  gives every answer a random confidence and viability margin and swaps a
  quarter of them between refusal and answer. The shell passes MycoNet
  exactly the same prompts and contexts in all three runs. A pass means no
  feedback was found under these changes, which change every part of an
  answer the shell reads; it is read together with the shell's code, which
  has no path back.

Six coupled shells serve as negative controls, each closing the loop by a
different channel: the running average written into MycoNet's
`stress_thermal`; a hazard flag after each refusal; stress set from how far
MycoNet's last confidence was from 0.5; a count of refusals in a context key
MycoNet ignores; a gate that tightens when the running average is low; and a
write straight into MycoNet's tube conductances after each answer. The
feedback check catches the first five; its simpler change alone misses three,
which is why the scramble is there. It misses the state write, which passes
nothing different through the interface. The replay test catches the first
three and the state write, and misses the refusal count (MycoNet ignores that
key) and the gate (the test's own gate assertion trips on the extra refusals,
but the replay comparison itself finds no mismatch). A seventh shell, which
puts a fixed template in front of every prompt, fails the replay test and
passes the feedback check: a fixed change, not a channel back, so it stays
one-way, and its card would say what it adds. So the two checks together, not
either alone, give the evidence. Neither would catch coupling that a separate
MycoNet would also see, such as a shared file or the environment; this shell
has none.

Shells nest (`compose.py --depth 3` gives
`Glion[Glion[Glion[myconet-base-v1]]]`), but each extra shell only wraps the
answer and blends the confidence again.

An independent check on 2026-12-31 (three investigators, an assessor and a
skeptic) found the same: as it stands, Glion[MycoNet] is a one-way composite,
not yet a coupled one.

## Two labels: wiring and ability

Every composite's card gives both, for example "one-way composite
architecture; no new ability measured".

- **Wiring:** one-way until a channel back is found and named: something
  the shell passes to, or writes into, MycoNet that depends on MycoNet's
  earlier answers (through the prompts and contexts passed through the
  interface, shared state, or joint training). Then coupled (two-way). The
  feedback check finds such a channel through the interface; a replay
  failure counts as one only when it is traced to such a dependence, as for
  the state write above, not to a fixed change such as a prompt template; the
  shell's code can show one too. A replay test that passes does not show
  one-way wiring, since a loop that closes through the gate alone can pass
  it.
- **Ability:** "no new ability measured" until a measurement planned in
  advance shows, on a held-out task, an ability neither part has alone, as
  set out below.
- **A new architecture of its own** is a coupled composite that meets all
  the conditions below, a measured new ability among them. The technical
  lead proposed the core of this in the explanation quoted above; the
  founder approved the card's one-way composite wording, and this rule is
  the technical lead's proposal, open for the founder (policy handbook
  STATUS). A one-way
  composite can show a new ability too (see Terms); it is then reported as a
  one-way composite with that ability, not as a new architecture.

## What a new architecture of its own must show

A composite is coupled once item 1 holds. All six are what the technical
lead proposes before calling one a new architecture of its own, a criterion
open for the founder (policy handbook STATUS). Each is shown by a test that
CI runs, or, where an ability needs training, by a recorded run anyone can
reproduce:

1. **A channel back, named:** something the shell passes to, or writes
   into, MycoNet depends on MycoNet's earlier answers, found by the feedback
   check, a replay failure traced to such a dependence, or the shell's code.
   If the loop runs through inputs MycoNet reads, the replay test fails too.
2. **MycoNet's answers change Glion's decisions,** not only its bookkeeping.
3. **The shell depends on what is inside it,** rather than treating every
   inner model the same.
4. **A measured ability neither part has alone,** on a held-out task, with
   each channel cut and each side replaced by a stub in turn. The task, the
   measures and the comparisons are written down before the runs, and the
   result is reported whatever it is.
5. **It can be trained or grown as one unit,** with joint outcomes changing
   shared state.
6. **The loop is stable.** A feedback loop around a resting state can
   contract (settle), hold a steady cycle, or expand (grow without bound),
   like a spiral turning inward or outward. Over long runs, and after a
   deliberate disturbance, the coupled state stays within bounds and settles
   again or returns to its cycle. A loop that spirals out fails, whatever else
   it does. The shell's own buffer is already a contracting loop: each step
   keeps 0.82 of the old value, so differences shrink.

If the coupled version never shows a measured gain, that is reported too.

## Starting points

- **Glion into MycoNet:** MycoNet's `infer` already reads stress from its
  context (`stress_thermal`, `stress_desiccation`, `hazard`,
  `obstacle_angle_deg`; MycoNet's `myconet/core.py`). The shell's buffer
  could set them, as the tests' first negative control does.
- **MycoNet into Glion:** MycoNet reports `viability_margin` and its stress
  priming in its metadata. These could tighten Glion's gate or change its
  decisions.
- **The rest of Glion:** the shell uses none of Glion's organism. A coupled
  version could use Glion's memory or its `PreActionGate` instead of three
  fixed phrases.
- **Brick 188's copilot loop** (`sim_env/glion_myconet_hybrid_engine.py`) is
  the closest existing loop. Each step, a salience from Glion's binder goes
  into MycoNet's prompt (line 83), and MycoNet's proposed action goes back to
  Glion's avatar. Whether the loop does anything neither part does alone has
  not been measured: its reported score divides by the better of the
  operator's score alone and a fixed 3.40 standing in for Glion alone (line
  351; `model_avatar/glion_model_avatar.py`, line 233), so Glion alone is
  never run.

## Open choices

- **Which MycoNet:** the base network (as released) or v1.1, which Glion's
  composition Bricks 201 to 207 used. Glion's note on its benchmarks
  ([WHAT_THE_BENCHMARKS_MEASURE.md](WHAT_THE_BENCHMARKS_MEASURE.md)) says
  which results from Brick 194 on are set by the code.
- **Its name:** a coupled version is released under a new version or name,
  so that the posted one-way composite stays what it is.
- **Who builds it,** and when. It is not started.

## Terms

On 2026-12-31 two surveys, one of machine learning and one of control theory,
cybernetics, physics, software design and cognitive science, asked what other
fields call these ideas, and a third agent checked every source (all 22 DOIs
through Crossref and all 45 arXiv IDs through the arXiv API; Scite was not
available). Almost everything already has a name, so the project can borrow
its vocabulary:

| Project term | Established names |
|---|---|
| shared model interface ("Order-1" in Glion's code) | interface, contract, signature (DSPy); provided interface (UML) |
| shell | wrapper, or Decorator: an object that "conforms to the interface of the component it decorates" (Gamma et al. 1994) |
| nesting, `X[Y]` | closure, the Composite pattern ("a decorator can be viewed as a degenerate composite with only one component", Gamma et al. 1994); substitution in an operad of wiring diagrams (Spivak 2013) |
| one-way composite | series connection (Åström and Murray 2008, §8.3); unidirectional coupling (Boccaletti et al. 2002) |
| coupled (two-way) composite | feedback connection, closed loop (Åström and Murray 2008, §1.1, §8.3); feedback, where each part affects the other (Ashby 1956, §4/11); bidirectional coupling (Boccaletti et al. 2002) |
| replay test | open-loop evaluation on recorded data (Dauner et al. 2023); driving a copy of a response system with the same signal (Pecora and Carroll 1990, as described by Boccaletti et al. 2002) |
| socket network | compound AI system (Zaharia et al. 2024); wiring diagram (Spivak 2013); for brain-region networks, cognitive architecture (Laird, Lebiere and Rosenbloom 2017) |
| a measured ability neither part has | generative effect (Fong and Spivak 2019, ch. 1) |

**Words that mislead without a definition:**

- **"Coupled" on its own.** In cybernetics and physics one-way coupling is
  still coupling, and in software design coupling is a dependence that good
  design keeps low. Define it on first use as two-way, or say "two-way" or
  "feedback-coupled".
- **"Order-1"** reads to machine-learning readers as first-order, as in
  first-order meta-learning (Nichol, Achiam and Schulman 2018). In outside
  writing, say "the shared model interface".
- **"Shell"** is also an expert system shell (the EMYCIN tradition of an
  empty engine that a knowledge base is put into, described by van Melle,
  Shortliffe and Buchanan 1984 and later called expert system shells) and a
  command line. Define it on first use.
- **"Open-loop test"** suggests more than a replay shows; hence "replay test"
  plus the feedback check.
- **"Cascade"** in machine learning means escalating to a larger model when a
  smaller one is unsure (FrugalGPT, Chen, Zaharia and Zou 2023), and
  "correction cascades" are a known hazard of stacked models (Sculley et al.
  2015). Say "series" or "feed-forward".
- **"Emergent"** in machine learning means, roughly, appearing with scale:
  "We consider an ability to be emergent if it is not present in smaller
  models but is present in larger models" (Wei et al. 2022). The idea is
  disputed (Schaeffer, Miranda and Koyejo 2023). Say "a new ability" or
  "generative effect".

**Two cautions from the reading.** A one-way composite can show an ability
neither part had: adversarial reprogramming wraps a frozen model's inputs and
outputs and gets it to do a task it was not trained for (Elsayed, Goodfellow
and Sohl-Dickstein 2019). CALM, which composes two frozen language models
through cross-attention, also shows an ability neither model had (Bansal et
al. 2024), but each generated token goes back into both models, so by this
note's terms it is coupled through its inputs. That is why the card reports
wiring and ability as two labels. And learning even a series composite needs a backward channel
(Fong, Spivak and Tuyéras 2019), so a coupled version trained as one unit
will need one.

**What the surveys did not find under one settled name:** a machine-learning
term for one-way versus two-way composition of whole, independently usable
models at the interface; and the replay test plus a feedback check as a
routine acceptance test for model composites. These are gaps in what two
limited surveys found, not claims that nobody has done this.

**Sources.**
Ashby, W. R. (1956). *An Introduction to Cybernetics*. Chapman & Hall, §4/6–4/11.
Åström, K. J. and Murray, R. M. (2008). *Feedback Systems*. Princeton University Press, §1.1, §8.3.
Bansal, R. et al. (2024). LLM Augmented LLMs: Expanding Capabilities through Composition. arXiv:2401.02412.
Boccaletti, S., Kurths, J., Osipov, G., Valladares, D. L. and Zhou, C. S. (2002). The synchronization of chaotic systems. *Physics Reports* 366, 1–101. doi:10.1016/S0370-1573(02)00137-0.
Chen, L., Zaharia, M. and Zou, J. (2023). FrugalGPT. arXiv:2305.05176.
Dauner, D., Hallgarten, M., Geiger, A. and Chitta, K. (2023). Parting with Misconceptions about Learning-based Vehicle Motion Planning. CoRL 2023. arXiv:2306.07962.
Elsayed, G. F., Goodfellow, I. and Sohl-Dickstein, J. (2019). Adversarial Reprogramming of Neural Networks. ICLR 2019. arXiv:1806.11146.
Fong, B. and Spivak, D. I. (2019). *An Invitation to Applied Category Theory: Seven Sketches in Compositionality*. Cambridge University Press. doi:10.1017/9781108668804.
Fong, B., Spivak, D. I. and Tuyéras, R. (2019). Backprop as Functor. LICS 2019. arXiv:1711.10455.
Gamma, E., Helm, R., Johnson, R. and Vlissides, J. (1994). *Design Patterns*. Addison-Wesley (Composite; Decorator).
Khattab, O. et al. (2023). DSPy. arXiv:2310.03714.
Laird, J. E., Lebiere, C. and Rosenbloom, P. S. (2017). A Standard Model of the Mind. *AI Magazine* 38(4), 13–26. doi:10.1609/aimag.v38i4.2744.
Nichol, A., Achiam, J. and Schulman, J. (2018). On First-Order Meta-Learning Algorithms. arXiv:1803.02999.
Pecora, L. M. and Carroll, T. L. (1990). Synchronization in chaotic systems. *Physical Review Letters* 64, 821–824. doi:10.1103/PhysRevLett.64.821.
Schaeffer, R., Miranda, B. and Koyejo, S. (2023). Are Emergent Abilities of Large Language Models a Mirage? arXiv:2304.15004.
Sculley, D. et al. (2015). Hidden Technical Debt in Machine Learning Systems. NIPS 2015.
Spivak, D. I. (2013). The operad of wiring diagrams. arXiv:1305.0297.
van Melle, W., Shortliffe, E. H. and Buchanan, B. G. (1984). EMYCIN. Ch. 15 in *Rule-Based Expert Systems*. Addison-Wesley.
Wei, J. et al. (2022). Emergent Abilities of Large Language Models. *TMLR*. arXiv:2206.07682.
Zaharia, M. et al. (2024). The Shift from Models to Compound AI Systems. BAIR Blog, 18 February 2024.
