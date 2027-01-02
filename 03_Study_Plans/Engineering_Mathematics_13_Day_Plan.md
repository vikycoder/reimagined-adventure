# 13-Day Plan: Engineering Mathematics (GATE 2027 EC, Section 1)

This plan covers the whole of **Section 1** of the GATE 2027 EC syllabus (`00_Syllabus/GATE2027_EC_Syllabus.pdf`):

> **Linear Algebra:** vector space, basis, linear dependence and independence, matrix algebra, eigen values and eigen vectors, rank, solution of linear equations: existence and uniqueness. **Calculus:** mean value theorems, theorems of integral calculus, evaluation of definite and improper integrals, partial derivatives, maxima and minima, multiple integrals, line, surface and volume integrals, Taylor series. **Differential Equations:** linear differential equations, Euler–Cauchy equation, nonhomogeneous equations, methods of solution using variation of parameters, complementary function and particular integral, partial differential equations, variable separable method, initial and boundary value problems. **Vector Analysis:** vectors in plane and space, vector operations, gradient, divergence and curl, Gauss's, Green's and Stokes' theorems. **Complex Analysis:** analytic functions, Cauchy's integral theorem, Cauchy's integral formula, sequences, series, convergence tests, Taylor and Laurent series, residue theorem. **Probability and Statistics:** mean, median, mode, standard deviation, combinatorial probability, probability distributions, binomial distribution, Poisson distribution, exponential distribution, normal distribution, joint and conditional probability, correlation and regression analysis.

**Numerical methods are not in the 2027 syllabus** (older GATE papers and older handbooks had them), so this plan has no day for them.

It is meant to be done **before or alongside** the 20-day plan for Networks, Signals and Control, and the 13-day plan for Digital Electronics, in the same style: a read-and-solve day with a concept note, solved past-year questions and 20 conceptual questions. Mathematics is a tool for the other subjects, so the order below follows the syllabus and the dependencies:

- Days 1 – 2 (matrices, eigenvalues) feed **Control Day 19** (state space) and the two-port matrices of Networks Day 5.
- Days 5 – 6 (differential equations) feed **Networks Day 3** (transients) and every time-domain question of Control.
- Days 8 – 9 (complex numbers, residues) feed **Signals Days 10 – 12** (Fourier, Laplace and z-transforms) and Networks Day 4 (phasors).
- Day 7 (vector analysis) is the language of Electromagnetics (not written yet); Days 10 – 12 (probability) are the basis of Communications (not written yet).

**Notes** = `01_Notes/GateOPedia_EC_ShortNotes_PW_2022.pdf`, chapter 1 "Engineering Mathematics" (page numbers as printed in the notes, 1.1 – 1.63). The handbook is in the order calculus, ordinary differential equations, vector calculus, linear algebra, probability and statistics, complex calculus. It does **not** cover the convergence tests of series, partial differential equations, regression and correlation (beyond the covariance line), the Laurent series in any depth, or the improper integrals and integral inequalities of the syllabus, so the concept notes are the main source for those parts.
**PYQs** = previous-year questions from `02_Previous_Year_Papers/` (2019–2026): 73 mathematics questions worth 105 marks in eight papers (13 marks a paper on average), to be solved in the notes with the official answers. A further 8 questions (14 marks) of other sections lean on a mathematics skill; they are listed in the Day 13 note and not counted.

## Daily routine (about 5–6 hours)

| Block | Time | What to do |
|---|---|---|
| 1. Warm-up | 20 min | Re-read yesterday's formula sheet and redo yesterday's wrong questions |
| 2. Concepts | 2 h | Read the day's concept note. **Cover each worked example, solve it, then compare** |
| 3. Problems | 2–2.5 h | Solve the day's past-year questions from the papers first, then read the solutions; then the practice problems |
| 4. Test | 40 min | The day's 20 conceptual questions, timed |
| 5. Wrap-up | 20 min | Add new rules to your one-page sheet; log every mistake and why it happened |

With only 3–4 hours a day, skip the practice problems and keep blocks 3 and 4.

---

## The 13 days

| Day | Topics | Notes pages | Concept note and questions | Done |
|---|---|---|---|---|
| M1 | Matrices and linear systems: types of matrices, transpose, trace, determinant and its properties, minors, cofactors, adjoint and inverse, rank, the system `Ax = b` (no solution, one, infinitely many), homogeneous systems, vector spaces (span, linear independence, basis, dimension, subspaces, rank and nullity), inner product, projection and least squares | 1.35 – 1.43, 1.45 (projection and least squares are not in the notes) | not written yet | ☐ |
| M2 | Eigenvalues and eigenvectors: the characteristic equation, sum and product of the eigenvalues, eigenvectors, Cayley–Hamilton, similar matrices, diagonalization and powers of a matrix, symmetric, orthogonal, Hermitian, idempotent, nilpotent and rank-one matrices | 1.43 – 1.46 | not written yet | ☐ |
| M3 | Limits, continuity, differentiability, Rolle's, Lagrange's and Cauchy's mean value theorems, maxima and minima of one variable, sequences and series (the convergence tests), Maclaurin and Taylor series | 1.1 – 1.9 (the convergence tests of series are not in the notes) | not written yet | ☐ |
| M4 | Integral calculus: the fundamental theorem, Leibniz's rule, definite and improper integrals, Beta and Gamma functions, integral inequalities, partial derivatives, maxima and minima of two variables, Lagrange multipliers, Jacobians, double and triple integrals (polar, cylindrical, spherical), areas, volumes and surface areas | 1.9 – 1.16 (improper integrals and integral inequalities are not in the notes) | not written yet | ☐ |
| M5 | First-order differential equations: order, degree, linearity, separable, homogeneous, exact, linear and Bernoulli equations, integrating factors, families of curves and orthogonal trajectories, singular solutions, initial value problems | 1.17 – 1.21 | not written yet | ☐ |
| M6 | Higher-order linear equations: the complementary function and the particular integral, the operator `D`, undetermined coefficients, variation of parameters, Euler–Cauchy equations, initial and boundary value problems; partial differential equations: first-order linear, wave, heat and Laplace equations by separation of variables | 1.22 – 1.25 (partial differential equations are not in the notes) | not written yet | ☐ |
| M7 | Vector analysis: vector algebra, gradient, divergence, curl, the Laplacian and the identities, directional derivative and normal to a surface, line, surface and volume integrals, conservative fields and potentials, Green's, Gauss's and Stokes' theorems | 1.26 – 1.34 | not written yet | ☐ |
| M8 | Complex numbers and functions: Cartesian and polar forms, roots, analytic functions, the Cauchy–Riemann equations, harmonic functions, complex integration, Cauchy's integral theorem and formula | 1.59 – 1.61 | not written yet | ☐ |
| M9 | Laurent series and residues: Taylor and Laurent series, singularities, residues at simple and multiple poles, the residue theorem, integrals over the unit circle and the real line by residues | 1.61 – 1.63 | not written yet | ☐ |
| M10 | Probability basics: sample space, events, axioms, counting (permutations and combinations), conditional probability, independence, total probability and Bayes' theorem, discrete expectation, a table of transition probabilities (2022 Q48) | 1.47 – 1.52 (the transition table is not in the notes) | not written yet | ☐ |
| M11 | Random variables and distributions: pmf, pdf and CDF, mean and variance, binomial, Poisson, uniform, exponential and normal distributions, functions of a random variable, memorylessness | 1.54 – 1.58 | not written yet | ☐ |
| M12 | Joint distributions and statistics: joint, marginal and conditional distributions, independence, covariance and correlation, mean, median, mode and standard deviation of data, the regression lines, the central limit theorem | 1.52 – 1.53, 1.58 (regression, the correlation coefficient and the central limit theorem are not in the notes) | not written yet | ☐ |
| M13 | **Revision + test:** the map of all mathematics PYQs 2019–2026, the master formula sheet, a method chooser, 20 mixed conceptual questions and a timed mock test | — | not written yet | ☐ |

**Where the 105 mathematics marks of 2019–2026 are** (counted from the list of questions in `04_Concept_Notes/05_Engineering_Mathematics/tools/math_pyq_data.py`, and re-counted in the Day 13 note): vector analysis 16 marks, integral calculus and multiple integrals 14, matrices and linear systems 11, eigenvalues 11, probability basics 11, differential calculus and series 10, differential equations 11 (first order 4, higher order and PDEs 7), random variables 7, Laurent series and residues 6, complex functions 5, joint distributions and statistics 3. That is linear algebra 22, calculus 24, differential equations 11, vector analysis 16, complex analysis 11 and probability and statistics 21.

## Rules that keep the plan on track

- **Behind schedule?** Don't skip days to catch up. Cut the practice problems and keep the PYQs and the 20 questions.
- **Days marked "not in the notes"** (M3, M4, M6, M10, M12 in part) need the concept note as the main source; one lecture or textbook chapter on the topic is a useful extra.
- **Write the method before the arithmetic.** Most mathematics PYQs are one-idea questions (a rank, a residue, a symmetry, an independence); naming the idea first is faster than computing.
- **Keep one formula sheet** for Mathematics: the master sheet of M13 is the one to copy.
