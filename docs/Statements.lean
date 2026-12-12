import Mathlib

set_option autoImplicit false

#check (∀ (a b : ℝ) (ha : 0 < a) (hb : 0 < b), (a^2 / b^2 + b / (a + 3 * b)) ≥ 6 - 9 / (4:ℝ)^(1/3))

#check (∀ (n : ℕ) (x : ℕ → ℝ), ∀ i : ℕ, i ≤ n → x i ≥ 0 → ∑ i ∈ Finset.range n, (x i)^2 ≥ 0)

#check (∀ (ε : ℝ) (a : ℕ → ℝ) (N : ℕ) (hN : N > 1 + Real.log (1/ε)) (ha : ∀ n ≥ N, |a n - Real.sqrt 2| ≤ ε), ∀ n ≥ N, |a n - Real.sqrt 2| ≤ ε)

#check (∀ (x : ℝ), 2 * (Real.sin (150 * Real.pi / 180) - Real.sin (80 * Real.pi / 180)) = 1 - 2 * Real.sin (80 * Real.pi / 180))

#check (∀ (p : ℕ) (hp : p.Prime) (hp1 : p ≡ 1 [ZMOD 7]), ∃ m : ℕ, ((7 : ℤ)∣(m^3 + m^2 - 2*m - 1) % p))

#check (∀ (n : ℕ) (a : Fin n → ℝ) (ha : ∀ i, a i ∈ Set.Icc 0 1), ∑ i, (∏ j, if j ≠ i then Real.sqrt (a j ^ n) * Real.sqrt (1 - a i) else 0) ≤ 1)

#check (∀ (m n : ℕ) (x : Fin m → ℕ) (y : Fin n → ℕ) (hm : 0 < m) (hx : ∀ i, x i ∈ Set.Icc 1 n) (hy : ∀ j, y j ∈ Set.Icc 1 m) (h₁ : m ≤ n) (h₂ : ∑ i, x i < ∑ j, y j), ∃ (A : Finset (Fin m)) (B : Finset (Fin n)), A.Nonempty ∧ B.Nonempty ∧ ∑ i ∈ A, x i = ∑ j ∈ B, y j)

#check (∀ a b c : ℝ, a^2 + b^2 + c^2 ≥ 3 * (a^2 * b^2 * c^2)^((1:ℝ)/3))

#check (∀ (x y z : ℝ), (x + y + z > 0 ∧ x > 0 ∧ y > 0 ∧ z > 0) → 2 / (x + y) + 2 / (y + z) + 2 / (x + z) ≥ 9 / (x + y + z))

#check (∀ (a b c : ℝ) (ha : 0 < a) (hb : 0 < b) (hc : 0 < c), 1 / (4 * a) + 1 / (4 * b) + 1 / (4 * c) ≥ 1 / (2 * a + b + c) + 1 / (2 * b + c + a) + 1 / (2 * c + a + b))

#check (∀ (a : ℝ) (z : ℂ) (h : ∀ θ : ℝ, ‖(a + Real.cos θ) + (2 * a - Real.sin θ) * Complex.I‖ ≤ 2), -2 ≤ a ∧ a ≤ 2)

#check (∀ (n m : ℤ) (p : ℕ) (hp : p.Prime) (h : n = m * p), (n + p^2) / p = m + p)

#check (∀ (r n : ℕ) (hn : 0 < n), (Fintype.card {f : Fin r → Fin n // Function.Surjective f} : ℤ) = (∑ i ∈ Finset.range (n + 1), (-1 : ℤ)^i * n.choose i * (n - i)^r))

#check (∀ (n : ℕ) (a : Fin n → ℝ) (h : ∀ k : ℕ, ∏ i, (1 + (a i)^k) = 1), ∀ i, a i = 0)

#check (∀ (x : ℝ), ∑' n : ℕ, (n / 3 ^ n) = 3 / 4)

#check (∀ (n : ℕ), ∑ k ∈ Finset.Icc 2 (n+1), (Nat.choose k 2) = Nat.choose (n+2) 3)

#check (∀ (m n : ℤ), ∃ m n, (m+1)*(n-1) = (m-n+1)*(m-n-1))

#check (∀ (n : ℕ), (∏ i ∈ Finset.Icc 1 n, (10:ℝ)^((i:ℝ)/11)) > 100000 ↔ 11 ≤ n)

#check (∀ (a b c : ℝ) (ha : a ≥ 0) (hb : b ≥ 0) (hc : c ≥ 0) (ha3 : a^3 + 2 * b^3 + 2 * c^3 = a + 2 * b + 2 * c), a^2 + 2 * b^2 + 2 * c^2 ≤ 5)

#check (∀ (x y n : ℕ), x^n * y^n * (x^2 + y^2) ≤ x^n * y^n * ((x + y)^2 - 2 * x * y))

#check (∀ a b : ℝ, (a * b ≠ 0) → 1 / (2 * a ^ 2) + 1 / (2 * b ^ 2) ≥ 1 / |a * b|)

#check (Filter.Tendsto (fun n : ℕ => ∑ k ∈ Finset.Icc (n+1) (2*n), (1:ℝ)/k) Filter.atTop (nhds (Real.log 2)))

#check (∀ (n : ℕ) (a : ℕ → ℝ) (b : ℕ → ℝ), (∑ i ∈ Finset.range n, (a i - 1) ^ 2) + (1 / 2) * (∑ i ∈ Finset.range n, (a i - b i) ^ 2) ≥ 0)

#check (∀ (n : ℕ) (hn : 0 < n) (R : ℕ → ℝ) (hR : ∀ i, R i ≥ 1), ∑ i ∈ Finset.Icc 1 n, (R i / (R i + 1)) ≤
    (∏ i ∈ Finset.Icc 1 n, R i)^((1:ℝ)/n) * (∑ i ∈ Finset.Icc 1 n, (1 / (R i + 1))))

#check (∀ (x : ℝ) (hx : Real.tan x < 0), (Real.sin x ≠ 0 ∧ Real.cos x ≠ 0 ∧ Real.sin x * Real.cos x < 0))

#check (∀ (a b c : ℝ) (ha : 0 < a) (hb : 0 < b) (hc : 0 < c), (a / (b + c) + b / (c + a) + c / (a + b)) ≥ 3 / 2)

#check (∀ (k : ℕ) (h₁ : 0 < k) (h₂ : 2 * 2009 ≤ 3 ^ k), k >= 8)

#check (∀ (θ α β p q : ℝ) (hp : p = Real.cos (θ - α)) (hq : q = Real.sin (θ + β)), p^2 + q^2 - 2 * p * q * Real.sin (α + β) = Real.cos (α + β)^2)

#check (∀ (f : ℝ → ℝ), (∀ x y z:ℝ, (x*y+y*z+z*x=0 → f (x-y) + f (y-z) - f (z-x) = f (x+y+z))) ↔ ∃ c:ℝ, ∀ x:ℝ, f x = c)

#check (∀ (f : ℝ → ℝ) (hf : ∀ x y, f (f x ^ 2 + f y) = x * f x + y), f 0 = 0)

#check (∀ (a_i : ℝ), 1 + a_i ≥ 2 * Real.sqrt a_i ↔ (1 + a_i) / 2 ≥ Real.sqrt (1 * a_i))

#check (∀ (n : ℕ), Real.sqrt ((3 * n + 3) / (3 * n + 1)) ≤ (2 * n + 2) / (2 * n + 1))

#check (∀ (n : ℕ) (x y : ℝ) (hx : x > 0) (hy : y > x), (x:ℝ) ^ (1 / n) - (y:ℝ) ^ (1 / n) ≤ (y - x:ℝ) ^ (1 / n))

#check (∀ (a b c : ℝ) (ha : a > 0) (hb : b > 0) (hc : c > 0), (1 + 2 * a / (b + c)) * (1 + 2 * b / (c + a)) * (1 + 2 * c / (a + b)) ≥ 2)

#check (∀ n : ℕ, n >= 1 → (∏ k ∈ Finset.Icc 1 n, ((2 : ℝ) * k - 1) / (2 * k)) ≤ 1 / (Real.sqrt (3 * n + 1)))

#check (∑' k : ℕ, (k / 3 ^ k) = 3 / 4)

#check (Real.sin (Real.pi / 11) ≠ 0)

#check (∀ (a b c : ℝ) (ha : 0 < a) (hb : 0 < b) (hc : 0 < c), a^3 + b^3 + c^3 + 6 * (a^2 * b + b^2 * c + c^2 * a) ≥ 3 * (a * b^2 + b * c^2 + c * a^2) + 12 * a * b * c)

#check (∑ i ∈ Finset.range 2019, Nat.gcd i (2019 - i) = 6725)

#check (∀ (p q r : ℚ) (h : (p * q ^ 2) ^ (1 / 3) + (q * r ^ 2) ^ (1 / 3) + (r * p ^ 2) ^ (1 / 3) ≠ 0), (r * (p ^ 2 * q) ^ (1 / 3)) ^ 2 + (p * (q ^ 2 * r) ^ (1 / 3)) ^ 2 + (q * (r ^ 2 * p) ^ (1 / 3)) ^ 2 ∈ Set.range Rat.cast)

#check (∀ (x : ℤ), x ^ 3 ≡ x [ZMOD 3])

#check (∀ (a b c : ℝ) (ha : 0 < a) (hb : 0 < b) (hc : 0 < c), (a^3 + 2) * (b^3 + 2) * (c^3 + 2) ≤ (a^3 + b^3 + c^3 + 6)^3 / 27)

#check (∀ (x : ℝ) (k : ℕ) (h₁ : 1.4 < x ∧ x < 1.6) (h₂ : 3 ≤ k), ⌊x + 1 / k⌋ = 1)

#check (∀ (x : ℚ) (n : ℕ) (k : ℤ) (m : ℤ) (hx : x = k / m) (hm : m ≠ 0) (hkm : IsCoprime k m) (a : ℕ → ℤ), x^n + ∑ i ∈ Finset.range n, a i * x^i = 0 ↔ k^n + ∑ i ∈ Finset.range n, m^(n - i) * k^i * a i = 0)

#check (∀ (x : ℝ), ∑' i : ℕ, (i + 1) / (3^i) = 1)

#check (∀ (n : ℕ) (hn : 2 ≤ n), ∃ f : ℝ → ℝ, (∀ x, ∑ i ∈ Finset.range n, f (i * x) = 0 ↔ x = 0) ∧ (∀ x, f x = 0 ↔ x = 0))

#check (∀ (a b c : ℝ), 6 * a ^ 2 + (3 * a + b + c) * (a + b + c) = a ^ 2 + b ^ 2 + c ^ 2 + 2 * (2 * a ^ 2 + b * c) + 4 * a * (a + b + c))

#check (∀ (f : ℝ → ℝ) (hf : ∀ x, x ≠ 0 ∧ x ≠ 1 → f x + f ((1:ℝ) / (1 - x)) = (2 * x - 1) ^ 2 + f (1 - (1:ℝ) / x)), f 3 = 113 / 9)

#check (∀ (n : ℕ), ∑ k ∈ Finset.Icc 1 n, ((2:ℝ) + k) / ((k:ℝ) * (k + 1) * (k + 3)) = (1:ℝ) / 6 * (29 / 6 - 4 / ((n:ℝ) + 1) - 1 / ((n:ℝ) + 2) - 1 / ((n:ℝ) + 3)))

#check (∀ (n : ℕ) (a : ℕ → ℝ) (x : ℝ), ∃ y, y = (∑ i ∈ Finset.range (n+1), (a i * x ^ (i + 1) / (i + 1))))

#check (∑ i ∈ (Finset.Icc (2 : ℕ) 1007), ((1:ℝ) / (2 * i) - (1:ℝ) / (2 * i + 1)) ≤ (1:ℝ) / 6 - 1 / 4030 ∧ (1:ℝ) / 6 - 1 / 4030 ≤ (1:ℝ) / 6)

#check (∀ n : ℕ, 3 ∣ n ^ 3 - n + 3)

#check (∀ n ≥ 2, 6 ∣ n * (n + 1) * (n + 2))

#check (∀ x : ℝ, x^8 - x^5 + x^2 - x + 1 > 0)

#check (∀ (n : ℕ), ∑ k ∈ Finset.Icc 1 n, (Nat.choose k 1) = Nat.choose (n + 1) 2)

#check (∀ (a b c : ℝ) (ha : a > 0) (hb : b > 0) (hc : c > 0), a / (1 + a + a * b) + b / (1 + b + b * c) + c / (1 + c + c * a) ≤ 1)

#check (∀ n : ℕ, n ∈ ({1, 2, 3, 4} : Finset ℕ) → ∑ k ∈ Finset.Icc 1 n, (1 : ℝ) / k ^ 2 < 5 / 3)

#check (∀ (θ : ℝ), 2 * Real.cos θ ^ 2 - 1 = Real.cos θ ^ 2 - Real.sin θ ^ 2)

#check (∀ (n : ℕ) (hn : 1 < n) (a : Fin n → ℝ) (ha : Function.Injective a), ∑ i, (∏ j ∈ Finset.univ.erase i, (a i - a j))⁻¹ = 0)

#check (∀ (a d c : ℝ) (hc : 0 < c) (ha : 0 < a ∧ a < c) (hd : 0 < d ∧ d < c)
    (had : a * d < c^2), 0 < (a + d) / (1 + a * d / c^2) ∧ (a + d) / (1 + a * d / c^2) < c)

#check (∀ (a b : ℝ) (ha : 0 < a) (hb : 0 < b), (2:ℝ) ^ (2 * a) * a ^ a * b ^ b < (a + b) ^ (a + b) ↔ 2 * a * Real.log 2 + a * Real.log a + b * Real.log b - (a + b) * Real.log (a + b) < 0)

#check (∑' k : ℕ, (↑(k + 1))^2 / (4^(k + 1)) = 20 / 27)

#check (∀ a : ℝ, 1 ≤ a → (a + 1) ^ 2 / a ≥ 12 * (a ^ 2 + 2) / (a + 2) ^ 2)

#check (∀ (x : ℝ) (hx : x = 2^Real.logb 6 18 * 3^Real.logb 6 3), x = 6)

#check (∀ (x y z : ℝ), (x^4 + y^4 + z^4) + 2 * (x^2 * y^2 + y^2 * z^2 + z^2 * x^2) ≥ (2 * (x^3 * y + y^3 * z + z^3 * x)) + (x * y^3 + y * z^3 + z * x^3))

#check (∀ n : ℕ, 1 < n → ∑ k ∈ Finset.filter (fun k => Nat.gcd k n = 1) (Finset.Icc 1 n), 1 = Nat.totient n)

#check (∀ (n : ℕ), (∑' n : ℕ, (2 * n) / (4 ^ n)) = 2 / 3)

#check (∀ (x : ℝ) (hx : 0 < x ∧ x < Real.pi), (9 * (x ^ 2 * (Real.sin x) ^ 2) + 4) / (x * Real.sin x) ≥ 12)

#check (∀ (n : ℕ) (hn : Odd n), 11 ∣ (10 ^ n + (- 1) ^ (n + 1)))

#check (∀ (a b c : ℝ), 2 * (a ^ 4 + b ^ 4 + c ^ 4 + a ^ 2 * b * c + b ^ 2 * a * c + c ^ 2 * a * b) ≥ 2 * (a ^ 3 * b + a ^ 3 * c + b ^ 3 * a + b ^ 3 * c + c ^ 3 * a + c ^ 3 * b))

#check (∀ (a b : ℝ) (hab : 0 < a ∧ 0 < b), 1 / a ^ 2 + 1 / b ^ 2 + 1 / (a ^ 2 - a * b + b ^ 2) ≥ 3 / (a * b))

#check (∀ (x y z : ℝ) (hx : 0 < x) (hy : 0 < y) (hz : 0 < z), (x^3 + y^3 + z^3) / (x * y * z) ≥ 3 * ((x^6 + y^6 + z^6) / (x^3 * y^3 + y^3 * z^3 + z^3 * x^3))^(25/81))

#check (∀ (x0 : ℝ) (a b c d : ℝ) (n : ℕ) (f : ℕ → ℝ) (hf: f 0 = x0) (hf1: f (n+1) = (a * f n + b) / (c * f n + d)), f (n+1) = (a * f n + b) / (c * f n + d))

#check (∑ m ∈ Finset.range 16, ∑ n ∈ Finset.range (16 - m), (Nat.choose (m + n) m * Nat.choose 15 (m + n) * 5 ^ n) = ∑ m ∈ Finset.range 16, (Nat.choose 15 m * 6 ^ (15 - m)))

#check (∀ (a : ℤ), a^3 ≡ 1 [ZMOD 10] → a ≡ 1 [ZMOD 10])

#check (∀ (x : ℕ)
  (h₀ : 0 < x)
  (h₁ : x < 10000)
  (h₂ : (123^1000 % 10000) = 1)
  (h₃ : (123^9999 % 10000) = x), x = 9187)

#check (∀ (n i : ℕ) (x y : ℕ → ℕ) (h₁ : ∑ j ∈ Finset.range n, x j ≥ y i) (h₂ : y i ≥ x i ^ 2), x i ^ 2 * y i ≤ y i ^ 2 ∧ y i ^ 2 ≤ (∑ j ∈ Finset.range n, x j) ^ 2)

#check (∀ (a n : ℝ)
  (h₀ : 1 < a)
  (h₁ : 0 < n), 1 / (a - 1) - 1 / (a + n) + 1 / (a + n + 1)^2 ≤ 1 / (a - 1) - 1 / (a + n + 1) ↔ (a + n + 2) * (a + n) ≤ (a + n + 1)^2)

#check (∀ (x y z : ℝ), 2 * (x^2 + y^2) * (y^2 + z^2) * (z^2 + x^2) ≥ (x * y * (x + y) + y * z * (y + z) + z * x * (z + x) - 2 * x * y * z)^2)

#check (∀ x y z : ℝ, 2 * (x ^ 2 * y + y ^ 2 * z + z ^ 2 * x + x * y * z) ≥ (x + y) * (y + z) * (z + x) + (x - y) * (x - z) * (y - z))

#check (∀ (x y : ℝ) (hx : 0 < x) (hy : 0 < y) (h : x * y ^ 4 + 2 * x ^ 3 * y ^ 2 = 1), x + y ≥ (81 / 8 : ℝ) ^ (1 / 5))

#check (∀ n : ℕ, n^5 ≡ n [ZMOD 10])

#check (∀ (a b c : ℝ), (2 * a ^ 2 - b * c) ^ (1 / 3) + (2 * b ^ 2 - c * a) ^ (1 / 3) + (2 * c ^ 2 - a * b) ^ (1 / 3) ≥ 0)

#check (∀ (n : ℕ), ∑ i ∈ Finset.range (n+1), (Nat.choose n i * ∑ j ∈ Finset.range (i+1), Nat.choose i j) = 3^n)

#check (∀ a b c : ℝ,
    a^2 * b + b^2 * c + c^2 * a ≤ Real.sqrt ((a^2 + b^2 + c^2) * (a^2 * b^2 + b^2 * c^2 + c^2 * a^2)))

#check (∀ (a b c : ℝ) (ha : 0 < a) (hb : 0 < b) (hc : 0 < c), (a + b) / c + (b + c) / (2 * a) + (c + a) / b = 13 / 2 → a ≤ b + c)

#check (∀ (a b c : ℝ)
  (h₀ : 0 < a ∧ 0 < b ∧ 0 < c)
  (h₁ : 1 ≠ a ∧ 1 ≠ b ∧ 1 ≠ c)
  (h₂ : a + b + c ≠ 0)
  (h₃ : a * b * c ≠ 0)
  (h₄ : a + b + c / (1 / a + 1 / b + 1 / c) ≠ 0)
  (h₅ : 1 / a + 1 / b + 1 / c ≠ 0), a * b + b * c + c * a ≥ 3 * (a + b + c) / (1 / a + 1 / b + 1 / c) ↔ a^2 * b^2 + b^2 * c^2 + c^2 * a^2 ≥ a * b * c * (a + b + c))

#check (∀ (x y z : ℝ) (h : x*y*z = 1), 2 * (x^4 + y^4 + z^4) + x^2*y^2 + y^2*z^2 + z^2*x^2 ≥ 3 * (x^3*y + y^3*z + z^3*x))

#check (∀ (a b c : ℝ) (hx: a > 0 ∧ b > 0 ∧ c > 0) (hab : a + b > c) (hbc : b + c > a) (hca : a + c > b), (a - b) / (b + c) + (b - c) / (c + a) + (c - a) / (a + b) < 1 / 2)

#check (∀ a b : ℝ, ‖(a : ℂ) + b * Complex.I‖ = Real.sqrt (a ^ 2 + b ^ 2))

#check (∀ (n p : ℕ) (hp : p.Prime) (h : Nat.Coprime n p), ∃ P k : ℕ, P.Prime ∧ n * k + p = P)

#check (∀ (a : ℝ) (h : a * (2 * a ^ 2 - 1) = 0), a ∈ ({-Real.sqrt 2 / 2, 0, Real.sqrt 2 / 2} : Finset ℝ))

#check (∀ (a b c : ℝ) (ha : 0 < a) (hb : 0 < b) (hc : 0 < c), (a + b + c) / (b + c) + b / (c + a) + c / (a + b) ≥ 2)

#check (∀ (n : ℕ), ∑ k ∈ Finset.range (n+1), Nat.fib k ^ 2 = Nat.fib n * Nat.fib (n + 1))

#check (∀ (n : ℕ), ∑ k ∈ Finset.range (n+1), (k * (k + 3)) = n * (n + 1) * (n + 5) / 3)

#check (∀ a b c d : ℕ, a * 10 ^ 3 + b * 10 ^ 2 + c * 10 + d ≡ 0 [ZMOD 8] ↔ b * 10 ^ 2 + c * 10 + d ≡ 0 [ZMOD 8])

#check (∑ k ∈ (Finset.Icc 1 99), (k * (k + 1)) = 333300)

#check (∀ (a b c x y z : ℝ) (ha : 0 < a) (hb : 0 < b) (hc : 0 < c) (hx : 0 < x) (hy : 0 < y) (hz : 0 < z), (a^2 / x + b^2 / y + c^2 / z) ≥ (a + b + c)^2 / (x + y + z))

#check (∀ (k : ℕ), Real.sqrt (k + 1) ≤ 1 + k / (Real.sqrt k + 1))

#check (∀ (a b c : ℝ) (ha : a ≠ 0) (hb : b ≠ 0) (hc : c ≠ 0) (hab : a ^ 2-b ^ 2 = b*c) (hbc : b ^ 2-c ^ 2 = a*c), a ^ 2-c ^ 2 = a*b)

#check (∀ (a b c : ℝ) (ha : 0 < a) (hb : 0 < b) (hc : 0 < c), (a / (a + b + c) + 2 / 3) * (b / (a + b + c) + 2 / 3) * (c / (a + b + c) + 2 / 3) ≤ 1)

#check (∀ n, ∑ k ∈ Finset.range (n + 1), k ^ 2 = n * (n + 1) * (2 * n + 1) / 6)

#check (∀ (k : ℕ), (∃ x : ℕ, x^2 = k) ↔ (∃ x : ℕ, x = Real.sqrt k))

#check (∀ (a b c : ℝ), 3 * |a| + |a + 3 * b| + |5 * b + c| + 5 * |c| ≥ (28 / 19) * |a + b + 4 * c|)

#check ((∑ k ∈ Finset.Icc 11 2006, k)^2 ≡ 56 [MOD 100])

#check (∀ {p q r : ℝ} (hp : p > 0 ∧ q > 0 ∧ r > 0) (hpq : p + q + r = 1) (hpqr : p * q * r = 1), 12 * p * q * r ≥ 2 * (4 * q - p ^ 2) * (p ^ 2 - q))

#check (∀ (a b c : ℝ) (ha : a ∈ Set.Icc 0 1) (hb : b ∈ Set.Icc 0 1) (hc : c ∈ Set.Icc 0 1), a * b + b * c + c * a ≤ 2 * a * b * c + 1)

#check (∀ (a b c : ℝ) (ha : 0 < a) (hb : 0 < b) (hc : 0 < c) (habc : a * (a + 2 * b + c) = 2 * (b ^ 2 + 2 * c ^ 2)), (a / (2 * b + c) ≥ 1 / 3))

#check (∀ a b c : ℝ, 3 * (a^2 * b^2 + b^2 * c^2 + c^2 * a^2) + (a + b + c) * (a^3 + b^3 + c^3) ≥
    2 / 3 * (a^2 + b^2 + c^2) * (a + b + c)^2)

#check (∀ (β θ : ℝ), (Real.sin β + Real.cos θ + 1)^2 ≥ 2 * (Real.sin β + 1) * (Real.cos θ + 1) → Real.sin β ^ 2 ≥ Real.sin θ ^ 2)

#check (∀ (z w : ℂ) (h₁ : z + w = 8 + 6 * Complex.I) (h₂ : ‖z - w‖ = 4), ‖z‖^2 + ‖w‖^2 = 58)

