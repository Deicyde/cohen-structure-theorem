# Editorial guide for this text

Read this alongside [STYLE.md](STYLE.md). These choices apply to the Cohen
structure theorem and its pinned TauCeti sources. The numbered statements and
their source relationships are recorded in [items.json](items.json).

## Audience and structure

The text is an expository paper of at most ten pages, for a reader who has
taken a first graduate course in commutative algebra: field extensions, local
rings, completions, tensor products. Assume nothing else. Define formal
smoothness, formal unramifiedness, perfect fields and rings, complete local
rings, coefficient fields, derivations, differentials, projective modules and
the naive cotangent complex where they are first used.

Prefer a worked example to a proof. Every theorem of Sections 1 to 4 keeps the
proof that TauCeti formalizes; elsewhere a sketch is enough, and a result may be
stated without proof if the text says so. Put an example after the result it
illustrates, and compute something in it.

Sections 1 and 2 define formal smoothness and formal unramifiedness by lifting
along an ideal of square zero, which is the form the proofs use. Mathlib defines
them by differentials. Section 6 gives Mathlib's definitions and the reasons
they agree, so the card beside the first definition shows the Lean theorem that
proves the equivalence:

| Notion | Where the text defines it | Mathlib's definition, in Section 6 |
| --- | --- | --- |
| Formally smooth | Section 1, existence of lifts, `Algebra.FormallySmooth.iff_comp_surjective` | $\Omega_{A/k}$ projective and $H_1(\mathit{NL}_{A/k})=0$ (6.5) |
| Formally unramified | Section 2, uniqueness of lifts, `Algebra.FormallyUnramified.iff_comp_injective` | $\Omega_{A/k}=0$ (6.4) |
| Complete for $I$ | Section 2: $\bigcap_nI^n=0$, and compatible sequences have limits | the same; $R\cong\varprojlim R/I^n$ is `AdicCompletion.of_bijective_iff` |
| Differentials | Section 6: $\Omega_{A/k}=J/J^2$, with $J$ the kernel of $A\otimes_kA\to A$ | the same |
| Naive cotangent complex | Section 6: $\mathfrak a/\mathfrak a^2\to A\otimes_{k[A]}\Omega_{k[A]/k}$ for $k[A]\to A$ | the same |

The argument of Sections 1 to 4 is TauCeti's. Where TauCeti uses a Mathlib
theorem that carries part of the proof, give Mathlib's argument too. Do not
substitute a different proof for either one. The one exception is a step where
the library quotes a general theorem and the case at hand has a two-line
reason: give the reason, and say in the reading note what the library quotes.
In 1.2 this is the irreducibility of $X^p-a^p$.

1. Lift $p$-th powers along a square-zero ideal, then prove that every
   extension of a perfect field is formally smooth.
2. Lift the residue field of a complete local ring, and obtain a coefficient
   field from the prime field or from a subfield of characteristic zero.
   Examples: two coefficient fields; a ring that is not complete; a
   coefficient field that cannot be linear over a given field.
3. Evaluate power series at generators of an ideal, and prove surjectivity by
   successive approximation. Example: the approximation carried out by hand.
4. Combine the two constructions. Example: the cusp.
5. Mixed characteristic with a perfect residue field: Teichmüller
   representatives, the ring of Witt vectors by its properties, tilting and
   Fontaine's map, the universal property, and the structure theorem. TauCeti
   has none of this; the results that Mathlib states are linked to Mathlib.
6. Derivations and differentials, why the universal derivation is a
   derivation, and the two equivalences of the table above.

TauCeti states no result of Sections 5 and 6, so they are not in `items.json`.
A result that Mathlib proves uses the `mathlibresult` environment, and each of
its linked steps points into Mathlib. An example, or a result that neither
library states (5.4, 5.7, 5.9), uses the `textresult` environment and has no
linked step. Both kinds are listed under `results` in `proofsteps.json`, with
`"links": "mathlib"` or `"links": "none"`.

The introduction has two paragraphs: what the theorem says and where the proof
comes from, then the plan of the sections. Introduce each letter where it is
needed, without a section that only collects notation.

## Notation

Keep shared notation in [notation.sty](notation.sty).

| Macro | Meaning |
| --- | --- |
| `\N`, `\Z`, `\Q` | Natural numbers, integers, rational numbers |
| `\Fp`, `\Zp` | The field with $p$ elements, the ring of $p$-adic integers |
| `\fa` | Kernel of $k[A]\to A$ |
| `\NL` | Naive cotangent complex |
| `\Hom`, `\Der` | Linear maps, derivations |
| `\fm` | Maximal ideal of $R$ |
| `\id` | Identity homomorphism |
| `\invlim` | Inverse limit |
| `\pol A`, `\pow A` | Polynomials and power series in $X_1,\dots,X_n$ over $A$ |
| `\ps kt` | Power series in the given variables over $k$ |

| Letter | Meaning |
| --- | --- |
| $k$ | Base ring, as in TauCeti; in 2.2, a field contained in $R$ |
| $A$ | A $k$-algebra; in 3.1, the ring of coefficients |
| $B$, $I$ | The ring and the ideal in a lifting problem; in Section 5, a ring complete for $I$ |
| $f$, $g$ | A homomorphism to $B/I$ and a lift of it |
| $L/K$ | Field extension, with $K$ perfect |
| $\Phi$ | The homomorphism $b+I\mapsto b^p$ of 1.1 |
| $L^p$, $\psi$ | The subfield of $p$-th powers of $L$, and the lift on it |
| $S$, $E$ | In 1.2, a transcendence basis of $L$ over $K$ and the field $K(S)$ |
| $(M,g)$ | A partial lift |
| $R$, $\kappa$, $\pi$ | Complete local ring, residue field, reduction map |
| $s$ | Section of $\pi$; in 3.1, the map $A\to R$; in 5.9, the map $W(\kappa)\to R$ |
| $\varphi$ | Evaluation homomorphism on power series; in 6.1, a linear map on differentials |
| $I$, $J$ | In 3.1, the ideals generated by the $x_i$ and by the $X_i$ |
| $x=(x_n)$, $x^\sharp$ | In Section 5, a sequence with $x_{n+1}^p=x_n$ and its limit of $p$-power lifts |
| $[a]$ | Teichmüller representative |
| $W(\kappa)$, $F$ | Ring of Witt vectors of a perfect ring $\kappa$, and its Frobenius automorphism |
| $B^\flat$, $\theta$, $f^\flat$ | Tilt, Fontaine's map, and the map to the tilt induced by $f$ |
| $J$ | In Section 6, the kernel of $A\otimes_kA\to A$ |
| $d$, $\widetilde D$ | The universal derivation; the extension of a derivation $D$ to $A\otimes_kA$ |
| $P$, $\delta$, $\beta$ | In Section 6, $k[A]$ and the two maps of the conormal sequence |
| $\rho$, $\sigma$, $\tau$ | A retraction of $\delta$; a section of $P/\mathfrak a^2\to A$; a lift of $P\to A$ |

## Hypotheses and specialization

`\hypCompleteLocal` prints “$R$ is a complete local ring containing a field”.
It stands for Lean's field $k$ with an algebra structure on $R$.

- A complete local ring is complete for its maximal ideal, with no Noetherian
  assumption. Completeness includes $\bigcap_n\fm^n=0$.
- Theorem 4.2 assumes only that $\fm$ is finitely generated. The Noetherian
  case is stated after its proof as a special case.
- The section $s$ need not be a $k$-algebra homomorphism, so 2.2 and Section 4
  say only that it is a ring homomorphism. In characteristic $p$ TauCeti lifts
  over the prime field. Example 2.5 shows that this is necessary.
- TauCeti indexes the variables by any finite type. The text uses $1,\dots,n$,
  with $n\ge0$.
- In the characteristic zero half of 1.2, the lifts over $E$ are $E$-algebra
  homomorphisms. Uniqueness fails for lifts that are only $K$-linear.
- The mixed characteristic case is not in TauCeti at this commit. The
  introduction says that the ring contains a field, and Section 5 says where
  its links point.
- In Section 5 a perfect ring is a ring in which $p=0$ and whose Frobenius map
  is bijective. Mathlib's lemmas on Witt vectors and on the tilt assume this,
  and for the tilt that $p$ is not a unit.

## Proof tags and reading notes

Use `\leanref` for numbered statement links. The `proofpassage` environment
formats a proof without linking its whole body. Use `\proofstep` for a
sentence or clause and `\proofequation` for a displayed equation.

Every marked step must match its entry in `proofsteps.json`, in order and
title. Usually it points to one exact Lean range; a short explicit helper
chain can have several. Link a Mathlib range when the argument is Mathlib's.

A reading note gives the conclusion of the selected lines, then a short table
from the text's notation to Lean's. Add a sentence about Lean only when the
code does something the text does not say. Do not repeat the title or the
printed sentence.

These Lean details belong in the notes, not in the text:

- Mathlib proves that nilpotent lifting follows from the square-zero case by
  induction on the ideal.
- TauCeti defines $L^{p^n}$ for every $n$ and uses $n=1$.
- In 1.2, TauCeti takes the irreducibility of $X^p-a^p$ over $M$ from Mathlib's
  theorem on $X^p-c$ for $c$ without a $p$-th root, which holds in every
  characteristic. The text gives the reason in characteristic $p$.
- Mathlib states successive approximation for modules over the power series ring.
- In 5.2, Mathlib's sequence of $p$-power lifts starts with the term $1$, and
  its sequences $x$ are the elements of the perfection of $B/I$.
- In 5.5, Mathlib's Teichmüller representative of $a$ is the Witt vector
  $(a,0,0,\dots)$, and the entries of a Witt vector are $p$-power powers of
  the coefficients of its Teichmüller expansion.
- In 5.8, Mathlib builds the isomorphism with the $p$-adic integers from the
  truncated Witt vectors.
- In 6.4, Mathlib finds the two lifts of the identity from the endomorphisms
  zero and the identity of $\Omega_{A/k}$.
- In 6.5, Mathlib builds the section from the retraction directly, without
  describing all lifts.

Mark a notion only where its definition helps the reader, at its first use.

## References

The introduction cites Cohen, TauCeti, and Mathlib, which supplies much of the
argument in 1.2, 2.1, and 3.1, and Hochster's notes, which prove the theorem in
all characteristics by other means.

Cite Hochster's notes by page wherever the text overlaps them. The pages cited
were read: the definitions of coefficient field and mixed characteristic (1),
the localization of $\mathbb R[x]$ at $(x^2+1)$, where the notes write $t$ (2--3), the coefficient field in
characteristic zero (4), the perfect residue field (5), the proposition on
maps from power series rings (7), the structure theorem (8), $p$-bases (12),
the remark on uniqueness (13), the lemma on $p$-power congruences (18), and
coefficient rings in mixed characteristic (23--25). In those notes a local ring
is Noetherian; say "compare" where the text's statement is more general.

Cite Serre's *Local Fields* by chapter and section only (Chapter II, §4 for
multiplicative representatives, §5 for the universal property, §6 for the
construction of Witt vectors). These sections were not checked against the
book; check them before relying on them. Cite Rabinoff's notes as a whole.

The entries for Mathlib and TauCeti print the first twelve digits of the pinned
commit, linked to the full commit.

Cite the Stacks project by tag: through `\fcref` for a numbered statement, and
with `\cite[Tag ...]{reference}` elsewhere. Do not add a tag without reading it.

- [Tag 032A](https://stacks.math.columbia.edu/tag/032A), for Theorem 4.2 and
  for Cohen rings in Section 5; it covers mixed characteristic.
- [Tag 00TI](https://stacks.math.columbia.edu/tag/00TI), the definition of a
  formally smooth algebra by lifting.
- [Tag 00UN](https://stacks.math.columbia.edu/tag/00UN), the definition of a
  formally unramified algebra by uniqueness of lifts.
- [Tag 031J](https://stacks.math.columbia.edu/tag/031J), (1) and (6), for the
  two forms of formal smoothness, in 6.5.
- [Tag 00UO](https://stacks.math.columbia.edu/tag/00UO), for the two forms of
  formal unramifiedness, in 6.4.
- [Tag 00S0](https://stacks.math.columbia.edu/tag/00S0), for the naive cotangent
  complex.
- [Tag 05GG](https://stacks.math.columbia.edu/tag/05GG), in 3.1: the completion
  of a ring for a finitely generated ideal is complete for the extended ideal.

The Stacks project takes the lifting forms as its definitions; the library takes
the differential ones.
