# Verification record for version 1.0.0

## What the two calculations establish

| Claim | Argument and direct computation | Separate computation |
| --- | --- | --- |
| First ambiguity at 22 vertices | Sections 2 and 3 reduce the difference of two profiles to two integer parameters. Subtree widths rule out a difference below width 21. An explicit pair gives equality at that width. | Check the two triangulations, the basis and the rank. Enumerate all profiles through width 21 and compare the profile and area counts at each width. |
| Exactly 50 ambiguous area multisets | At width 21 the two parameters are fixed up to sign. Remove the five positive or five negative types from a pair of conflicting profiles. Section 4 splits the common part into two possible routes and 25 distinct forest profiles. | Group every profile by the multiset of doubled areas. Check the two profiles in every nonsingleton group, their difference, their common route and the remaining forest. |
| Exactly 49,120,542,720 pairs | Section 5 assigns types to ordered intervals by decreasing width. For each of the 50 records multiply the two multiplicities, then sum. The profile on one side fixes which count is taken first. Each unordered pair occurs once. | Count labelled triangulations by ordered interval splits. Check the multiplicity of every profile against the product formula and compare all 50 pairs of counts. |

The proof covers the range of widths in the theorem. The programs check finite identities and examples. The second program uses a different algorithm and shares the definitions in the article. The two programs accompany the same work.

## How to read the generated JSON

All area lists use twice the geometric area. Types are written with the smaller gap first. Repeated entries represent multiplicity. The vertex set has labels 0 through 21 in the examples.

- `threshold.json` contains the vertex count, the nine repeated-area groups of Table 1 and a basis of the kernel in their ten free entries before imposing width balance. Coordinates eight and ten of the two vectors form the identity. Exact matrix products show that both vectors lie in the kernel. A rank-eight minor modulo 101 gives a lower bound of eight on the rational rank. The rank bound and two independent vectors determine the rational kernel. The two coordinate positions force integer coefficients for every integer solution. Arrays `X` and `Y` give faces as triples of labels. The checks include boundary and diagonal incidences and the absence of crossings.
- `profiles.json` lists the positive and negative parts of the signed difference, two routes, 25 residual profiles and 50 groups. A group has the form `[areas, profile_X, profile_Y]`. The first profile has root split (5,16), the second (1,20). In the forest calculation 33 combinations give 25 different profile sums. Combining equal sums is essential.
- `count.json` contains one `[areas, count_X, count_Y]` per group. Each triple in `factors` is a row of the factor table in Section 5. The sum of the products of all three entries in each row is `dot` = 9,593,856. The two routes scale both counts by 32 or both by 64. This gives the check $9{,}593{,}856(32^2+64^2)=49{,}120{,}542{,}720$.

## Checks on the implementations

`reproduce.py` uses rational elimination, a small recursive enumeration of trees up to width seven and an integer formula for assignments to intervals. The count concerns pairs with different profiles. A pair having the same profile on both sides contributes zero.

`replay.py` starts with an empty profile of width one and multiplicity one. At width $w$, it joins all pairs of child profiles of widths $i$ and $w-i$ for every $1\leq i<w$. It multiplies the child multiplicities and adds the result to the total for the assembled profile. Summing at each width gives the Catalan number for that width. The area calculation uses determinants of triples of points. Each histogram packs its counts into six-bit fields. A triangulation has at most 20 faces in the range tested, so no addition can carry into the next field. The algorithm retains all smaller widths and takes about 230 MiB of peak memory in our Linux test. Memory use varies across Python versions.

The tests in [test_reproduce.py](test_reproduce.py) include a scaled kernel vector, a duplicate face, missing boundary data, duplicated or missing profile data, a changed count under an unchanged total, noninteger values, and repeated JSON keys. The output directory must be new. The replay takes exactly three regular files and rejects symbolic links.

## Scope and attribution

The profile counts are related to the products of chains in Schwob's study of middle orders. Section 6 explains how the component size and longest chain recover a type. The counting question here groups the profiles by the value $ab(a+b)$ for each type. The determinant computations and ordered split counts proceed directly from the definitions.

The arguments concern consecutive integer abscissas and triangulations with the given vertices. Our tests make no assertion of uniqueness of the diagonal set. The article identifies the related results used for context and gives the computational method in full. AI systems assisted with proofs, software, checks, literature searches and drafting. The author takes responsibility for the results.
