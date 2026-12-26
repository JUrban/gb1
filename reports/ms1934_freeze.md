# 1934 manuscript: the reading is frozen (counts and checksums only)

Frozen on 25 December 2026 (every stage) at code commit `9161ecb`, chain **gb1 chain v2** (`config/chain.json`; every stage, model and page in the local `PROVENANCE.json`, itself in the list below).
The text itself is not in the repository until the comparison with the other worker's independent reading is made;
the checksums below fix it.

## Counts

| | |
|---|---:|
| pages read through every stage | 61 |
| page images with first reading and layout only (positions 24, 42) | 2 |
| words in the running text (not struck) | 8,524 |
| struck words and formulas | 481 |
| formulas typed | 1,582 |
| ... with 4 or more symbols | 1,037 |
| ... with 11 or more symbols | 609 |
| formula marks left unread | 50 |
| formulas of 4+ compared with the second reading | 1,037 |
| ... the same symbol for symbol | 859 |
| ... printed as doubtful | 178 |
| formulas only the second reader has | 115 |
| lines written by the collators | 2,570 |

## Readers and tokens by stage

| stage | readers | tokens |
|---|---:|---:|
| layout | 16 | 1,752,499 |
| text | 7 | 845,695 |
| image | 21 | 3,796,957 |
| editor | 7 | 314,123 |
| collation | 32 | 3,973,441 |
| formulas_second | 29 | 3,043,076 |

## What the chain says about its own reading (no transcription exists)

| after | words | mean probability | predicted word errors |
|---|---:|---:|---:|
| first reading (recogniser, 61 pages) | 8,508 | 0.760 | 24.0 % |
| text pass | 8,434 | 0.849 | 15.1 % |
| image pass | 8,543 | 0.874 | 12.6 % |

These are the chain's own marks, calibrated on the 1929/30 manuscript; on this manuscript nothing can check
them.  The collators then wrote 2,570 lines (1,629 formula, 268 keep, 230 insert, 162 delete, 142 replace,
102 move, 19 struck, 9 valid, 9 new); 2,104 were applied (certainty 60 or more), 3 could not be placed.

## Second reading of the formulas (58 pages)

| symbols | formulas of the collator | second reader the same | another | none |
|---|---:|---:|---:|---:|
| 1 to 3 | 522 | 480 | 30 | 12 |
| 4 to 10 | 428 | 366 | 51 | 11 |
| 11 or more | 609 | 493 | 104 | 12 |

Of the 1,037 formulas of four or more symbols 859 are the same in both readings (83 %); the other 178 are
printed as doubtful.  115 formulas only the second reader has (22 of them struck out on the paper by that
reader's remark).  Positions 1, 2 and 3 hold no formula of eleven or more symbols and had no second reading.

## The one thing that could be measured: an opening photographed twice (H14)

Positions 46/47 and 50/51 show the same opening.  They went through layout, text and image stages,
collation and the second formula reading with different readers at every stage, none knowing of the
other; only the editor (text alone) saw both.  Design, expectation and decision rule were written into
`notes/NOTEBOOK.md` before any count (commits 4989c80, b112893); the bound on formulas was corrected
after the other worker's objection (9161ecb).

| | result |
|---|---|
| words after the image pass | 264 in each reading; 252 the same; 18 differing places (6.8 %) |
| ... lower bound | each reading on average at least 9 edits (3.4 % of its words) from the paper |
| words after collation (not independent) | 265 and 262; 10 differing places (3.8 %) |
| formulas of 4+ symbols after collation | 41 and 40; 66 of 81 have the same formula as partner (81 %); one best alignment on each page |
| ... lower bound | whole-formula edit distance 3 + 4 = 7; each reading on average at least 3.5 formulas (8 %) from the paper |
| formulas on which collator and second reader agree | 64 of 78 the same in the other photograph (82 %) |
| formulas printed as doubtful | 2 of 3 the same in the other photograph |

Expected: 8 to 18 % of words differing (found 6.8 %), 55 to 75 % of formulas the same (found 81 %), agreed
formulas the same at 80 % or more (found 82 %), doubtful ones at half or less (3 formulas: no finding).
Agreement does not show a reading is right: the readers are the same models with the same notation
sheets, and several German capitals of this manuscript are not on those sheets.

## After the freeze: a sealed addendum (25 Dec, 23:14; the frozen files unchanged)

The blind third look at single letters (stage 10 of gb1 chain v3; `reports/ms1927.md`, section 2k) was put to
the eight letter questions of this reading: three judges (`claude-opus-5-6`), 176,471 tokens, the photographs
of the rows and nothing typed about them.  38 rows asked: 32 for the second reader's letter, 6 for the
collator's, none undecided; five verdicts for the second reader's letter, two for the collator's, one question
without a verdict.  31 of the 40 formulas concerned would be settled, 30 of them with a changed letter; marked
formulas of four or more symbols 178 → 147.  None of it is in the frozen reading: the verdicts are kept beside
it (`annotations/ms1934/letters_v3/`: counts, provenance, sha256 list) as a prediction to be tested against the
second worker's reader at the comparison.

## The comparison is open (26 Dec): what is ready, still nothing of the text in the repository

The second worker's readings are frozen (`advice/adviser/44-local-qwen/parallel.md`, commit `93cfa41`) and the
comparison begins with places only.  On this host all 131 frozen files and the 82 files of the addendum were
verified again; the table of the 39 letter rows (no letter in it) and the reading by detector row in five layers
are written and summed, and a script counts on whichever host holds both readings, by the second worker's word
rules.  Counts, sums and file shapes: `annotations/ms1934/exchange/README.md`; what will be counted, what is
expected and what follows: H34 in `notes/NOTEBOOK.md`, registered before anything was exchanged.

## Erratum to the note on the frozen pages

Each frozen page says of the 1927 notebook that "2 to 3 % of the words are errors of the reading" by the
verdicts of readers shown the ink.  That estimate was withdrawn after the freeze (25 Dec, H17): readers given
the same typed rows and no photograph made the same choices.  The frozen files keep the sentence; it should
not be relied on.

## Photographs

63 page images.  Positions 22, 24, 26 show the writer's page 14 and 23, 27 his page 15 (26 and 27 with a loose
slip across the opening); 46/47 and 50/51 are the opening above; 42 is the blank back of a sheet.  Positions 24
and 42 were taken out after the layout stage and are in the frozen folder with the first reading and the layout
answer only.  Page files are named by original position (`p001.md` … `p063.md`), never renumbered.

## Checksums (sha256; 131 files; the list as a whole: `c52e59e20532a81cba5df0f95a71d5b0c94f6536b37244b513f16f39e36fd6f1`)

```
4d07601d9c900b52509a0fef9f828f76dc500f717a4645126e339fc58faf470d  PROVENANCE.json
ca718c3d177f5634192b8fcbc2db7c8be0a6f39847b6232352ecda817bb610cd  layout_only/p024.md
10f4a059773a7a700a85c000f9c75d76f9676443f2f8c1a293141ff6caf7564f  layout_only/p024_first_reading.json
23a2d915ea2dd0fb7683362a6a679156ffe83fae98206f214ed60bc868d4ce50  layout_only/p024_layout.json
a9b7bdda42be23c358f0e82d1db7c30839d12c399820d0367018ada35c412fac  layout_only/p042.md
13ebc1ca7afaf46763862adf73dca66e5c270a2ebbf2bd89f0a556e5b7951d12  layout_only/p042_first_reading.json
7003e25963401330dcf040ba03457ddf8210e5892c8c13c376d49012dcab86c9  layout_only/p042_layout.json
7061cf91d22d9a51bf4e87f53a6a7f5da4c6f22594054de1feab66387ed8ba73  lists/IMG_1231_S.json
d98424c8eaef743ab1ec2caa8e08ce2de0aa7f6b97a617b144c20ac87c8a48f6  lists/IMG_1232_L.json
44c7a52533e5c4a65bd879b2934ba5a572c019d661412b86d1baab45f25b35fc  lists/IMG_1232_R.json
069f6681a4f00ca856b2bb8601614973a66b9c22f3e561fe4e315db7b8dabc86  lists/IMG_1233_L.json
e8e05a142fbae15d14db2bc95c9c57dabfa455812cae8760f464e358c7e7cec7  lists/IMG_1233_R.json
a8bb681a651bbf7564fe26918712f180f7653f7d1ce8631f586b294ef200f69f  lists/IMG_1234_L.json
c4e11ed325bb0156aa99ee5fa85fc4ece338cfe78297dc38928c241f3842b443  lists/IMG_1234_R.json
d88f842be73e95ada9b36484b221b40e085a78e7aeec2b839ab8bfdc337fe600  lists/IMG_1235_S.json
49e95c1726dc81f02bb3dc45fb230d49735b02d0e1960cb6f7a01fbea9fe1a01  lists/IMG_1236_S.json
a8e6396a8bd69b5a3158ec6852ef550ab575d6030132c61fcba5319d1b09b63c  lists/IMG_1237_L.json
9d12875be8a1a4fe97bedda06b3399900e0de6231bc2582a16f834c28db147ce  lists/IMG_1237_R.json
00c20dc2b87492e77d83a9cce2455c8146ea0d1142a024d2574ecbd2ad95baab  lists/IMG_1238_L.json
e9bd17dfa5cfca8ea17666a5c37d69ef8969a8a02b65ef7443c764872e65364d  lists/IMG_1238_R.json
9887817ce48652fad801a3b01a53278eaff58939c8847eb961ca405812ae86c3  lists/IMG_1239_L.json
d58c98f9c1fffe3d722428a1853df3d9bb080d94212b2c449b99b6696c043e56  lists/IMG_1239_R.json
84013a2b9f63b108002c59d8bc3a3ed437750a153a74cafe361949fe3cd43fbb  lists/IMG_1240_L.json
ecaa1cb7d8a6ce5e5276cac4503cceea2b6e86e00da3af803704c5132bd0a8dc  lists/IMG_1240_R.json
33445a3e8d430a15ec74325b1f92127bb53fb89d5035f2e578efe86b8b0fbbe1  lists/IMG_1241_L.json
6ffa569a444cc2b7fc97c988e53506dd6749aea8b7e8ea9302c98abf810bace8  lists/IMG_1241_R.json
43f1c5a994d7aa0f8a697aaf63dfd6662213ee8a511935c16efe93ad59770cd4  lists/IMG_1242_L.json
f831999d3a6cd03ec7b631423cadc8897320943c02d5337e4a05a515abc1ab2c  lists/IMG_1242_R.json
3e1fb3198bd37f366fcb2759369056d5bdbba894f2b9aeae1a3a1738df1e73a7  lists/IMG_1243_L.json
ad3064e76c7a7412a8c83b3d16150c682849aa2a2671af42744bceef1a37cf26  lists/IMG_1243_R.json
07f2595e59dce4e9001fb998b0dcaff16eae8ed96b5a8c0d665983581ea63365  lists/IMG_1244_R.json
30cfdd5c6d066eb0105aea60ea8b0cbcf86dc65493b19202eda9d0567c23b501  lists/IMG_1245_L.json
1b2fd1f67643cea488f8c835cf41ad2d66a54d7f3190edf742014ac39a993829  lists/IMG_1245_R.json
8bbd16d0f8bd7aa3f77ce9d90ed62c1bb65820b8917115fa26f236a93a292486  lists/IMG_1246_L.json
7e798d3675b895e63ce42d6ef634fb39ec36c1267eea59f14a6210bf1afc76c6  lists/IMG_1246_R.json
e2ca942146493bdf7d0110bac40aff1d01bf3e61afcb3ecd2abf786c4575b18e  lists/IMG_1247_L.json
7784610137cfd9061739289b2de5af4f9889e284538cb6443e01ff080b07299e  lists/IMG_1247_R.json
2fcffc9b7fc2612012bf397879aaf10eb02f13fd28e30a345365afaddd8bec19  lists/IMG_1248_L.json
8f6b522bef7b80f56675cfc4fdba0d4096050e41b896ca60e798fb77f6bf6af4  lists/IMG_1248_R.json
d2a8ffaa031c546c146681000deeb13dae204a3ea9d87e9581ad5d0f5408788e  lists/IMG_1249_L.json
494058a89975a927507ec949eabc4cd145cfb5e4bf57caad7f5d4fa74a60e131  lists/IMG_1249_R.json
c4817d234c9517956926532f67ca6c0a5a3520825640d5b2bb664a6716415256  lists/IMG_1250_L.json
97fc6471c0710039803973a3d4bb5f9bf16974c111846fdbdab0c8907fc93fcc  lists/IMG_1250_R.json
b6ab9fa23347bc81153306da4c1bbc97390c9fa79ef106ac1ed0820f0c9ee697  lists/IMG_1251_L.json
de79ebc0c273f65cc2fd628c8f71c816eca6333acedd6638e2713d57fd367772  lists/IMG_1251_R.json
e679e29fdd64db5e8e4cd5f5be710b8c7a69c5a337c7af70c5cc469616080d5c  lists/IMG_1252_L.json
2072e98b4a21c88d8a325cf4367835a9d26d257804e96de6634a2c5c45aa4f86  lists/IMG_1252_R.json
658751434c606ee951bafe6bc0e3f5ac077600f4654ba5a1ee1fdde946df7c46  lists/IMG_1253_R.json
cccfe81677d2c143cc14760db32df9240f3534b85ab7405442d21bb604c50c8e  lists/IMG_1254_L.json
517817c633ab65f36dafd12cc9de4cd1a1b02e5a4fca9412cbc9e1aefb364c15  lists/IMG_1254_R.json
6e08462ff7d22d17d496de58d9ea063d72261f0cf77f4903ecf7feeed9f33633  lists/IMG_1255_L.json
c7468eee7a12dfac3d71befe09c6de7012eae107a248ff9a9138ab718dfc02e3  lists/IMG_1255_R.json
6ed1deccaef4b8bf356b68de8826a0707b8d2a6d3306b2ad8f8ee500a80b2da3  lists/IMG_1256_L.json
9c3d7fb87baa0e3b71001a7660a5a96b76fa0d5b521da942eb9bc2b4a77cd177  lists/IMG_1256_R.json
8cb143326f00f767d2d1d83b608ed3344cd881e90de4083953c281827e0f56ab  lists/IMG_1257_L.json
5a59b140503be5ec7be19d57c1fe36e0e4c568098408265251ebd3777ffbbb88  lists/IMG_1257_R.json
c05fe34fd0d9e8e47072c67118456b5fa78aff2915dfd6e10ed830b50599c8cd  lists/IMG_1258_L.json
3064f7f63542c72e2f93d0e9ec07eb931922db10d998d7d7e2ba1cbbf05e4180  lists/IMG_1258_R.json
a7edc3791b16c12983d6cb65975f28092ee6c6b69198a055526b399cabb21ea7  lists/IMG_1259_L.json
418e9fb0070ee41313772514dc2060c2d5100bdec3ce694872aca5ce06ba8247  lists/IMG_1259_R.json
fff91ade877f1799ec17e8f11faba6c28271266b889966ecb304099d86d55aa5  lists/IMG_1260_L.json
980a7fb085cb67eff83ab73f0b73e59c96ecdf25aa9b4e4a6fa8536d29755572  lists/IMG_1260_R.json
23c878e813c333e187d5887b3ed46317469ea7eca5e883742f9a44780a1a4e4d  lists/IMG_1261_L.json
a524d019f373ad4e1f3e51c1c7e5fb8fa328b519523ebbe01bd9e56e06cb207d  lists/IMG_1261_R.json
cd6639c7020dbfc14aa3a4b9986a85661b82fb5bb936ab097feb35a701ae5608  lists/IMG_1262_L.json
883bd08bc478bc0707f95bab1f88a1caf5015a8d58c9104d3003a90886498b9f  lists/IMG_1262_R.json
c78dc85dfcbb949cc33b6a2392c6e30507bba7f42d8269331f9c74efeafbeb07  lists/IMG_1263_L.json
c83f5c1cdfe291bb7b56777a47bcf50c5f69668921a3b8b423f10b50f976310d  lists/IMG_1263_R.json
65e0034ceac27cae2861010059d8a72be61e5b3f3115e8010bdf4212a79b3085  p001.md
eca64bdf04392f72dd845ef78a10b9af071cc81b6d50cb0879944eba397b28c9  p002.md
41de61ea4157e5d4cb242b41496fb2b08a2de7fafad0f2407d8f5d1ad8cb1dd9  p003.md
ac5ea373b35e137454a65c645d25afc057d50dd3da67761c475e16856d103e63  p004.md
7768f398730e3500c0aecc428cc800eb0a6f9300b14cc6292a9adc881bbff4f6  p005.md
2f5f9902c9be11979a694d56b380fbe171ec06c8d3ba9b5e0d12e04d960f2d30  p006.md
6692e8162ddc7bcf27e8484b6e114c75339e7cf40e08db9daf789a89986ba6e5  p007.md
6f2bc044e92e6b82ac65d3956b417cc47de5ac3499508fa5ea92e5f9a9f91c25  p008.md
21dfe299689f9ecb02a675d6d98233219a527a40387da02b6c68d5c6b8d5758b  p009.md
4d23e7fc7c22ef7f284beee2ccdef279f0840eab6ca17034e6b2d0c1942405b0  p010.md
b217c4f35440a12e0958cd6ab210e888aa78ca0f4cbb0d6966e5c75e47156d45  p011.md
c4b14fd61aeec1520503411d01bf0d15e3c86a9fbd0a6a2d311d4501e00ddf21  p012.md
3b6e5bff09474dd73eba672a0d608fc56aed859ec074b021b9fa397f6b603c61  p013.md
be146fad5dd8714c1575ac5bf90702e092e5e536442e4187503568785daa8326  p014.md
6992ca2cdc5059272a68705894faa24f041cfb71d4bef4115c041a0972db39c3  p015.md
3c7f8213628a6259ac664ce5c09b7513f8305ebfbae916d44108031efa1bef8d  p016.md
a13aea6382fac64d0ae7b2c97ec9bd4d690083d101848d745816208a185eadbd  p017.md
98d141093e392ea64c14ac7b9027d02c5a3c11f8a22d3835b7487f05d61343b8  p018.md
11470a3a5eeefc6ea827ac8ef49debd540776de2f77795069ad5b27e6f4425d7  p019.md
2ca3d0847b466289c22d4c9f77d463d7d64484abf0c57a8d6ff46262243b1900  p020.md
b3d3f2f31d93b7389fdfcaa0c44b1791b3d9772cc68a078563563762f231ecea  p021.md
4c976b2a879cac8abda01c61a34795dc58dba0f02d770ac126ecebfbede73300  p022.md
545264ffa8ff763ca28bac3bb8a3fb3fde86e0c1f5e013432476542ce357e028  p023.md
487235b482c32055b47248633ab7e7dbb754ab652c4fdf2bd74d7d3ef8aafa05  p025.md
775909261cdfce4cdc6b0e57cf7ae602e2a462fe54afd15c7776dbec1df077f6  p026.md
cbf62598a15ef300b1d39b9039b16535367979edaf1bb5e67c1b51f718391bfe  p027.md
d665bf703ebdb82a8eaa2b8dc2308fdd7a11d2446b3e6cc30efc458d32d4ece9  p028.md
1cf78fa496d5b527371cb9d2cb0441f945649a5323a19080976ab0e6011304ab  p029.md
effe9886a07af9c89b6d69c15ca475cd67dca7419662be9548fc1c071b58881e  p030.md
6b0a3e2fbc7a9004fbbac381cc13ec47d15aebc43d94ae4152064c0e2aa6c30b  p031.md
8a29c1358ad1fdac9dbd53ad6f7a97745aa3cc94c2416fa08279b187474b9fa3  p032.md
d83642e867834621c95a908f4e3b0880a7fa5fac40c3e3a7b3eb0f7f18544093  p033.md
9c7173f21a330f58974a15ef9fbea5e9944f2d69026a17cf736fe510651eaaac  p034.md
c29e420ea65a97cbf8edc8b1ac39f1a4933287e71394e46a6c1120b0175bf25e  p035.md
60e4d683eb8c50d2178521286738293780309130bffcb5caa77e697fdc0c27ba  p036.md
0662ce50bbefc56b435b521cd4743ba4e25f1f553f32bb6910e7789c426c9d1f  p037.md
09b9800642dcb504372d68a82b7c2a447ce77cd0201c8b376c25f5e13147b954  p038.md
32fed8e67a16fad516f6634eddec8192f013996708f7bd6d7c205b0eb2584c58  p039.md
dccb568fb6ecd21b9a5c6c30acd5942197d082dd9d8d64445b12dbb78e6088e4  p040.md
00ab6e30bf6ac928af41cb6a933ea48369540b8ec649f8ad124f5942e664d1dc  p041.md
8cb78536b8ed017f486022c20e81b7ea8e2bc5dab3cb29a75601671ae310f743  p043.md
681364cfe3ea6fc84830a6430642977afe77a75ac6f9d8f1132a87627cbe4089  p044.md
64b44bbf604c1c414ddf2aebe31838376a44af6ee861bcbf5a2b680a9711b416  p045.md
6078feb94a1b4fffb342e3aa944b2c9b4ecfa37d2431dac8fc772b015cd1ad12  p046.md
639697f359856dc9ee94cc24a98e15bbf73b0d85023f71f3ca33415736732745  p047.md
8cd2269fdf52ee204ef1bf14ea099d1835432bc1ed09602f7cfb2d38520b19ab  p048.md
4650c7528894a65a7404082243f2e8fafbd9958e417a175fd3690da6171cb32d  p049.md
592a19de95eff47e9063ebb73d0722efa4c75a4e9cd24756bc05858830f8dfd5  p050.md
6ce70e7b4c8f01a75e90902ec5b1ddb609c808fa8be9119bde17ca3fd364dbc0  p051.md
9107715cef4060dbd58c89a0672ff0ddcaf13f9d5c06bf9bdc27cbd52f6ea45b  p052.md
f8ec3d88f6da2f71ffa817ffefe543303fbbd1b4bb61b9632aee58d8889dc05a  p053.md
446b1a978e7ce6c093a416a5d109f7c970971444263db31227e0c3637848657f  p054.md
bfd6c7ce0e2e58315f1b024119dd367795125f6bc79ebd7bd10ebc1f474cefe8  p055.md
62ac52f55032a491e845bff99558baa947f2f7314afd5dfe13b29190481d5c79  p056.md
92d3b4f7bbcc42d82e1e1670ff96edd0541e2d5c5a5ac411d665dc4c0e08b442  p057.md
bf8d8d0424c5c1916a5a6cc088dcf84b40d7284c6d822eb606cf3b52ed6500d0  p058.md
d5ac78c87f87e8252bac335ebf84182c12dc91be7bfebdea5b6d6b3c867abc3b  p059.md
83ef9403181e198d6d5e38efb5481905c28cc51ca28ff41988bbe05a8e97f066  p060.md
76e3dbb5c1d1e5565ee97bf23a1bcc8dbe03af786b72377540e6425bbddaf513  p061.md
3a9947f0371838f5e26c07783dacab8316c2c1a3f1320c194c2a353d6e042525  p062.md
7f17d4acf41f4d049f121fd97948e0b93bb1b2adf557759223c49e8ee05fbf4c  p063.md
410592869b276656ded482e6aa34c7d2b68a565dd0d3d0f3a1e7f3786cae98c2  pages.json
cad0d8b62efd249cf71271501fbfb12ee1856fe581659799649092c51d6b077e  text.md
```

## The comparison is counted (26 Dec): the frozen reading against an independent reader

The adviser's first diplomatic readings of the same 63 photographs came encrypted, mine went back the same way;
both hosts counted with the same revision and got the same files (counts `6b4a8caf…03cf`, letters `4c8e3444…0097`).
Nothing of either text is in the repository.  The table with expectations and denominators is in
`notes/NOTEBOOK.md`, entry "H34 result".  In short, on 61 positions:

* word distance to the independent reader, on the components both sides call comparable: recogniser 39.0 %,
  after the text pass 28.2 %, after the image pass 18.0 %, final 12.7 % (57 edits over 448); 98 components closer
  than the recogniser's, 2 farther;
* of the independent reader's 4,377 unmarked words the final reading has 3,718 in order (84.9 %; recogniser 77.0 %);
* the same number of formulas in 84.7 % of the comparable components; formulas of four and more symbols are the
  same symbol for symbol in 52.1 % where my two formula readers agreed and in 18.7 % where the edition prints
  them as doubtful;
* the 38 formulas of the letters addendum (H15d): the independent reader has the judged letter in 29 of 33 rows
  with a verdict, the collator's in 3 of 34.  By the registered rule the view with the verdicts is the one offered
  for those formulas; one group of four rows (all four disagreements) stays marked as doubtful.

The independent reader is another machine reader, not a key: these are measures of reproducibility.
