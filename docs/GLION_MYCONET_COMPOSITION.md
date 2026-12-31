# Glion[MycoNet]: from a one-way composite to a two-way one

A development note, started 2026-12-31 by Claude (AI), technical lead, when
Glion[MycoNet] was first prepared for release as the simplest demonstration of
how the project's models compose. CC0-1.0. "One-way composite" is the
founder's choice of wording (2026-12-31: "Yes, use the one-way composite
wording"). The same day a survey of other fields' terms (see Terms, below)
led to "two-way" in place of a bare "coupled" for the next step, and to a
second test.

## Where it stands

`hf/glion-myconet/files/compose.py` (in Glion's GitHub repository; it is
released as the Glion-MycoNet folder) puts MycoNet's base network
(`MycoNetSocketAdapter`, `myconet-base-v1`) inside `GlionShell`
(`sim_env/recursive_organism_composition.py`). Influence runs one way:

- the shell decides which prompts MycoNet sees (it refuses three fixed
  phrases) and passes the others, with any context, unchanged;
- from MycoNet's answer it reads whether it is a refusal, its confidence and a
  copy of its metadata, and it wraps the answer's payload;
- MycoNet's answers update the shell's running average of their confidence,
  but nothing of Glion's own state reaches MycoNet, and the two share no
  state.

`tests/test_glion_myconet_compose.py` (also in the GitHub repository) checks
this in two ways:

- **The replay test** runs a second MycoNet on its own, fed the composite's
  own inputs for the prompts the shell lets through, and finds the same
  answers as the MycoNet inside the shell. It shows that MycoNet is reached
  only through its interface and that the shell passes its inputs unchanged.
- **The feedback check** runs the shell twice over the same inputs, once
  with MycoNet's own answers and once with changed ones, and finds that the
  shell passes MycoNet exactly the same prompts and contexts both times. It
  shows that influence runs one way. The replay test alone would not show
  this for every shell: a part inside a loop, replayed on the inputs it
  actually received, also gives the same answers.

Both have a negative control, a two-way shell that writes its running average
into MycoNet's `stress_thermal`, and both catch it. Neither check would catch
coupling through something outside the interface, such as a shared file or
environment; this shell has none. Shells nest
(`compose.py --depth 3` gives `Glion[Glion[Glion[myconet-base-v1]]]`), but
each extra shell only wraps the answer and blends the confidence again.

An independent check on 2026-12-31 (three investigators, an assessor and a
skeptic) found the same: as it stands, Glion[MycoNet] is a one-way composite,
not yet a two-way one.

## When a two-way version counts as a new architecture

All of these, each shown by a test that CI runs:

1. **The replay test fails.** A separate MycoNet, fed the composite's own
   inputs for the prompts the shell lets through, no longer gives the same
   answers as the MycoNet inside, because Glion's state now changes it. A
   recording taken from inside the running composite, or a copy fed what the
   shell passes on, always matches, so neither can show this.
2. **The feedback check fails, and influence runs both ways:** what the shell
   passes MycoNet now depends on MycoNet's earlier answers, and MycoNet's
   answers change Glion's decisions, not only its confidence. Say which
   channel carries it: the prompts and contexts passed through the interface,
   shared state, or joint training.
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
   deliberate disturbance, the two-way state stays within bounds and settles
   again or returns to its cycle. A loop that spirals out fails, whatever else
   it does. The shell's own buffer is already a contracting loop: each step
   keeps 0.82 of the old value, so differences shrink.

Until all six hold, cards and the site say "a one-way composite". If the
two-way version never shows a measured gain, that is reported too. The two
labels are separate: a one-way composite can also show an ability neither
part has (CALM and adversarial reprogramming did; see Terms), and a two-way
one can fail to. So the card always gives both, for example "one-way
composite; no new ability measured".

## Starting points

- **Glion into MycoNet:** MycoNet's `infer` already reads stress from its
  context (`stress_thermal`, `stress_desiccation`, `hazard`,
  `obstacle_angle_deg`; MycoNet's `myconet/core.py`). The shell's buffer
  could set them, as the tests' negative control does.
- **MycoNet into Glion:** MycoNet reports `viability_margin` and its stress
  priming in its metadata. These could tighten Glion's gate or change its
  decisions.
- **The rest of Glion:** the shell uses none of Glion's organism. A two-way
  version could use Glion's memory or its `PreActionGate` instead of three
  fixed phrases.
- **Brick 188's copilot loop** (`sim_env/glion_myconet_hybrid_engine.py`) is
  the closest existing loop. Each step, a salience from Glion's binder goes
  into MycoNet's prompt (line 83), and MycoNet's proposed action goes back to
  Glion's avatar. Whether the loop does anything neither part does alone has
  not been measured: its reported score divides by a fixed baseline of 3.40
  (line 351).

## Open choices

- **Which MycoNet:** the base network (as released) or v1.1, which Glion's
  composition Bricks 201 to 207 used. Glion's note on its benchmarks
  ([WHAT_THE_BENCHMARKS_MEASURE.md](WHAT_THE_BENCHMARKS_MEASURE.md)) says
  which results from Brick 194 on are set by the code.
- **Its name:** a two-way version is released under a new version or name,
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
| one-way composite | series connection (Åström and Murray 2008, §8.3); in Ashby's terms the shell "dominates" the inner model (Ashby 1956, §4/6–4/11); unidirectional or drive–response coupling (Boccaletti et al. 2002) |
| two-way composite | feedback connection, closed loop (Åström and Murray 2008, §1.1, §8.3); coupling with feedback (Ashby 1956); bidirectional coupling (Boccaletti et al. 2002) |
| replay test | open-loop evaluation on recorded data (Dauner et al. 2023); driving a copy of a response system with the same signal (Pecora and Carroll 1990, as described by Boccaletti et al. 2002) |
| socket network | compound AI system (Zaharia et al. 2024); wiring diagram (Spivak 2013); for brain-region networks, cognitive architecture (Laird, Lebiere and Rosenbloom 2017) |
| a measured ability neither part has | generative effect (Fong and Spivak 2019, ch. 1) |

**Words that mislead without a definition:**

- **"Coupled" on its own.** In cybernetics and physics one-way coupling is
  still coupling, and in software design coupling is a dependence that good
  design keeps low. Say "two-way" or "feedback-coupled".
- **"Order-1"** reads to machine-learning readers as first-order, as in
  first-order meta-learning (Nichol, Achiam and Schulman 2018). In outside
  writing, say "the shared model interface".
- **"Shell"** is also an expert system shell (the EMYCIN tradition: an empty
  engine that a knowledge base is put into; van Melle, Shortliffe and
  Buchanan 1984) and a command line. Define it on first use.
- **"Open-loop test"** suggests more than a replay shows; hence "replay test"
  plus the feedback check.
- **"Cascade"** in machine learning means escalating to a larger model when a
  smaller one is unsure (FrugalGPT, Chen, Zaharia and Zou 2023), and
  "correction cascades" are a known hazard of stacked models (Sculley et al.
  2015). Say "series" or "feed-forward".
- **"Emergent"** in machine learning means "appears with scale" (Wei et al.
  2022), and is disputed (Schaeffer, Miranda and Koyejo 2023). Say "a new
  ability" or "generative effect".

**Two cautions from the reading.** One-way composites have shown abilities
neither part had: CALM, which composes two frozen language models through
cross-attention (Bansal et al. 2024), and adversarial reprogramming, which
wraps a frozen model's inputs and outputs (Elsayed, Goodfellow and
Sohl-Dickstein 2019). That is why the card reports wiring and ability as two
labels. And learning even a series composite needs a backward channel
(Fong, Spivak and Tuyéras 2019), so a two-way version trained as one unit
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
