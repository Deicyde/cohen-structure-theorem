# Editorial guide for this text

Read this alongside [STYLE.md](STYLE.md). These choices apply to the Cohen
structure theorem and its pinned TauCeti sources. The numbered statements and
their source relationships are recorded in [items.json](items.json).

## Audience and structure

The text is an expository paper of at most ten pages, for a reader who has
taken a first graduate course in commutative algebra: field extensions, local
rings, completions, tensor products. Assume nothing else. Define formal
smoothness, formal unramifiedness, perfect fields and rings, complete local
rings, coefficient fields, Cohen rings, coefficient rings and $p$-bases where
they are first used. Completeness for an ideal is course material, so the text does not
define it. It says only that a complete local ring is one that is complete
for its maximal ideal.

Prefer a worked example to a proof. The theorems of Sections 1 to 4 keep the
proof that TauCeti formalizes. To save space a proof may be cut to a sketch
that carries the idea and not every detail: Lemma 1.4, whose proof is Mathlib's,
is a sketch. In Sections 5 and 6 a sketch is enough, and a result may be stated
without proof if the text says so. Put an example after the result or
definition it illustrates, as a numbered example, and compute something in it.

The paper is about the mathematics. It names Mathlib once, in the introduction,
as the library that TauCeti builds on. Elsewhere, do not say which library has
a statement or how a library defines a notion: the viewer shows that beside the
text. In particular the text does not give Mathlib's definition of a formally
smooth algebra, by differentials and the naive cotangent complex. The lifting
definition is the standard one and is all the proofs use.

Definition 1.1 introduces formal smoothness and formal unramifiedness
together. For a $k$-algebra $B$ and an ideal $I\subseteq B$ with $I^2=0$,
composition with $B\to B/I$ is a map $\Hom_k(A,B)\to\Hom_k(A,B/I)$, which the
definition displays. The algebra $A$ is formally smooth if this map is always
surjective, and formally unramified if it is always injective. Mathlib defines
both notions by differentials, so each term in the definition is marked with
the Lean theorem that proves the two forms equivalent, and the card beside it
shows that theorem:

| Notion | Where the text defines it | Lean theorem on the card |
| --- | --- | --- |
| Formally smooth | Definition 1.1: the map on homomorphisms is surjective, so lifts exist | `Algebra.FormallySmooth.iff_comp_surjective` |
| Formally unramified | Definition 1.1: the same map is injective, so lifts are unique | `Algebra.FormallyUnramified.iff_comp_injective` |
| Complete for $I$ | Not defined: course material. First used in Section 2, for the maximal ideal of a local ring | Mathlib's definition `IsAdicComplete`, on that first use |

The argument of Sections 1 to 4 is TauCeti's. Where TauCeti uses a Mathlib
theorem that carries part of the proof, give Mathlib's argument too, in full
or as a sketch. Do not substitute a different proof for either one. The
exceptions are steps where the library quotes a general theorem and the case
at hand has a short direct reason: give the reason, and say in the reading
note what the library does. In 1.2 the text lifts the variables, where Mathlib
checks its definition by differentials. In 1.6 the text proves the
irreducibility of $X^p-a^p$ directly. In 2.2 the text lifts along the ideals
$\fm^n/\fm^{n+1}$, which have square zero, and proves uniqueness by induction
on $n$, where Mathlib's lemmas are stated for nilpotent ideals.

A long proof is split into lemmas where the Lean proof is. The lemmas of
Section 1 are the declarations that TauCeti's proof of 1.7 calls:

| Result | Lean declaration |
| --- | --- |
| 1.4, separably generated extensions | Mathlib's `Algebra.FormallySmooth.of_algebraicIndependent_of_isSeparable` |
| 1.5, lifting $p$-th powers | TauCeti's `Ideal.Quotient.powLift` |
| 1.6, adjoining a $p$-th root | TauCeti's private `PartialLift.exists_le_of_pow_mem` |
| 1.7, extensions of perfect fields | TauCeti's `formallySmooth_of_perfectField`; in characteristic $p$, the private `exists_comp_eq_of_charP` |

The lift $\psi$ on $L^p$ (`powFieldLift`) stays inside the proof of 1.7. It
could be a fourth lemma, at the cost of about four lines.

1. Define formal smoothness and formal unramifiedness in one numbered
   definition (1.1), as above, and end it with the lifting diagram. The
   diagram shows what a lift is, so the text does not define the word in a
   sentence of its own. Polynomial algebras (1.2) and
   $k[X]/(X^2)$ (1.3) are the examples; in 1.3, say why the image of the
   class of $X$ must square to zero. Then the three lemmas above (1.4 with
   a sketch of Newton's method, 1.5, 1.6), each placed before its use, and the
   theorem that every extension of a perfect field is formally smooth (1.7):
   by 1.4 in characteristic zero, and in characteristic $p$ by the lift on
   $L^p$ and Zorn's lemma.
2. Define a coefficient field in a numbered definition (2.1): first as the
   cited notes do, as a subfield that the reduction map sends isomorphically
   onto the residue field, then in the equivalent form that the theorems use,
   as the image of a section of the reduction map. Lift the
   residue field of a complete local ring (2.2), one square-zero ideal
   $\fm^n/\fm^{n+1}$ at a time, and obtain a coefficient
   field from the prime field or from a subfield of characteristic zero
   (2.3). Examples: two coefficient fields (2.4); a ring that is not complete
   (2.5); a coefficient field that cannot be linear over a given field (2.6).
3. Evaluate power series at generators of an ideal, and prove surjectivity by
   successive approximation. Example: the approximation carried out by hand.
4. Combine the two constructions. Example: the cusp.
5. Open with the reason that a local ring contains a field exactly when it
   has the characteristic of its residue field: a few sentences after the
   cited notes, in the running text, not a numbered result. The argument does
   not use the Noetherian hypothesis of the notes. Then mixed characteristic
   with a perfect residue field: Teichmüller
   representatives, the ring of Witt vectors by its properties, tilting and
   Fontaine's map, the universal property, and the structure theorem. TauCeti
   has none of this; the results that Mathlib states are linked to Mathlib.
6. Cohen rings and the structure theorem for all complete local rings, with
   the statements of Hochster's notes: the definition (6.1); three examples,
   one of them a Cohen ring with an automorphism that is the identity on the
   residue field (6.2); existence (6.3, with a sketch of Hochster's
   construction); a map from a Cohen ring to every complete local ring with
   the same residue field (6.4); coefficient rings and $p$-bases, in the
   running text; the structure theorem (6.5), proved from 6.4 and 3.1; and
   complete regular local rings (6.6), stated without proof. The sketch of
   6.4 is the successive lifting of 2.2 again, from the formal smoothness of
   $C/p^nC$ over $\Z/p^n\Z$, which is cited and not proved; this is the proof
   in the Stacks project. Hochster's proof, by $p$-bases, is described after
   it, because it explains what the map depends on. Neither library has any
   of this, so the section has no linked step.

TauCeti exports no statement for the results of Sections 5 and 6, for the
numbered definitions (1.1, 2.1, 6.1), for the examples, or for Lemmas 1.4 and
1.6, so they are not in `items.json`. A result that Mathlib proves (1.2, 1.4,
and results of Section 5) uses the `mathlibresult` environment, and each of
its linked steps points into Mathlib. A lemma that TauCeti proves in a private
declaration (1.6) uses the `libraryresult` environment: its statement is its
first linked step, and that step points into TauCeti. A definition, an
example, or a result that neither library states (1.3, 5.4, 5.7, 5.9, and all
of Section 6) uses the `textresult` environment and has no linked step. No two
numbered results have the same title. All three kinds are listed under
`results` in `proofsteps.json`, with `"links": "mathlib"`,
`"links": "library"` or `"links": "none"`.

`main.tex` keeps the statement of a numbered result on one page. Examples are
longer and may break across pages.

The introduction has two paragraphs: what the theorem says and where the proof
comes from, then the plan of the sections. Introduce each letter where it is
needed, without a section that only collects notation.

## Notation

Keep shared notation in [notation.sty](notation.sty).

| Macro | Meaning |
| --- | --- |
| `\N`, `\Z`, `\Q` | Natural numbers, integers, rational numbers |
| `\Fp`, `\Zp` | The field with $p$ elements, the ring of $p$-adic integers |
| `\Hom` | In 1.1, `\Hom_k` is the set of $k$-algebra homomorphisms, and the text says so |
| `\fm` | Maximal ideal of $R$ |
| `\id` | Identity homomorphism |
| `\invlim` | Inverse limit |
| `\pol A`, `\pow A` | Polynomials and power series in $X_1,\dots,X_n$ over $A$ |
| `\ps kt` | Power series in the given variables over $k$ |

| Letter | Meaning |
| --- | --- |
| $k$ | Base ring, as in TauCeti; in 2.3, a field contained in $R$ |
| $A$ | A $k$-algebra; in 3.1, the ring of coefficients |
| $B$, $I$ | The ring and the ideal in a lifting problem; in Section 5, a ring complete for $I$ |
| $f$, $g$ | A homomorphism to $B/I$ and a lift of it |
| $L/K$ | Field extension, with $K$ perfect |
| $\Phi$ | The homomorphism $b+I\mapsto b^p$ of 1.5 |
| $L^p$, $\psi$ | The subfield of $p$-th powers of $L$, and the lift on it |
| $S$, $E$ | In 1.4, an algebraically independent subset of $L$ and the field $K(S)$; in 1.7, $S$ is a transcendence basis |
| $\alpha$, $P$, $b$ | In 1.4, an element of $L$, its minimal polynomial over $E$, and a lift of $f(\alpha)$ |
| $(M,g)$ | In 1.6, a subfield of $L$ and a homomorphism on it; in 1.7, a partial lift |
| $R$, $\fm$, $\kappa$, $\pi$ | Local ring, its maximal ideal, the residue field $R/\fm$, the reduction map $R\to\kappa$ |
| $s$ | Section of $\pi$; in 3.1, the map $A\to R$; in 5.9, the map $W(\kappa)\to R$; in Section 6, the map $C\to R$ |
| $\varphi$ | Evaluation homomorphism on power series |
| $I$, $J$ | In 3.1, the ideals generated by the $x_i$ and by the $X_i$ |
| $x=(x_n)$, $x^\sharp$ | In Section 5, a sequence with $x_{n+1}^p=x_n$ and its limit of $p$-power lifts |
| $[a]$ | Teichmüller representative |
| $W(\kappa)$, $F$ | Ring of Witt vectors of a perfect ring $\kappa$, and its Frobenius automorphism |
| $B^\flat$, $\theta$, $f^\flat$ | Tilt, Fontaine's map, and the map to the tilt induced by $f$ |
| $C$, $\sigma$ | A Cohen ring; in 6.2, its automorphism induced by $t\mapsto t+p$ |
| $V$ | In 6.2 and 6.3, a discrete valuation ring with maximal ideal $(p)$; after 6.4, the coefficient ring $s(C)$ |
| $\Lambda$ | A $p$-base of $\kappa$ |
| $d$, $G$ | In 6.6, the dimension of $R$ and a power series; in 6.3, $G$ is a monic polynomial |

## Hypotheses and specialization

`\hypCompleteLocal` prints “$R$ is a complete local ring containing a field”.
It stands for Lean's field $k$ with an algebra structure on $R$.

- A statement about a local ring names what it uses. The maximal ideal
  $\fm$, the residue field $\kappa=R/\fm$ and the reduction map
  $\pi:R\to\kappa$ are introduced in the statement itself (2.2, 2.3, 5.9, 6.4 to 6.6) or
  in the standing assumptions of the section (Section 4), not only in the
  running text before it. Statement 2.2 also says that $\kappa$ is a
  $k$-algebra through $\pi$; this is the structure that Lean gives the
  residue field of a $k$-algebra.
- A complete local ring is complete for its maximal ideal, with no Noetherian
  assumption. Completeness includes $\bigcap_n\fm^n=0$: the proof of 2.2 uses
  both $R=\varprojlim R/\fm^n$ and $\bigcap_n\fm^n=0$, and Mathlib's
  `IsAdicComplete` provides both. Theorem 6.6 and the last sentence of
  Section 6 assume that $R$ is Noetherian, and say so.
- Theorem 4.2 assumes only that $\fm$ is finitely generated. The Noetherian
  case is stated after its proof as a special case.
- The section $s$ need not be a $k$-algebra homomorphism, so 2.3 and Section 4
  say only that it is a ring homomorphism. In characteristic $p$ TauCeti lifts
  over the prime field. Example 2.6 shows that this is necessary.
- TauCeti indexes the variables by any finite type. The text uses $1,\dots,n$,
  with $n\ge0$.
- In 1.4, the lifts over $E$ are $E$-algebra homomorphisms. Uniqueness fails
  for lifts that are only $K$-linear.
- In 1.6, Lean's statement is about an intermediate field of an extension
  $L/K$ and $K$-algebra homomorphisms. The text leaves $K$ out: a ring
  homomorphism that extends a $K$-linear one is $K$-linear.
- The mixed characteristic case is not in TauCeti at this commit. The
  introduction says that the ring contains a field, and Section 5 says where
  its links point. Section 6 has no links.
- In Section 6, $\kappa$ is a field of characteristic $p>0$. A Cohen ring is a
  complete discrete valuation ring with maximal ideal $(p)$, the term of the
  Stacks project. Hochster's notes call such a ring, and its quotients by
  powers of $p$, a coefficient ring; the text uses that term only for a
  subring of $R$.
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

- In 2.2, Mathlib's lemmas on lifting and on uniqueness are stated for
  nilpotent ideals, and Mathlib derives them from the square-zero case by
  induction on the ideal. The text needs only square-zero ideals.
- In 1.4, Mathlib chooses $u$ lifting $-1/f(P'(\alpha))$ and takes the root
  $b+uP(b)$. The text writes the same element as $b-P(b)/P'(b)$.
- In 1.2, Mathlib proves that a polynomial algebra is formally smooth from its
  own definition: the algebra presents itself with kernel zero, so the first
  homology of its cotangent complex vanishes. The text lifts the variables.
- TauCeti defines $L^{p^n}$ for every $n$ and uses $n=1$.
- In 1.6, TauCeti takes the irreducibility of $X^p-a^p$ over $M$ from Mathlib's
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

Mark a notion only where its definition helps the reader, at its first use.

## References

The introduction cites Cohen, TauCeti, and Mathlib, which supplies much of the
argument in 1.4, 2.2, and 3.1, and Hochster's notes, which prove the theorem in
all characteristics by other means.

Cite Hochster's notes by page wherever the text overlaps them. The pages cited
were read: the definitions of coefficient field and mixed characteristic, and
the reason that a local ring contains a field exactly when it has the
characteristic of its residue field (1),
the localization of $\mathbb R[x]$ at $(x^2+1)$, where the notes write $t$ (2--3), the coefficient field in
characteristic zero (4), the perfect residue field (5), the proposition on
maps from power series rings (7), the structure theorem in equal
characteristic, with finiteness over a power series ring (8), $p$-bases and
the coefficient field that contains a lifted $p$-base (12), the remark on
uniqueness (13), the definition of a coefficient ring with its three cases and
the lemma on $p$-power congruences (18), the existence of a complete discrete
valuation ring with a given residue field (23--24), Cohen's theorem, with the
unique coefficient ring that contains a lifted $p$-base (24), the corollaries
on quotients of power series rings and on finiteness over them (25), and
complete regular local rings (26). In those notes a local ring is Noetherian;
say "compare" where the text's statement is more general.

Cite Serre's *Local Fields* by chapter and section only (Chapter II, §4 for
multiplicative representatives, §5 for the universal property, §6 for the
construction of Witt vectors). These sections were not checked against the
book; check them before relying on them. Cite Rabinoff's notes as a whole.

The entries for Mathlib and TauCeti print the first twelve digits of the pinned
commit, linked to the full commit.

Cite the Stacks project by tag: through `\fcref` for a numbered statement, and
with `\cite[Tag ...]{reference}` elsewhere. Do not add a tag without reading it.

- [Tag 032A](https://stacks.math.columbia.edu/tag/032A), for Theorems 4.2,
  6.4 and 6.5. Its proof is the successive lifting that the sketch of 6.4
  follows.
- [Tag 0327](https://stacks.math.columbia.edu/tag/0327), the definition of a
  Cohen ring, and [Tag 0328](https://stacks.math.columbia.edu/tag/0328), its
  existence.
- [Tag 0329](https://stacks.math.columbia.edu/tag/0329): a Cohen ring modulo
  $p^n$ is formally smooth over $\Z/p^n\Z$. Cited in the sketch of 6.4, and
  not proved in the text.
- [Tag 032D](https://stacks.math.columbia.edu/tag/032D), in the last sentence
  of Section 6: finiteness over a power series ring.
- [Tag 00TI](https://stacks.math.columbia.edu/tag/00TI), the definition of a
  formally smooth algebra by lifting.
- [Tag 00UN](https://stacks.math.columbia.edu/tag/00UN), the definition of a
  formally unramified algebra by uniqueness of lifts.
- [Tag 05GG](https://stacks.math.columbia.edu/tag/05GG), in 3.1: the completion
  of a ring for a finitely generated ideal is complete for the extended ideal.

The Stacks project states both definitions with the lifting diagram.
Definition 1.1 says the same through the map on homomorphisms, and then shows
the diagram.
