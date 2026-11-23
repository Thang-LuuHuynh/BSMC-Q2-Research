# DeepSeek review of `ThuatToanDKver1.docx`

## 0. Version reviewed and method

| Item | Value |
|---|---|
| File | `C:\Users\luuth\orca\workspaces\test1\Paper-BSMC\ThuatToanDKver1.docx` |
| Size | 88,742 bytes |
| Last write time | `2026-11-17T12:58:32.1644420+07:00` |
| SHA-256 | `CB2B4A4EE05EC744CFA11A6043DD3E2FCCF46DB129E6ACCD95559A8ADCCE815A` |
| Review time | `2026-11-17T13:37+07:00` |
| Review mode | Read-only; DOCX and `build_thuat_toan_dk_ver1.py` were not modified |

Method: extracted `word/document.xml` and converted all OMML equations to a readable linear form; inspected equation structure (including matrix/delimiter objects); independently recomputed the counterexample, Jacobian, Routh coefficients, analytic remainder bound, radii and exponential estimate with double-precision Python; inspected run/style fonts, page setup, footer and table widths structurally. **No rendering or image inspection was performed**, so this review does not certify visual appearance, page count, line breaking, or equation glyph sizing; Anti's visual QA remains authoritative for those.

I also checked the corrections recorded in `bsmc_word_synthesis.md`. The document applies all central corrections; one optional-variant sentence remains imprecise (B3 below).

---

## 1. Verdict

**PASS WITH REQUIRED MINOR REVISIONS — no blocking mathematical defect found.**

The central mathematics is correct and substantially complete: the exact \(\dot V_0\) (Eq. 14), the sign-indefinite \(K_{s2}\) term, the numerical counterexample with command-limit check, the Jacobian \(A\), the cubic Routh–Hurwitz conditions, the integral construction of \(P\), the analytic remainder bound, the strict invariant sublevel set, and the exponential estimate all check out. The residual-constant and component-bound caveats, the time-varying equilibrium-solution statement, and the rejection of sampled \(K_{\rm emp}\) are handled correctly.

The remaining issues are text quality and one optional-variant formula. They do not undermine the theorem, but B1–B2 should be fixed before delivery, and B3 should be fixed or deleted.

---

## 2. Blocking issues (must fix before delivery)

### B1 — Garbled heading in §6.3

- **Location:** Section 6.3 heading, P090.
- **Current:** `6.3. Giải thích trực관: Tại sao V0_dot > 0 ...`
- **Problem:** The heading text contains `trực관` with a Korean character (`관`) instead of Vietnamese `quan`; this is a text-extraction-level defect, not a visual judgment.
- **Correction:** `6.3. Giải thích trực quan: Tại sao V0_dot > 0 ...`

### B2 — Typo in §6.1

- **Location:** §6.1, P070, immediately before Eq. (15).
- **Current:** `... (ơi |e_x| < φ_1 và |σ_2| < min(φ_2, π)), ...`
- **Problem:** `ơi` is not a word; the intended word is `nơi` (or `trong đó`).
- **Correction:** `... (nơi |e_x| < φ_1 và |σ_2| < min(φ_2, π)), ...` or `... (trong đó |e_x| < φ_1 ...)`.

Both are trivial edits but should be made before the document is shown to the user.

---

## 3. Major correctness issue (fix or delete the optional sentence)

### B3 — §8.2, P207: the optional-variant formula conflates two different controllers

- **Location:** §8.2, the paragraph beginning `Ghi chú về biến thể thay đổi bộ điều khiển ...`, P207, after Eq. (48).
- **Current sentence:** it says that if one chooses \(c=0\) (so \(\sigma_2=e_\theta\)) **or** replaces \(\bar\sigma_2\) by \(\sin e_\theta\), then the last term of \(\dot V_0\) becomes exactly
  \[
  -\frac{K_{s2}}{k_2}\sin e_\theta\,\operatorname{sat}(e_\theta/\phi_2)\le 0.
  \]
- **Problem:** That formula is correct only for \(c=0\). If one replaces \(\bar\sigma_2\) by \(\sin e_\theta\), the exact term is
  \[
  -\frac{K_{s2}}{k_2}\sin e_\theta\,\operatorname{sat}\!\left(\frac{\sin e_\theta}{\phi_2}\right)\le 0,
  \]
  not \(\operatorname{sat}(e_\theta/\phi_2)\). The two variants are different changed controllers.
- **Correction (preferred, also matches the synthesis instruction to keep focus):** delete the `hoặc thay \bar\sigma_2 bằng sin e_\theta` clause and keep only the \(c=0\) example. If both variants are kept, write the two formulas separately and label both as changed, untested controllers.
- **Note:** The main BSMC law is unaffected; this is an optional-design paragraph.

---

## 4. Major clarity/completeness issues (recommended, not blocking the theorem)

### M1 — §6.3, P093: the numerical \(V_L\) comparison is outside the proven radius

- **Location:** §6.3, P093, the sentence comparing
  \(\dot V_L(e_{ce})=-1.848532\times10^{-3}\) with \(-\tfrac12\|e_{ce}\|_2^2=-1.300000\times10^{-3}\).
- **Issue:** \(e_{ce}=[0,-0.05,0.01]^\top\) has \(\|e_{ce}\|_2=0.05099\), while the proven radius is \(r^*=0.010494\). The inequality is true by direct computation, but \(-\tfrac12\|e\|_2^2\) is the bound (38) guaranteed only for \(\|e\|_2\le r^*\). As written, a student may think (38) is being applied at \(e_{ce}\), which is outside its hypothesis. P212 later clarifies that the simulation initial condition is outside \(r^*\), but §6.3 should not create the confusion in the first place.
- **Suggested correction:** add one sentence: “Đây là kiểm tra số trực tiếp tại \(e_{ce}\), nằm ngoài bán kính bảo đảm \(r^*\); không phải là áp dụng bất đẳng thức (38).” Alternatively, phrase the comparison as “tính trực tiếp cho thấy …” and avoid presenting \(-1/2\|e\|_2^2\) as the theorem’s bound there.

### M2 — §4, P038: citations `[1]`, `[2]` have no reference list

- **Location:** §4, P038 (`... Kanayama et al. [1] và Jiang & Nijmeijer [2] ...`).
- **Issue:** The document has no `Tài liệu tham khảo` section or equivalent, so `[1]` and `[2]` are dangling. The names are real, but a standalone document should let the reader resolve them.
- **Suggested correction:** add a two-item reference list at the end (Kanayama et al.; Jiang & Nijmeijer), or replace the bracketed numbers with inline author–year citations. Do not invent theorem numbers.

---

## 5. Minor issues and polish

| # | Location | Issue | Suggested correction |
|---|---|---|---|
| m1 | §9.3, P212 | Initial error norm is written as `0.06354`; exact value from \(0.03, -0.02, 3^\circ\) is `0.063574`. | Use `0.06357` (or `\approx 0.0636`). |
| m2 | Table 1, row \(V_0,V_L\) | Unit cell says `m^2, quy ước`; \(V_L=e^\top Pe\) is not literally in m² under a mixed \(m\)/rad norm. | Say `đơn vị quy ước` and refer to the coordinate convention in §7.1, or define normalized dimensionless \(\bar e\) explicitly. |
| m3 | §1, P005 | The summary calls the \(K_{s2}\) saturation term itself a `số hạng tích chéo`. Strictly, the cross term appears after linearizing \(\operatorname{sat}\) near zero. | Say `số hạng bất định dấu (sinh ra tích chéo khi tuyến tính hóa)`. |
| m4 | §7.5 Table 3 / §7.5 text | Table 3 uses \(r_{clip,w}\), text uses \(r_{clip,\omega}\). | Unify to \(r_{clip,\omega}\) (or \(r_{clip,w}\) everywhere). |
| m5 | §2, P018; §5, P055 | Text says the wrapped angle lies in `[-π, π]`; `atan2` returns `(-π, π]`. The proof uses strict \((-π, π)\). | Use `(-π, π]` for the codomain, or say “gần đúng/đoạn chính \([-π,π]\)” if the endpoint is irrelevant. |
| m6 | §9.3, P212 | `ước lượng r* với Q=I_3` uses an undefined \(Q\). The Lyapunov equation uses the right-hand side \(-I_3\). | Say `với vế phải \(-I_3\)` or `với ma trận đơn vị`. |
| m7 | Document properties | `docProps/core.xml` still has python-docx defaults (creator `python-docx`, created 2013) and `docProps/app.xml` reports `Pages=1, Words=0`; these are stale. | Optionally set title/author and let Word refresh statistics. Not a content defect. |

---

## 6. Independent verification matrix

The following were recomputed independently from the DOCX formulas and the recorded circular gain set
\(k_1=0.3500\), \(k_2=12.8544\), \(k_3=4.6899\), \(c=2.0000\), \(K_{s1}=0.01164\), \(K_{s2}=0.01841\),
\(\phi_1=0.12893\), \(\phi_2=0.21354\), \(v_r=\omega_r=0.108\), \(v_{\min}=0\), \(v_{\max}=0.18\), \(\omega_{\max}=0.85\).

| Claim in DOCX | Independent check | Result |
|---|---|---|
| Eq. (14): exact \(\dot V_0\) with the \(K_{s2}\) term | Re-derived from (5a)–(5c) and (13a)–(13b); numerically differentiated \(V_0\) along the ideal flow | **PASS**; formula and signs match; numerical derivative matches formula to ~\(3\times10^{-12}\) |
| Counterexample \(e_{ce}=[0,-0.05,0.01]\): \(\dot V_0=+2.09589677\times10^{-6}\) | Recomputed exact formula and command values | **PASS**; \(+2.09589677\times10^{-6}\), \(v_c=0.107994600\), \(\omega_c=0.035892046\), both inside limits |
| \(e_{ce,2}=[0,-0.10,0.01]\): \(+8.80269902\times10^{-6}\) | Recomputed | **PASS**; value matches; \(|\sigma_2|=0.19<\phi_2\), \(\omega_c=-0.042143\) |
| \(e_{ce,3}=[0.002,-0.05,0.01]\): \(+3.34770573\times10^{-7}\) | Recomputed | **PASS**; value matches |
| Eq. (15): quadratic expansion with \(O(\|e\|^4)\) | Numerically fitted remainder for several directions; \(R/\|e\|^4\) stays constant while \(R/\|e\|^3\to0\) | **PASS — do not change to \(O(\|e\|^3)\).** Cubic terms cancel because the retained terms are even in the combined degree. This is correct but non-obvious; add a one-line explanation (“do cấu trúc chẵn lẻ, các số hạng bậc ba triệt tiêu”) so it does not look like a typo. |
| §6.1 quadratic form is indefinite | Matrix \(\begin{bmatrix}0&q_{12}\\q_{12}&q_{22}\end{bmatrix}\) has determinant \(-q_{12}^2<0\) | **PASS** |
| Eq. (22): \(\alpha,\beta,\gamma\) | Recomputed | **PASS**; \(0.440282,\ 1.560702,\ 0.592723\) |
| Eq. (25): Jacobian \(A\) | Hand derivation + finite-difference Jacobian | **PASS**; entries exactly \([-\alpha,\omega_r,0;-\omega_r,0,v_r;0,-\beta,-\gamma]\) |
| Eqs. (26)–(28): characteristic polynomial and Routh | Symbolic expansion of \(\det(\lambda I-A)\) | **PASS**; \(a_1=1.033004\), \(a_2=0.441185\), \(a_3=0.081126\), \(a_1a_2-a_3=0.374620>0\); eigenvalues \(-0.455391,\ -0.288807\pm0.307791i\) |
| Eq. (29)–(30): \(P=\int e^{A^\top\tau}e^{A\tau}d\tau\), \(A^\top P+PA=-I\) | Verified derivation; solved Lyapunov equation numerically | **PASS**; \(P\) symmetric, eigenvalues \(0.786349,1.381428,14.200716\); document reports residual \(5.527\times10^{-16}\), independent solver gives \(\sim5\times10^{-15}\), both at machine precision |
| Eq. (32)–(35): analytic remainder bound | Recomputed thresholds, \(K\), \(r^*\), \(h\), \(r_{in}\) | **PASS**; \(r_{sat,1}=0.128930\), \(r_{sat,2}=0.095498\), \(r_{clip,v}=0.160377\), \(r_{clip,\omega}=0.444454\), \(K=1.677664\) (document displays \(1.677631\); small ~\(3.3\times10^{-5}\) absolute discrepancy, \(2\times10^{-5}\) relative, not affecting the proof), \(r^*=0.010494\), \(h=4.32947\times10^{-5}\), \(r_{in}=0.001746\) |
| Eq. (38)–(44): strict invariant set and exponential estimate | Checked \(\Omega\subset\{\|e\|\le\sqrt{\eta}r^*\}\), \(\eta=1/2\), and the differential inequality | **PASS**; \(\sqrt{\eta}r^*<r^*\le r_0\); factor \(\sqrt{\lambda_{\max}/\lambda_{\min}}=4.2496\), rate \(1/(4\lambda_{\max})=0.017605\ \mathrm{s^{-1}}\) |
| Eq. (45): \(a_1a_2-a_3\) as a quadratic in \(\kappa=K_{s2}/\phi_2\) | Expanded symbolically; all three coefficients positive | **PASS**; no lower \(K_{s2}\) threshold for local Hurwitz; every finite \(K_{s2}\ge0\) keeps \(A\) Hurwitz; large \(\kappa\) shrinks \(r_{clip,\omega}\) and \(r_{quad}\) |
| Eq. (46)–(48): \(\dot\sigma_2\) and non-reaching | Differentiated \(\sigma_2=e_\theta+ce_y\); substituted BSMC and SMC laws | **PASS**; the BSMC \(\dot\sigma_2\) contains the drift terms and the factor \((1+ce_x)\); no universal \(K_{s2}\) disturbance threshold |
| Residual constant | Checked Eq. (18) algebra | **PASS**; \(b^2/(2a)\) with \(-a z^2/2\) retained; \(b^2/(4a)\) only when all \(-a z^2\) is dropped. The document states this correctly. |
| Component ultimate bounds | Checked §6.4 wording | **PASS**; the document explicitly denies individual \(e_x\)/\(e_\theta\) ultimate bounds without extra arguments, and denies full-vector ultimate boundedness from (19). |
| Time-varying reference | Checked §9.1 wording | **PASS**; \(e=0\) is correctly called an equilibrium solution for matched feedforward; frozen-time Hurwitz is correctly said to be insufficient; no claim that slow variation is the only remedy. |
| Empirical \(K\) | Checked §7.5 wording | **PASS**; the document explicitly rejects sampled \(K_{\rm emp}\) as a proof and uses the analytic bound. |

### 6.1. Exact derivative check

The document’s Eq. (14) is

\[
\dot V_0=-k_1e_x^2-\frac{v_dk_3}{k_2}\sin^2e_\theta
-K_{s1}e_x\operatorname{sat}(e_x/\phi_1)
-\frac{K_{s2}}{k_2}\sin e_\theta\operatorname{sat}(\bar\sigma_2/\phi_2).
\]

I re-derived it from (5a)–(5c) and (13a)–(13b). The \(\omega_c e_x e_y\) terms cancel exactly; the \(e_y v_d\sin e_\theta\) term cancels against the \(k_2v_de_y\) term in the \(\dot e_\theta\) channel; the remaining terms are exactly as printed. This matches the PDF Eq. (17). No missing term.

### 6.2. Counterexample check

At \(e_{ce}=[0,-0.05,0.01]^\top\):

\[
\sigma_2=-0.09,\quad \operatorname{sat}(\sigma_2/\phi_2)=-0.421466704,
\]
\[
v_c=0.107994600\ \mathrm{m/s}\in(0,0.18),\quad
\omega_c=0.035892046\ \mathrm{rad/s}\in(-0.85,0.85),
\]
\[
\dot V_0=-3.94022527\times10^{-6}+6.03612203\times10^{-6}
=+2.09589677\times10^{-6}>0.
\]

All numbers match. The point is inside the linear saturation band and inside the command limits, so the counterexample is valid exactly where the document claims.

At the same point, the direct \(V_L\) derivative is \(-1.848532\times10^{-3}\). This is a genuine numerical value, but see M1: the point is outside \(r^*\), so this is not an application of the theorem’s bound (38).

### 6.3. Remainder and invariant set

The document’s analytic bound is
\[
\|r(e)\|_2\le K\|e\|_2^2,\qquad
K=\sqrt{\beta^2+\gamma^2}+\frac{v_r r_0\sqrt{1+k_3^2}}{6}.
\]
This follows from
\[
r_1=[e_y\tilde\omega,\,-e_x\tilde\omega,\,0]^\top,\qquad
r_2=[0,\,v_r(\sin e_\theta-e_\theta),\,-v_rk_3(\sin e_\theta-e_\theta)]^\top
\]
and
\[
|\sin e_\theta-e_\theta|\le\frac{|e_\theta|^3}{6}\le\frac{r_0}{6}\|e\|_2^2
\quad(\|e\|_2\le r_0).
\]
The constants and the resulting \(r^*\), \(h\), \(r_{in}\) are correct. The set \(\Omega=\{V_L\le h\}\) with \(h=\eta\lambda_{\min}(P)(r^*)^2\), \(\eta=1/2\), lies strictly inside \(\|e\|_2<r^*\le r_0\) and inside the smooth region \(U\); the boundary derivative is strictly negative. The initial sufficient ball \(r_{in}=\sqrt{\eta\lambda_{\min}/\lambda_{\max}}\,r^*\) is also correct. This is the corrected invariant-set construction requested in the synthesis, and it is applied correctly.

---

## 7. Structural font/layout check (no visual claim)

| Check | Structural result |
|---|---|
| Prose/headings/captions font | 927 non-math runs, all `Times New Roman`, size `26` half-points = 13 pt, color `000000`, no bad samples |
| Math font/size | 4,772 math runs, all `Cambria Math`, size `26` = 13 pt, color `000000` |
| Headings/title | `Heading1`, `Heading2`, `Title` styles are Times New Roman 13 pt, black, bold; title is not oversized |
| Page size | A4: `w:pgSz w=11906 h=16838` twips |
| Margins | 1,247 twips ≈ 2.2 cm on all sides |
| Page numbers | Footer contains a centered `PAGE \* MERGEFORMAT` field |
| Equations | 630 `m:oMath` objects; 6 matrix objects; no `m:oMathPara`; all standalone equation paragraphs are centered |
| Images/objects | 0 `w:drawing`, 0 `w:pict`, 0 `w:object`; equations are editable OMML, not images |
| Tables | 3 tables; grid widths sum to 9,410–9,411 twips vs text width 9,412 twips; no structural overflow |
| Tracked changes/comments | 0 insertions, 0 deletions, 0 comment references |

**Structural conclusion:** the document meets the font/size/color, A4, margin, page-number and editable-equation requirements at the XML level. The main structural caveat is that all equations are inline OMML objects in centered paragraphs rather than `m:oMathPara` display objects; this is still editable and 13 pt, but visual QA should check fraction/limit sizing and long-equation line breaking. `docProps/app.xml` reports `Pages=1, Words=0`, which is stale and cannot be used for page count.

---

## 8. What this review did not check

- No rendered pages or images were produced or inspected; visual appearance, page count, line breaking, equation glyph size, table wrapping, and headers/footers are left to Anti's visual QA.
- No deployed controller source or hardware behavior was checked. The document correctly limits itself to the ideal model and says the deployed `bsmc_circle` source is not fully archived.
- No modification was made to the DOCX or the builder.

---

## 9. Final recommendation

1. Fix **B1** (`trực관` → `trực quan`) and **B2** (`ơi` → `nơi`).
2. Fix or delete **B3** (the optional-variant formula in §8.2); if kept, split the \(c=0\) and \(\sin e_\theta\) variants and give each its exact saturation argument.
3. Apply **M1** (label the §6.3 numerical comparison as outside \(r^*\)) and **M2** (add the two references or use inline author–year).
4. Consider the minor items in §5; they do not affect the theorem.
5. After these edits, the document is mathematically sound and suitable for the coordinator's final review, subject to Anti's visual QA.

The mathematical core — exact \(\dot V_0\), the sign-indefinite \(K_{s2}\) term, the counterexample, the Hurwitz/Routh analysis, the analytic remainder bound, the strict invariant set, and the exponential estimate — is correct. I found **no blocking mathematical defect**.
