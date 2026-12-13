# Checks and revisions for version 1.0.0

| Question | Where to check the answer |
| --- | --- |
| What exactly is recovered from areas? | Section 1 defines both multisets and gives two different diagonal sets with the same profile in a quadrilateral. |
| Which previous counts are related? | Section 6 identifies the products of chains in Schwob's work and gives the indexing convention for the profile sequence. |
| How does the local example with doubled area 30 extend to a polygon? | Sections 2 and 3 give the full integer relation and the first two trees. The threshold witness lists all faces. |
| Could different forests yield the same sum? | Sections 4 and 5 use distinct sums. The direct computation reduces 33 possible choices to 25 profiles. |
| Are reflections and unordered pairs treated consistently? | Section 5 counts labelled intervals first and uses one product per conflicting pair of profiles. |
| How can a reader check exhaustiveness? | The interval recurrence in Section 6 counts every profile and compares the multiplicities with the width formula. |
| What can be reproduced from the accompanying files? | The repository includes the proof, the three exact claims, the two algorithms, checks for corrupted data and the hashes of the generated results. |

## Changes after independent review

The three mathematical claims and the computations are unchanged.

| Review point | Revision |
| --- | --- |
| E1. Page breaks | The sections flow across five pages. The two tables stay with their calculations. |
| E2. Indexing the known counts | Section 6 distinguishes column $n=W$ in Schwob's Table 1 from term $W-1$ of A247139. That sequence starts at index 1. |
| E3. What gives the factor 50? | The abstract now separates the two routes from the 25 distinct forest profiles. |
| E4. Could two choices give the same area multiset? | Section 4 derives injectivity from the two-profile bound and recovery of the common part. |
| E5. Meaning of a child in the common part | Section 4 counts contributions to each width equation without assuming a tree for the common part. |
| E6. Vocabulary | Section 1 defines the gap profile and the area multiset. The README maps both to the record names in the claim file. |
| E7. Related counts | Section 6 compares the Loday coordinates $ab$ with the doubled areas $ab(a+b)$. |
