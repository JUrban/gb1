# After seeing the first scores

The planned detector and link rule got all 22 parent sets on the manually
centred inputs. Earlier evidence alone fixed 19 signs. Looking down the
page fixed 54, or 59 with the two existence assumptions. No wrong decisions.
This seems too easy. Before running the following sensitivity checks I expect
two ways these numbers could mislead a reader.

1. Move each coordinate independently by an integer drawn uniformly in
   ±5 or ±10 half-scale pixels (100 draws per radius, Python Random, seeds
   132000 through 132099 per radius in file order, x then y). Run the same
   detector and solver, without the existence assumptions. Expect at least
   two of the 22 links to be lost on average at ±10. Count wrong decisions.
2. On the hand graph, take each ordered pair of different positions in
   one inference, including premise-premise pairs. Hide the first and give
   a wrong polarity at the second. I expect at least ten forced errors in
   total. Then allow both positions to vary, checking all steps touching
   either one. Count how often logic still determines the hidden sign.
   Include the two explicit existence assumptions to isolate the effect
   of a misread. These are manufactured disturbances.
