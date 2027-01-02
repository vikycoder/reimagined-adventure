"""The Engineering Mathematics past-year questions of GATE EC 2019-2026, as used by the day notes and by the Day 13 revision note.

One row per question: (year, question number, type, marks, official key, day, PDF page, concept).
The keys follow the official answer keys in 02_Previous_Year_Papers/.  For 2020 and 2022-2026 the keys have a text layer and
vtools.check_pyq re-checks type, marks and key against it; the 2019 and 2021 keys are scanned pages, so those 19 rows were
read from the page images by eye and only their marks can be re-derived (the 55-question layout of 2019 - 2021: Q1 - Q25 one
mark, Q26 - Q55 two marks).  The papers of 2019 - 2021 number the technical questions Q1 - Q55 after a separate General
Aptitude block; the papers of 2022 - 2026 number all 65 questions in one run (the technical ones are Q11 - Q65).

What counts as an Engineering Mathematics question: its solution needs only the topics of Section 1 of the GATE 2027 EC
syllabus (linear algebra, calculus, differential equations, vector analysis, complex analysis, probability and statistics).
Questions of other sections that lean on one of these skills are listed in ADJACENT and are NOT counted in the totals.

The rows come from a sweep of all eight papers: all 55 technical questions of 2019, 2020 and 2021 (read from the page images /
OCR) and all 55 technical questions of 2022 - 2026 (text layer), checked a second time by keyword.  Numerical Methods is not in
the 2027 syllabus, so no question of that kind is counted.
"""

# (year, q, type, marks, key, day, pdf page, concept)
PYQ = [
    # ---- Day 1: linear algebra I (vectors, matrices, determinants, rank, linear systems, independence, projection)
    (2020, 1, 'MCQ', 1, 'C', 1, 3, 'Six vectors in R^4: which statement is false (span, independence, basis)'),
    (2020, 26, 'MCQ', 2, 'A', 1, 9, 'Conditions for four linear equations in two unknowns to have a solution'),
    (2021, 16, 'NAT', 1, '8', 1, 18, 'The value that makes three vectors of R^3 linearly dependent'),
    (2022, 12, 'MCQ', 1, 'C', 1, 10, 'The solutions of A x = b when A is singular'),
    (2023, 11, 'MCQ', 1, 'C', 1, 9, 'The coefficient that minimises the length of the error vector (projection)'),
    (2024, 30, 'NAT', 1, '5', 1, 24, 'The value for which a set of three vectors of R^3 is dependent'),
    (2025, 11, 'MCQ', 1, 'A', 1, 10, 'When an upper-triangular 4 x 4 matrix has rank at least three'),
    (2025, 59, 'NAT', 2, '2.95 to 3.05', 1, 50, 'The least squared distance from a vector to a line (projection)'),
    (2026, 26, 'MSQ', 1, 'B, D', 1, 26, 'What det M != 0 implies for a 3 x 3 matrix'),
    # ---- Day 2: linear algebra II (eigenvalues and eigenvectors)
    (2019, 17, 'NAT', 1, '3', 2, 13, 'The number of distinct eigenvalues of a matrix'),
    (2021, 36, 'NAT', 2, '10', 2, 29, 'A 2 x 2 matrix with a repeated eigenvalue: the unknown entry'),
    (2022, 37, 'MCQ', 2, 'A', 2, 30, 'The eigenvalues of alpha v1 v1^T + beta v2 v2^T for orthonormal vectors'),
    (2023, 15, 'MCQ', 1, 'C', 2, 11, 'The eigenvalues and eigenvectors of P^-1 B P'),
    (2023, 38, 'MCQ', 2, 'A', 2, 25, 'The trace of x x^T'),
    (2024, 55, 'MSQ', 2, 'A, B', 2, 43, 'Which vectors are eigenvectors of a 2 x 2 matrix with a parameter k'),
    (2026, 11, 'MCQ', 1, 'A', 2, 11, 'The solution of w-dot = A w from the eigenvalues (shared with Control Day 19)'),
    # ---- Day 3: differential calculus, series and Taylor series
    (2019, 26, 'MCQ', 2, 'B', 3, 16, 'A bound on f(3) from f(-1) = 0 and |f\'| <= 2 (mean value theorem)'),
    (2022, 36, 'MCQ', 2, 'B', 3, 30, 'The minimum of 8 ln x - x^2 + 3 on [1, e]'),
    (2022, 45, 'MSQ', 2, 'B, D', 3, 38, 'For which parameter values a series converges'),
    (2025, 12, 'MCQ', 1, 'B', 3, 11, 'Which of three series converge'),
    (2025, 25, 'MSQ', 1, 'A, B', 3, 24, 'True statements about a cubic (stationary points, extremes)'),
    (2026, 36, 'MCQ', 2, 'A', 3, 33, 'Convergence of two series'),
    # ---- Day 4: integral calculus, partial derivatives and multiple integrals
    (2019, 19, 'NAT', 1, '1.99 to 2.01', 4, 14, 'A definite double integral'),
    (2020, 3, 'MCQ', 1, 'B', 4, 3, 'A partial derivative at a point'),
    (2020, 51, 'NAT', 2, '2.25', 4, 17, 'A triple integral of x over a solid'),
    (2022, 53, 'NAT', 2, '512', 4, 45, 'A double integral over a triangular region'),
    (2023, 55, 'NAT', 2, '0', 4, 41, 'The double integral of x y over a region symmetric in x'),
    (2024, 36, 'MCQ', 2, 'A', 4, 27, 'The area of the cap of a sphere north of a latitude circle'),
    (2025, 51, 'MSQ', 2, 'A', 4, 45, 'Inequalities for the integral of a bounded non-negative function'),
    (2026, 61, 'NAT', 2, '0.60 to 0.70', 4, 57, 'A double integral over a shaded square'),
    # ---- Day 5: first-order differential equations
    (2019, 2, 'MCQ', 1, 'C', 5, 6, 'The families of curves of a first-order equation for n = -1 and n = +1'),
    (2020, 27, 'MCQ', 2, 'A', 5, 9, 'Two solutions of dy/dx = (y - 1) x (separable equation, singular solution)'),
    (2021, 2, 'MCQ', 1, 'B', 5, 9, 'The integrating factor of a first-order equation'),
    # ---- Day 6: higher-order linear ODEs, Euler-Cauchy equations, partial differential equations
    (2019, 43, 'NAT', 2, '5.24 to 5.26', 6, 23, 'An Euler-Cauchy equation with two boundary values: y(1.5)'),
    (2020, 4, 'MCQ', 1, 'C', 6, 3, 'The general solution of y\'\' - 6 y\' + 9 y = 0'),
    (2022, 25, 'MSQ', 1, 'A, B', 6, 23, 'Solutions of a first-order linear PDE a f_x + b f_y = f'),
    (2022, 30, 'MSQ', 1, 'A, C', 6, 26, 'Solutions of the wave equation with speed 100'),
    (2024, 11, 'MCQ', 1, 'A', 6, 10, 'The differential equation whose complementary function is (A t + B) e^-2t'),
    (2025, 32, 'NAT', 1, '0.25', 6, 29, 'An Euler-Cauchy equation t^2 y\'\' - 2 t y\' + 2 y = 0 with two conditions'),
    # ---- Day 7: vector analysis
    (2019, 27, 'MCQ', 2, 'C', 7, 16, 'A line integral around a closed curve (Green\'s theorem)'),
    (2020, 2, 'MCQ', 1, 'C', 7, 3, 'Which statement about a vector field is false (solenoidal, irrotational, curl curl)'),
    (2021, 1, 'MCQ', 1, 'A', 7, 8, 'A line integral of -x i + y j over a closed contour'),
    (2021, 17, 'NAT', 1, '0', 7, 18, 'The constant that makes a vector field irrotational'),
    (2021, 37, 'NAT', 2, '56.50 to 56.60', 7, 29, 'The flux of a field out of a cylinder (divergence theorem)'),
    (2022, 11, 'MCQ', 1, 'A', 7, 9, 'The circulation of x i + y j around a contour'),
    (2023, 12, 'MCQ', 1, 'B', 7, 9, 'The rate of increase of x y z in a direction (directional derivative)'),
    (2023, 37, 'MCQ', 2, 'B', 7, 25, 'A line integral along a straight segment'),
    (2024, 16, 'MCQ', 1, 'B', 7, 14, 'A true statement about a given vector field'),
    (2024, 25, 'MSQ', 1, 'A, C', 7, 22, 'The continuity equation from the divergence theorem'),
    (2024, 54, 'MSQ', 2, 'A, B, D', 7, 42, 'Conditions for a line integral to be independent of the path'),
    (2026, 12, 'MCQ', 1, 'D', 7, 12, 'The unit normal of a surface at a point'),
    # ---- Day 8: complex numbers, analytic functions, Cauchy's theorem and formula
    (2019, 1, 'MCQ', 1, 'D', 8, 6, 'Which function is analytic over the whole plane'),
    (2019, 16, 'NAT', 1, '-0.0001 to 0.0001', 8, 13, 'A contour integral over the unit circle'),
    (2022, 32, 'NAT', 1, '0.50', 8, 28, 'A contour integral of 2/(z^2 - 1) around a given contour'),
    (2023, 13, 'MCQ', 1, 'A', 8, 10, 'The fourth roots of 16 j'),
    (2023, 14, 'MCQ', 1, 'B', 8, 10, 'A contour integral of (z + 2)/(z^2 + 2z + 2) around a circle'),
    # ---- Day 9: Laurent series and residues
    (2021, 26, 'MCQ', 2, 'MTA', 9, 21, 'A contour integral of sin x/(x (x^2 + 4)) (the official key is marks to all)'),
    (2024, 43, 'MCQ', 2, 'D', 9, 33, 'A contour integral over |z| = 3 with poles inside'),
    (2025, 52, 'MSQ', 2, 'A, B', 9, 46, 'Which contour integrals over the unit circle are true'),
    # ---- Day 10: probability I (counting, conditional probability, Bayes, expectation)
    (2019, 18, 'NAT', 1, '11', 10, 14, 'E[X] + E[Y] from E[2X + Y] and E[X + 2Y] (linearity of expectation)'),
    (2020, 25, 'NAT', 1, '0.25', 10, 9, 'The expected value of the smaller of two fair coin labels'),
    (2021, 27, 'MCQ', 2, 'B', 10, 21, 'Bayes\' theorem with three coins'),
    (2022, 48, 'MSQ', 2, 'A, C', 10, 41, 'What is universally true of the transition probabilities of a three-state chain'),
    (2025, 13, 'MCQ', 1, 'A', 10, 12, 'Two balls drawn without replacement from two red and two blue'),
    (2025, 58, 'NAT', 2, '6.95 to 7.05', 10, 50, 'The expected sum of two fair dice'),
    (2025, 60, 'NAT', 2, '0.0', 10, 50, 'A joint probability table of two Bernoulli variables (covariance)'),
    # ---- Day 11: random variables and distributions
    (2019, 20, 'NAT', 1, '0.36 to 0.38', 11, 14, 'An exponential variable: a conditional probability (memorylessness)'),
    (2020, 54, 'NAT', 2, '0.299 to 0.301', 11, 18, 'A uniform variable, Y = 2X - 6: a conditional probability'),
    (2021, 3, 'MCQ', 1, 'B', 11, 9, 'The variance of Y = 2X + 3'),
    (2023, 36, 'MCQ', 2, 'B', 11, 24, 'The density of Y = h(X) for a standard normal X'),
    (2024, 33, 'NAT', 1, '0.50', 11, 25, 'The probability that one of two independent uniform variables exceeds the other'),
    # ---- Day 12: joint distributions and statistics
    (2022, 31, 'NAT', 1, '4.0', 12, 27, 'The median of a distribution read from a bar graph'),
    (2026, 38, 'MCQ', 2, 'A', 12, 35, 'The correlation of X with X + N and with X^2 + N'),
]

DAYS = {
    1: ('Math01_Linear_Algebra_Matrices_and_Linear_Systems.md', 'Matrices, determinants, rank, linear systems, vector spaces'),
    2: ('Math02_Eigenvalues_and_Eigenvectors.md', 'Eigenvalues and eigenvectors'),
    3: ('Math03_Differential_Calculus_Series_and_Taylor.md', 'Limits, derivatives, mean value theorems, series, Taylor series'),
    4: ('Math04_Integral_Calculus_and_Multiple_Integrals.md', 'Integrals, partial derivatives, multiple integrals'),
    5: ('Math05_First_Order_Differential_Equations.md', 'First-order differential equations'),
    6: ('Math06_Higher_Order_ODEs_and_PDEs.md', 'Higher-order linear ODEs, Euler-Cauchy, PDEs'),
    7: ('Math07_Vector_Analysis.md', 'Vector analysis'),
    8: ('Math08_Complex_Functions_and_Cauchys_Theorem.md', 'Analytic functions, Cauchy\'s theorem and formula'),
    9: ('Math09_Laurent_Series_and_Residues.md', 'Laurent series and residues'),
    10: ('Math10_Probability_Basics.md', 'Probability basics'),
    11: ('Math11_Random_Variables_and_Distributions.md', 'Random variables and distributions'),
    12: ('Math12_Joint_Distributions_and_Statistics.md', 'Joint distributions, correlation, statistics'),
}

# Questions of other sections that lean on an Engineering Mathematics skill.  They belong to Communications, Electromagnetics,
# Networks or Signals, and are NOT counted in the totals; the day note named in the last column shows the mathematics they use.
# (year, question, marks, what the question asks, key, day that teaches the skill)
ADJACENT = [
    (2019, 41, 2, 'an RC circuit with R(t) = R0 (1 - t/T): a linear first-order equation with a variable coefficient', '0.23 to 0.27', 5),
    (2020, 12, 1, 'the probability that a block of N independent bits is in error', 'D', 10),
    (2020, 22, 1, 'the value of alpha that maximises the entropy of a two-valued variable', '0.5', 3),
    (2021, 51, 2, 'the information gained by learning that a girl studies Commerce (Bayes, then -log2)', '3.320 to 3.325', 10),
    (2022, 62, 2, 'the probability that a (7,4) Hamming decoder fails on a binary symmetric channel', '0.84 to 0.86', 11),
    (2022, 65, 2, 'the charge in a region from the divergence of D (Gauss\'s law)', '0.48 to 0.52', 7),
    (2025, 49, 2, 'the total charge on a metal sheet with surface density 4 |y| (a double integral)', 'C', 4),
    (2026, 63, 2, 'the probability that a (7,4) Hamming decoder fails at a bit error rate of 0.1', '0.10 to 0.20', 11),
]
