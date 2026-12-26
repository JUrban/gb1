# Page 16: argument (state after round 3)

Notation: k' and n' are the successors of k and n (axioms of page 5). M is a positive real, i.e. a normal set of pairs.

* **S1** (r01–r04), completes the definition begun on page 15. (m_k,n_k) is a fundamental sequence for M if (1) (m_k,n_k) < (m_{k'},n_{k'}) for all k; (2) all pairs (m_k,n_k) occur in M (as a set); (3) every pair (m,n) occurring in M is exceeded by some (m_k,n_k). So the sequence is strictly increasing, below M and cofinal in it; its limit is M. `holds`
* **S2** (r06–r07): the decimal fraction is obtained as follows, 0 being added to the whole numbers. `holds`
* **S3** (r08–r10): to a real M take the greatest positive whole number a₀ with (a₀) < M, or 0 if there is none. It exists by axiom 6 and because a bounded set of numbers has a greatest element. `holds`
* **S4** (r10–r13): there is exactly one M₁ with (a₀) + M₁ = M (axioms 3 and 2); if a₀ = 0, M₁ = M, by the *stipulation* (0) + A = A, needed because (0) is not a positive real. And M₁ ≦ (1), since otherwise (a₀ + 1) < M. `holds` (round 1: the word before the formula had not been read)
* **S5** (r14–r15): take the greatest a₁ with (a₁) < (10)·M₁, or 0. Then a₁ < 10, as (10)M₁ ≦ (10). `holds`
* **S6** (r17): 10 M₁ = (a₁) + M₂, M₂ ≦ (1), and so on. `holds`
* **S7** (r18–r19): in this way one obtains *recursively*, uniquely, a sequence a₁, a₂, a₃, … of whole numbers, where 10 M_n = (a_n) + M_{n'}, M_{n'} ≦ (1), a_n < 10. `holds` (round 1: `conflict`, the noun as read is ungrammatical here; and M_n' has to be the M₂ of S6 when n = 1, hence the prime belongs to the index)
* **S8** (r20): a₀ may itself be written in the decimal system. This is *that* representation by the decimal fraction in which the period 0 is avoided (r21). Proof of the avoidance (mine): every M_n > 0; if a_n = 0 for all n ≥ N then M_{N+j} = 10^j M_N, which exceeds (1) by axiom 6, against M ≦ (1). `holds`
* **S9** (r21, r23–r26): likewise the binary fraction: a_n = 0 or 1, 2 M_n = (a_n) + M_{n'}, a_n being 0 or 1 according as 2 M_n ≦ (1) or > (1); beginning again with (a₀) + M₁ = M (r26). At 2M_n = (1): a_n = 0, M_{n'} = (1), then only ones: again no period 0. `holds`
* **S10** (r27–r31): formal comparison. 1)) a normal set is a function of two variables m, n with values 0, 1 and certain properties; 2)) a fundamental sequence is a pair of functions f(k) = m_k, g(k) = n_k, with certain properties: monotonically increasing, not increasing without bound (r29, inserted at the end of r31). 3)) follows on page 17. `holds`
