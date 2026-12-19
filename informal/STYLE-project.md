# Editorial guide for this text

Read this alongside [STYLE.md](STYLE.md). These choices apply to the Cohen
structure theorem and its pinned TauCeti sources. The numbered statements and
their source relationships are recorded in [items.json](items.json).

Version 39 merged the first two sections and renumbered the items: old 2.2 is
now 1.2, old 1.2 to 1.8 are 1.3 to 1.9, old 2.3 to 2.7 are 1.10 to 1.14,
Definition 2.1 is gone, and an item $N.M$ with $N\ge3$ is now $(N-1).M$. The
version history below keeps the numbers of its time. From "Each file in
`informal/sections/`" on, this guide uses the new numbers.

## Audience and structure

The text is an expository paper of at most ten pages, for a reader who has
taken a first graduate course in commutative algebra: field extensions, local
rings, completions, tensor products. Assume nothing else. Define formal
smoothness, formal unramifiedness, perfect fields and rings, coefficient
fields, coefficient rings and regular local rings where they are first used.
Completeness for an ideal is course material, and so is the notion of a
complete local ring: the text defines neither. The author had the sentence
"We call $R$ a complete local ring if it is complete for $\fm$" cut in
version 17. Do not put it back.

Prefer a worked example to a proof. The theorems of Sections 1 to 4 keep the
proof that TauCeti formalizes. To save space a proof may be cut to a sketch
that carries the idea and not every detail: Lemma 1.4, whose proof is Mathlib's,
is a sketch. In Sections 5 and 6 a sketch is enough, and a result may be stated
without proof if the text says so. Put an example after the result or
definition it illustrates, as a numbered example, and compute something in it.

The title is "The Cohen Structure Theorem", with no mention of a library.

The paper is about the mathematics. The introduction names the sources of the
Lean code: TauCeti for rings that contain a field, the formalization of the
Stacks project for the general case, and the examples repository. Elsewhere,
do not say which library has a statement or how a library defines a notion:
the viewer shows that beside the text. In particular the text does not give Mathlib's definition of a formally
smooth algebra, by differentials and the naive cotangent complex. The lifting
definition is the standard one and is all the proofs use.

Definition 1.1 introduces formal smoothness and formal unramifiedness
together, over a base ring $R$. For an $R$-algebra $B$ and an ideal $I\subseteq B$ with $I^2=0$,
composition with $B\to B/I$ is a map $\Hom_R(A,B)\to\Hom_R(A,B/I)$, which the
definition gives inline since version 26, when the author asked for it "to be
more concise". The algebra $A$ is formally smooth if this map is always
surjective, and formally unramified if it is always injective, "for all such
choices of $B$ and $I$" (the author's words, version 37). The box ends there.
After it comes the author's reformulation, "Equivalently, this means that
$f:A\to B/I$ always lifts to $g:A\to B$ if $A$ is formally smooth, and lifts are
unique when $A$ is formally unramified", and then the lifting diagram. Mathlib defines
both notions by differentials, so each term in the definition is marked with
the Lean theorem that proves the two forms equivalent, and the card beside it
shows that theorem:

| Notion | Where the text defines it | Lean theorem on the card |
| --- | --- | --- |
| Formally smooth | Definition 1.1: the map on homomorphisms is surjective, so lifts exist | `Algebra.FormallySmooth.iff_comp_surjective` |
| Formally unramified | Definition 1.1: the same map is injective, so lifts are unique | `Algebra.FormallyUnramified.iff_comp_injective` |
| Complete for $I$ | Not defined: course material. First used in the statement of 2.2, in "a complete local ring" | Mathlib's definition `IsAdicComplete`, on that first use |

The argument of Sections 1 to 4 is TauCeti's. Where TauCeti uses a Mathlib
theorem that carries part of the proof, give Mathlib's argument too, in full
or as a sketch. Do not substitute a different proof for either one. The
exceptions are steps where the library quotes a general theorem and the case
at hand has a short direct reason: give the reason, and say in the reading
note what the library does. In 1.2 the text lifts the variables, where Mathlib
checks its definition by differentials. In 1.6 the text finds the minimal
polynomial of $a$ directly, as a power of $X-a$. In 2.2 the text lifts along the ideals
$\fm^n/\fm^{n+1}$, which have square zero, and proves uniqueness by induction
on $n$, where Mathlib's lemmas are stated for nilpotent ideals. In 3.1 the text
defines the value of a power series $F$ through the sums $F_m$ of its terms of
degree less than $m$, and chooses the coefficients of the preimage one degree
at a time. The Lean proof extends polynomial evaluation by uniform continuity
and quotes Mathlib's lemma on successive approximation for modules, which
needs the power series ring to be complete. The two arguments are the same,
step for step, and every sentence is still linked; the reading notes say what
Lean does at each step.

In version 20 the author asked for a pass over the whole paper for style, and
wrote that simpler proofs, more intuitive arguments and a more unified theory
"are especially welcome". The proofs of 1.6 and 3.1 above date from that pass.
So do five passages that tie the sections together; keep them short, and keep
them when the text around them changes:

- Before 1.4: where the lift is chosen freely and where it is determined, in
  each characteristic. This is the plan of the proof of 1.7.
- In the proof of 1.7, after the lift $\psi$ on $L^p$: if $L$ is perfect, then
  $\psi$ is the only lift, so $L$ is also formally unramified over $k$.
  The remark after Example 2.4 uses this, with 2.2 and the sketch of 1.4, for
  the uniqueness of the coefficient field when the residue field is perfect of
  characteristic $p$ or algebraic over $\Q$; 5.4 describes it in the first case.
- At the end of Example 2.6: the lifts of 2.2 are unique here, by the sketch
  of 1.4, and the value of each at the class of $x$ comes from the one before
  by a step of Newton's method for $T^2+1$. The partial sums of the series
  represent these values; they are not themselves Newton iterates in
  $\widehat R$. The example thus shows the lifts of 2.2 and the step of 1.4 in
  one computation, and it writes out the first step modulo $u^2$.
- At the head of Section 3: how 3.1 is used in every structure theorem, with
  $I=\fm$ and $A$ a field (Section 4) or a discrete valuation ring (Sections 5
  and 6).
- After the proof of 5.1: the case $I^2=0$, $m=1$ is the fact behind 1.5, and
  5.2 iterates it in a complete ring.

In version 21 the author asked for "a deep pass for style and structure",
"well written to the rubric" of the assignment: an expository paper of five
to ten pages, with a few proofs and many worked examples, that assumes
nothing outside the course. That pass gave Sections 1, 4 and 6 a lead-in that
says what the section does for the theorem (Section 3 had one, and Section 5
opens with the argument on characteristics), carried the running example of
2.5 and 2.6 to its end in 4.4, where the completion is $\ps{\mathbb C}X$, and
closed Section 6 with the analogy to polynomial rings and Noether
normalization. Keep them; version 22 moved the analogy with polynomial rings
into the opening sentence, version 24 into a remark of the introduction, and
version 26 to the first sentence of the introduction, with the analogy with
Noether normalization just before 6.6. Version 28 cut it from the introduction
(see below); only the analogy with Noether normalization remains. Two proposals of that pass were declined: merging
4.1 into 4.2, because they are two TauCeti theorems with links of their own,
and shortening the opening of Section 5, because the author asked for its
argument.

In version 22 the author asked for every change of a critique of version 21
("Make all the changes"). That pass opened Section 1 with the ring of 2.5
and its completion; added Example 1.8, which runs the proof of 1.7 on
$\Fp(t)$ and the dual numbers, and which 2.4 now cites for its two sections
modulo $x^2$; replaced the citation in 2.4 by a remark that proves when the
coefficient field is unique (exactly when $K$ is perfect of characteristic
$p$ or algebraic over $\Q$, if $R$ is not a field); opened 2.7 with what the
proof of 2.3 shows (every perfect subfield lies in a coefficient field);
wrote out one Newton step in 2.6 and the first two digits in 3.2(a); put the
hypothesis of 4.1 and 4.2 into their statements; showed after 4.2 that
$\ker\varphi\subseteq(X_1,\dots,X_n)^2$, with equality to zero exactly for
regular rings; said after 5.6 that $\theta$ is the lift of 5.7 in one
universal case, with $\Zp^\flat=\Fp$ as an instance; split the general case
of the sketch of 5.7 into its steps; turned the claim after 5.9 into Example
5.10, $\Zp[\sqrt p]\cong\ps\Zp X/(X^2-p)$, worked like 4.3; gave 6.2 one point,
two coefficient rings, and moved its other points into the remark after 6.1;
said after 6.5 that $g\equiv p$ modulo the variables and that every complete
Noetherian local ring is a quotient of a complete regular local ring; gave
the number of variables in 6.6 and the reason that "domain" matters only in
mixed characteristic ($\ps\Zp x/(px)$); and closed with the geometric meaning
of 6.5. To keep ten pages, three proposals of the critique were left out: a
sketch of 6.6 (a system of parameters with $x_1=p$, the successive
approximation of 3.1 with module generators, and injectivity by dimension),
the node $y^2=x^2+x^3$, whose completion $\ps K{U,V}/(UV)$ is not a domain, and
$W(\mathbb F_4)\cong\Z_2[\omega]$. The displays of 3.1 and 5.2 became
inline steps for the same reason.

In version 23 the author asked for every change of a critique of version 22
and also for a sketch of 6.6 ("Also add the 6.6 sketch"). That pass said in
the opening how Section 2 finds the residue field, by lifting along the
square-zero ideals $\fm^n/\fm^{n+1}$; wrote $\Fp(t,t^{1/p},t^{1/p^2},\dots)$
for the perfect closure of $\Fp(t)$; ended 1.8 with "Different $c$ give
different lifts" instead of derivations; rewrote the remark after 2.4 so that
it builds a section $s_c$ for each $c\in K$ and says why the $s_c$ and their
images are distinct; renamed the evaluation map of 3.1 and 3.2(b) $\eta$,
since $\varepsilon$ is the dual number of 1.8; retitled Section 4, so that
"The Cohen structure theorem" names only 6.4; cut the proof of 4.2 to one
line; defined perfect rings where Teichmüller representatives first use them;
added a one-line bridge before 5.6; made the remark after 5.6 say that
$\theta\circ W(f^\flat)$ is the lift of 5.7 for $I=(p)$, and the sketch of 5.7
cite it, without the forward reference to 5.8; gave the reason in the opening
of Section 6 ($W(K)/pW(K)\cong K$ only for perfect $K$); proved in the remark
after 6.3 that the coefficient ring is unique for perfect $K$, from 5.7 and
5.9; and replaced the remark after 6.6 by a sketch, two examples and the reason
that "domain" matters only in mixed characteristic. No source was found that
proves the existence of Fontaine's map $\theta$ for every ring complete for
$(p)$: Rabinoff's notes do not treat it, and Scholze's paper treats perfectoid
rings only. So the text says "we do not prove it" and cites nothing; the Lean
box links the proof. To keep ten pages, two sentences were cut: the reason in
2.6 that substituting $u$ is multiplicative, and the remark after 6.4 that a
variable sent to $p$ can be omitted, which the remark after 6.5 repeats. The
definition of a regular local ring stays before 6.5, because the course may
not have covered regular rings.

In version 24 the author asked for an introduction and for the text to be
humanized, with the analogy to polynomial rings "best left as a remark for
the intro". The paper now opens with an unnumbered section, Introduction
(`\section*`, so that no number of a section or result changes). Its first
paragraph was the old opening. An unnumbered Remark (`introremark`, defined in
`main.tex` in the style of the numbered remarks) held the analogy with
polynomial rings, the analogy of 6.6 with Noether normalization, and the
geometric meaning of 6.5, with 4.4 as its instance; the last two closed
Section 6 until version 23. Three paragraphs then gave the organization: the
gap in the analogy, the coefficient field, with 2.5 and 2.6; Sections 1 to 4
for rings that contain a field, with what each section does; and mixed
characteristic, with Sections 5 and 6. The prose of the sections was rewritten
to say why each step comes, with fewer asides in parentheses. Section 1 opened
with one Newton step in the completion of the ring of 2.5, to show why square
zero makes lifting work, and 2.6 referred back to it; the paragraph on perfect
fields says how 1.4 to 1.7 fit together; Sections 3 and 4 open with what they
add. To keep ten pages, the remark after 2.4 keeps only the case of uniqueness
(its construction of infinitely many coefficient fields was cut), Section 6
has no closing paragraph, and many sentences were shortened. Section headings
have less space around them, close to amsart; a proof passage has 6pt above
it, the amsthm default, instead of $.8$ of a line; and the references print
their URLs without `https://`. Tighter spacing around statements was tried and
gained nothing, since the pages already use the full shrink of that glue.

In version 26 the author rewrote the introduction and the opening of Section 1
through these requests, which stand. The Remark is gone: its geometric part
was cut ("cut the last part entirely"), the analogy with finitely generated
algebras goes "right before the discussion of the Cohen theorem", that is,
just before the statement of the theorem at the start of the introduction,
and the analogy with Noether normalization goes before 6.6. The paragraph on
the gap in the analogy (the coefficient field, with 2.5 and 2.6) was cut. The
organization reads like a table of contents: "Don't mix examples with the
overview. This should just be like a Table of contents, don't go into
specifics." The opening of Section 1 had to stop pre-empting Section 2 ("don't
pre-empt section 2") and become "shorter and just give a basic motivation of
the section": one Newton step along an ideal of square zero, and the question
of the section. Example 2.6 therefore names its Newton step,
$b\mapsto b-(b^2+1)/(2b)$, instead of pointing to the start of Section 1.

Also in version 26 the author asked that Example 1.2 say in its first
sentence that a polynomial algebra "is formally smooth but not formally
unramified", and end with "The lift is not unique since each $b_j$ may be
changed by any element of $I$". The first sentence keeps "in any set of
variables", which the proof of 1.4 needs for $k[S]$, and puts the hypotheses
$R\ne0$ and $J\ne\emptyset$ on the second half; the last sentence names a
nonzero ideal of square zero, $(\varepsilon)$ in $R[\varepsilon]$. Asked
whether $R[X]/(X^2)$ is formally unramified, the author had Example 1.3 say
that it is neither formally smooth nor formally unramified, with a last
sentence on the lifts $x\mapsto a\varepsilon$ to $R[\varepsilon]$. The word
"perfect" is in italics where perfect fields are defined, "so it's clear it's a
definition". That paragraph no longer says how the proofs of 1.4 to 1.7 go:
"I'd rather just keep these in the proofs themselves, this doesn't really help
'tell the story'".

In version 28 the author called the first sentence of the introduction, "A
finitely generated algebra over a field $k$ is a quotient of a polynomial ring
over $k$", a "bad opening line" and had it cut. The sentence after the
statement of the theorem, that in this local analogue power series take the
place of polynomials because $R$ is complete, referred to it and went too. Do
not put the analogy with polynomial rings back at the start of the
introduction.

In version 29 the author said they "generally dislike the framing of the
intro" and gave its new outline: "Consider some examples of complete local
rings [give some concrete examples]", then a field $k\subseteq R$ that maps
isomorphically onto $K$ through $k\hookrightarrow R\twoheadrightarrow R/\fm$,
called a coefficient field; the splitting $R=k\oplus\fm$; the surjection from
power series when $\fm$ is finitely generated ("see Theorem 3.1"); a lemma, that
a complete Noetherian local ring with a coefficient field $k$ is a quotient of a
power series ring over $k$, "the simplest form of the Cohen Structure Theorem";
then, for "the sharp statement", when $R$ has a coefficient field, and otherwise
a discrete valuation ring and Witt vectors. The text follows that outline with
three corrections: power series, not polynomials, in the lemma; the Witt vectors
of the residue field, $W(K)$, which is $V$ only when $K$ is perfect (in general
$V$ is the complete discrete valuation ring of Section 6); and "ring of Witt
vectors", the name of Section 5, for the author's "Witt ring", which also names
the ring of quadratic forms of a field.

In version 30 the author asked to "rewrite the paper in a similar
conversational tone", the tone of their outline for the introduction ("Consider
some examples", "let us assume", "In order to get the sharp statement, we must
determine"). Sections and some examples now open with the question they answer
("Which field extensions are formally smooth?", "When does a local ring contain
one?", "What if $K$ is not perfect?"), the text says "we" and "let us", and a
few short questions join results ("Are there others?", "What about
$\ker\varphi$?", "Is $C$ unique?"). Keep that tone, but keep the questions few:
at most one where a section, an example or a proof turns, not one in every
paragraph. In version 43 the author found even those too frequent and
formulaic (see below): one direct question remains, at the opening of
Section 1, and the others are statements. The statements, the step ids and titles, and the reading notes did
not change; only the printed text of some steps did. To keep ten pages,
version 30 prints the title and the author with less space around them and no
date line (the `\@maketitle` of `main.tex`), and drops a few redundant words and
clauses.

In version 31 the author said that opening the examples with "power series over
a field and their quotients" "leads the question", and suggested "other examples
like polynomial rings, convergent power series, etc. (which are of course
quotients of power series, but that is the point I suppose)". Those two are not
complete local rings: a polynomial ring is not local, and the ring of convergent
power series is local but not complete (its completion is the ring of formal
power series). Both are subrings of power series rings, not quotients. The list
now names complete local rings whose description does not present them as
quotients of power series rings, and the paper works out each one: $\Zp$, its
quotients $\Z/p^n\Z$ and its extension $\Zp[\sqrt p]$ (5.10); completions of
polynomial rings at maximal ideals, such as that of $\mathbb R[x]$ at $(x^2+1)$
(2.5, 2.6 and 4.4); and the power series in $t$ with no term of degree 1 (4.3).
Do not put power series rings and their quotients back at the head of the list.
In the same version the author asked:
- to call $0\to\fm\to R\to K\to0$ a "short exact sequence" and to keep it on one
  line of text. It sits in an `\mbox`, and the sentence calls it a sequence of
  $k$-vector spaces, so that the line breaks before it;
- to say "if $\fm=(x_1,\dots,x_n)$ is finitely generated";
- to say "In particular, Theorem 3.1 gives a surjective homomorphism";
- to state the lemma of the introduction for a complete local ring with finitely
  generated maximal ideal, instead of the sentence "As $\fm$ is finitely
  generated when $R$ is Noetherian, we get:", which they called awkward.

In version 33 the author called that list of version 31 "a little convoluted"
and asked for "some standard examples". The list is now the ring $\Zp$ of
$p$-adic integers, the power series rings $\pow k$ over a field $k$, Artinian
local rings such as $\Z/p^n\Z$ and $k[x]/(x^n)$, and the completion of any
Noetherian local ring at its maximal ideal. It starts with $\Zp$, and it names
the power series rings without "and their quotients", the phrase the author said
leads the question. Keep the examples standard and short. In version 34 the
author cut the last example, "the completion of any Noetherian local ring at its
maximal ideal".

In version 32 the author replaced the sentence "It has one exactly when it
contains a field (Theorem 2.3), though not always an obvious one: the completion
of $\mathbb R[x]$ at $(x^2+1)$ has residue field $\mathbb C$, and its coefficient
fields need a square root of $-1$, which Example 2.6 finds" with their own: "When
$R$ contains a field $k$, it always has a coefficient field (Theorem 2.3), but
this may be distinct from $k$ (Example 2.6)". Keep their wording.

After version 33 the author asked whether the paper gives "the sharp statement",
and proposed cutting "In order to get the sharp statement, we must determine
when $R$ has a coefficient field", since "we don't actually determine the
conditions for which $R$ contains a field". The paper does determine both:
- Theorem 2.3: $R$ has a coefficient field exactly when it contains a field;
- the first paragraph of Section 5: $R$ contains a field exactly when $R$ and
  $K$ have the same characteristic.

Theorem 6.4 is the sharp statement. Once told this, the author answered "Keep
it". Keep the sentence, and do not ask again.

In version 35 the author asked to say "We replace k above with a local dvr
(V, (p), K) where p = Char K" in place of "the characteristic of $K$ is a prime
$p$, and a complete discrete valuation ring $V$ with maximal ideal $(p)$ and
residue field $K$ takes the place of $k$". The text says "we replace $k$ above
with a complete discrete valuation ring $(V,(p),K)$, where
$p=\operatorname{char}K$". A discrete valuation ring is local by definition, so
"local" adds nothing, and $V$ must be complete. Keep "complete", and write the
words out rather than "dvr", as elsewhere in the text. In the same version the
author asked "does R always contain a field in char zero? If so, we should say
that like 'In particular, this always happens when K has charactaristic zero.
Otherwise, when R contains no field...'". It does when $K$ has characteristic
zero, since every nonzero integer is then a unit of $R$; a ring of
characteristic zero such as $\Zp$ need not contain one. The text says: "In
particular, $R$ has a coefficient field when $K$ has characteristic zero, since
$R$ then contains $\Q$. Otherwise, when $R$ contains no field, ..." Also in
version 35 the author cut the statement of the theorem and the sentence after
it from the end of that paragraph, as described below.

In version 36 the author asked for "then because R is complete" in the
power-series sentence. It now reads "Hence, if $\fm=(x_1,\dots,x_n)$ is finitely
generated, then because $R$ is complete, every element of $R$ is a power series
in the $x_i$ over $k$". The author then said that "the opening sentence feels out
of place now. The second sentence is a complete non-sequitur". The examples had
led nowhere: the next sentence assumed a coefficient field without saying what
the examples showed. A sentence now connects them: "In $\pow k$ and
$k[x]/(x^n)$, the constants form a copy of the residue field". The next sentence
then assumes that $R$ "likewise" contains such a field. The other two examples,
$\Zp$ and $\Z/p^n\Z$, return in the second paragraph as rings that contain no
field.

The author also asked whether the characteristic-zero fact is a lemma of the
paper, so that it can be cited. It is not a numbered lemma, but the first
paragraph of Section 5 proves it in prose, so the sentence cites "(Section 5)".
At the author's request the sentence reads "$R$ \emph{always} has a coefficient
field", with the emphasis they marked.

In version 37 the author suggested ending Definition 1.1 with "it is always
injective, for all such choices of B, I", followed by a new paragraph:
"Equivalently, this means that f : A -> B/I always lifts A->B if A is formally
smooth, and lifts are unique when A is formally ramified. [Show diagram]".
"Ramified" is a slip for "unramified", and the text says "unramified". The
definition now ends "for all such choices of $B$ and $I$", and its box ends
there. The reformulation and the diagram follow the box as ordinary text. I
tried three ways of keeping them inside the box:
- with the paragraph break, the definition broke across pages 1 and 2;
- without it, the definition moved to page 2 and the paper ran to eleven pages;
- a shorter "Equivalently, $f$ ..." fit in ten pages but left seven empty lines
  at the foot of page 1.

Outside the box, the author's words fit. Page 1 ends with the definition, 2.3
lines short of the foot. Page 2 opens with the reformulation and the diagram,
which stay together, since the diagram environment forbids a page break before
itself.

In version 38 the author rewrote Example 1.2. They asked to "remove the j in
J index set, and just leave it implicit also cut the R≠0 caveat", and gave the
explanation "Given f : R[X_j] -> B/I choose elements b_j \in B with [b_j] =
f(X\j). Then there is an algebra homomorphism g : R[X_j] -> B defined by g(X_j)
= b_j which lifts f. Since there are many possible choices of b_j, the lift is
not unique." The text follows it with two small changes: the class of $b_j$ is
written $b_j+I$, the paper's notation (as after Lemma 5.1), and the homomorphism
is an "$R$-algebra homomorphism". The steps "We never used $I^2=0$" (1.2-s05)
and the dual numbers (1.2-s07) are gone from the text and from
`proofsteps.json`. The hypotheses $R\ne0$ and $J\ne\emptyset$ stay in the Lean.

The author also asked that Example 1.3 not specify that $R$ is nonzero, and not
mention that $R[X]/(X^2)$ is not formally smooth. I asked whether they meant
"not formally smooth", since dropping it leaves only the sentence on lifts to
$R[\varepsilon]$, which makes the same point as 1.2. They chose to drop "not
formally unramified" instead. So 1.3 says only that $A=R[X]/(X^2)$ is not
formally smooth over $R$, with its argument. The sentence on lifts to
$R[\varepsilon]$ (1.3-s09) is gone, and the titles of 1.3 and of its first step
are now "Not formally smooth".

The author called the version 36 sentence connecting the opening examples to
coefficient fields ("the constants form a copy of the residue field") "not the
right explanation": "I wanted you to point out how each of these spaces "looks
like" a power series. Actually, don't use a plain power series at all since
that sorta spoils the examples". The examples are now $\Zp$ and Artinian local
rings such as $\Z/p^n\Z$ and $k[x]/(x^n)$. A sentence says how each looks like
a ring of power series: series $\sum a_ip^i$ with digits $0\le a_i<p$, or sums
$\sum_{i<n}a_ix^i$ with $a_i\in k$. The next sentence notes that in
$k[x]/(x^n)$ the coefficients lie in a subfield that maps isomorphically onto
the residue field; this is what "likewise" in the definition of a coefficient
field refers to. Do not list a power series ring among the examples.

The author also asked not to pre-empt Theorem 1.7 after the question "Which
field extensions are formally smooth?": "No need to pre-empt Theorem 1.7 like
this. Instead just say "Recall that a field is *perfect* if..."". The paragraph
now reads "Recall that a field $k$ is perfect if every irreducible polynomial
over $k$ is separable", says when this holds, and no longer states 1.7.

In version 39 the author asked: "Is it possible to combine sections 1 and 2,
and move Theorem 2.2 to immediately after we introduce the definition of
formally smooth? I feel like we could even say "The reason for this
definition is immediately motivated by the following theorem:"". The two
sections are now one, "Formal smoothness and coefficient fields", and the
theorem on a formally smooth residue field (old 2.2, now 1.2) follows the
definition and its diagram. It is introduced by "This definition is
immediately motivated by the following theorem:", the author's sentence
without "The reason for", which made a reason the thing motivated.
Definition 2.1 is gone, since the introduction defines coefficient fields; a
paragraph between the statement of 1.2 and its proof fixes $(R,\fm,K)$, the
residue map and sections. The question that opened Section 2 ("We now come
back to the question of the introduction") now comes before 1.10. Every later
item moved down a section, and the examples repository followed in its tag v3.
The author also asked to "Start section 3 by saying "Let (R,m) be local with
m = (m_1, ..., m_n) is finitely generated and we are given a subring A \subset
R mapping surjectively onto R/m (in particular, this always holds if A = k is
a coefficient field). It is clear that we can construct map A[x_1, ..., x_n]
-> R by taking x_j |-> m_j. When R is local, this map then extends to power
series A[[x_1, ..., x_n]] -> R. If the map is surjective, this gives the
desired structure theorem R = A[...]/I. In fact, we can give a stronger proof
for a any adically complete ring: [Theorem 3.1]"". The paragraph opens what is
now Section 2. It uses the letters of 2.1 (generators $x_i$, variables
$X_i$) and says "When $R$ is complete": a power series converges in $R$ only
when $R$ is complete. It writes $R\cong\pow A/\ker\varphi$, and "a stronger
statement, for any ring that is complete for a finitely generated ideal".
Then: "Also cut the explanation of multiindices. In the proof of 3.1 just say
"For a multi-index d = (d_1, ..., d_n), ..." somewhere before you introduce
it." The sentence defining $|d|$, $X^d$ and $x^d$ is gone, and the proof of
2.1 says "where $d=(d_1,\dots,d_n)$ runs over multi-indices" where it defines
$F_m$.

In version 40 the author, reading the first paragraph of Section 4, wrote:
"woah woah this is big. We should emphasize in the intro that we wish to obtain
a sharp statement.we prof : When char R = char K , then we call R
*equicharactaristic* and we then show that R has a coefficient field.
Alternatively we call R *mixed charactaristic* and we must modify the lemma
above by replacing k with a complete DVR." The paragraph after the lemma of the
introduction now says "We wish to obtain a sharp statement, so we must
determine exactly when $R$ has a coefficient field". It defines
*equicharacteristic* ($\operatorname{char}R=\operatorname{char}K$; then $R$
contains a field by Section 4, and has a coefficient field by 1.10) and
*mixed characteristic* (otherwise; then $R$ contains no field, and $k$ is
replaced by a complete discrete valuation ring). It keeps the author's earlier
sentences: the coefficient field may be distinct from the field $k$ that $R$
contains (1.13), and $R$ *always* has one when $K$ has characteristic zero.
Version 40 had reworded the first as "it may not contain a given field $k$
(Example 1.13)", which is the point of 1.14 and not of 1.13; version 42
restored the author's "it may be distinct from $k$", and names the field:
"then $R$ contains a field $k$ (Section 4)". "Distinct from $k$" goes with
1.13, "need not contain $k$" with 1.14. It says "we say that $R$ has
mixed characteristic" for the author's "we call R mixed characteristic", for
the grammar. Section 4 no longer sets "mixed characteristic" in italics, since
the introduction defines it.

In version 41 the author asked "Why are theorem 5.7 and 5.9 untagged?" (now
4.7 and 4.10) and then "Please fix that". No library that the paper links to
states them, so the repository of examples now proves both
(`WittUniversal.lean`, `PerfectResidueField.lean`, tag v4), and every sentence
of their statements and sketches links there. The Lean follows the sketch of
4.7: uniqueness compares two lifts on Teichmüller representatives by 4.1, and
modulo $I^{n+1}+pB$ the map $a\mapsto c^\sharp$ is defined by its formula
$y^{p^n}$; the notes of the steps say so. The statement of 4.7 now ends with
its square, after "makes the following square commute, where the vertical maps
are the reductions modulo $p$ and modulo $I$:", so that the step ends before
the diagram, as in the proof of 1.2. The bibliography entry read "Lean proofs
of the examples and of Theorems 4.7 and 4.9 of this paper", in the numbering
of that version; since version 44 it reads "Lean proofs for this paper".

In version 42 the author wrote of Theorems 5.4, 5.5 and 5.6 that "they seem to
be saying more or less the same thing?", and accepted one sentence of contrast
before 5.5 and one before 5.6 ("Add them"). Before 5.5: "When such a ring is
complete, we can describe the kernel of the surjection in Theorem 5.4:".
Before 5.6, the paragraph on Noether normalization ends "The local analogue
puts a power series ring inside $R$, whereas Theorem 5.4 maps one onto $R$".
The paper's last paragraph shows both descriptions on the two running
examples: $\ps K{X,Y}/(Y^2-X^3)$ is free on $1,Y$ over $\ps KX$ (3.3), and
$\ps\Zp X/(X^2-p)$ is free on $1,X$ over $\Zp$ (4.11). It comes after the
remark that only the choice $x_1=p$ uses that $R$ is a domain, so that the
paper ends on its examples.

In the same version the author asked for a last pass: "go over the paper one
more time in detail. Look at my notes and feedback from the last 42 revisions
so you can understand my general writing style. Try to get a clean, final
version that flows well". Two independent readings, one of the mathematics and
one of the flow, found no mathematical error of substance; the second found
Section 4 the hardest to follow. What changed:

- Corrections. The reference in the introduction (above). Example 1.3 no
  longer says "in any set of variables", which made "not formally unramified"
  false for no variables: the index set is implicit, as the author asked in
  version 38. The uniqueness of the coefficient ring for perfect $K$ cites
  4.7, not 4.10. The remark after 1.11 cites "the proofs of" 1.5 and 1.8,
  whose statements say nothing of formal unramifiedness, and says "a complete
  local ring with residue field $K$" for "a complete $R$".
- No word before its definition, and no preview. The paragraph after 3.2 no
  longer says that the kernel is zero exactly when $R$ is regular. Example
  4.11 opens with "an example in which $p\in\fm^2$", not "a ramified
  example". The remark after 4.6 no longer names what it gives "the existence
  in Theorem 4.7"; it answers the question asked before 4.6 ("This answers
  the question: ..."), and the sketch of 4.7 then says why the square
  commutes.
- Section 4. A sentence after 4.4 says why $K$ must be replaced when
  $p\ne0$ in $R$ ("just as $\Zp$ replaces $\Fp$"). The sentence before 4.2
  says which elements get canonical lifts: those with $p^n$-th roots for all
  $n$. The sketch of 4.7 says why 4.2 applies in $B/(I^m+pB)$: there $p=0$
  and $I^m=0$. "Perfect" for rings is in italics, as a defined word. The
  proof of 4.4 and Example 4.9 no longer cite a paragraph by its position.
- Wording. "There exist a section ... and a surjective ring homomorphism" in
  3.1 and 3.2, and 3.2 ends "such that $\varphi|_K=s$ and the
  $\varphi(X_i)$ generate $\fm$". Definition 5.1 puts "maps onto $K$ under
  the residue map" first. The sketch of 5.6 takes $x_1=p$ in a sentence of
  its own. The statement of 5.5 ends "with $g\ne0$ and $C$ as in Theorem
  5.4".

Every page starts where it did in version 41. The statement of 3.2 still ends
page 5, with its one-line proof on page 6.

In version 43 the author asked for a final pass for style and named three
habits of the text to drop.

- Asides: "Please try to remove the random asides like "a prime or zero"".
  A fact added in passing, in apposition, is now a sentence of its own or is
  gone.
- Questions: "too often using questions like "Is C unique?" "What do
  coefficient rings look like?" This is okay framing, but try to make this
  less formulaic". One direct question remains, at the opening of Section 1.
  The others are statements: "In order to apply Theorem 1.2, we must know
  which field extensions are formally smooth", "Coefficient rings come in
  three kinds", "The ring $C$ is determined by $K$ up to isomorphism".
- Short sentences that end in a colon to announce the next one, such as "Only
  the choice $x_1=p$ uses that $R$ is a domain:" and "Our examples show both
  descriptions:". A colon now introduces only a display or a statement, as in
  the author's own sentences.

Of "We prove neither fact", in the sketch of 5.3, the author wrote: "Please
explain why you don't prove the facts and what it might require". The sketch
now says that both proofs need tools that the paper has not developed: the
ring $C$ is built by a transfinite recursion, adjoining lifts of the elements
of $K$ to $\Zp$ one at a time, and then completing; and the smoothness of
$C/p^nC$ is an induction on $n$ that starts from 1.8 and uses a criterion for
formal smoothness in terms of differentials. In the same way the text after
4.6 says that the additivity of $\theta$ requires the universal polynomials
of Witt's construction.

The author asked why Section 4 recalls the definition of "perfect" again.
Section 1 recalls perfect fields, and Section 4 needs perfect rings, which
version 42 defined without saying that the notion was being extended. The
text now says "Generalizing perfect fields, we call an $\Fp$-algebra $A$
perfect if ...".

Long statements are broken up, as the author asked ("break up some of the
longer proposition statements like 4.2, 4.6 ... or 5.4 by breaking it into
bullet point cases"). The `parts` environment of `main.tex` sets the parts of
a statement as a compact list on which the page does not break: (a), (b), (c)
in 4.2 and 4.6, and two bullets for the two cases of 5.4. No step was added
or removed and no target changed. The step `4.6-s01-tilt` moved to the
paragraph before 4.6, and `5.4-s03-quotient` is now the first sentence of
5.4, so the steps of 5.4 changed order in `proofsteps.json`. A step cannot
start before a list and end inside it. The sentence that the parts share is
therefore a step of its own in 5.4, and carries no link in 4.2 and 4.6, where
it only fixes notation.

Theorem 4.5 is named "Functoriality of $W$": "Call 4.5 the "functoriality of
W" and do your best to emphasize a categorical perspective". The outline of
Section 4 above says where the functor, the tilt and the adjunction are
stated.

Two sentences that the author found unclear or awkward were rewritten. Before
5.6, "The local analogue puts a power series ring inside $R$, whereas Theorem
5.4 maps one onto $R$" is now "The same holds for complete Noetherian local
domains, with power series in place of polynomials. Thus such a ring is a
quotient of one power series ring (Theorem 5.4) and a finitely generated
module over another." In the introduction, "as do $\Zp$ and $\Z/p^n\Z$ with
$n\ge2$" is now a sentence of its own: "For example, $\Zp$ and $\Z/p^n\Z$
with $n\ge2$ have mixed characteristic."

To stay within ten pages, version 43 cut the remark after 4.1 that relates it
to 1.6, the remark after 4.10 that $s$ factors through $K$ when $p=0$ in $R$,
the remark after 5.4 on the kernel for $\Z/p^2\Z$, the remark after the
sketch of 5.6 on $\ps\Zp X/(pX)$, and, in the opening of Section 4, the
examples of mixed characteristic and the parenthesis "(some authors also
require characteristic zero)". The uniqueness of the coefficient ring for
perfect $K$ is one clause, which still cites 4.7. Pages 1 to 5 are exactly
full: one more line anywhere in the introduction or in Sections 1 to 3 moves
a statement to the next page, and the paper then has eleven pages. Build
after every change of wording there.

In version 44 the author asked for three changes. Of the opening of Section 1:
"please explain the Newton's method stuff more clearly. Also just write I^2=0
instead of saying "square zero"". The opening now takes a root $b$ of $P$
modulo $I$, expands $P(b+h)=P(b)+P'(b)h$ for $h\in I$, and names the step
from $b$ to $b-P(b)/P'(b)$. The text and the titles of the steps write
$I^2=0$ (1.2, 1.4, 5.3). Of the uniqueness of $C$ after the sketch of 5.3,
which read "which is injective, and surjective because $C'=s(C)+pC'$ and $C$
is complete": "this needs to be explained more clearly. Injective why?
Surjective why?" The paragraph now gives both reasons: $\ker s$ is $0$ or
$(p^n)$, and $p^n\ne0$ in $C'$; and by 2.1 with $A=C$ and $I=(p)$, every
element of $C'$ is a sum $\sum_is(a_i)p^i$, which is $s(\sum_ia_ip^i)$. Of
the sentence after the sketch of 4.7 that $W$ is left adjoint to tilting:
"please write this as a corollary of Theorem 4.7". It is Corollary 4.8. The
repository of examples proves it (`WittAdjunction.lean`, tag v5) as the
bijection, its naturality in $S$ and in $B$, and its counit; the two
categories are not bundled, and the note of the step says so. The items after
it moved: the 4.8, 4.9 and 4.10 of version 43 are 4.9, 4.10 and 4.11, and this
guide uses the new numbers throughout.

The corollary and the longer paragraph cost about nine lines on pages 8 and 9.
To stay within ten pages, version 44 shortened the following, without dropping
a result or an example. In the introduction, the overview of the sections has
three lines, which pays for the longer opening of Section 1 on page 1. The
opening of Section 5 lost the sentence that Witt vectors exist for every field
but have residue ring $K$ only for a perfect $K$. In the remark after 5.1 the
first case ends "and $V$ is a coefficient field", and the last "as for
$V=R=\Z/p^2\Z$". The sketch of 5.3 ends "so $s(C)\cong C/\ker s$ is a
coefficient ring of $R$". The second case of 5.4 no longer says "$p>0$" or "of
$R$". The proof of 5.4 ends "Then $C\to R/\fm$ is surjective, so Theorem 2.1
with $A=C$ and $I=\fm$ applies". The bibliography entry of the repository of
examples is "Lean proofs for this paper". Pages 8 to 10 now have about half a
line free each, and the statement of 5.4 is the last thing on page 9: one more
line before it moves it to page 10, and the paper then has eleven pages.

Each file in `informal/sections/` starts with `% !TEX root = ../main.tex`, so that
TeXShop and VS Code typeset the whole paper from a section file. It was added in
version 31 for editing offline; keep it.

A long proof is split into lemmas where the Lean proof is. The lemmas of
Section 1 are the declarations that TauCeti's proof of 1.8 calls:

| Result | Lean declaration |
| --- | --- |
| 1.5, separably generated extensions | Mathlib's `Algebra.FormallySmooth.of_algebraicIndependent_of_isSeparable` |
| 1.6, lifting $p$-th powers | TauCeti's `Ideal.Quotient.powLift` |
| 1.7, adjoining a $p$-th root | TauCeti's private `PartialLift.exists_le_of_pow_mem` |
| 1.8, extensions of perfect fields | TauCeti's `formallySmooth_of_perfectField`; in characteristic $p$, the private `exists_comp_eq_of_charP` |

The lift $\psi$ on $L^p$ (`powFieldLift`) stays inside the proof of 1.7. It
could be a fourth lemma, at the cost of about four lines.

1. Open with one step of Newton's method along an ideal $I$ with $I^2=0$,
   written out: a root $b$ of $P$ modulo $I$, the expansion
   $P(b+h)=P(b)+P'(b)h$ for $h\in I$, and the step from $b$ to
   $b-P(b)/P'(b)$. Then ask when homomorphisms lift along such ideals. The
   text writes $I^2=0$ and never "square zero"; the author asked for both in
   version 44. Define formal smoothness
   and formal unramifiedness in one numbered definition (1.1), as above, and
   follow it with the author's reformulation and the lifting diagram. The
   diagram shows what a lift is, so the text does not define the word in a
   sentence of its own. Then comes the author's sentence of version 39,
   "This definition is immediately motivated by the following theorem:", and
   1.2, which lifts the residue field of a complete local ring along one
   ideal $I=\fm^n/\fm^{n+1}$ at a time, with $I^2=0$. Between its statement and
   its proof, a paragraph fixes the notation $(R,\fm,K)$ of the cited notes
   for a local ring, its maximal ideal and its residue field, calls $R\to K$
   the residue map, and says that the coefficient fields are exactly the
   images of sections of it, the form that the proofs use. There is no
   numbered definition of a coefficient field since version 39: the
   introduction defines it, in the author's outline. State 1.2 and 1.10 for
   coefficient fields: "$R$ has a coefficient field", not "the residue map
   has a section". The author asked for this wording in version 17.
   Polynomial algebras (1.3), formally smooth but not formally unramified,
   and $R[X]/(X^2)$ (1.4), not formally smooth, are the examples; in 1.4,
   say why the image of the class of $X$ must square to zero. Then a sentence
   that to apply 1.2 we must know which field extensions are formally
   smooth, the three lemmas
   above (1.5 with a sketch of Newton's method, 1.6, 1.7), each placed
   before its use, and the theorem that every extension of a perfect field
   is formally smooth (1.8): by 1.5 in characteristic zero, and in
   characteristic $p$ by the lift on $L^p$ and Zorn's lemma. Example 1.9
   runs that proof. The question of the introduction comes back before
   1.10, which obtains a coefficient field from the prime field or from a
   subfield of characteristic zero. Examples: two coefficient fields
   (1.11); a ring that is not complete and has no coefficient field (1.12);
   a coefficient field of its completion, written down (1.13); a subfield
   that no coefficient field contains (1.14). Examples 1.12 and 1.13 were
   one example until version 19, when the author asked for it to be split
   in two. Do not merge them. Each example makes one point. Example 1.11
   also identifies its two sections, modulo $x^2$, with the lifts of 1.9,
   and the remark after it says that a complete local ring with residue
   field $K$ has at most one coefficient field when $K$ is algebraic over
   $\Q$ or perfect of characteristic $p$.
2. Open with the author's paragraph of version 39: a local ring $(R,\fm)$
   with $\fm=(x_1,\dots,x_n)$ and a subring $A$ that maps onto $R/\fm$ (a
   coefficient field, for one); the map $\pol A\to R$ with $X_i\mapsto x_i$;
   its extension to power series when $R$ is complete; the structure
   theorem when that extension is surjective; then "In fact, we can prove a
   stronger statement, for any ring that is complete for a finitely
   generated ideal:" and 2.1. Evaluate power series at generators of an
   ideal, and prove surjectivity by successive approximation, one degree at
   a time. The proof calls $d=(d_1,\dots,d_n)$ a multi-index where it first
   appears and does not explain the notation further: the author asked to
   "cut the explanation of multiindices". The proof uses congruences modulo
   the powers of $I$ and no topology. Example: the approximation carried
   out by hand.
3. The title is "The structure theorem for rings containing a field"; until
   version 22 it was "The Cohen structure theorem", the name of 6.4.
   Open with what Sections 1 and 2 contribute. Combine the two
   constructions (3.1, 3.2). After 3.2, say that the rings it covers are the
   Noetherian ones, give $n$ by Nakayama's lemma, and deduce
   $\ker\varphi\subseteq(X_1,\dots,X_n)^2$.
   Examples: the cusp (3.3), and the completion of the ring of 1.12, which is
   $\ps{\mathbb C}X$ (3.4).
4. Open with the reason that a local ring contains a field exactly when it
   has the characteristic of its residue field: a few sentences after the
   cited notes, in the running text, not a numbered result. The argument does
   not use the Noetherian hypothesis of the notes. Then mixed characteristic
   with a perfect residue field: Teichmüller
   representatives, the ring of Witt vectors by its properties, tilting and
   Fontaine's map, the universal property, and the structure theorem. TauCeti
   has none of this; the results that Mathlib states are linked to Mathlib.
   Tilting (4.6) and the sketch of 4.7 are the least elementary part of the
   paper, and they say why $W(K)$ maps to $R$. After version 20 the author
   was asked whether to cut them to a bare statement of 4.7, and answered
   "Keep it". Do not cut them, and do not ask again. The section ends with
   Example 4.11, the ring $\Zp[\sqrt p]$, in which $p\in\fm^2$ (the text
   does not say "ramified", a word it never defines), whose relation $X^2-p$
   is the $g$ of 5.5. The opening ends with "Fix a prime $p$". Since version
   43 the paragraph after 4.1 defines a perfect $\Fp$-algebra ("Generalizing
   perfect fields, we call an $\Fp$-algebra $A$ perfect if ...") and the
   perfection $A^{\mathrm{perf}}$ of an $\Fp$-algebra, so that 4.2 takes
   $c\in(B/I)^{\mathrm{perf}}$ and the tilt is
   $B^\flat=(B/pB)^{\mathrm{perf}}$. Theorem 4.5 is named "Functoriality of
   $W$" and states that $W$ is a functor. The paragraph before 4.6 says that
   functoriality only gives maps between rings of Witt vectors, and defines
   the tilt there, outside the statement of 4.6. Corollary 4.8, after the
   sketch of 4.7, states that $h\mapsto\theta\circ W(h)$ is a bijection
   $\Hom(S,B^\flat)\to\Hom(W(S),B)$, natural in $S$ and $B$, so that $W$ is
   left adjoint to tilting, with counit $\theta$. Until version 43 this was
   a sentence of the running text; the author asked for the corollary in
   version 44. Its proof has three sentences: the reduction modulo $p$
   determines $h$ (4.6), every $g$ is the lift of its reduction (the
   uniqueness in 4.7), and naturality in $B$ follows from the same
   uniqueness. The remark that 4.7 determines $W(S)$ up to isomorphism comes
   after it, since Example 4.9 uses it.
5. Coefficient rings and the structure theorem for all complete local rings,
   in the language of Hochster's notes: the definition of a coefficient ring
   of $R$ with its three cases and their examples (5.1, and the remark after
   it); a ring of mixed characteristic with two coefficient rings (5.2);
   existence (5.3);
   uniqueness of the ring $C$, and of the coefficient ring when $K$ is perfect,
   in the running text; the structure theorem (5.4), proved from 3.1, 5.3 and
   2.1; complete regular local rings (5.5), with a sketch of its argument and,
   after the sketch, the case $p\notin\fm^2$ and the corollary that every
   complete Noetherian local ring is a quotient of a complete regular one;
   and finiteness over a power series ring (5.6), with a sketch: a system of
   parameters, with $x_1=p$ when $R$ contains no field, the approximation of
   2.1 with module generators, and injectivity by dimension. The paper closes
   with its two running examples, the cusp of 3.3 and the ring of 4.11, each
   free over a power series subring. The section opens with
   one sentence, that residue fields that are not perfect remain; until
   version 43 it also said that Witt vectors exist for every field but have
   residue ring $K$ only for perfect $K$, which was cut for space. The analogy of 5.6 with Noether
   normalization is the paragraph before it, which ends with the contrast
   with 5.4; the geometric meaning of 5.5 was
   cut in version 26. The
   uniqueness of the coefficient ring for perfect $K$ goes through 4.7, which
   holds for every complete local ring; 4.10 needs generators of $\fm$.
   Each sentence of the statements of 5.4 and 5.5 is a linked
   step, so that the whole statement is boxed in the viewer. Since version 43
   the first sentence of 5.4 states the theorem, and two bullets give its two
   cases. The sketch of 5.3 is the proof in the Stacks
   project: a complete discrete valuation ring $C$ with maximal ideal $(p)$
   and residue field $K$ exists, $C/p^nC$ is formally smooth over
   $\Z/p^n\Z$, and the successive lifting of 1.2 gives a homomorphism
   $C\to R$ whose image is a coefficient ring. The first two facts are cited
   and not proved, and the sketch says what each proof needs. The text does
   not use the term "Cohen ring", the name of the Stacks project for the
   rings $C$: it says "complete discrete valuation ring with maximal ideal
   $(p)$". The cards explain Lean's `IsCohenRing`.

TauCeti and Mathlib have almost none of Section 5. Its statements are linked to
the formalization of the Stacks project by Axiom Math, at a pinned commit: to
Tag 0326 for 5.1, Tag 032A for 5.3 and 5.4, Tags 0328 and 0329 in the sketch
of 5.3, Tag 0C0S for the first sentence of 5.5, and Tag 032D for 6.6. The steps
of the sketch of 5.3 and of the proof of 5.4 are linked to the proof of Tag
032A in that library. Two sentences are linked elsewhere:

- The first case of 5.4, on a ring that contains a field, is Theorem 3.1,
  and it is linked to TauCeti's theorem.
- The second sentence of 5.5, on a regular ring that contains no field, is
  linked to `Stacks.SerreIntersection.exists_surjective_mvPowerSeries_ker_eq_span`,
  in the file of that library that proves Serre's inequality on the dimensions
  of intersections. The theorem carries no Stacks tag. It gives the quotient
  by one nonzero power series $g$; the sketch after 5.5 gives the form of
  $g$, and the paragraph after the sketch the case $p\notin\fm^2$, after
  Hochster's notes, without a link.

All the linked files of that library are in `StacksFrontier`, the part which
was written by AI agents and which people have not yet reviewed. Lean has
checked the proofs. Neither the text nor the README says this: the author had
that sentence cut from the opening in version 14 and then from the README.
Do not put it back.

TauCeti exports no statement for the results of Sections 4 and 5, for the
numbered definitions (1.1 and 5.1), for the examples, or for Lemmas 1.5 and
1.7, so they are not in `items.json`. A result that Mathlib proves (1.5 and
results of Section 4) uses the `mathlibresult` environment, and each of its
linked steps points into Mathlib. A statement of Section 5 that the
formalization of the Stacks project states under its tag (5.1, 5.3 to 5.6)
uses the `stacksresult` environment. Each of its linked steps points into
that library, or into TauCeti for a part that TauCeti proves, and at least one
points into that library. Every example uses the `examplesresult`
environment: each of its sentences is a linked step, which points into the
repository of Lean proofs of the examples (`Deicyde/cohen-examples`), or into
Mathlib or TauCeti for a statement or a proof that library gives (the first
sentence of 1.3, the second of 4.9, and the sentence of 2.2 about the proof of
2.1). A part label such as "(a)" stays outside the steps. At least one step of
each example points into that repository. A lemma that TauCeti proves
in a private declaration (1.7) uses the `libraryresult` environment: its
statement is its first linked step, and that step points into TauCeti. A
definition or a result that no linked library states (1.1, 4.4) uses the
`textresult` environment and has no linked step. Theorem 4.7, Corollary 4.8
and Theorem 4.10, which no library states either, are proved in the repository
of examples and use the `examplesresult` environment: every sentence of their
statements and of their proofs except "First, uniqueness. Let $g$ be such a homomorphism." and "In
general, fix $m$." is a linked step. No two
numbered results have the same title. A title is a label for the source and
the viewer; whether the PDF prints it is a separate choice (see "Names of
results and proofs"). All five kinds are listed under `results` in
`proofsteps.json`, with `"links": "mathlib"`, `"links": "stacks"`,
`"links": "examples"`, `"links": "library"` or `"links": "none"`.

`main.tex` keeps the statement of a numbered result on one page. Examples are
longer and may break across pages.

The paper opens with an unnumbered Introduction, with no diagram. Its first
paragraph lists standard examples of complete local rings ($\Zp$; Artinian
local rings such as $\Z/p^n\Z$ and $k[x]/(x^n)$; no plain power series ring),
says how each looks like a ring of power series, notes that in $k[x]/(x^n)$ the
coefficients lie in a subfield that maps isomorphically onto the residue field,
defines a coefficient field (a field that $R$
"likewise" contains) with the display
$k\hookrightarrow R\twoheadrightarrow R/\fm=K$, splits the short exact sequence
to get $R=k\oplus\fm$, gets the surjection from \itemref{2.1} when $\fm$ is
finitely generated, and ends with an unnumbered Lemma (`introlemma`, in the
style `fcplain` of the numbered statements) for a complete local ring with
finitely generated maximal ideal. The second
asks when $R$ has a coefficient field (always when it contains a field $k$, 1.10,
though it may be distinct from $k$, 1.13; in particular, \emph{always} when $K$ has characteristic zero, since $R$ then
contains $\Q$, Section 4), and says what takes the place of $k$ when $R$
contains no field. Until version 34 the paragraph ended with the statement of
the theorem in one clause, "Cohen's structure theorem [1] says that a complete
Noetherian local ring $R$ is a quotient of a ring of formal power series over a
field or a discrete valuation ring", and with "We prove the theorem; when $R$
contains no field, the proof cites two facts about discrete valuation rings".
In version 35 the author cut both ("we can cut this"). The citation of Cohen's
paper moved to "the simplest form of Cohen's structure theorem [1]", its only
place in the text. Do not restore the two sentences. The third paragraph is the author's own two
sentences on the viewer, which replaced one they called slop: the PDF is meant
to be read with the Literature Links viewer, which shows the Lean
formalizations of its statements and proofs, and the paper follows the code in
TauCeti for rings that contain a field, the formalization of the Stacks
project for the general case, and its own repository for the examples. It
does not say "each statement", since 1.1 and 4.4 have no Lean statement. It
does not mention that the repository of examples also proves 4.7, 4.8 and
4.10; the bibliography entry, "Lean proofs for this paper", covers them. The fourth paragraph is the organization, like a table of contents:
one clause for what each section does, with no examples and no numbers of
results. Do not present the paper as an account of the equal characteristic
case only.
Introduce each letter where it is needed, without a section that only
collects notation.

### Names of results and proofs

The heading of a result or of a proof carries a name in parentheses only
where the name helps the reader: where it is the name by which the result is
known, or where it says what the first sentence does not. Seven results have
one: Theorems 3.2, 4.5, 4.7, 4.10 and 5.4, and Examples 1.12 and 3.3. No proof
has one. Theorem 4.5 is "Functoriality of $W$" at the author's request, in
version 43. Do not name a result whose statement says the same thing. Since version
21 the general theorem, 5.4, is "The Cohen structure theorem", and 3.2 is
"The Cohen structure theorem for rings containing a field".

A proof is headed "Proof." and a sketched proof "Sketch.", not "Sketch of
proof.": the author's wording, version 17.

Every result still has a title in the source, and so does every proof: it is
the label the viewer shows. The PDF prints it only where `\named` comes right
before the environment, as in
`\named\begin{theorem}[id=3.2]{The Cohen structure theorem for rings containing a field}`.

For the results of `items.json`, `check_items.py` looks for each word of the
title, of four letters or more, in the item's box on the page. A title that
the PDF does not print must therefore use words of the statement: "Every
extension of a perfect field is formally smooth", not "Extensions of perfect
fields". The titles of the other results, in `proofsteps.json`, are not
checked in this way.

## Diagrams

The proof is told with diagrams, one for each idea that a reader should
remember. A diagram replaces prose: when one is added, cut the sentences that
it makes unnecessary, and keep the paper within ten pages.

| Where | Diagram |
| --- | --- |
| After Definition 1.1 | The lifting triangle |
| Proof of 1.8 | The square that defines $\psi$ on $L^p$; it is the linked display step, numbered (1) |
| Proof of 1.2 | One inductive step: the triangle of 1.1 with $K$, $R/\fm^{n+1}$ and $R/\fm^n$, and the dashed lift $s_{n+1}$ of $s_n$ |
| Proof of 3.1 | $K\hookrightarrow\pow K\twoheadrightarrow R\to K$ with the section $s$ and the surjection $\varphi$: the two parts of the proof are its two arrows into $R$ |
| Theorem 4.7 | The square that states the universal property of $W(S)$ |
| Sketch of 5.3 | The same step with $C/p^nC$ in place of $K$, which makes it a square |

Draw a diagram with TikZ inside the `diagram` environment of `notation.sty`,
with the options `>=stealth` and plain nodes. A dashed arrow is one whose
existence the sentence asserts; a hooked arrow is an inclusion and a
two-headed arrow a surjection. Label an arrow with `\scriptstyle`. The remark
after 5.4 draws no diagram.
The environment keeps a diagram on the page of the line that leads to it, and
inside a statement it also keeps the lines after it there. The introduction has no
diagram: the author had it moved into the text.

Draw one step, not the whole construction. Versions 13 to 16 drew the tower
$R\to\dots\to R/\fm^2\to R/\fm$ with all the lifts in the proof of 1.2; the
author found it "more confusing than helpful" and asked for a single
inductive step.

## Notation

Keep shared notation in [notation.sty](notation.sty).

| Macro | Meaning |
| --- | --- |
| `\N`, `\Z`, `\Q` | Natural numbers, integers, rational numbers |
| `\Fp`, `\Zp` | The field with $p$ elements, the ring of $p$-adic integers |
| `\Hom` | In 1.1, `\Hom_R` is the set of $R$-algebra homomorphisms, and the text says so |
| `\fm` | Maximal ideal of $R$ |
| `\id` | Identity homomorphism |
| `\invlim` | Inverse limit |
| `\pol A`, `\pow A` | Polynomials and power series in $X_1,\dots,X_n$ over $A$ |
| `\ps Kt` | Power series in the given variables over $K$ |

| Letter | Meaning |
| --- | --- |
| $R$ | In 1.1, 1.3 and 1.4, the base ring; in 1.2 and from 1.10 on, the local ring of $(R,\fm,K)$ |
| $k$ | The ground field, always a field: perfect in 1.8 and 1.9; in 1.2 and 1.10, a field contained in $R$ |
| $A$ | In 1.1, 1.3 and 1.4, an $R$-algebra; in Section 2, the ring of coefficients |
| $B$, $I$ | The ring and the ideal in a lifting problem; in Section 4, a ring complete for $I$ |
| $f$, $g$ | A homomorphism to $B/I$ and a lift of it |
| $L/k$ | Field extension, with $k$ perfect in 1.8 |
| $\Phi$ | The homomorphism $b+I\mapsto b^p$ of 1.6 |
| $L^p$, $\psi$ | The subfield of $p$-th powers of $L$, and the lift on it |
| $J$ | Until version 38, the index set of the variables of 1.3, which the author asked to leave implicit |
| $S$, $E$ | In 1.5, an algebraically independent subset of $L$ and the field $k(S)$; in 1.8, $S$ is a transcendence basis; in Section 4, $S$ is a perfect ring in which $p=0$ |
| $\varepsilon$, $c$ | In 1.9, the class with $\varepsilon^2=0$ in $L[\varepsilon]$ and the coefficient in the lift $h\mapsto h+ch'\varepsilon$; 1.11 sets $\varepsilon=x$ |
| $\alpha$, $P$, $b$ | In 1.5, an element of $L$, its minimal polynomial over $E$, and a lift of $f(\alpha)$ |
| $(M,g)$ | In 1.7, a subfield of $L$ and a homomorphism on it; in 1.8, a partial lift |
| $(R,\fm,K)$ | Local ring, its maximal ideal, the residue field $K=R/\fm$. The quotient map $R\to K$ is "the residue map" and has no letter |
| $K$ | The residue field only; in 2.2(b) and 3.3, a field that is the residue field of the ring built from it |
| $u$, $\iota$ | In 1.13 and 3.4, the element $x^2+1$ and the square root of $-1$ in $\widehat R$ |
| $s_c$, $a$, $y$ | In the remark after 1.11, the section built from $c\in K$, an element of $K$ that is transcendental or not a $p$-th power, and an element of $\fm\setminus\fm^2$ |
| $s$ | Section of the residue map; in 2.1, the map $A\to R$; in 4.10, the map $W(K)\to R$; in Section 5, the map $C\to R$ |
| $\varphi$ | Evaluation homomorphism on power series |
| $\eta$, $F_m$ | In 2.1 and 2.2(b), evaluation of polynomials (until version 22 the letter was $\varepsilon$, which clashed with 1.9), and the sum of the terms of degree less than $m$ of a power series $F$ |
| $I$ | In 2.1, the ideal generated by the $x_i$. The ideal generated by the variables has no letter; the reading notes call it "the ideal of the variables" |
| $d$, $\lvert d\rvert$ | An exponent in $\N^n$ and its degree $d_1+\dots+d_n$ |
| $c=(c_n)$, $c^\sharp$ | In Section 4, a sequence with $c_{n+1}^p=c_n$ and its limit of $p$-power lifts. Until version 21 the letter was $x$, which clashed with the generators $x_1,\dots,x_n$ of $\fm$ in 4.10 |
| $[a]$ | Teichmüller representative |
| $A^{\mathrm{perf}}$ | Perfection of an $\Fp$-algebra $A$: the ring of sequences $c$ in $A$ with $c_{n+1}^p=c_n$ |
| $W(S)$ | Ring of Witt vectors of a perfect $\Fp$-algebra $S$; $W(K)$ when the residue field is perfect |
| $B^\flat$, $\theta$, $f^\flat$ | Tilt $(B/pB)^{\mathrm{perf}}$, Fontaine's map, and the map to the tilt induced by $f$ |
| $p$ | A prime; in Section 5, the characteristic of $K$, a prime or zero |
| $V$ | A coefficient ring of $R$ |
| $C$, $\sigma$ | A complete discrete valuation ring with maximal ideal $(p)$ and residue field $K$; in 5.2, the homomorphism $C\to\ps CX$ with $t\mapsto t+X$ |
| $d$, $g$ | In 5.5, the dimension of $R$ and a power series; in its sketch, $a_i$ and $t_i$ are the coefficients of $p$ and their lifts; in the sketch of 5.6, $d=\dim R$ again, $x_1,\dots,x_d$ is a system of parameters and $A$ the image of the power series ring |

The reading notes in `informal/proofsteps.json` use these letters too. The
`math` column of a notation row is always in the letters of the text, and so
is a conclusion written in the text's notation, such as one with $c^\sharp$.
A conclusion may instead use Lean's own names, as in 4.1 ($x$, $y$, $m$),
because its notation rows translate them. When a letter of the text changes,
change the notes in the same commit. Version 22 renamed $x$ to $c$ in Section
4 and $S$ to $J$ in 1.3 in the text only, and the notes of nine steps kept
the old letters until a later fix (it also gave 4.5's expansion the $w$ of
the text).

Write a kernel with $\ker$, not in words:
$\fm^n/\fm^{n+1}=\ker(R/\fm^{n+1}\longrightarrow R/\fm^n)$ and
$\ker\varphi=(X^2-p)$, not "the kernel $\fm^n/\fm^{n+1}$ of" and "has kernel".
The author asked for this in version 17. To use $\ker$ on a map, give the
map a letter.

A map $s:C\longrightarrow R$, an inclusion $K\subseteq\pow K$ and a
$\ker(\dots)$ must not break across two lines. TeX breaks such a formula
after its colon, arrow or relation when it falls at the end of a line. Where
a draft shows that, put the formula in braces, as in
`${s:C\longrightarrow R}$`, and reword the sentence if a line then becomes
too wide.

## Hypotheses and specialization

`\hypCompleteLocal` prints “$(R,\fm,K)$ is a complete local ring containing a
field”. It stands for Lean's field $k$ with an algebra structure on $R$.

- A statement about a local ring begins "Let $(R,\fm,K)$ be a complete local
  ring", which names the maximal ideal and the residue field in the statement
  itself (1.2, 4.4, 4.10, 5.3 to 5.5), or, in the TauCeti statements 1.10, 3.1
  and 3.2, "Suppose that `\hypCompleteLocal`". Until version 21 a block of
  standing assumptions before 3.1 carried this hypothesis; version 22 put it
  into 3.1 and 3.2, so that the named theorem 3.2 states all its
  hypotheses. The residue map is called by that
  name and is not given a letter. Statement 1.2 also says that $K$ is a
  $k$-algebra through the residue map; this is the structure that Lean gives
  the residue field of a $k$-algebra.
- The letters do not change their meaning within a section, and two of them
  have one meaning throughout: $K$ is a residue field and $k$ is a ground
  field. TauCeti states 1.2 for any commutative ring of scalars over which
  $R$ is an algebra; the text states it for a field $k$ contained in $R$,
  which is the only case it uses, so that $k$ is never a ring that is not a
  field.
- Theorems 1.2 and 1.10 are stated for coefficient fields, and TauCeti's
  theorems for sections of the residue map. The paragraph after 1.2 translates: a
  coefficient field is the image of a section, and a section is a
  $k$-algebra homomorphism exactly when its image contains $k$. The proof of
  1.2 says each direction in one sentence. Theorems 3.1 and 3.2 still name
  the section $s$, because they need the map: $\varphi$ restricts to it.
- A complete local ring is complete for its maximal ideal, with no Noetherian
  assumption. The text no longer says this in words; each statement names
  the further hypotheses it needs. Completeness includes $\bigcap_n\fm^n=0$: the proof of 1.2 uses
  both $R=\varprojlim R/\fm^n$ and $\bigcap_n\fm^n=0$, and Mathlib's
  `IsAdicComplete` provides both. Theorems 5.5 and 5.6 assume that $R$ is
  Noetherian, and say so.
- Theorem 3.2 assumes only that $\fm$ is finitely generated. The remark after
  its proof says that these rings are exactly the Noetherian ones.
- The coefficient field of 1.10 need not contain the field that $R$ is given
  with: in characteristic $p$ TauCeti lifts over the prime field, so its
  section is only a ring homomorphism, and Section 3 says only that.
  Example 1.14 shows that this is necessary.
- TauCeti indexes the variables by any finite type. The text uses $1,\dots,n$,
  with $n\ge0$.
- In 1.5, the step of Newton's method is exact, and the sketch shows why:
  $P(b+h)=P(b)+P'(b)h$ for $h\in I$, by the binomial theorem, because
  $h^2=0$. Mathlib uses this identity for the root and for its uniqueness.
- In 1.5, the lifts over $E$ are $E$-algebra homomorphisms. Uniqueness fails
  for lifts that are only $k$-linear.
- In 1.7, Lean's statement is about an intermediate field of an extension
  $L/k$ and $k$-algebra homomorphisms. The text leaves $k$ out: a ring
  homomorphism that extends a $k$-linear one is $k$-linear.
- The mixed characteristic case is not in TauCeti at this commit. The
  introduction says that the paper follows TauCeti's code for rings that contain
  a field and the formalization of the Stacks project for the general case.
  Section 4 links to Mathlib, and Section 5 to the formalization of the
  Stacks project.
- In Section 5, $p$ is the characteristic of $K$, a prime or zero, so that
  the definition of a coefficient ring covers coefficient fields. Hochster's
  notes also call a ring a coefficient ring when it is a field or a complete
  local ring with maximal ideal generated by $p$; the text uses the term only
  for a subring of $R$, as the Stacks project does.
- In Section 4 a perfect $\Fp$-algebra is a ring in which $p=0$ and whose
  Frobenius map is bijective. Until version 42 the text said "perfect ring in
  which $p=0$". Mathlib's lemmas on Witt vectors and on the tilt assume this,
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

- In 1.2, Mathlib's lemmas on lifting and on uniqueness are stated for
  nilpotent ideals, and Mathlib derives them from the case $I^2=0$ by
  induction on the ideal. The text needs only that case.
- In 1.5, Mathlib chooses $u$ lifting $-1/f(P'(\alpha))$ and takes the root
  $b+uP(b)$. The text writes the same element as $b-P(b)/P'(b)$.
- In 1.3, Mathlib proves that a polynomial algebra is formally smooth from its
  own definition: the algebra presents itself with kernel zero, so the first
  homology of its cotangent complex vanishes. The text lifts the variables.
- TauCeti defines $L^{p^n}$ for every $n$ and uses $n=1$.
- In 1.7, TauCeti takes the irreducibility of $X^p-a^p$ over $M$ from Mathlib's
  theorem on $X^p-c$ for $c$ without a $p$-th root, which holds in every
  characteristic. The text finds the minimal polynomial directly, which is
  possible in characteristic $p$.
- In 2.1, Lean evaluates power series by topology: $R$ has the $I$-adic
  topology, $A$ the discrete one, and evaluation of polynomials extends by
  uniform continuity. The text says the same with congruences modulo $I^m$.
- Mathlib states successive approximation for modules over the power series
  ring, with arbitrary approximations, so it needs that ring to be complete
  for the ideal of its variables. In the text the approximations are the
  sums $F_m$ of one power series, and their limit is that series.
- In 4.2, Mathlib's sequence of $p$-power lifts starts with the term $1$, and
  its sequences $x$ are the elements of the perfection of $B/I$.
- In 4.5, Mathlib's Teichmüller representative of $a$ is the Witt vector
  $(a,0,0,\dots)$, and the entries of a Witt vector are $p$-power powers of
  the coefficients of its Teichmüller expansion.
- In 4.9, Mathlib builds the isomorphism with the $p$-adic integers from the
  truncated Witt vectors.
- In Section 5, `IsCohenRing Λ` is a complete discrete valuation ring whose
  maximal ideal is generated by a prime number. The Lean statement of Tag
  032A does not say where the variables of the power series ring go; its
  proof does. In residue characteristic $p$ that proof always uses the
  discrete valuation ring $C$, also when $R$ contains a field.

Mark a notion only where its definition helps the reader, at its first use.

## References

Cite a source in the text only where the reader needs it: for a fact that
the text uses and does not prove, for an example taken from a source, and
once for a source that a section follows. A statement that the text proves,
or that the viewer links to Lean, carries no citation. The citations are:

- The introduction: Cohen for the theorem, and the sources of the Lean code:
  TauCeti, the formalization of the Stacks project, to which most of Section 5
  is linked, and the examples repository.
- Theorem 3.2: Tag 032A, through `\fcref`, as the reference for the theorem
  of the title.
- Example 1.11 no longer cites Hochster's notes, p. 13: since version 22 the
  remark after it says when the coefficient field is unique.
- Example 1.12: Hochster's notes, pp. 2--3, the source of the example.
- After 4.5: Mathlib and Rabinoff's notes, as a whole, for the construction of
  Witt vectors, which the text omits. This is the only citation of Mathlib, which
  the author asked the text not to name.
- The head of Section 5: Hochster's notes, pp. 8 and 18--26, for the proofs
  that the section omits.
- The sketch of 5.3: Tags 0328 and 0329, the two facts that it does not prove.

The pages of Hochster's notes that the text follows were read: the
definitions of coefficient field and mixed characteristic, and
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
complete regular local rings (26). In those notes a local ring is Noetherian.
The text does not describe the proofs of the notes by $p$-bases.

Serre's *Local Fields* is not cited: its section numbers were never checked
against the book. Check them before citing it again.

The entries for Mathlib, TauCeti and the formalization of the Stacks project
print the first twelve digits of the pinned commit, linked to the full commit.
The last one names the authors that its repository lists.

Cite the Stacks project by tag: through `\fcref` for a numbered statement, and
with `\cite[Tag ...]{reference}` elsewhere. Do not add a tag without reading it.
These tags were read. Only 032A, 0328 and 0329 are cited in the text;
the others are reached through the Lean formalization or are background.

- [Tag 032A](https://stacks.math.columbia.edu/tag/032A), for Theorems 3.2,
  5.3 and 6.4. Its proof is the successive lifting that the sketch of 5.3
  follows.
- [Tag 0326](https://stacks.math.columbia.edu/tag/0326), the definition of a
  coefficient ring, with its remarks on the three cases.
- [Tag 0328](https://stacks.math.columbia.edu/tag/0328), the existence of a
  complete discrete valuation ring with maximal ideal $(p)$ and a given
  residue field. [Tag 0327](https://stacks.math.columbia.edu/tag/0327) names
  these rings; the text does not cite it.
- [Tag 0329](https://stacks.math.columbia.edu/tag/0329): such a ring modulo
  $p^n$ is formally smooth over $\Z/p^n\Z$. Cited in the sketch of 5.3, and
  not proved in the text.
- [Tag 0C0S](https://stacks.math.columbia.edu/tag/0C0S), for the first
  sentence of 5.5: a complete regular local ring containing a field.
- [Tag 032D](https://stacks.math.columbia.edu/tag/032D), for 5.6: finiteness
  over a power series ring.
- [Tag 00TI](https://stacks.math.columbia.edu/tag/00TI), the definition of a
  formally smooth algebra by lifting.
- [Tag 00UN](https://stacks.math.columbia.edu/tag/00UN), the definition of a
  formally unramified algebra by uniqueness of lifts.
- [Tag 05GG](https://stacks.math.columbia.edu/tag/05GG): the completion
  of a ring for a finitely generated ideal is complete for the extended ideal.
  The proof of 2.1 cited it until version 19. The proof no longer uses the
  fact; Lean's proof does, and the reading note on its last step says so.

The Stacks project states both definitions with the lifting diagram.
Definition 1.1 says the same through the map on homomorphisms, and then shows
the diagram.
