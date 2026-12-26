# Page 60 (S. 58)
The page continues S. 57 (page 109), where P = product over i of (1 + 1/p_i + ... + 1/p_i^(n_i)) was written down. Write N = 2^(2^(k+1)).

- **S1** (r00): p_1, ..., p_k are any primes, different from one another. Status: holds.
- **S2** (r01): every factor of P is < 2, hence P < 2^k. Reason: 1 + 1/p + ... + 1/p^n <= 1 + 1/2 + ... + 1/2^n < 2. Status: holds.
- **S3** (r02–r04): consider the numbers n <= N. In them no prime can occur in a higher than the 2^(k+1)-th power, since p^m >= 2^m > N for m > 2^(k+1). Status: holds; the ink has the feminine singular "in dieser", where the plural "in diesen" is wanted.
- **S4** (r05–r09): so if n_1 = ... = n_k = 2^(k+1), the reciprocal of each number <= N that is composed of powers of p_1, ..., p_k occurs exactly once when P is multiplied out. Status: holds ("at least once" is S3; "exactly once" uses unique factorization, not mentioned here and not needed: at least once is enough).
- **S5** (r10–r14): suppose all numbers <= N were composed of p_1, ..., p_k. Then 2^k > P > sum_{n=1}^{N} 1/n. Status: holds; the second > is strict because P also has terms with denominators > N.
- **S6** (r14–r20): grouping by powers of 2: 1 + 1/2 + (1/3+1/4) + (1/5+...+1/8) + ... + (1/(2^(2^(k+1)-1)+1) + ... + 1/2^(2^(k+1))) > (1/2)·2^(k+1) = 2^k. There are 2^(k+1) groups after the 1, each >= 1/2. Status: holds.
- **S7** (r21): contradiction 2^k > 2^k. Status: holds.
- **S8** (r22): so Euler's proof can be carried out wholly in the finite. Status: holds.
- **S9** (r22–r25): it gives more: among the numbers up to N there are certainly some divisible by a prime greater than the first k primes. Status: holds (take p_1, ..., p_k as the first k primes): the (k+1)-th prime is <= 2^(2^(k+1)). An explicit bound replaces the pure existence statement.
- **S10** (r26, continued page 61 r00): but it also shows how we are cramped by the finite mode of inference: one must go into estimates which are irrelevant to the theorem. Status: holds.

Remark: rows 18–19 are struck: Bernays first worked with the exponent 2^k and corrected to 2^(k+1) everywhere, because the bound (1/2)·2^k would not have reached 2^k.
