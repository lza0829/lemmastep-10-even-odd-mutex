namespace Lemmastep.MutexInduct

/-- 偶数归纳定义 -/
inductive Even : Nat → Prop where
  | zero : Even 0
  | succ_succ (n : Nat) : Even n → Even (n + 2)

/-- 奇数 -/
inductive Odd : Nat → Prop where
  | one : Odd 1
  | succ_succ (n : Nat) : Odd n → Odd (n + 2)

theorem even_zero : Even 0 := Even.zero

theorem odd_one : Odd 1 := Odd.one

/-- 缺口：偶加偶仍偶（需互斥归纳辅助） -/
theorem even_add_even_gap {a b : Nat} (ha : Even a) (hb : Even b) : Even (a + b) := by
  sorry

/-- 奇数构造反演：Odd x 要么是 1，要么由 Odd k 步进 +2 得到。 -/
theorem odd_inv {x : Nat} (ho : Odd x) : x = 1 ∨ ∃ k, x = k + 2 ∧ Odd k := by
  cases ho with
  | one => exact Or.inl rfl
  | succ_succ k hk => exact Or.inr ⟨k, rfl, hk⟩

/-- 偶奇互斥：同一自然数不能既偶又奇；对 Even 推导归纳，逐构造反演 Odd 推出矛盾。 -/
theorem even_odd_mutex_gap {n : Nat} (he : Even n) (ho : Odd n) : False :=
  Even.rec (motive := fun k _ => Odd k → False)
    (fun ho0 => by
      rcases odd_inv ho0 with (h | ⟨k, hk, _⟩) <;> omega)
    (fun m _hem ih ho' => by
      rcases odd_inv ho' with (h1 | ⟨k, hk, hok⟩)
      · omega
      · have hkm : k = m := by omega
        exact ih (hkm ▸ hok))
    he ho

end Lemmastep.MutexInduct
