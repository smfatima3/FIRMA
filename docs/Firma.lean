import Mathlib

set_option autoImplicit false

theorem lean_workbook_plus_8738 (y₁ y₂ : ℝ)
    (h₁ : y₁ ^ 3 + y₁ = y₂ ^ 3 + y₂) : y₁ = y₂ := by
  have hp : 0 < y₁ ^ 2 + y₁ * y₂ + y₂ ^ 2 + 1 := by
    nlinarith [sq_nonneg (y₁ + y₂), sq_nonneg y₁, sq_nonneg y₂]
  have hz : (y₁ - y₂) * (y₁ ^ 2 + y₁ * y₂ + y₂ ^ 2 + 1) = 0 := by
    linear_combination h₁
  exact sub_eq_zero.mp ((mul_eq_zero.mp hz).resolve_right hp.ne')
#print axioms lean_workbook_plus_8738

theorem cubic_not_injective_complex :
    ¬ Function.Injective (fun z : ℂ => z ^ 3 + z) := by
  intro hinj
  have h : Complex.I = 0 := hinj (by
    change Complex.I ^ 3 + Complex.I = (0 : ℂ) ^ 3 + 0
    rw [pow_succ, Complex.I_sq]
    ring)
  exact Complex.I_ne_zero h
#print axioms cubic_not_injective_complex

theorem lean_workbook_plus_5399 (n : ℤ) : 8 ∣ n ∧ 5 ∣ n ↔ 40 ∣ n := by
  omega
#print axioms lean_workbook_plus_5399

theorem lean_workbook_plus_29010 (x : ℝ) : x^2 + x + 1 > 0 := by
  nlinarith [sq_nonneg (2*x + 1)]
#print axioms lean_workbook_plus_29010

theorem lean_workbook_plus_65923 : ⌊- Real.sqrt 17⌋ = -5 := by
  rw [Int.floor_eq_iff]
  have hs := Real.sq_sqrt (by norm_num : (0:ℝ) ≤ 17)
  norm_num
  constructor <;> nlinarith [Real.sqrt_nonneg 17]
#print axioms lean_workbook_plus_65923

theorem lean_workbook_plus_5441 (f : ℕ → ℕ) (h : f 0 = f 0 ^ 2) : f 0 = 0 ∨ f 0 = 1 := by
  by_cases hz : f 0 = 0
  · exact Or.inl hz
  · right
    have hp : 0 < f 0 := Nat.pos_of_ne_zero hz
    nlinarith
#print axioms lean_workbook_plus_5441

theorem lean_workbook_plus_1031 (x : ℝ) (hx : x > 0) : x + 1 / x ≥ 2 := by
  field_simp
  nlinarith [sq_nonneg (x - 1)]
#print axioms lean_workbook_plus_1031

theorem lean_workbook_plus_1263 (x y z : ℝ) :
  Real.sqrt ((x ^ 2 + y ^ 2 + z ^ 2) / 3) ≥ (x + y + z) / 3 := by
  apply Real.le_sqrt_of_sq_le
  nlinarith [sq_nonneg (x-y), sq_nonneg (y-z), sq_nonneg (z-x)]
#print axioms lean_workbook_plus_1263

theorem lean_workbook_plus_5456 (x : ℂ) (hx1 : x^2 + x + 1 = 0) (hx2 : x^3 = 1) : x^2015 + x^2016 = -x := by
  rw [show 2015 = 3*671 + 2 by decide, show 2016 = 3*672 by decide, pow_add, pow_mul, pow_mul, hx2,one_pow,one_pow]
  linear_combination hx1
#print axioms lean_workbook_plus_5456

theorem lean_workbook_plus_6366 (x y : ℝ) (hx : 0 < x) (hy : 0 < y) : (x^3 + y^3) / (x^2 + x * y + y^2) - (x + y) / 3 = 2 * (x + y) * (x - y)^2 / (3 * (x^2 + x * y + y^2)) ∧ 2 * (x + y) * (x - y)^2 / (3 * (x^2 + x * y + y^2)) >= 0 := by
  constructor
  · field_simp
    <;> ring
  · positivity
#print axioms lean_workbook_plus_6366

theorem lean_workbook_plus_6373 (a b : ℝ) : (a^4 + 1) * (1 + b^4) ≥ (a^2 + b^2)^2 := by
  nlinarith [sq_nonneg (a^2 * b^2 - 1)]
#print axioms lean_workbook_plus_6373

theorem lean_workbook_plus_6629 (x : ℕ) (hx : x = 9) : (x + 1)^10 = 10000000000 := by
  subst x
  norm_num
#print axioms lean_workbook_plus_6629

theorem lean_workbook_plus_6938 :
    (∑ x ∈ Finset.Icc 1 26, (x * (53 - x))) = (∑ x ∈ Finset.Icc 1 26, (53 * x)) - (∑ x ∈ Finset.Icc 1 26, x ^ 2) ∧
    (∑ x ∈ Finset.Icc 1 26, (x * (53 - x))) = 12402 := by
  decide
#print axioms lean_workbook_plus_6938

theorem lean_workbook_plus_7236 : ∃ a z : ℤ, 6*a+1=5*z := by
  exact ⟨4, 5, by norm_num⟩
#print axioms lean_workbook_plus_7236

theorem lean_workbook_plus_9919 : √((-4 : ℝ) ^ 2) = 4 := by
  norm_num
#print axioms lean_workbook_plus_9919

theorem lean_workbook_plus_11093  (x y : ℝ) :
  Real.sqrt (x^2 + x * y + y^2) ≥ Real.sqrt (3 * x * y) := by
  apply Real.sqrt_le_sqrt
  nlinarith [sq_nonneg (x - y)]
#print axioms lean_workbook_plus_11093

theorem lean_workbook_plus_12670 {a b c : ℝ} (ha : a ∈ Set.Icc 1 2) (hb : b ∈ Set.Icc 1 2) (hc : c ∈ Set.Icc 1 2) : 2 * (a * b + b * c + c * a) ≥ a ^ 2 + b ^ 2 + c ^ 2 + a + b + c := by
  rcases ha with ⟨ha,ha'⟩
  rcases hb with ⟨hb,hb'⟩
  rcases hc with ⟨hc,hc'⟩
  nlinarith [mul_nonneg (sub_nonneg.mpr ha) (sub_nonneg.mpr hb),mul_nonneg (sub_nonneg.mpr hb) (sub_nonneg.mpr hc),mul_nonneg (sub_nonneg.mpr hc) (sub_nonneg.mpr ha)]
#print axioms lean_workbook_plus_12670

theorem lean_workbook_plus_14673 (x : ℝ) (hx: 1<x ∧ x<2) : 2 < x + 2 / x ∧ x + 2 / x < 3 := by
  obtain ⟨ha,hb⟩ := hx
  have hp : 0 < x := by linarith
  have h : x * (x + 2 / x) = x^2 + 2 := by field_simp
  constructor
  · apply (mul_lt_mul_iff_right₀ hp).mp
    nlinarith [sq_nonneg (x-1)]
  · apply (mul_lt_mul_iff_right₀ hp).mp
    nlinarith
#print axioms lean_workbook_plus_14673

theorem lean_workbook_plus_15188 : 4^31 * 4 ≡ 4^32 [ZMOD 12] := by
  norm_num [Int.ModEq]
#print axioms lean_workbook_plus_15188

theorem lean_workbook_plus_15864 : ∀ a b : ℝ, 1 + |a| + |b| ≠ 0 ∧ 1 + |a| ≠ 0 ∧ 1 + |b| ≠ 0 →
  |a| / (1 + |a| + |b|) + |b| / (1 + |a| + |b|) ≤ |a| / (1 + |a|) + |b| / (1 + |b|) := by
  intro a b _
  apply add_le_add
  · exact div_le_div_of_nonneg_left (abs_nonneg _) (by positivity) (by linarith [abs_nonneg b])
  · exact div_le_div_of_nonneg_left (abs_nonneg _) (by positivity) (by linarith [abs_nonneg a])
#print axioms lean_workbook_plus_15864

theorem lean_workbook_plus_15958 (n : ℤ) : 3 ∣ n ^ 3 - n := by
  have h : n % 3 = 0 ∨ n % 3 = 1 ∨ n % 3 = 2 := by omega
  obtain ⟨k, hk⟩ : ∃ k, n = n % 3 + 3 * k := ⟨n / 3, by omega⟩
  rcases h with h|h|h
  · use 9*k^3-k
    rw [hk,h]
    ring
  · use 9*k^3+9*k^2+2*k
    rw [hk,h]
    ring
  · use 9*k^3+18*k^2+11*k+2
    rw [hk,h]
    ring
#print axioms lean_workbook_plus_15958

theorem lean_workbook_plus_16474 (a k : ℤ) : (3 * k ^ 2 + 11 * k + a - 9 = 3 * k ^ 2 + k + 3 - 2 * a) ↔ 3 * a + 10 * k = 12 := by
  constructor <;> intro h <;> linarith
#print axioms lean_workbook_plus_16474

theorem lean_workbook_plus_16613 (a : ℝ) (ha : 0 < a) (z : ℂ) (hz : z ≠ 0) (h : ‖z + 1/z‖ = a) : ‖z‖ ∈ Set.Ioi 0 ∪ Set.Ioi a := by
  exact Or.inl (norm_pos_iff.mpr hz)
#print axioms lean_workbook_plus_16613

theorem lean_workbook_plus_17443 (a b c : ℝ) (hx: a > 0 ∧ b > 0 ∧ c > 0) (hab : a + b > c) (hbc : b + c > a) (hca : a + c > b) : a^3 + b^3 + c^3 < (a + b + c) * (a * b + b * c + c * a) := by
  obtain ⟨ha,hb,hc⟩ := hx
  nlinarith [mul_pos (sq_pos_of_pos ha) (sub_pos.mpr hbc), mul_pos (sq_pos_of_pos hb) (sub_pos.mpr hca), mul_pos (sq_pos_of_pos hc) (sub_pos.mpr hab), mul_pos (mul_pos ha hb) hc]
#print axioms lean_workbook_plus_17443

theorem lean_workbook_plus_18562 (a b c d x y : ℝ) : (b^2 + d^2) * x^2 - 2 * (a * b + c * d) * x * y + (a^2 + c^2) * y^2 ≥ 0 := by
  nlinarith [sq_nonneg (b*x-a*y), sq_nonneg (d*x-c*y)]
#print axioms lean_workbook_plus_18562

theorem lean_workbook_plus_23841 (a b c s A B C : ℕ → ℕ) (hA : A = b + c) (hB : B = a + c) (hC : C = a + b) (hs : s = a + b + c) : a^2 + b^2 + c^2 + s^2 = A^2 + B^2 + C^2 := by
  rw [hA,hB,hC,hs]
  ring
#print axioms lean_workbook_plus_23841

theorem lean_workbook_plus_24916 (y : ℝ) (hy : 1 ≤ y) : y ^ (y - 1) ≥ 1 := by
  exact Real.one_le_rpow hy (by linarith)
#print axioms lean_workbook_plus_24916

theorem lean_workbook_plus_24949 (x y z r : ℝ) (u v w : ℝ) (h1 : u^2 + v^2 + w^2 = 1) (h2 : x = r * u) (h3 : y = r * v) (h4 : z = r * w) : x^2 + y^2 + z^2 = r^2 := by
  rw [h2,h3,h4]
  linear_combination r^2 * h1
#print axioms lean_workbook_plus_24949

theorem lean_workbook_plus_25788 (a b c : ℝ) : (b - c) ^ 2 * (c - a) ^ 2 * (a - b) ^ 2 / (2 * a ^ 2 * b ^ 2 * c ^ 2) ≥ 0 := by
  positivity
#print axioms lean_workbook_plus_25788

theorem lean_workbook_plus_29281 (a b c : ℝ) (hab : a + b + c = 0) : (a^2 + b^2 + c^2)^3 - 54 * a^2 * b^2 * c^2 = 2 * (a - b)^2 * (b - c)^2 * (c - a)^2 := by
  have h : c = -a-b := by linarith
  rw [h]
  ring
#print axioms lean_workbook_plus_29281

theorem lean_workbook_plus_29636 (a b c : ℤ) (h : a + b + c ≠ 0) (habc : a + b + c ∣ a^2 + b^2 + c^2) : ∃ n : ℕ, a + b + c ∣ a^n + b^n + c^n := by
  exact ⟨2,habc⟩
#print axioms lean_workbook_plus_29636

theorem lean_workbook_plus_29800 (k : ℤ) (h : k % 2 = 1) : ∃ n : ℤ, k ^ 2 = 8 * n + 1 := by
  obtain ⟨l,hl⟩ : ∃ l, k = 2*l+1 := ⟨k/2, by omega⟩
  rcases show l%2=0 ∨ l%2=1 from by omega with e | e
  · obtain ⟨a,ha⟩ : ∃ a, l=2*a := ⟨l/2,by omega⟩
    exact ⟨2*a^2+a,by rw [hl,ha];ring⟩
  · obtain ⟨a,ha⟩ : ∃ a, l=2*a+1 := ⟨l/2,by omega⟩
    exact ⟨2*a^2+3*a+1,by rw [hl,ha];ring⟩
#print axioms lean_workbook_plus_29800

theorem lean_workbook_plus_30088 : ∀ n m : ℤ, Odd n ∧ Odd m → Even (n - m) := by
  rintro n m ⟨⟨k, hk⟩, ⟨l, hl⟩⟩
  exact ⟨k-l, by omega⟩
#print axioms lean_workbook_plus_30088

theorem lean_workbook_plus_31615 : ∀ n:ℕ, (10^n + 3) % 3 = 1 := by
  intro n
  induction n with
  | zero => decide
  | succ n ih => rw [pow_succ]; omega
#print axioms lean_workbook_plus_31615

theorem lean_workbook_plus_32004 : (2 * Real.sqrt 3 - 2) > Real.sqrt 2 := by
  have a := Real.sq_sqrt (by norm_num : (0:ℝ) ≤ 3)
  have b := Real.sq_sqrt (by norm_num : (0:ℝ) ≤ 2)
  nlinarith [Real.sqrt_nonneg 3, Real.sqrt_nonneg 2, sq_nonneg (Real.sqrt 3 - 1.7), sq_nonneg (Real.sqrt 2 - 1.42)]
#print axioms lean_workbook_plus_32004

theorem lean_workbook_plus_33526 (x y : ℤ) : x^2 - y^2 = (x + y) * (x - y) := by
  ring
#print axioms lean_workbook_plus_33526

theorem lean_workbook_plus_33783 : ContinuousAt (fun x : ℝ => x^2) 3 := by
  fun_prop
#print axioms lean_workbook_plus_33783

theorem lean_workbook_plus_34137 (x : ℚ) (hx : x = 7 / 25) : x = 0.28 := by
  rw [hx]
  norm_num
#print axioms lean_workbook_plus_34137

theorem lean_workbook_plus_34371 : ∀ a b : ℝ,  Real.sqrt (a ^ 2 - a * b + b ^ 2) ≥ (a + b) / 2 ↔ (a - b) ^ 2 ≥ 0 := by
  intro a b
  constructor
  · exact fun _ => sq_nonneg _
  · intro _
    apply Real.le_sqrt_of_sq_le
    nlinarith [sq_nonneg (a-b)]
#print axioms lean_workbook_plus_34371

theorem lean_workbook_plus_37435 (x : ℝ) : x + 2 < 0 ↔ x < -2 := by
  constructor <;> intro h <;> linarith
#print axioms lean_workbook_plus_37435

theorem lean_workbook_plus_37830 (x : ℝ) (hx : |x - 4| < 1) : 1 / |x + 4| ≤ 1 / 7 := by
  rw [abs_lt] at hx
  apply one_div_le_one_div_of_le (by norm_num)
  exact le_trans (by linarith : (7:ℝ) ≤ x+4) (le_abs_self _)
#print axioms lean_workbook_plus_37830

theorem lean_workbook_plus_40170 (n : ℕ) :
    ∃ k : ℤ, (2 - Real.sqrt 3)^n + (2 + Real.sqrt 3)^n = 2 * (k : ℝ) := by
  let w := 2 - Real.sqrt 3
  let z := 2 + Real.sqrt 3
  have ht : w * z = 1 := by
    dsimp [w,z]
    nlinarith [Real.sq_sqrt (show (0:ℝ) ≤ 3 by norm_num)]
  have hu : w + z = 4 := by dsimp [w,z]; ring
  change ∃ k : ℤ, w^n + z^n = 2 * (k : ℝ)
  induction n using Nat.twoStepInduction with
  | zero => exact ⟨1, by norm_num⟩
  | one => exact ⟨2, by norm_num; linarith⟩
  | more n h0 h1 =>
    obtain ⟨k,hk⟩ := h0
    obtain ⟨l,hl⟩ := h1
    refine ⟨4*l - k, ?_⟩
    push_cast
    linear_combination 4 * hl - hk + (w^(n+1) + z^(n+1)) * hu - (w^n+z^n)*ht
#print axioms lean_workbook_plus_40170

theorem lean_workbook_plus_40829 (n j : ℕ) (h₁ : 2 * j + 1 > n) : Nat.choose n (2 * j + 1) = 0 := by
  exact Nat.choose_eq_zero_of_lt h₁
#print axioms lean_workbook_plus_40829

theorem lean_workbook_plus_41280 : 2^36 ≡ 736 [MOD 1000] := by
  decide
#print axioms lean_workbook_plus_41280

theorem lean_workbook_plus_42255 (f : ℝ → ℝ) (hf : ∀ x y, f (x + y) = f x * f y) (h : f 0 ≠ 0) : ∀ x, f (-x) = 1 / f x := by
  intro x
  have hf0 : f 0 = 1 := by
    have := hf 0 0
    rw [add_zero] at this
    exact mul_left_cancel₀ h (by simpa using this.symm)
  have he := hf (-x) x
  rw [neg_add_cancel, hf0] at he
  exact (eq_div_iff (right_ne_zero_of_mul_eq_one he.symm)).2 he.symm
#print axioms lean_workbook_plus_42255

theorem lean_workbook_plus_42805 (x y : ℝ) : (1 + x + y) ^ 2 ≥ 3 * (x + y + x * y) := by
  nlinarith [sq_nonneg (x - y), sq_nonneg (x - 1), sq_nonneg (y - 1)]
#print axioms lean_workbook_plus_42805

theorem lean_workbook_plus_43618 (x : ℝ) : (∑ i ∈ Finset.range 10, x^i) = (1 + x + x^2 + x^3 + x^4 + x^5 + x^6 + x^7 + x^8 + x^9) := by
  simp [Finset.sum_range_succ]
#print axioms lean_workbook_plus_43618

theorem lean_workbook_plus_46069 (n : ℕ) (x : Fin n → ℝ) :
    ∃ ε : Fin n → ℝ, (∀ i, ε i = 1 ∨ ε i = -1) ∧
      (∑ i, ε i * x i) ^ 2 ≤ ∑ i, (x i) ^ 2 := by
  suffices h : ∀ s : Finset (Fin n), ∃ ε : Fin n → ℝ, (∀ i, ε i = 1 ∨ ε i = -1) ∧
      (∑ i ∈ s, ε i * x i) ^ 2 ≤ ∑ i ∈ s, (x i) ^ 2 from h Finset.univ
  intro s
  induction s using Finset.induction_on with
  | empty => exact ⟨fun _ => 1, fun _ => Or.inl rfl, by simp⟩
  | @insert i s hi ih =>
    obtain ⟨ε,hε,hs⟩ := ih
    obtain ⟨a,ha,hle⟩ : ∃ a : ℝ, (a = 1 ∨ a = -1) ∧
        a * x i * (∑ j ∈ s, ε j * x j) ≤ 0 := by
      rcases le_total (x i * (∑ j ∈ s, ε j * x j)) 0 with h|h
      · exact ⟨1, Or.inl rfl, by simpa⟩
      · exact ⟨-1, Or.inr rfl, by simpa⟩
    refine ⟨Function.update ε i a, ?_, ?_⟩
    · intro j
      by_cases hij : j = i
      · subst j; simpa using ha
      · simpa [hij] using hε j
    · have eq : (∑ j ∈ s, Function.update ε i a j * x j) = ∑ j ∈ s, ε j * x j := by
        apply Finset.sum_congr rfl
        intro j hj
        rw [Function.update_of_ne (show j ≠ i from fun he => hi (he ▸ hj))]
      rw [Finset.sum_insert hi, Finset.sum_insert hi, Function.update_self, eq]
      rcases ha with rfl|rfl <;> nlinarith
#print axioms lean_workbook_plus_46069

theorem lean_workbook_plus_46338 (a b : ℝ) (ha : 0 < a) (hb : 0 < b) : 2 * (a ^ 4 + b ^ 4) + 17 > 16 * a * b := by
  nlinarith [sq_nonneg (a^2 - b^2), sq_nonneg (a*b - 2)]
#print axioms lean_workbook_plus_46338

theorem lean_workbook_plus_47302 (a b : ℝ) : |a| - |b| ≤ |a + b| ∧ |a + b| ≤ |a| + |b| := by
  constructor
  · have h := abs_add_le (a+b) (-b)
    rw [add_neg_cancel_right, abs_neg] at h
    linarith
  · exact abs_add_le a b
#print axioms lean_workbook_plus_47302

theorem lean_workbook_plus_47346 (a : ℤ) (h : a % 2 = 0 ∨ a % 2 = 1) : 3 ∣ a ∨ 3 ∣ (a + 2) ∨ 3 ∣ (a + 4) := by
  omega
#print axioms lean_workbook_plus_47346

theorem lean_workbook_plus_48427 : ∀ c : ℝ, (c - 1) ^ 2 * (71 * c ^ 2 + 2 * c + 631) ≥ 0 := by
  intro c
  apply mul_nonneg (sq_nonneg _)
  nlinarith [sq_nonneg (c + 1), sq_nonneg c]
#print axioms lean_workbook_plus_48427

theorem lean_workbook_plus_48533 : ∀ n : ℕ, ∑ i ∈ Finset.range n, Real.sqrt i ≤ n * Real.sqrt n := by
  intro n
  calc
    _ ≤ ∑ _i ∈ Finset.range n, Real.sqrt n := by
      exact Finset.sum_le_sum fun i hi => Real.sqrt_le_sqrt (by exact_mod_cast (Finset.mem_range.mp hi).le)
    _ = _ := by simp
#print axioms lean_workbook_plus_48533

theorem lean_workbook_plus_48825 (k : ℝ) : k^2 - 20 * k + 100 ≥ 0 := by
  nlinarith [sq_nonneg (k-10)]
#print axioms lean_workbook_plus_48825

theorem lean_workbook_plus_49099 :
  (7^2011) % 100 = 43 := by
  change 7^2011 ≡ 43 [MOD 100]
  have h : 7^4 ≡ 1 [MOD 100] := by decide
  rw [show 2011 = 4 * 502 + 3 from rfl, pow_add, pow_mul]
  have hp := (h.pow 502).mul_right (7^3)
  have h1 : (1:ℕ)^502 * 7^3 = 7^3 := by simp
  rw [h1] at hp
  exact hp.trans (by decide)
#print axioms lean_workbook_plus_49099

theorem lean_workbook_plus_49259 (a b x y : ℝ) (h₁ : a + b = x) (h₂ : a * b = y) (h₃ : a^2 + b^2 = a + b) : x^2 - 2*y = x := by
  rw [← h₁, ← h₂]
  linarith
#print axioms lean_workbook_plus_49259

theorem lean_workbook_plus_49857 (n : ℕ) : ∑ k ∈ Finset.range (n + 1), (2 : ℕ) ^ k * (n.choose k) = (3 : ℕ) ^ n := by
  simpa [mul_comm] using (add_pow (2:ℕ) 1 n).symm
#print axioms lean_workbook_plus_49857

theorem lean_workbook_plus_50128 (x y z : ℝ) : x^2 + y^2 + 12 * z^2 + 1 - 4 * z * (x + y + 1) = (x - 2 * z)^2 + (y - 2 * z)^2 + (2 * z - 1)^2 ∧ (x - 2 * z)^2 + (y - 2 * z)^2 + (2 * z - 1)^2 >= 0 := by
  constructor
  · ring
  · positivity
#print axioms lean_workbook_plus_50128

theorem lean_workbook_plus_50338 (a b c : ℝ) : |a^3| ≤ b * c → a^6 + b^6 + c^6 ≤ b^6 + c^6 + b^2 * c^2 := by
  intro h
  have hs := pow_le_pow_left₀ (abs_nonneg _) h 2
  rw [sq_abs] at hs
  nlinarith
#print axioms lean_workbook_plus_50338

theorem lean_workbook_plus_51867 : √2 + √3 = √(2 + 3 + 2 * Real.sqrt 6) := by
  symm
  apply (Real.sqrt_eq_iff_eq_sq (by positivity) (by positivity)).2
  rw [show (6:ℝ) = 2 * 3 by norm_num,Real.sqrt_mul (by norm_num : (0:ℝ) ≤ 2)]
  nlinarith [Real.sq_sqrt (by norm_num : (0:ℝ) ≤ 2), Real.sq_sqrt (by norm_num : (0:ℝ) ≤ 3)]
#print axioms lean_workbook_plus_51867

theorem lean_workbook_plus_53425 (x : ℝ) : x^2 - x + 1 / 4 ≥ 0 := by
  nlinarith [sq_nonneg (2*x-1)]
#print axioms lean_workbook_plus_53425

theorem lean_workbook_plus_53539 (n : ℕ) : (∑ k ∈ Finset.Icc 1 n, (1 : ℝ)/(2 * k)) = (1:ℝ)/2 * ∑ k ∈ Finset.Icc 1 n, (1:ℝ)/k := by
  simp only [Finset.mul_sum]
  apply Finset.sum_congr rfl
  intro k hk
  ring
#print axioms lean_workbook_plus_53539

theorem lean_workbook_plus_53900 : ∑ k ∈ Finset.Icc 11 20, ((k:ℕ)^2 + 1) = 2495 := by
  decide
#print axioms lean_workbook_plus_53900

theorem lean_workbook_plus_53984 (a b c : ℝ) : a^3 + b^3 + c^3 = 3 * a * b * c + (a + b + c) * (a^2 + b^2 + c^2 - a * b - b * c - c * a) := by
  ring
#print axioms lean_workbook_plus_53984

theorem lean_workbook_plus_55030 : ∀ x y : ℝ, 3 * (x ^ 2 + x * y + y ^ 2) ≥ (9 / 4) * (x + y) ^ 2 := by
  intro x y
  nlinarith [sq_nonneg (x-y)]
#print axioms lean_workbook_plus_55030

theorem lean_workbook_plus_55874 (x y z : ℝ) :
  (x + y + z) / 3 ≤ Real.sqrt ((x ^ 2 + y ^ 2 + z ^ 2) / 3) := by
  apply Real.le_sqrt_of_sq_le
  nlinarith [sq_nonneg (x-y), sq_nonneg (y-z), sq_nonneg (z-x)]
#print axioms lean_workbook_plus_55874

theorem lean_workbook_plus_56586 (G : Type*) [CommGroup G] (H : Subgroup G) : H.Normal := by
  infer_instance
#print axioms lean_workbook_plus_56586

theorem lean_workbook_plus_57279 (x : ℝ) : 3 * x - 5 < 7 ↔ x < 4 := by
  constructor <;> intro h <;> linarith
#print axioms lean_workbook_plus_57279

theorem lean_workbook_plus_58382 (x y : ℤ) (h : x^2 + y^2 = 884) : x + y ≤ 42 := by
  nlinarith [sq_nonneg (x-y)]
#print axioms lean_workbook_plus_58382

theorem lean_workbook_plus_58886 (a b : ℝ) (h₁ : a > b) (h₂ : b > 0) : Real.sqrt a > Real.sqrt b := by
  exact Real.sqrt_lt_sqrt (by linarith) h₁
#print axioms lean_workbook_plus_58886

theorem lean_workbook_plus_59156 : ∀ a b : ℝ, a > 0 ∧ b > 0 ∧ a^2 + b^2 = 1 → 1 < a + b ∧ a + b ≤ Real.sqrt 2 := by
  rintro a b ⟨ha,hb,h⟩
  constructor
  · nlinarith [mul_pos ha hb]
  · rw [Real.le_sqrt (by positivity) (by norm_num)]
    nlinarith [sq_nonneg (a-b)]
#print axioms lean_workbook_plus_59156

theorem counterexample_59662 : ¬ (∀ x : ℝ, x ≤ 3 → 28 * x ^ 2 - 33 * x - 267 ≤ 0) := by
  push Not
  exact ⟨-3, by norm_num, by norm_num⟩
#print axioms counterexample_59662

theorem lean_workbook_plus_62586 : 10110 ≡ 6 [ZMOD 8] := by
  decide
#print axioms lean_workbook_plus_62586

theorem lean_workbook_plus_65968 (x y : ℝ) : 5 * (x ^ 2 + y ^ 2) ^ 2 ≤ 4 + (x + y) ^ 4 ↔ x ^ 4 + y ^ 4 + x ^ 2 * y ^ 2 ≤ 1 + x ^ 3 * y + x * y ^ 3 := by
  constructor <;> intro h <;> linarith
#print axioms lean_workbook_plus_65968

theorem lean_workbook_plus_67890 (a b : ℝ) (h₁ : b - a = 1 ∨ b - a = 2) : |a - b| ≤ 2 := by
  rw [abs_le]
  rcases h₁ with h | h <;> constructor <;> linarith
#print axioms lean_workbook_plus_67890

theorem lean_workbook_plus_68270 : ∑ k ∈ Finset.Icc 1 4, k = 10 := by
  decide
#print axioms lean_workbook_plus_68270

theorem lean_workbook_plus_71974  (x : ℝ)
  (h₀ : 2 * Real.sqrt 2 ≤ x) :
  3 * x - 2 ≥ 6 * Real.sqrt 2 - 2 := by
  linarith
#print axioms lean_workbook_plus_71974

theorem lean_workbook_plus_74095 (n : ℕ) (a : ℕ → ℝ) : 4 * ∑ i ∈ Finset.range n, (a i - 1 / 2)^2 ≥ 0 := by
  apply mul_nonneg (by norm_num)
  exact Finset.sum_nonneg fun _ _ => sq_nonneg _
#print axioms lean_workbook_plus_74095

theorem lean_workbook_plus_74363 : ∃ f : ℝ → ℝ, ∀ x ∈ Set.Icc 0 (1 / 8), f x = 0 ∧ ∀ x ≥ 1 / 8, f x = (8 * x - 1) / 14 := by
  refine ⟨fun x => max 0 ((8*x-1)/14), ?_⟩
  intro x hx
  exact ⟨max_eq_left (by linarith [hx.2]), fun y hy => max_eq_right (by linarith)⟩
#print axioms lean_workbook_plus_74363

theorem lean_workbook_plus_74744 (a b c : ℝ) (ha : a ≠ 0) (hb : b ≠ 0) (hc : c ≠ 0) (hab : a + b + c = 0) : (a^3 + b^3 + c^3 + a^2 - b^2 - c^2) / (b * c) = 3 * a + 2 := by
  apply (div_eq_iff (mul_ne_zero hb hc)).2
  have h : a = -b-c := by linarith
  rw [h]
  ring
#print axioms lean_workbook_plus_74744

theorem lean_workbook_plus_74798 (a b c d : ℝ) : (a > 0 ∧ b > 0 ∧ c > 0 ∧ d > 0 ∧ a ≠ 1 ∧ c ≠ 1) → (Real.logb a b) * (Real.logb c d) = (Real.logb a d) * (Real.logb c b) := by
  intro _
  simp only [Real.logb]
  ring
#print axioms lean_workbook_plus_74798

theorem lean_workbook_plus_77210 : 1 + Real.sqrt 6 = Real.sqrt (1 + 6 + 2 * Real.sqrt 6) := by
  symm
  apply (Real.sqrt_eq_iff_eq_sq (by positivity) (by positivity)).2
  nlinarith [Real.sq_sqrt (by norm_num : (0:ℝ) ≤ 6)]
#print axioms lean_workbook_plus_77210

theorem lean_workbook_plus_79556 (a b c : ℝ) (h₁ : a ≥ b ∧ b ≥ c ∧ c ≥ a) (k : ℕ) :
  (a - b)^(2 * k + 1) + (b - c)^(2 * k + 1) + (c - a)^(2 * k + 1) ≤ 0 := by
  obtain ⟨h,h',h''⟩ := h₁
  have eq : a = b := by linarith
  have eq' : b = c := by linarith
  simp [eq,eq']
#print axioms lean_workbook_plus_79556

theorem lean_workbook_plus_79778 (a : ℝ) : a^2 * (1 - Real.pi / 4) = a^2 - a^2 * Real.pi / 4 := by
  ring
#print axioms lean_workbook_plus_79778

theorem lean_workbook_plus_81491 (a b c : ℝ) (ha : 1 / 2 ≤ a ∧ a ≤ 1) (hb : 1 / 2 ≤ b ∧ b ≤ 1) (hc : 1 / 2 ≤ c ∧ c ≤ 1) : a * b + b * c + c * a + 3 / 4 ≥ a + b + c := by
  nlinarith [mul_nonneg (sub_nonneg.mpr ha.1) (sub_nonneg.mpr hb.1), mul_nonneg (sub_nonneg.mpr hb.1) (sub_nonneg.mpr hc.1), mul_nonneg (sub_nonneg.mpr hc.1) (sub_nonneg.mpr ha.1)]
#print axioms lean_workbook_plus_81491
