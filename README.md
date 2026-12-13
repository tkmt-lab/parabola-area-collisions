# When triangle areas determine gap pairs on a parabola

[Article (PDF)](paper.pdf) · [TeX source](paper.tex) · [Claims and scope](claims.json) · [Verification record](VERIFICATION-RECORD.md) · [日本語](#日本語)

Tatsuhiko Takimoto · Independent researcher · Version 1.0.0

Take the points $(i,i^2)$ for $i=0,1,\ldots,n-1$. Triangulate their convex hull with diagonals. For each triangle, read the three indices from left to right and keep the two gaps in nondecreasing order. If you know all the triangle areas with their multiplicities but lose their positions, can you recover the multiset of gap pairs?

A triangle with gaps $a,b$ has doubled area $ab(a+b)$. For example, $(1,5)$ and $(2,3)$ both give 30. The other triangles must fit around it, and that constraint resolves every ambiguity in the gap counts through 21 vertices.

**The first failure occurs at 22 vertices.** Of the 418,944 area multisets there, exactly 50 have two gap profiles each. The difference between the two profiles is the same up to sign in all 50 cases. There are **49,120,542,720** unordered pairs of labelled triangulations with the same area multiset and different gap profiles.

The question concerns counts of gap pairs. Even for four vertices, choosing either diagonal gives the same counts. We use consecutive integer abscissas, no interior points, and fixed labels. Reflection can give a different triangulation.

In [claims.json](claims.json), “type record” means the gap profile and “area record” means the area multiset. The calculations double each area to use integers. For example, area 15 appears as 30.

## Reproduce the results

Python 3.10 or later and the standard library suffice. From the repository root run

```sh
python3 -B check_packet.py
python3 -B -m unittest -q
```

The first command checks the distribution hashes, creates three JSON witnesses in a temporary directory, checks their contents by a second algorithm, and verifies their hashes. The tests include corrupted witnesses. Both commands also work with `-OB` in place of `-B`.

To keep the three JSON files, choose a new output directory and run

```sh
python3 -B reproduce.py --output build/witnesses
python3 -B replay.py build/witnesses
```

[reproduce.py](reproduce.py) uses the linear constraints and a small forest count. Run it with `threshold`, `profiles` or `count` for one claim. [replay.py](replay.py) takes all three files together. It builds every possible gap profile by joining intervals and checks how many triangulations have each profile. Its last row counts triangulations, gap profiles and area multisets, in that order. Width is one less than the number of vertices.

```text
   21      6564120420        418994        418944
PASS threshold 22
PASS profiles 50
PASS count 49120542720
```

The [verification record](VERIFICATION-RECORD.md) explains what each calculation tests, the memory needed and how to read the witnesses. [PROVENANCE.json](PROVENANCE.json) records the output hashes. The [article](paper.pdf) gives the proof, including why no smaller polygon works.

## Article and citation

Cite the article and software version using [CITATION.cff](CITATION.cff). See [changes.md](changes.md) for choices made during review. To rebuild the article, copy [paper.tex](paper.tex) into an empty directory and run `tectonic --untrusted paper.tex`. The illustrations and bibliography are in the source. A fresh TeX installation may download packages. A rebuild can differ in its PDF metadata.

AI systems assisted with proofs, checks, literature searches and drafting. The author is responsible for the article and software.

Research contact · research@tatsuhikotakimoto.com

## 日本語

放物線上で横座標が 0 から始まる連続した整数の点を取り、対角線で三角形に分けます。各三角形の頂点を左から読み、横座標の二つの差を小さい順に並べます。三角形の位置を忘れ、面積とその出現回数だけを残すと、この差の組が何回ずつ現れたかを復元できるでしょうか。

差が (1, 5) でも (2, 3) でも面積は 15 です。ところが残りの三角形の配置にも制約があるため、21 頂点までは全体で各組の回数が決まります。**初めて決まらなくなるのは 22 頂点**です。面積の記録 418,944 通りのうち、50 通りで差の組の記録が二つずつあります。面積の記録が同じで差の組の記録が異なる分割の対は、順序を区別せずに 49,120,542,720 対です。頂点の番号を固定し、対角線の集合が変わる鏡映は区別します。

[論文](paper.pdf)の証明では、どの頂点間の区間が現れるかを手がかりに、可能な違いを絞り込みます。上の二つ目のコマンド例で証拠を出力し、小さい区間から順に全体を数え直せます。

## Licenses

The article, original text and generated data use [CC BY 4.0](CC-BY-4.0.txt). Software and the CI workflow use [Apache-2.0](Apache-2.0.txt). See [LICENSE](LICENSE).
