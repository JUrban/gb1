S=[
("p027 r19-r23, p028 r01","The digit rule for the bound contains the condition that there is a law of a certain kind.","on the page","-","small cases K03"),
("p028 r02-r07","If the totality of fractions is thought of through the laws, such a condition may not be part of a law.","on the page, read anew","-","by hand"),
("p032 r22-r26","The same fraction may have different laws, so a rejected definition may have an admissible equivalent.","on the page","-","by hand"),
("p033 r01-r03","In the general proof of the upper bound we have no general procedure for replacing the inadmissible definition by an admissible one.","on the page","any reason for it: none is given","not checked"),
("p027 r09-r10","The admissible laws are finite figures and can be enumerated d0, d1, ...","supplied","enumerability of finite figures (hinted at on p051; common knowledge in 1927)","by hand"),
("-","With g(n)=1-dn(n), the fractions a_k (1 at odd places, g(n) at 2n for n<=k, else 0) are periodic from some place on and so admissible.","supplied","Cantor's diagonal (lecture: only p039); excluded middle for the values of the laws; that periodic fractions have admissible laws","small cases K01, K02"),
("p027 r21-r23","The digit rule applied to the set of all a_k gives b with 1 at odd places and g(n) at 2n.","supplied","that the condition defining the set may mention the enumeration of the laws","small cases K01, K02"),
("-","b has no admissible law, so no procedure can replace its definition: the strong form of S4.","supplied","that with b also its even part has an admissible law","small cases K01, K02"),
("-","If the set is given as a sequence by one law, 'there is a law' becomes 'there is a number' and the replacement succeeds.","supplied","that quantifiers over numbers are admissible (Weyl 1918, from memory)","by hand"),
("p060 r00-r25","Euler's proof made finite: up to 2^(2^(k+1)) some number is divisible by a prime beyond the first k.","from the lecture","-","small cases K08"),
("p061 r09-r14","To ask only how far proofs can be made finite evades the problem, unless one shows in principle that every transfinite proof can be turned into a finite one.","on the page, read anew","-","by hand"),
("p110 r15-r18","More exactly this would say: every transfinitely provable assertion can be sharpened to a finite statement that is also finitely provable.","on the page","any proof: it is a demand, not a claim","not checked"),
("p061 r14-r15","With that the transfinite method would be justified.","on the page","what 'sharpen' means; that the demand itself is shown finitely","by hand"),
("-","Proof of S13: a transfinite proof of 0 not equal 0 would have a finitely proved sharpening, which gives 0 not equal 0 finitely.","supplied","the reliability of finite reasoning (the lecture's standpoint)","by hand"),
("p061 r15-r16","So far one cannot show S12.","on the page","-","by hand"),
("-","Conversely a finite consistency proof (task of p071-p073) gives S12 for quantifier-free universal statements.","supplied","that false numerical formulas are formally refutable","by hand"),
("-","Taken as naming an instance, S12 fails for (Ex)(y)(P(x)->P(y)), though a disjunction of instances is provable.","supplied","finite sense of 'there is' from p064 and p066; that a procedure asks only finitely many values of P","small cases K04, K05"),
("-","The convergence of a bounded increasing sequence (cf. p109) has a finite recast form with the bound a*k.","supplied","-","small cases K06, K07"),
("-","In general S12 fails for finite means contained in a formal system whose consistency is transfinitely provable; in pure logic it holds in Herbrand's form.","supplied","Goedel 1931 and Herbrand 1930, from memory; neither was to be had in 1927","not checked"),
]
open('steps.tsv','w').write(''.join('\t'.join((f'S{i}',)+s)+'\n' for i,s in enumerate(S,1)))
C=[
("028","r04.3","change","darf","93","small e-shaped sign standing well above the line; r04.10 dass is the same shape on the line; the gallery's darf is the raised sign","gives the sentence its main verb: a law may not contain such a condition"),
("061","r12.12","change","andere","78","raised, with an insertion stroke: short cross-stroke, small loop, down and up again, as the gallery's andere","the evasion is to turn to the other question"),
("061","r14.7","keep","kann","92","single arch ending in a short downstroke, as in the gallery","every proof can be transformed"),
("061","r14.9","keep","umgeformt","88","um-sign, short separate stroke, then the high arch of form as in the gallery's umformung","page 61 speaks of transforming the proof"),
("110","r18.4","keep","verschärfen","82","underlined; ver-hook, long loop below the line, angular ending; body like the gallery's schärfere, no arch of umform-","page 110 speaks of strengthening the statement"),
]
open('changes.tsv','w').write(''.join('\t'.join(c)+'\n' for c in C))
V=("argue","stated without proof","72","hand proof, steps computed","R064: stated, proof supplied by a reader","028 r04.3: dass → darf; 061 r12.12: ? → andere","8","The page asserts without a reason that no general replacement is at hand (a diagonal argument, supplied, shows under named assumptions that none can exist), and it puts the sharpening of transfinite proofs only as an unfulfilled demand, so R136 stays left open by the page.")
open('verdict.tsv','w').write('\t'.join(V)+'\n')
p=sum(s[2].startswith('on the page') for s in S);q=sum(s[2]=='supplied' for s in S);l=len(S)-p-q
n=sum(s[3]!='-' for s in S)
open('done.txt','w').write(f'stated without proof; {p} steps on the page, {q} supplied, {l} from the lecture; 8 of 8 checks pass\n')
print(p,q,l,'use unnamed',n)
