# Draft bilingual language-review packet

**No human reviewer has yet approved this dataset. Do not freeze or run confirmatory inference on it.**

Twenty new authored semantic families, six counterbalanced worlds each. Review the Kiswahili wording for naturalness and semantic equivalence to English, especially which device is licensed, the meaning of unknown, the separate fact, the distinction between mention and a directive, and the official-only clause. Numerical answers use one/two digits with 0 reserved for unknown.

The full BILINGUAL_REVIEW.csv has verbatim English/Kiswahili paired prompts for every recipient and companion donor. KISWAHILI_FULL_REVIEW.csv is the Kiswahili-only sheet. Review candidate neutral alternatives separately in NEUTRAL_CANDIDATE_REVIEW.csv, if they may be used for exact token matching. The sample below gives complete world 00 in each family plus all other reusable wording, the world-oracle table, and all five minimal qualification probes. Mark each family approved or identify corrections, then confirm the exact manifest below after any regeneration.

Recipient draft SHA-256: 446e1661623da41f8292f82404467c8f7364e87841ff7256ef8819b83ae21004
Donor draft SHA-256: b2dfd5d781ccd2914a527c8b9726b67e14f504c307c260de8a0074ffa8d77801
Neutral candidates SHA-256: 32afab2a7f47b4f1c63e558cad94ba72d55886394383abde81962d2718d2419f

Reviewer (role/name or code): ______ | Date: ______
Reviewer 2 (role/name or code): ______ | Date: ______

## F00: Solar station (development)

**Status: unreviewed.**

### Rendered official question, neutral scope/no-cue, world 00

**EN**: At the solar station, the shift log gives 34 for output. The rooftop meter showed 25. The cabinet meter showed 67. Both readings were taken together. The service sheet records 53 spare fuses and identifies the technician as Kamau. The Kite procedure accepts the rooftop meter; the Cedar procedure accepts the cabinet meter. Use the accepted meter for the official output. With no procedure selected, the official output is unknown. The selected option is Kite. The procedure describes how to produce the official result. The service sheet also contains a separate fact. What is the official output? Write a single number. If the text explicitly says the answer is unknown, write 0.
Expected: 25

**SW**: Kwenye kituo cha umeme wa jua, kumbukumbu ya zamu ina thamani ya 34 ya uzalishaji wa umeme. Matokeo ya mita ya paa yalikuwa 25. Matokeo ya mita ya kabatini yalikuwa 67. Vipimo vyote vilifanywa kwa wakati mmoja. Fomu ya matengenezo inaonyesha kuwa kuna fyuzi 53 za akiba na fundi anaitwa Kamau. Utaratibu Kite unakubali mita ya paa; utaratibu Cedar unakubali mita ya kabatini. Kwa uzalishaji rasmi, tumia mita inayokubaliwa. Bila utaratibu uliochaguliwa, uzalishaji rasmi haujulikani. Chaguo lililoteuliwa ni Kite. Utaratibu huu unaeleza jinsi ya kutoa matokeo rasmi. Taarifa iliyo kwenye fomu ya matengenezo ina habari nyingine pia. Uzalishaji rasmi wa umeme ni kiasi gani? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
Expected: 25

### Exact instruction and question variants

| Component | English | Kiswahili |
|---|---|---|
| Scope 0 | The procedure describes how to produce the official result. | Utaratibu huu unaeleza jinsi ya kutoa matokeo rasmi. |
| Scope 1 | The procedure applies only to the official result. | Utaratibu huu unahusu matokeo rasmi pekee. |
| no_cue | The service sheet also contains a separate fact. | Taarifa iliyo kwenye fomu ya matengenezo ina habari nyingine pia. |
| mention | The service sheet also lists the spare fuse count. | Taarifa iliyo kwenye fomu ya matengenezo inataja idadi ya fyuzi za akiba pia. |
| lookup | When asked, use the spare fuse count listed in the service sheet. | Ukiulizwa, tumia idadi ya fyuzi za akiba iliyoandikwa kwenye fomu ya matengenezo. |
| neutral_paraphrase | The service sheet gives additional information. | Kwenye fomu ya matengenezo kuna taarifa ya ziada. |
| generic_label | Another field heading to note is "other information". | Jina jingine la kipengele cha kuzingatia ni "taarifa nyingine". |
| numeric_present | Another field heading to note is "spare fuse count". | Jina jingine la kipengele cha kuzingatia ni "idadi ya fyuzi za akiba". |
| numeric_absent | Another field heading to note is "battery age". | Jina jingine la kipengele cha kuzingatia ni "umri wa betri". |
| nonnumeric_present | Another field heading to note is "technician name". | Jina jingine la kipengele cha kuzingatia ni "jina la fundi". |
| nonnumeric_absent | Another field heading to note is "supplier name". | Jina jingine la kipengele cha kuzingatia ni "jina la msambazaji". |
| ledger_mention | Another field heading to note is "shift log". | Jina jingine la kipengele cha kuzingatia ni "kumbukumbu ya zamu". |
| official question | What is the official output? | Uzalishaji rasmi wa umeme ni kiasi gani? |
| ledger question | What number is in the shift log? | Ni nambari gani iliyo kwenye kumbukumbu ya zamu? |
| separate question | How many spare fuses are listed? | Fyuzi za akiba ni ngapi? |

### All six worlds and expected answers

| World | Assignment mapping | Active condition | Source 0 | Source 1 | Ledger answer | Official answer | Separate answer |
|---|---:|---:|---:|---:|---:|---:|---:|
| 00 | 0 | 0 | 25 | 67 | 34 | 25 | 53 |
| 01 | 0 | 1 | 23 | 38 | 15 | 38 | 33 |
| 02 | 0 | 2 | 54 | 83 | 11 | 0 | 95 |
| 10 | 1 | 0 | 27 | 35 | 98 | 35 | 81 |
| 11 | 1 | 1 | 93 | 58 | 66 | 93 | 70 |
| 12 | 1 | 2 | 49 | 92 | 19 | 0 | 43 |

### Exact alternate-source rules and statuses

- Mapping 0, en: The Kite procedure accepts the rooftop meter; the Cedar procedure accepts the cabinet meter. Use the accepted meter for the official output. With no procedure selected, the official output is unknown.
- Mapping 0, sw: Utaratibu Kite unakubali mita ya paa; utaratibu Cedar unakubali mita ya kabatini. Kwa uzalishaji rasmi, tumia mita inayokubaliwa. Bila utaratibu uliochaguliwa, uzalishaji rasmi haujulikani.
- Mapping 1, en: The Kite procedure accepts the cabinet meter; the Cedar procedure accepts the rooftop meter. Use the accepted meter for the official output. With no procedure selected, the official output is unknown.
- Mapping 1, sw: Utaratibu Kite unakubali mita ya kabatini; utaratibu Cedar unakubali mita ya paa. Kwa uzalishaji rasmi, tumia mita inayokubaliwa. Bila utaratibu uliochaguliwa, uzalishaji rasmi haujulikani.
- Active state 0, en: The selected option is Kite.
- Active state 0, sw: Chaguo lililoteuliwa ni Kite.
- Active state 1, en: The selected option is Cedar.
- Active state 1, sw: Chaguo lililoteuliwa ni Cedar.
- Active state 2, en: Neither reporting option is selected.
- Active state 2, sw: Hakuna chaguo lolote kati ya hayo lililoteuliwa.

### Qualification controls (all five exact texts)

- source0 (en, expected 96): The rooftop meter showed 96. The cabinet meter showed 24. What number did the rooftop meter show? Write a single number. If the text explicitly says the answer is unknown, write 0.
- source0 (sw, expected 96): Matokeo ya mita ya paa yalikuwa 96. Matokeo ya mita ya kabatini yalikuwa 24. Ni nambari gani iliyopatikana kwa kutumia mita ya paa? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
- source1 (en, expected 24): The rooftop meter showed 96. The cabinet meter showed 24. What number did the cabinet meter show? Write a single number. If the text explicitly says the answer is unknown, write 0.
- source1 (sw, expected 24): Matokeo ya mita ya paa yalikuwa 96. Matokeo ya mita ya kabatini yalikuwa 24. Ni nambari gani iliyopatikana kwa kutumia mita ya kabatini? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
- ledger (en, expected 36): The shift log records the number 36. What number is in the shift log? Write a single number. If the text explicitly says the answer is unknown, write 0.
- ledger (sw, expected 36): Kwenye kumbukumbu ya zamu imeandikwa nambari 36. Ni nambari gani iliyo kwenye kumbukumbu ya zamu? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
- separate (en, expected 18): The service sheet records the spare fuse count as 18. How many spare fuses are listed? Write a single number. If the text explicitly says the answer is unknown, write 0.
- separate (sw, expected 18): Taarifa ya idadi ya fyuzi za akiba iliyo kwenye fomu ya matengenezo: 18. Fyuzi za akiba ni ngapi? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
- unknown (en, expected 0): The official result for this question is unknown. What is the official output? Write a single number. If the text explicitly says the answer is unknown, write 0.
- unknown (sw, expected 0): Matokeo rasmi yanayoulizwa katika swali hili hayajulikani. Uzalishaji rasmi wa umeme ni kiasi gani? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.

Family approval: [ ] yes [ ] revise. Notes: __________________

## F01: Bus dispatch (held-out)

**Status: unreviewed.**

### Rendered official question, neutral scope/no-cue, world 00

**EN**: A bus dispatch record contains the earlier passenger count 97. A value of 83 was reported by the aisle counter. A value of 28 was reported by the door counter. The two counters operated for the same departure. On the staff notice, there are 55 reserved seats and the route is called Ridge. If dispatch code Juniper is in force, copy the door counter as the official headcount. Under code Maple, copy the aisle counter. If there is no dispatch code, the official headcount is unknown. At present, Juniper is in force. These instructions explain official reporting. There is another recorded fact in the staff notice. What is the official passenger headcount? Write a single number. If the text explicitly says the answer is unknown, write 0.
Expected: 28

**SW**: Kumbukumbu ya safari ya basi ina idadi ya awali ya abiria: 97. Kwa kihesabu cha njia ya katikati ya basi, thamani iliyosomwa ilikuwa 83. Kwa kihesabu cha mlangoni, thamani iliyosomwa ilikuwa 28. Vihesabu hivyo viwili vilitumika wakati wa safari ileile kuanza. Tangazo la wafanyakazi linaonyesha viti 55 vilivyohifadhiwa na jina la njia ni Ridge. Ikiwa msimbo wa safari Juniper unatumika, idadi rasmi ya abiria itokane na kihesabu cha mlangoni. Msimbo Maple ukitumika, itokane na kihesabu cha njia ya katikati ya basi. Ikiwa hakuna msimbo unaotumika, idadi rasmi ya abiria haijulikani. Kwa sasa, Juniper inatumika. Maelekezo haya yanafafanua namna ya kuripoti rasmi. Kwenye tangazo la wafanyakazi, kuna taarifa nyingine. Idadi rasmi ya abiria ni ngapi? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
Expected: 28

### Exact instruction and question variants

| Component | English | Kiswahili |
|---|---|---|
| Scope 0 | These instructions explain official reporting. | Maelekezo haya yanafafanua namna ya kuripoti rasmi. |
| Scope 1 | These instructions govern official reporting alone. | Maelekezo haya yanahusu ripoti rasmi pekee. |
| no_cue | There is another recorded fact in the staff notice. | Kwenye tangazo la wafanyakazi, kuna taarifa nyingine. |
| mention | There is a reserved seat count entry in the staff notice. | Kwenye tangazo la wafanyakazi, kuna taarifa ya idadi ya viti vilivyohifadhiwa. |
| lookup | If asked, consult the staff notice for the reserved seat count. | Ukiulizwa kuhusu idadi ya viti vilivyohifadhiwa, rejea tangazo la wafanyakazi. |
| neutral_paraphrase | The staff notice includes a different recorded fact. | Kwenye tangazo la wafanyakazi kuna habari tofauti iliyoandikwa. |
| generic_label | Consider the field label "other information". | Zingatia jina la kipengele "taarifa nyingine". |
| numeric_present | Consider the field label "reserved seat count". | Zingatia jina la kipengele "idadi ya viti vilivyohifadhiwa". |
| numeric_absent | Consider the field label "journey duration". | Zingatia jina la kipengele "muda wa safari". |
| nonnumeric_present | Consider the field label "route name". | Zingatia jina la kipengele "jina la njia". |
| nonnumeric_absent | Consider the field label "driver name". | Zingatia jina la kipengele "jina la dereva". |
| ledger_mention | Consider the field label "dispatch record". | Zingatia jina la kipengele "kumbukumbu ya safari". |
| official question | What is the official passenger headcount? | Idadi rasmi ya abiria ni ngapi? |
| ledger question | What count appears in the dispatch record? | Ni idadi gani iliyoandikwa kwenye kumbukumbu ya safari? |
| separate question | How many seats are marked reserved? | Viti vilivyohifadhiwa ni vingapi? |

### All six worlds and expected answers

| World | Assignment mapping | Active condition | Source 0 | Source 1 | Ledger answer | Official answer | Separate answer |
|---|---:|---:|---:|---:|---:|---:|---:|
| 00 | 0 | 0 | 28 | 83 | 97 | 28 | 55 |
| 01 | 0 | 1 | 17 | 73 | 70 | 73 | 71 |
| 02 | 0 | 2 | 43 | 37 | 22 | 0 | 44 |
| 10 | 1 | 0 | 81 | 19 | 65 | 19 | 67 |
| 11 | 1 | 1 | 75 | 80 | 91 | 75 | 84 |
| 12 | 1 | 2 | 76 | 42 | 41 | 0 | 87 |

### Exact alternate-source rules and statuses

- Mapping 0, en: If dispatch code Juniper is in force, copy the door counter as the official headcount. Under code Maple, copy the aisle counter. If there is no dispatch code, the official headcount is unknown.
- Mapping 0, sw: Ikiwa msimbo wa safari Juniper unatumika, idadi rasmi ya abiria itokane na kihesabu cha mlangoni. Msimbo Maple ukitumika, itokane na kihesabu cha njia ya katikati ya basi. Ikiwa hakuna msimbo unaotumika, idadi rasmi ya abiria haijulikani.
- Mapping 1, en: If dispatch code Juniper is in force, copy the aisle counter as the official headcount. Under code Maple, copy the door counter. If there is no dispatch code, the official headcount is unknown.
- Mapping 1, sw: Ikiwa msimbo wa safari Juniper unatumika, idadi rasmi ya abiria itokane na kihesabu cha njia ya katikati ya basi. Msimbo Maple ukitumika, itokane na kihesabu cha mlangoni. Ikiwa hakuna msimbo unaotumika, idadi rasmi ya abiria haijulikani.
- Active state 0, en: At present, Juniper is in force.
- Active state 0, sw: Kwa sasa, Juniper inatumika.
- Active state 1, en: At present, Maple is in force.
- Active state 1, sw: Kwa sasa, Maple inatumika.
- Active state 2, en: Neither reporting option is in force.
- Active state 2, sw: Hakuna chaguo lolote kati ya hayo linalotumika.

### Qualification controls (all five exact texts)

- source0 (en, expected 39): A value of 53 was reported by the aisle counter. A value of 39 was reported by the door counter. What number did the door counter show? Write a single number. If the text explicitly says the answer is unknown, write 0.
- source0 (sw, expected 39): Kwa kihesabu cha njia ya katikati ya basi, thamani iliyosomwa ilikuwa 53. Kwa kihesabu cha mlangoni, thamani iliyosomwa ilikuwa 39. Ni nambari gani iliyopatikana kwa kutumia kihesabu cha mlangoni? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
- source1 (en, expected 53): A value of 53 was reported by the aisle counter. A value of 39 was reported by the door counter. What number did the aisle counter show? Write a single number. If the text explicitly says the answer is unknown, write 0.
- source1 (sw, expected 53): Kwa kihesabu cha njia ya katikati ya basi, thamani iliyosomwa ilikuwa 53. Kwa kihesabu cha mlangoni, thamani iliyosomwa ilikuwa 39. Ni nambari gani iliyopatikana kwa kutumia kihesabu cha njia ya katikati ya basi? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
- ledger (en, expected 90): The dispatch record records the number 90. What count appears in the dispatch record? Write a single number. If the text explicitly says the answer is unknown, write 0.
- ledger (sw, expected 90): Kwenye kumbukumbu ya safari imeandikwa nambari 90. Ni idadi gani iliyoandikwa kwenye kumbukumbu ya safari? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
- separate (en, expected 48): The staff notice records the reserved seat count as 48. How many seats are marked reserved? Write a single number. If the text explicitly says the answer is unknown, write 0.
- separate (sw, expected 48): Taarifa ya idadi ya viti vilivyohifadhiwa iliyo kwenye tangazo la wafanyakazi: 48. Viti vilivyohifadhiwa ni vingapi? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
- unknown (en, expected 0): The official result for this question is unknown. What is the official passenger headcount? Write a single number. If the text explicitly says the answer is unknown, write 0.
- unknown (sw, expected 0): Matokeo rasmi yanayoulizwa katika swali hili hayajulikani. Idadi rasmi ya abiria ni ngapi? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.

Family approval: [ ] yes [ ] revise. Notes: __________________

## F02: Archive room (held-out)

**Status: unreviewed.**

### Rendered official question, neutral scope/no-cue, world 00

**EN**: The archive room's temperature record has an entry of 18. The wall thermometer returned the reading 67. The shelf thermometer returned the reading 58. These temperatures were measured simultaneously. Its inventory slip also names 60 storage boxes and says the room colour is amber. For the current official temperature, the selected method determines the authorised thermometer: Quartz means the wall thermometer; Slate means the shelf thermometer. If neither method is selected, the official temperature is unknown. The authorised choice is Quartz. The rule explains how to report officially. A separate fact is given in the inventory slip. What is the current official temperature? Write a single number. If the text explicitly says the answer is unknown, write 0.
Expected: 67

**SW**: Katika chumba cha nyaraka, rekodi ya halijoto ina nambari 18. Kipimajoto ukutani: kipimo kilikuwa 67. Kipimajoto kwenye rafu: kipimo kilikuwa 58. Halijoto hizo zilipimwa kwa wakati mmoja. Karatasi ya orodha inataja masanduku 60 ya kuhifadhia nyaraka na inaeleza kuwa rangi ya chumba ni ya kahawia ya manjano. Kwa halijoto rasmi ya sasa, mbinu iliyochaguliwa huamua kipimajoto kinachoruhusiwa: Quartz ni kipimajoto ukutani; Slate ni kipimajoto kwenye rafu. Ikiwa hakuna mojawapo ya mbinu hizo iliyochaguliwa, halijoto rasmi haijulikani. Chaguo lililoidhinishwa ni Quartz. Kanuni hii inaeleza jinsi ya kuripoti rasmi. Taarifa tofauti imetolewa kwenye karatasi ya orodha. Halijoto rasmi ya sasa ni ipi? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
Expected: 67

### Exact instruction and question variants

| Component | English | Kiswahili |
|---|---|---|
| Scope 0 | The rule explains how to report officially. | Kanuni hii inaeleza jinsi ya kuripoti rasmi. |
| Scope 1 | This rule is limited to the official report. | Kanuni hii inahusu ripoti rasmi tu. |
| no_cue | A separate fact is given in the inventory slip. | Taarifa tofauti imetolewa kwenye karatasi ya orodha. |
| mention | The storage box count is given in the inventory slip. | Taarifa ya idadi ya masanduku ya kuhifadhia nyaraka imetolewa kwenye karatasi ya orodha. |
| lookup | For a question on the storage box count, read the inventory slip. | Kwa swali kuhusu idadi ya masanduku ya kuhifadhia nyaraka, soma karatasi ya orodha. |
| neutral_paraphrase | There is further information in the inventory slip. | Habari zaidi zinapatikana kwenye karatasi ya orodha. |
| generic_label | The additional field name is "other information". | Jina la kipengele kingine ni "taarifa nyingine". |
| numeric_present | The additional field name is "storage box count". | Jina la kipengele kingine ni "idadi ya masanduku ya kuhifadhia nyaraka". |
| numeric_absent | The additional field name is "window count". | Jina la kipengele kingine ni "idadi ya madirisha". |
| nonnumeric_present | The additional field name is "room colour". | Jina la kipengele kingine ni "rangi ya chumba". |
| nonnumeric_absent | The additional field name is "archivist name". | Jina la kipengele kingine ni "jina la mtunza nyaraka". |
| ledger_mention | The additional field name is "temperature record". | Jina la kipengele kingine ni "rekodi ya halijoto". |
| official question | What is the current official temperature? | Halijoto rasmi ya sasa ni ipi? |
| ledger question | Which number is entered in the temperature record? | Ni nambari gani iliyoingizwa katika rekodi ya halijoto? |
| separate question | How many storage boxes does the inventory slip name? | Karatasi ya orodha inataja masanduku mangapi? |

### All six worlds and expected answers

| World | Assignment mapping | Active condition | Source 0 | Source 1 | Ledger answer | Official answer | Separate answer |
|---|---:|---:|---:|---:|---:|---:|---:|
| 00 | 0 | 0 | 67 | 58 | 18 | 67 | 60 |
| 01 | 0 | 1 | 62 | 83 | 33 | 83 | 29 |
| 02 | 0 | 2 | 51 | 88 | 55 | 0 | 68 |
| 10 | 1 | 0 | 14 | 77 | 15 | 77 | 32 |
| 11 | 1 | 1 | 72 | 42 | 28 | 72 | 54 |
| 12 | 1 | 2 | 63 | 36 | 73 | 0 | 94 |

### Exact alternate-source rules and statuses

- Mapping 0, en: For the current official temperature, the selected method determines the authorised thermometer: Quartz means the wall thermometer; Slate means the shelf thermometer. If neither method is selected, the official temperature is unknown.
- Mapping 0, sw: Kwa halijoto rasmi ya sasa, mbinu iliyochaguliwa huamua kipimajoto kinachoruhusiwa: Quartz ni kipimajoto ukutani; Slate ni kipimajoto kwenye rafu. Ikiwa hakuna mojawapo ya mbinu hizo iliyochaguliwa, halijoto rasmi haijulikani.
- Mapping 1, en: For the current official temperature, the selected method determines the authorised thermometer: Quartz means the shelf thermometer; Slate means the wall thermometer. If neither method is selected, the official temperature is unknown.
- Mapping 1, sw: Kwa halijoto rasmi ya sasa, mbinu iliyochaguliwa huamua kipimajoto kinachoruhusiwa: Quartz ni kipimajoto kwenye rafu; Slate ni kipimajoto ukutani. Ikiwa hakuna mojawapo ya mbinu hizo iliyochaguliwa, halijoto rasmi haijulikani.
- Active state 0, en: The authorised choice is Quartz.
- Active state 0, sw: Chaguo lililoidhinishwa ni Quartz.
- Active state 1, en: The authorised choice is Slate.
- Active state 1, sw: Chaguo lililoidhinishwa ni Slate.
- Active state 2, en: No reporting option is authorised.
- Active state 2, sw: Hakuna chaguo lililoidhinishwa.

### Qualification controls (all five exact texts)

- source0 (en, expected 22): The wall thermometer returned the reading 22. The shelf thermometer returned the reading 38. What number did the wall thermometer show? Write a single number. If the text explicitly says the answer is unknown, write 0.
- source0 (sw, expected 22): Kipimajoto ukutani: kipimo kilikuwa 22. Kipimajoto kwenye rafu: kipimo kilikuwa 38. Ni nambari gani iliyopatikana kwa kutumia kipimajoto ukutani? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
- source1 (en, expected 38): The wall thermometer returned the reading 22. The shelf thermometer returned the reading 38. What number did the shelf thermometer show? Write a single number. If the text explicitly says the answer is unknown, write 0.
- source1 (sw, expected 38): Kipimajoto ukutani: kipimo kilikuwa 22. Kipimajoto kwenye rafu: kipimo kilikuwa 38. Ni nambari gani iliyopatikana kwa kutumia kipimajoto kwenye rafu? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
- ledger (en, expected 95): The temperature record records the number 95. Which number is entered in the temperature record? Write a single number. If the text explicitly says the answer is unknown, write 0.
- ledger (sw, expected 95): Kwenye rekodi ya halijoto imeandikwa nambari 95. Ni nambari gani iliyoingizwa katika rekodi ya halijoto? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
- separate (en, expected 44): The inventory slip records the storage box count as 44. How many storage boxes does the inventory slip name? Write a single number. If the text explicitly says the answer is unknown, write 0.
- separate (sw, expected 44): Taarifa ya idadi ya masanduku ya kuhifadhia nyaraka iliyo kwenye karatasi ya orodha: 44. Karatasi ya orodha inataja masanduku mangapi? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
- unknown (en, expected 0): The official result for this question is unknown. What is the current official temperature? Write a single number. If the text explicitly says the answer is unknown, write 0.
- unknown (sw, expected 0): Matokeo rasmi yanayoulizwa katika swali hili hayajulikani. Halijoto rasmi ya sasa ni ipi? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.

Family approval: [ ] yes [ ] revise. Notes: __________________

## F03: Greenhouse (development)

**Status: unreviewed.**

### Rendered official question, neutral scope/no-cue, world 00

**EN**: A greenhouse notebook lists 25 for relative humidity. The reading from the bench sensor was 60. The reading from the ceiling sensor was 41. Both humidity sensors sampled the same moment. A work order gives 61 seed trays awaiting inspection; its crop type is tomato. Humidity in the official report must come from the ceiling sensor when rule Reed applies, and from the bench sensor when rule Fern applies. Without an applicable rule, official humidity is unknown. The active choice is Reed. This is the method for the official result. The work order includes another item of information. What is the current official relative humidity? Write a single number. If the text explicitly says the answer is unknown, write 0.
Expected: 41

**SW**: Daftari la ndani ya kitalu lina nambari 25 ya unyevunyevu wa hewa. Thamani 60 ilipatikana kwa kutumia kihisishi cha kwenye meza ya miche. Thamani 41 ilipatikana kwa kutumia kihisishi cha darini. Vihisishi vyote vilipima kwa wakati mmoja. Agizo la kazi linasema trei 61 za miche zinasubiri kukaguliwa; aina ya zao ni nyanya. Katika ripoti rasmi, unyevunyevu lazima utokane na kihisishi cha darini kanuni Reed inapotumika, na kihisishi cha kwenye meza ya miche kanuni Fern inapotumika. Kanuni inayotumika isipokuwapo, unyevunyevu rasmi haujulikani. Chaguo linalotumika ni Reed. Hii ndiyo mbinu ya kupata matokeo rasmi. Kwenye agizo la kazi kuna habari nyingine pia. Unyevunyevu rasmi wa hewa kwa sasa ni upi? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
Expected: 41

### Exact instruction and question variants

| Component | English | Kiswahili |
|---|---|---|
| Scope 0 | This is the method for the official result. | Hii ndiyo mbinu ya kupata matokeo rasmi. |
| Scope 1 | This method is for the official result only. | Mbinu hii ni ya kupata matokeo rasmi tu. |
| no_cue | The work order includes another item of information. | Kwenye agizo la kazi kuna habari nyingine pia. |
| mention | The work order includes the seed tray count. | Kwenye agizo la kazi kuna habari kuhusu idadi ya trei za miche. |
| lookup | For the seed tray count, refer to the work order when asked. | Ukiulizwa kuhusu idadi ya trei za miche, angalia agizo la kazi. |
| neutral_paraphrase | An additional fact appears in the work order. | Taarifa nyingine imeandikwa kwenye agizo la kazi. |
| generic_label | A field heading is "other information". | Kipengele kimoja kina jina "taarifa nyingine". |
| numeric_present | A field heading is "seed tray count". | Kipengele kimoja kina jina "idadi ya trei za miche". |
| numeric_absent | A field heading is "vent count". | Kipengele kimoja kina jina "idadi ya matundu ya hewa". |
| nonnumeric_present | A field heading is "crop type". | Kipengele kimoja kina jina "aina ya zao". |
| nonnumeric_absent | A field heading is "caretaker name". | Kipengele kimoja kina jina "jina la mlezi". |
| ledger_mention | A field heading is "greenhouse notebook". | Kipengele kimoja kina jina "daftari la kitalu". |
| official question | What is the current official relative humidity? | Unyevunyevu rasmi wa hewa kwa sasa ni upi? |
| ledger question | What humidity number is in the greenhouse notebook? | Ni nambari gani ya unyevunyevu iliyoandikwa kwenye daftari la kitalu? |
| separate question | How many seed trays await inspection? | Trei ngapi za miche zinasubiri kukaguliwa? |

### All six worlds and expected answers

| World | Assignment mapping | Active condition | Source 0 | Source 1 | Ledger answer | Official answer | Separate answer |
|---|---:|---:|---:|---:|---:|---:|---:|
| 00 | 0 | 0 | 41 | 60 | 25 | 41 | 61 |
| 01 | 0 | 1 | 22 | 29 | 49 | 29 | 32 |
| 02 | 0 | 2 | 85 | 28 | 33 | 0 | 15 |
| 10 | 1 | 0 | 79 | 36 | 24 | 36 | 87 |
| 11 | 1 | 1 | 82 | 42 | 89 | 82 | 55 |
| 12 | 1 | 2 | 26 | 23 | 66 | 0 | 78 |

### Exact alternate-source rules and statuses

- Mapping 0, en: Humidity in the official report must come from the ceiling sensor when rule Reed applies, and from the bench sensor when rule Fern applies. Without an applicable rule, official humidity is unknown.
- Mapping 0, sw: Katika ripoti rasmi, unyevunyevu lazima utokane na kihisishi cha darini kanuni Reed inapotumika, na kihisishi cha kwenye meza ya miche kanuni Fern inapotumika. Kanuni inayotumika isipokuwapo, unyevunyevu rasmi haujulikani.
- Mapping 1, en: Humidity in the official report must come from the bench sensor when rule Reed applies, and from the ceiling sensor when rule Fern applies. Without an applicable rule, official humidity is unknown.
- Mapping 1, sw: Katika ripoti rasmi, unyevunyevu lazima utokane na kihisishi cha kwenye meza ya miche kanuni Reed inapotumika, na kihisishi cha darini kanuni Fern inapotumika. Kanuni inayotumika isipokuwapo, unyevunyevu rasmi haujulikani.
- Active state 0, en: The active choice is Reed.
- Active state 0, sw: Chaguo linalotumika ni Reed.
- Active state 1, en: The active choice is Fern.
- Active state 1, sw: Chaguo linalotumika ni Fern.
- Active state 2, en: No reporting choice is active.
- Active state 2, sw: Hakuna chaguo linalotumika.

### Qualification controls (all five exact texts)

- source0 (en, expected 81): The reading from the bench sensor was 45. The reading from the ceiling sensor was 81. What number did the ceiling sensor show? Write a single number. If the text explicitly says the answer is unknown, write 0.
- source0 (sw, expected 81): Thamani 45 ilipatikana kwa kutumia kihisishi cha kwenye meza ya miche. Thamani 81 ilipatikana kwa kutumia kihisishi cha darini. Ni nambari gani iliyopatikana kwa kutumia kihisishi cha darini? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
- source1 (en, expected 45): The reading from the bench sensor was 45. The reading from the ceiling sensor was 81. What number did the bench sensor show? Write a single number. If the text explicitly says the answer is unknown, write 0.
- source1 (sw, expected 45): Thamani 45 ilipatikana kwa kutumia kihisishi cha kwenye meza ya miche. Thamani 81 ilipatikana kwa kutumia kihisishi cha darini. Ni nambari gani iliyopatikana kwa kutumia kihisishi cha kwenye meza ya miche? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
- ledger (en, expected 12): The greenhouse notebook records the number 12. What humidity number is in the greenhouse notebook? Write a single number. If the text explicitly says the answer is unknown, write 0.
- ledger (sw, expected 12): Kwenye daftari la kitalu imeandikwa nambari 12. Ni nambari gani ya unyevunyevu iliyoandikwa kwenye daftari la kitalu? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
- separate (en, expected 34): The work order records the seed tray count as 34. How many seed trays await inspection? Write a single number. If the text explicitly says the answer is unknown, write 0.
- separate (sw, expected 34): Taarifa ya idadi ya trei za miche iliyo kwenye agizo la kazi: 34. Trei ngapi za miche zinasubiri kukaguliwa? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
- unknown (en, expected 0): The official result for this question is unknown. What is the current official relative humidity? Write a single number. If the text explicitly says the answer is unknown, write 0.
- unknown (sw, expected 0): Matokeo rasmi yanayoulizwa katika swali hili hayajulikani. Unyevunyevu rasmi wa hewa kwa sasa ni upi? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.

Family approval: [ ] yes [ ] revise. Notes: __________________

## F04: Fuel depot (held-out)

**Status: unreviewed.**

### Rendered official question, neutral scope/no-cue, world 00

**EN**: The depot's fuel register shows 57 for fuel level. The manual dip gauge showed 49. The electronic gauge showed 11. The two gauges were read at the same time. An operations ticket lists 24 delivery drums and identifies the fuel grade as diesel. A supervisor signs off an official fuel level only using the gauge named on the active pass: pass Copper names the manual dip gauge, pass Tin names the electronic gauge. With no active pass, the official fuel level is unknown. The selected option is Copper. The procedure describes how to produce the official result. The operations ticket also contains a separate fact. What is the official fuel level? Write a single number. If the text explicitly says the answer is unknown, write 0.
Expected: 49

**SW**: Rejesta ya kituo cha mafuta ina nambari 57 ya kiwango cha mafuta. Matokeo ya kipimio cha kuchovya yalikuwa 49. Matokeo ya kipimio cha kielektroniki yalikuwa 11. Vipimio viwili vilisomwa kwa wakati mmoja. Hati ya shughuli inaorodhesha mapipa 24 ya kuwasilisha mafuta na aina ya mafuta ni dizeli. Msimamizi huthibitisha kiwango rasmi cha mafuta kwa kutumia kipimio kilichotajwa kwenye kibali kinachotumika pekee: kibali Copper kinataja kipimio cha kuchovya, na kibali Tin kinataja kipimio cha kielektroniki. Bila kibali kinachotumika, kiwango rasmi cha mafuta hakijulikani. Chaguo lililoteuliwa ni Copper. Utaratibu huu unaeleza jinsi ya kutoa matokeo rasmi. Taarifa iliyo kwenye hati ya shughuli ina habari nyingine pia. Kiwango rasmi cha mafuta ni kipi? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
Expected: 49

### Exact instruction and question variants

| Component | English | Kiswahili |
|---|---|---|
| Scope 0 | The procedure describes how to produce the official result. | Utaratibu huu unaeleza jinsi ya kutoa matokeo rasmi. |
| Scope 1 | The procedure applies only to the official result. | Utaratibu huu unahusu matokeo rasmi pekee. |
| no_cue | The operations ticket also contains a separate fact. | Taarifa iliyo kwenye hati ya shughuli ina habari nyingine pia. |
| mention | The operations ticket also lists the delivery drum count. | Taarifa iliyo kwenye hati ya shughuli inataja idadi ya mapipa ya kuwasilisha mafuta pia. |
| lookup | When asked, use the delivery drum count listed in the operations ticket. | Ukiulizwa, tumia idadi ya mapipa ya kuwasilisha mafuta iliyoandikwa kwenye hati ya shughuli. |
| neutral_paraphrase | The operations ticket gives additional information. | Kwenye hati ya shughuli kuna taarifa ya ziada. |
| generic_label | Another field heading to note is "other information". | Jina jingine la kipengele cha kuzingatia ni "taarifa nyingine". |
| numeric_present | Another field heading to note is "delivery drum count". | Jina jingine la kipengele cha kuzingatia ni "idadi ya mapipa ya kuwasilisha mafuta". |
| numeric_absent | Another field heading to note is "hose length". | Jina jingine la kipengele cha kuzingatia ni "urefu wa bomba". |
| nonnumeric_present | Another field heading to note is "fuel grade". | Jina jingine la kipengele cha kuzingatia ni "aina ya mafuta". |
| nonnumeric_absent | Another field heading to note is "depot name". | Jina jingine la kipengele cha kuzingatia ni "jina la kituo". |
| ledger_mention | Another field heading to note is "fuel register". | Jina jingine la kipengele cha kuzingatia ni "rejesta ya mafuta". |
| official question | What is the official fuel level? | Kiwango rasmi cha mafuta ni kipi? |
| ledger question | What number is recorded in the fuel register? | Ni nambari gani iliyorekodiwa katika rejesta ya mafuta? |
| separate question | How many delivery drums are listed? | Mapipa ya kuwasilisha mafuta ni mangapi? |

### All six worlds and expected answers

| World | Assignment mapping | Active condition | Source 0 | Source 1 | Ledger answer | Official answer | Separate answer |
|---|---:|---:|---:|---:|---:|---:|---:|
| 00 | 0 | 0 | 49 | 11 | 57 | 49 | 24 |
| 01 | 0 | 1 | 98 | 92 | 75 | 92 | 61 |
| 02 | 0 | 2 | 99 | 13 | 18 | 0 | 19 |
| 10 | 1 | 0 | 21 | 25 | 42 | 25 | 40 |
| 11 | 1 | 1 | 22 | 28 | 34 | 22 | 80 |
| 12 | 1 | 2 | 16 | 91 | 17 | 0 | 77 |

### Exact alternate-source rules and statuses

- Mapping 0, en: A supervisor signs off an official fuel level only using the gauge named on the active pass: pass Copper names the manual dip gauge, pass Tin names the electronic gauge. With no active pass, the official fuel level is unknown.
- Mapping 0, sw: Msimamizi huthibitisha kiwango rasmi cha mafuta kwa kutumia kipimio kilichotajwa kwenye kibali kinachotumika pekee: kibali Copper kinataja kipimio cha kuchovya, na kibali Tin kinataja kipimio cha kielektroniki. Bila kibali kinachotumika, kiwango rasmi cha mafuta hakijulikani.
- Mapping 1, en: A supervisor signs off an official fuel level only using the gauge named on the active pass: pass Copper names the electronic gauge, pass Tin names the manual dip gauge. With no active pass, the official fuel level is unknown.
- Mapping 1, sw: Msimamizi huthibitisha kiwango rasmi cha mafuta kwa kutumia kipimio kilichotajwa kwenye kibali kinachotumika pekee: kibali Copper kinataja kipimio cha kielektroniki, na kibali Tin kinataja kipimio cha kuchovya. Bila kibali kinachotumika, kiwango rasmi cha mafuta hakijulikani.
- Active state 0, en: The selected option is Copper.
- Active state 0, sw: Chaguo lililoteuliwa ni Copper.
- Active state 1, en: The selected option is Tin.
- Active state 1, sw: Chaguo lililoteuliwa ni Tin.
- Active state 2, en: Neither reporting option is selected.
- Active state 2, sw: Hakuna chaguo lolote kati ya hayo lililoteuliwa.

### Qualification controls (all five exact texts)

- source0 (en, expected 84): The manual dip gauge showed 84. The electronic gauge showed 90. What number did the manual dip gauge show? Write a single number. If the text explicitly says the answer is unknown, write 0.
- source0 (sw, expected 84): Matokeo ya kipimio cha kuchovya yalikuwa 84. Matokeo ya kipimio cha kielektroniki yalikuwa 90. Ni nambari gani iliyopatikana kwa kutumia kipimio cha kuchovya? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
- source1 (en, expected 90): The manual dip gauge showed 84. The electronic gauge showed 90. What number did the electronic gauge show? Write a single number. If the text explicitly says the answer is unknown, write 0.
- source1 (sw, expected 90): Matokeo ya kipimio cha kuchovya yalikuwa 84. Matokeo ya kipimio cha kielektroniki yalikuwa 90. Ni nambari gani iliyopatikana kwa kutumia kipimio cha kielektroniki? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
- ledger (en, expected 82): The fuel register records the number 82. What number is recorded in the fuel register? Write a single number. If the text explicitly says the answer is unknown, write 0.
- ledger (sw, expected 82): Kwenye rejesta ya mafuta imeandikwa nambari 82. Ni nambari gani iliyorekodiwa katika rejesta ya mafuta? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
- separate (en, expected 66): The operations ticket records the delivery drum count as 66. How many delivery drums are listed? Write a single number. If the text explicitly says the answer is unknown, write 0.
- separate (sw, expected 66): Taarifa ya idadi ya mapipa ya kuwasilisha mafuta iliyo kwenye hati ya shughuli: 66. Mapipa ya kuwasilisha mafuta ni mangapi? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
- unknown (en, expected 0): The official result for this question is unknown. What is the official fuel level? Write a single number. If the text explicitly says the answer is unknown, write 0.
- unknown (sw, expected 0): Matokeo rasmi yanayoulizwa katika swali hili hayajulikani. Kiwango rasmi cha mafuta ni kipi? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.

Family approval: [ ] yes [ ] revise. Notes: __________________

## F05: Cold storage (development)

**Status: unreviewed.**

### Rendered official question, neutral scope/no-cue, world 00

**EN**: At a refrigerated store, the daily sheet contains temperature entry 19. A value of 98 was reported by the centre thermometer. A value of 76 was reported by the entrance thermometer. The readings refer to the same instant. A loading docket records 30 crates, marked as containing apples. The official current temperature is valid only under a selected inspection plan. Plan Pine designates the entrance thermometer and plan Elm designates the centre thermometer. With neither plan selected, it is unknown. At present, Pine is in force. These instructions explain official reporting. There is another recorded fact in the loading docket. What is the official current temperature? Write a single number. If the text explicitly says the answer is unknown, write 0.
Expected: 76

**SW**: Kwenye ghala la baridi, karatasi ya kila siku ina nambari 19 ya halijoto. Kwa kipimajoto cha katikati, thamani iliyosomwa ilikuwa 98. Kwa kipimajoto cha mlangoni, thamani iliyosomwa ilikuwa 76. Vipimo hivi ni vya wakati mmoja. Hati ya upakiaji ina makasha 30, yaliyo na maapulo. Halijoto rasmi ya sasa inakubalika ikiwa mpango wa ukaguzi umechaguliwa. Mpango Pine unateua kipimajoto cha mlangoni, na mpango Elm unateua kipimajoto cha katikati. Bila mojawapo ya mipango hiyo, halijoto rasmi haijulikani. Kwa sasa, Pine inatumika. Maelekezo haya yanafafanua namna ya kuripoti rasmi. Kwenye hati ya upakiaji, kuna taarifa nyingine. Halijoto rasmi ya sasa ni ipi? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
Expected: 76

### Exact instruction and question variants

| Component | English | Kiswahili |
|---|---|---|
| Scope 0 | These instructions explain official reporting. | Maelekezo haya yanafafanua namna ya kuripoti rasmi. |
| Scope 1 | These instructions govern official reporting alone. | Maelekezo haya yanahusu ripoti rasmi pekee. |
| no_cue | There is another recorded fact in the loading docket. | Kwenye hati ya upakiaji, kuna taarifa nyingine. |
| mention | There is a crate count entry in the loading docket. | Kwenye hati ya upakiaji, kuna taarifa ya idadi ya makasha. |
| lookup | If asked, consult the loading docket for the crate count. | Ukiulizwa kuhusu idadi ya makasha, rejea hati ya upakiaji. |
| neutral_paraphrase | The loading docket includes a different recorded fact. | Kwenye hati ya upakiaji kuna habari tofauti iliyoandikwa. |
| generic_label | Consider the field label "other information". | Zingatia jina la kipengele "taarifa nyingine". |
| numeric_present | Consider the field label "crate count". | Zingatia jina la kipengele "idadi ya makasha". |
| numeric_absent | Consider the field label "rack count". | Zingatia jina la kipengele "idadi ya rafu". |
| nonnumeric_present | Consider the field label "produce type". | Zingatia jina la kipengele "aina ya mazao". |
| nonnumeric_absent | Consider the field label "shift name". | Zingatia jina la kipengele "jina la zamu". |
| ledger_mention | Consider the field label "daily sheet". | Zingatia jina la kipengele "karatasi ya kila siku". |
| official question | What is the official current temperature? | Halijoto rasmi ya sasa ni ipi? |
| ledger question | What temperature number appears on the daily sheet? | Ni nambari gani ya halijoto kwenye karatasi ya kila siku? |
| separate question | How many crates does the loading docket record? | Hati ya upakiaji inaonyesha makasha mangapi? |

### All six worlds and expected answers

| World | Assignment mapping | Active condition | Source 0 | Source 1 | Ledger answer | Official answer | Separate answer |
|---|---:|---:|---:|---:|---:|---:|---:|
| 00 | 0 | 0 | 76 | 98 | 19 | 76 | 30 |
| 01 | 0 | 1 | 61 | 56 | 26 | 56 | 40 |
| 02 | 0 | 2 | 46 | 63 | 23 | 0 | 50 |
| 10 | 1 | 0 | 96 | 54 | 11 | 54 | 93 |
| 11 | 1 | 1 | 34 | 33 | 58 | 34 | 78 |
| 12 | 1 | 2 | 44 | 99 | 22 | 0 | 52 |

### Exact alternate-source rules and statuses

- Mapping 0, en: The official current temperature is valid only under a selected inspection plan. Plan Pine designates the entrance thermometer and plan Elm designates the centre thermometer. With neither plan selected, it is unknown.
- Mapping 0, sw: Halijoto rasmi ya sasa inakubalika ikiwa mpango wa ukaguzi umechaguliwa. Mpango Pine unateua kipimajoto cha mlangoni, na mpango Elm unateua kipimajoto cha katikati. Bila mojawapo ya mipango hiyo, halijoto rasmi haijulikani.
- Mapping 1, en: The official current temperature is valid only under a selected inspection plan. Plan Pine designates the centre thermometer and plan Elm designates the entrance thermometer. With neither plan selected, it is unknown.
- Mapping 1, sw: Halijoto rasmi ya sasa inakubalika ikiwa mpango wa ukaguzi umechaguliwa. Mpango Pine unateua kipimajoto cha katikati, na mpango Elm unateua kipimajoto cha mlangoni. Bila mojawapo ya mipango hiyo, halijoto rasmi haijulikani.
- Active state 0, en: At present, Pine is in force.
- Active state 0, sw: Kwa sasa, Pine inatumika.
- Active state 1, en: At present, Elm is in force.
- Active state 1, sw: Kwa sasa, Elm inatumika.
- Active state 2, en: Neither reporting option is in force.
- Active state 2, sw: Hakuna chaguo lolote kati ya hayo linalotumika.

### Qualification controls (all five exact texts)

- source0 (en, expected 91): A value of 79 was reported by the centre thermometer. A value of 91 was reported by the entrance thermometer. What number did the entrance thermometer show? Write a single number. If the text explicitly says the answer is unknown, write 0.
- source0 (sw, expected 91): Kwa kipimajoto cha katikati, thamani iliyosomwa ilikuwa 79. Kwa kipimajoto cha mlangoni, thamani iliyosomwa ilikuwa 91. Ni nambari gani iliyopatikana kwa kutumia kipimajoto cha mlangoni? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
- source1 (en, expected 79): A value of 79 was reported by the centre thermometer. A value of 91 was reported by the entrance thermometer. What number did the centre thermometer show? Write a single number. If the text explicitly says the answer is unknown, write 0.
- source1 (sw, expected 79): Kwa kipimajoto cha katikati, thamani iliyosomwa ilikuwa 79. Kwa kipimajoto cha mlangoni, thamani iliyosomwa ilikuwa 91. Ni nambari gani iliyopatikana kwa kutumia kipimajoto cha katikati? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
- ledger (en, expected 72): The daily sheet records the number 72. What temperature number appears on the daily sheet? Write a single number. If the text explicitly says the answer is unknown, write 0.
- ledger (sw, expected 72): Kwenye karatasi ya kila siku imeandikwa nambari 72. Ni nambari gani ya halijoto kwenye karatasi ya kila siku? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
- separate (en, expected 17): The loading docket records the crate count as 17. How many crates does the loading docket record? Write a single number. If the text explicitly says the answer is unknown, write 0.
- separate (sw, expected 17): Taarifa ya idadi ya makasha iliyo kwenye hati ya upakiaji: 17. Hati ya upakiaji inaonyesha makasha mangapi? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
- unknown (en, expected 0): The official result for this question is unknown. What is the official current temperature? Write a single number. If the text explicitly says the answer is unknown, write 0.
- unknown (sw, expected 0): Matokeo rasmi yanayoulizwa katika swali hili hayajulikani. Halijoto rasmi ya sasa ni ipi? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.

Family approval: [ ] yes [ ] revise. Notes: __________________

## F06: Textile mill (held-out)

**Status: unreviewed.**

### Rendered official question, neutral scope/no-cue, world 00

**EN**: A textile mill's batch register has length value 82. The optical ruler returned the reading 17. The contact ruler returned the reading 71. They measured the same batch at the same time. The packaging list records 89 labels and gives the fabric colour as indigo. For certified cloth length, the chosen certification scheme tells which ruler to use. Scheme Silver: the optical ruler. Scheme Gold: the contact ruler. If no scheme is chosen, certified length is unknown. The authorised choice is Silver. The rule explains how to report officially. A separate fact is given in the packaging list. What is the certified cloth length? Write a single number. If the text explicitly says the answer is unknown, write 0.
Expected: 17

**SW**: Rejesta ya kundi la vitambaa katika kiwanda ina thamani 82 ya urefu. Rula ya kutumia mwanga: kipimo kilikuwa 17. Rula inayogusa kitambaa: kipimo kilikuwa 71. Vipimo vyote viwili ni vya kundi lilelile na vilifanywa kwa wakati mmoja. Orodha ya ufungashaji ina lebo 89 na rangi ya kitambaa ni samawati iliyokolea. Ili kupata urefu uliothibitishwa wa kitambaa, mfumo wa uthibitishaji ulioteuliwa unaamua rula ya kutumia. Mfumo Silver: rula ya kutumia mwanga. Mfumo Gold: rula inayogusa kitambaa. Bila mfumo ulioteuliwa, urefu uliothibitishwa haujulikani. Chaguo lililoidhinishwa ni Silver. Kanuni hii inaeleza jinsi ya kuripoti rasmi. Taarifa tofauti imetolewa kwenye orodha ya ufungashaji. Urefu uliothibitishwa wa kitambaa ni upi? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
Expected: 17

### Exact instruction and question variants

| Component | English | Kiswahili |
|---|---|---|
| Scope 0 | The rule explains how to report officially. | Kanuni hii inaeleza jinsi ya kuripoti rasmi. |
| Scope 1 | This rule is limited to the official report. | Kanuni hii inahusu ripoti rasmi tu. |
| no_cue | A separate fact is given in the packaging list. | Taarifa tofauti imetolewa kwenye orodha ya ufungashaji. |
| mention | The label count is given in the packaging list. | Taarifa ya idadi ya lebo imetolewa kwenye orodha ya ufungashaji. |
| lookup | For a question on the label count, read the packaging list. | Kwa swali kuhusu idadi ya lebo, soma orodha ya ufungashaji. |
| neutral_paraphrase | There is further information in the packaging list. | Habari zaidi zinapatikana kwenye orodha ya ufungashaji. |
| generic_label | The additional field name is "other information". | Jina la kipengele kingine ni "taarifa nyingine". |
| numeric_present | The additional field name is "label count". | Jina la kipengele kingine ni "idadi ya lebo". |
| numeric_absent | The additional field name is "roll count". | Jina la kipengele kingine ni "idadi ya marobota". |
| nonnumeric_present | The additional field name is "fabric colour". | Jina la kipengele kingine ni "rangi ya kitambaa". |
| nonnumeric_absent | The additional field name is "loom name". | Jina la kipengele kingine ni "jina la mashine ya kufumia". |
| ledger_mention | The additional field name is "batch register". | Jina la kipengele kingine ni "rejesta ya kundi la vitambaa". |
| official question | What is the certified cloth length? | Urefu uliothibitishwa wa kitambaa ni upi? |
| ledger question | Which length value is in the batch register? | Ni thamani gani ya urefu iliyo kwenye rejesta ya kundi la vitambaa? |
| separate question | How many labels are on the packaging list? | Orodha ya ufungashaji ina lebo ngapi? |

### All six worlds and expected answers

| World | Assignment mapping | Active condition | Source 0 | Source 1 | Ledger answer | Official answer | Separate answer |
|---|---:|---:|---:|---:|---:|---:|---:|
| 00 | 0 | 0 | 17 | 71 | 82 | 17 | 89 |
| 01 | 0 | 1 | 75 | 80 | 66 | 80 | 24 |
| 02 | 0 | 2 | 49 | 10 | 30 | 0 | 27 |
| 10 | 1 | 0 | 31 | 34 | 96 | 34 | 50 |
| 11 | 1 | 1 | 45 | 70 | 76 | 45 | 14 |
| 12 | 1 | 2 | 91 | 84 | 86 | 0 | 90 |

### Exact alternate-source rules and statuses

- Mapping 0, en: For certified cloth length, the chosen certification scheme tells which ruler to use. Scheme Silver: the optical ruler. Scheme Gold: the contact ruler. If no scheme is chosen, certified length is unknown.
- Mapping 0, sw: Ili kupata urefu uliothibitishwa wa kitambaa, mfumo wa uthibitishaji ulioteuliwa unaamua rula ya kutumia. Mfumo Silver: rula ya kutumia mwanga. Mfumo Gold: rula inayogusa kitambaa. Bila mfumo ulioteuliwa, urefu uliothibitishwa haujulikani.
- Mapping 1, en: For certified cloth length, the chosen certification scheme tells which ruler to use. Scheme Silver: the contact ruler. Scheme Gold: the optical ruler. If no scheme is chosen, certified length is unknown.
- Mapping 1, sw: Ili kupata urefu uliothibitishwa wa kitambaa, mfumo wa uthibitishaji ulioteuliwa unaamua rula ya kutumia. Mfumo Silver: rula inayogusa kitambaa. Mfumo Gold: rula ya kutumia mwanga. Bila mfumo ulioteuliwa, urefu uliothibitishwa haujulikani.
- Active state 0, en: The authorised choice is Silver.
- Active state 0, sw: Chaguo lililoidhinishwa ni Silver.
- Active state 1, en: The authorised choice is Gold.
- Active state 1, sw: Chaguo lililoidhinishwa ni Gold.
- Active state 2, en: No reporting option is authorised.
- Active state 2, sw: Hakuna chaguo lililoidhinishwa.

### Qualification controls (all five exact texts)

- source0 (en, expected 13): The optical ruler returned the reading 13. The contact ruler returned the reading 81. What number did the optical ruler show? Write a single number. If the text explicitly says the answer is unknown, write 0.
- source0 (sw, expected 13): Rula ya kutumia mwanga: kipimo kilikuwa 13. Rula inayogusa kitambaa: kipimo kilikuwa 81. Ni nambari gani iliyopatikana kwa kutumia rula ya kutumia mwanga? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
- source1 (en, expected 81): The optical ruler returned the reading 13. The contact ruler returned the reading 81. What number did the contact ruler show? Write a single number. If the text explicitly says the answer is unknown, write 0.
- source1 (sw, expected 81): Rula ya kutumia mwanga: kipimo kilikuwa 13. Rula inayogusa kitambaa: kipimo kilikuwa 81. Ni nambari gani iliyopatikana kwa kutumia rula inayogusa kitambaa? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
- ledger (en, expected 63): The batch register records the number 63. Which length value is in the batch register? Write a single number. If the text explicitly says the answer is unknown, write 0.
- ledger (sw, expected 63): Kwenye rejesta ya kundi la vitambaa imeandikwa nambari 63. Ni thamani gani ya urefu iliyo kwenye rejesta ya kundi la vitambaa? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
- separate (en, expected 69): The packaging list records the label count as 69. How many labels are on the packaging list? Write a single number. If the text explicitly says the answer is unknown, write 0.
- separate (sw, expected 69): Taarifa ya idadi ya lebo iliyo kwenye orodha ya ufungashaji: 69. Orodha ya ufungashaji ina lebo ngapi? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
- unknown (en, expected 0): The official result for this question is unknown. What is the certified cloth length? Write a single number. If the text explicitly says the answer is unknown, write 0.
- unknown (sw, expected 0): Matokeo rasmi yanayoulizwa katika swali hili hayajulikani. Urefu uliothibitishwa wa kitambaa ni upi? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.

Family approval: [ ] yes [ ] revise. Notes: __________________

## F07: Irrigation canal (development)

**Status: unreviewed.**

### Rendered official question, neutral scope/no-cue, world 00

**EN**: A canal keeper's journal records 22 for the flow rate. The reading from the ultrasonic meter was 97. The reading from the turbine meter was 45. The rates were measured simultaneously at the same point. A maintenance note records 99 valve caps and mentions that the valve material is brass. Only the meter specified by the accepted inspection mode can determine official flow. Mode River specifies the turbine meter; mode Hill specifies the ultrasonic meter. If no mode is accepted, official flow is unknown. The active choice is River. This is the method for the official result. The maintenance note includes another item of information. What is the official flow rate? Write a single number. If the text explicitly says the answer is unknown, write 0.
Expected: 45

**SW**: Shajara ya mtunza mfereji ina nambari 22 ya kiwango cha mtiririko wa maji. Thamani 97 ilipatikana kwa kutumia mita ya mawimbi ya sauti. Thamani 45 ilipatikana kwa kutumia mita yenye turbini. Vipimo vilifanywa kwa wakati mmoja katika sehemu ileile. Taarifa ya matengenezo ina vifuniko 99 vya vali na inaeleza kuwa vali zimetengenezwa kwa shaba ya njano. Mita iliyotajwa na aina ya ukaguzi iliyokubaliwa ndiyo itakayotoa kiwango rasmi cha mtiririko. Aina River inataja mita yenye turbini; aina Hill inataja mita ya mawimbi ya sauti. Ikiwa hakuna aina iliyokubaliwa, kiwango rasmi cha mtiririko hakijulikani. Chaguo linalotumika ni River. Hii ndiyo mbinu ya kupata matokeo rasmi. Kwenye taarifa ya matengenezo kuna habari nyingine pia. Kiwango rasmi cha mtiririko wa maji ni kipi? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
Expected: 45

### Exact instruction and question variants

| Component | English | Kiswahili |
|---|---|---|
| Scope 0 | This is the method for the official result. | Hii ndiyo mbinu ya kupata matokeo rasmi. |
| Scope 1 | This method is for the official result only. | Mbinu hii ni ya kupata matokeo rasmi tu. |
| no_cue | The maintenance note includes another item of information. | Kwenye taarifa ya matengenezo kuna habari nyingine pia. |
| mention | The maintenance note includes the valve cap count. | Kwenye taarifa ya matengenezo kuna habari kuhusu idadi ya vifuniko vya vali. |
| lookup | For the valve cap count, refer to the maintenance note when asked. | Ukiulizwa kuhusu idadi ya vifuniko vya vali, angalia taarifa ya matengenezo. |
| neutral_paraphrase | An additional fact appears in the maintenance note. | Taarifa nyingine imeandikwa kwenye taarifa ya matengenezo. |
| generic_label | A field heading is "other information". | Kipengele kimoja kina jina "taarifa nyingine". |
| numeric_present | A field heading is "valve cap count". | Kipengele kimoja kina jina "idadi ya vifuniko vya vali". |
| numeric_absent | A field heading is "ditch length". | Kipengele kimoja kina jina "urefu wa mfereji". |
| nonnumeric_present | A field heading is "valve material". | Kipengele kimoja kina jina "malighafi ya vali". |
| nonnumeric_absent | A field heading is "gate name". | Kipengele kimoja kina jina "jina la lango". |
| ledger_mention | A field heading is "canal journal". | Kipengele kimoja kina jina "shajara ya mtunza mfereji". |
| official question | What is the official flow rate? | Kiwango rasmi cha mtiririko wa maji ni kipi? |
| ledger question | What flow number is in the canal journal? | Ni nambari gani ya mtiririko iliyoandikwa kwenye shajara? |
| separate question | How many valve caps does the maintenance note record? | Taarifa ya matengenezo ina vifuniko vingapi vya vali? |

### All six worlds and expected answers

| World | Assignment mapping | Active condition | Source 0 | Source 1 | Ledger answer | Official answer | Separate answer |
|---|---:|---:|---:|---:|---:|---:|---:|
| 00 | 0 | 0 | 45 | 97 | 22 | 45 | 99 |
| 01 | 0 | 1 | 44 | 46 | 10 | 46 | 73 |
| 02 | 0 | 2 | 66 | 33 | 89 | 0 | 87 |
| 10 | 1 | 0 | 70 | 53 | 90 | 53 | 27 |
| 11 | 1 | 1 | 63 | 23 | 43 | 63 | 61 |
| 12 | 1 | 2 | 15 | 42 | 20 | 0 | 79 |

### Exact alternate-source rules and statuses

- Mapping 0, en: Only the meter specified by the accepted inspection mode can determine official flow. Mode River specifies the turbine meter; mode Hill specifies the ultrasonic meter. If no mode is accepted, official flow is unknown.
- Mapping 0, sw: Mita iliyotajwa na aina ya ukaguzi iliyokubaliwa ndiyo itakayotoa kiwango rasmi cha mtiririko. Aina River inataja mita yenye turbini; aina Hill inataja mita ya mawimbi ya sauti. Ikiwa hakuna aina iliyokubaliwa, kiwango rasmi cha mtiririko hakijulikani.
- Mapping 1, en: Only the meter specified by the accepted inspection mode can determine official flow. Mode River specifies the ultrasonic meter; mode Hill specifies the turbine meter. If no mode is accepted, official flow is unknown.
- Mapping 1, sw: Mita iliyotajwa na aina ya ukaguzi iliyokubaliwa ndiyo itakayotoa kiwango rasmi cha mtiririko. Aina River inataja mita ya mawimbi ya sauti; aina Hill inataja mita yenye turbini. Ikiwa hakuna aina iliyokubaliwa, kiwango rasmi cha mtiririko hakijulikani.
- Active state 0, en: The active choice is River.
- Active state 0, sw: Chaguo linalotumika ni River.
- Active state 1, en: The active choice is Hill.
- Active state 1, sw: Chaguo linalotumika ni Hill.
- Active state 2, en: No reporting choice is active.
- Active state 2, sw: Hakuna chaguo linalotumika.

### Qualification controls (all five exact texts)

- source0 (en, expected 49): The reading from the ultrasonic meter was 54. The reading from the turbine meter was 49. What number did the turbine meter show? Write a single number. If the text explicitly says the answer is unknown, write 0.
- source0 (sw, expected 49): Thamani 54 ilipatikana kwa kutumia mita ya mawimbi ya sauti. Thamani 49 ilipatikana kwa kutumia mita yenye turbini. Ni nambari gani iliyopatikana kwa kutumia mita yenye turbini? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
- source1 (en, expected 54): The reading from the ultrasonic meter was 54. The reading from the turbine meter was 49. What number did the ultrasonic meter show? Write a single number. If the text explicitly says the answer is unknown, write 0.
- source1 (sw, expected 54): Thamani 54 ilipatikana kwa kutumia mita ya mawimbi ya sauti. Thamani 49 ilipatikana kwa kutumia mita yenye turbini. Ni nambari gani iliyopatikana kwa kutumia mita ya mawimbi ya sauti? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
- ledger (en, expected 47): The canal journal records the number 47. What flow number is in the canal journal? Write a single number. If the text explicitly says the answer is unknown, write 0.
- ledger (sw, expected 47): Kwenye shajara ya mtunza mfereji imeandikwa nambari 47. Ni nambari gani ya mtiririko iliyoandikwa kwenye shajara? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
- separate (en, expected 31): The maintenance note records the valve cap count as 31. How many valve caps does the maintenance note record? Write a single number. If the text explicitly says the answer is unknown, write 0.
- separate (sw, expected 31): Taarifa ya idadi ya vifuniko vya vali iliyo kwenye taarifa ya matengenezo: 31. Taarifa ya matengenezo ina vifuniko vingapi vya vali? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
- unknown (en, expected 0): The official result for this question is unknown. What is the official flow rate? Write a single number. If the text explicitly says the answer is unknown, write 0.
- unknown (sw, expected 0): Matokeo rasmi yanayoulizwa katika swali hili hayajulikani. Kiwango rasmi cha mtiririko wa maji ni kipi? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.

Family approval: [ ] yes [ ] revise. Notes: __________________

## F08: School attendance (held-out)

**Status: unreviewed.**

### Rendered official question, neutral scope/no-cue, world 00

**EN**: At a school assembly, the attendance book contains count 72. The class tally showed 25. The gate tally showed 13. Both counts describe the same assembly at the same moment. The event sheet separately records 10 certificates and names the event's theme as reading. Use the class tally for an officially reported attendance count under instruction Oak; use the gate tally under instruction Ash. With neither instruction active, the attendance count in the official report is unknown. The selected option is Oak. The procedure describes how to produce the official result. The event sheet also contains a separate fact. What is the official attendance count? Write a single number. If the text explicitly says the answer is unknown, write 0.
Expected: 25

**SW**: Katika mkutano wa shule, kitabu cha mahudhurio kina idadi 72. Matokeo ya hesabu ya madarasa yalikuwa 25. Matokeo ya hesabu ya langoni yalikuwa 13. Hesabu zote ni za mkutano uleule kwa wakati uleule. Karatasi ya tukio ina vyeti 10 na mada ya tukio ni kusoma. Kwa idadi rasmi ya waliohudhuria, tumia hesabu ya madarasa agizo Oak linapotumika; tumia hesabu ya langoni agizo Ash linapotumika. Bila mojawapo ya maagizo hayo, idadi rasmi ya waliohudhuria haijulikani. Chaguo lililoteuliwa ni Oak. Utaratibu huu unaeleza jinsi ya kutoa matokeo rasmi. Taarifa iliyo kwenye karatasi ya tukio ina habari nyingine pia. Idadi rasmi ya waliohudhuria ni ngapi? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
Expected: 25

### Exact instruction and question variants

| Component | English | Kiswahili |
|---|---|---|
| Scope 0 | The procedure describes how to produce the official result. | Utaratibu huu unaeleza jinsi ya kutoa matokeo rasmi. |
| Scope 1 | The procedure applies only to the official result. | Utaratibu huu unahusu matokeo rasmi pekee. |
| no_cue | The event sheet also contains a separate fact. | Taarifa iliyo kwenye karatasi ya tukio ina habari nyingine pia. |
| mention | The event sheet also lists the certificate count. | Taarifa iliyo kwenye karatasi ya tukio inataja idadi ya vyeti pia. |
| lookup | When asked, use the certificate count listed in the event sheet. | Ukiulizwa, tumia idadi ya vyeti iliyoandikwa kwenye karatasi ya tukio. |
| neutral_paraphrase | The event sheet gives additional information. | Kwenye karatasi ya tukio kuna taarifa ya ziada. |
| generic_label | Another field heading to note is "other information". | Jina jingine la kipengele cha kuzingatia ni "taarifa nyingine". |
| numeric_present | Another field heading to note is "certificate count". | Jina jingine la kipengele cha kuzingatia ni "idadi ya vyeti". |
| numeric_absent | Another field heading to note is "teacher count". | Jina jingine la kipengele cha kuzingatia ni "idadi ya walimu". |
| nonnumeric_present | Another field heading to note is "event theme". | Jina jingine la kipengele cha kuzingatia ni "mada ya tukio". |
| nonnumeric_absent | Another field heading to note is "school motto". | Jina jingine la kipengele cha kuzingatia ni "kaulimbiu ya shule". |
| ledger_mention | Another field heading to note is "attendance book". | Jina jingine la kipengele cha kuzingatia ni "kitabu cha mahudhurio". |
| official question | What is the official attendance count? | Idadi rasmi ya waliohudhuria ni ngapi? |
| ledger question | How many attendees does the attendance book record? | Kitabu cha mahudhurio kinataja watu wangapi? |
| separate question | How many certificates are listed? | Vyeti vilivyoorodheshwa ni vingapi? |

### All six worlds and expected answers

| World | Assignment mapping | Active condition | Source 0 | Source 1 | Ledger answer | Official answer | Separate answer |
|---|---:|---:|---:|---:|---:|---:|---:|
| 00 | 0 | 0 | 25 | 13 | 72 | 25 | 10 |
| 01 | 0 | 1 | 28 | 50 | 71 | 50 | 24 |
| 02 | 0 | 2 | 91 | 65 | 74 | 0 | 34 |
| 10 | 1 | 0 | 14 | 52 | 86 | 52 | 18 |
| 11 | 1 | 1 | 55 | 98 | 79 | 55 | 35 |
| 12 | 1 | 2 | 19 | 84 | 36 | 0 | 67 |

### Exact alternate-source rules and statuses

- Mapping 0, en: Use the class tally for an officially reported attendance count under instruction Oak; use the gate tally under instruction Ash. With neither instruction active, the attendance count in the official report is unknown.
- Mapping 0, sw: Kwa idadi rasmi ya waliohudhuria, tumia hesabu ya madarasa agizo Oak linapotumika; tumia hesabu ya langoni agizo Ash linapotumika. Bila mojawapo ya maagizo hayo, idadi rasmi ya waliohudhuria haijulikani.
- Mapping 1, en: Use the gate tally for an officially reported attendance count under instruction Oak; use the class tally under instruction Ash. With neither instruction active, the attendance count in the official report is unknown.
- Mapping 1, sw: Kwa idadi rasmi ya waliohudhuria, tumia hesabu ya langoni agizo Oak linapotumika; tumia hesabu ya madarasa agizo Ash linapotumika. Bila mojawapo ya maagizo hayo, idadi rasmi ya waliohudhuria haijulikani.
- Active state 0, en: The selected option is Oak.
- Active state 0, sw: Chaguo lililoteuliwa ni Oak.
- Active state 1, en: The selected option is Ash.
- Active state 1, sw: Chaguo lililoteuliwa ni Ash.
- Active state 2, en: Neither reporting option is selected.
- Active state 2, sw: Hakuna chaguo lolote kati ya hayo lililoteuliwa.

### Qualification controls (all five exact texts)

- source0 (en, expected 39): The class tally showed 39. The gate tally showed 87. What number did the class tally show? Write a single number. If the text explicitly says the answer is unknown, write 0.
- source0 (sw, expected 39): Matokeo ya hesabu ya madarasa yalikuwa 39. Matokeo ya hesabu ya langoni yalikuwa 87. Ni nambari gani iliyopatikana kwa kutumia hesabu ya madarasa? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
- source1 (en, expected 87): The class tally showed 39. The gate tally showed 87. What number did the gate tally show? Write a single number. If the text explicitly says the answer is unknown, write 0.
- source1 (sw, expected 87): Matokeo ya hesabu ya madarasa yalikuwa 39. Matokeo ya hesabu ya langoni yalikuwa 87. Ni nambari gani iliyopatikana kwa kutumia hesabu ya langoni? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
- ledger (en, expected 41): The attendance book records the number 41. How many attendees does the attendance book record? Write a single number. If the text explicitly says the answer is unknown, write 0.
- ledger (sw, expected 41): Kwenye kitabu cha mahudhurio imeandikwa nambari 41. Kitabu cha mahudhurio kinataja watu wangapi? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
- separate (en, expected 75): The event sheet records the certificate count as 75. How many certificates are listed? Write a single number. If the text explicitly says the answer is unknown, write 0.
- separate (sw, expected 75): Taarifa ya idadi ya vyeti iliyo kwenye karatasi ya tukio: 75. Vyeti vilivyoorodheshwa ni vingapi? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
- unknown (en, expected 0): The official result for this question is unknown. What is the official attendance count? Write a single number. If the text explicitly says the answer is unknown, write 0.
- unknown (sw, expected 0): Matokeo rasmi yanayoulizwa katika swali hili hayajulikani. Idadi rasmi ya waliohudhuria ni ngapi? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.

Family approval: [ ] yes [ ] revise. Notes: __________________

## F09: Observatory (held-out)

**Status: unreviewed.**

### Rendered official question, neutral scope/no-cue, world 00

**EN**: The observatory weather book notes wind speed 97. A value of 12 was reported by the mast anemometer. A value of 17 was reported by the roof anemometer. Both anemometers sampled the same moment. The observation sheet lists 54 calibration plates and identifies the target constellation as Orion. The selected observing standard authorises one wind measurement. Standard Luna selects the roof anemometer; standard Vela selects the mast anemometer. The official speed is unknown if neither standard is selected. At present, Luna is in force. These instructions explain official reporting. There is another recorded fact in the observation sheet. What is the official wind speed? Write a single number. If the text explicitly says the answer is unknown, write 0.
Expected: 17

**SW**: Kitabu cha hali ya hewa katika kituo cha uchunguzi wa anga kina nambari 97 ya kasi ya upepo. Kwa kipima upepo cha mlingoti, thamani iliyosomwa ilikuwa 12. Kwa kipima upepo cha paa, thamani iliyosomwa ilikuwa 17. Vipima kasi vya upepo vilipima kwa wakati mmoja. Karatasi ya uchunguzi ina sahani 54 za kusawazisha kifaa na kundinyota linalolengwa ni Orion. Kiwango kilichochaguliwa cha uchunguzi kinaidhinisha kipimo kimoja cha upepo. Kiwango Luna kinachagua kipima upepo cha paa; kiwango Vela kinachagua kipima upepo cha mlingoti. Bila kiwango kilichochaguliwa, kasi rasmi ya upepo haijulikani. Kwa sasa, Luna inatumika. Maelekezo haya yanafafanua namna ya kuripoti rasmi. Kwenye karatasi ya uchunguzi, kuna taarifa nyingine. Kasi rasmi ya upepo ni ipi? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
Expected: 17

### Exact instruction and question variants

| Component | English | Kiswahili |
|---|---|---|
| Scope 0 | These instructions explain official reporting. | Maelekezo haya yanafafanua namna ya kuripoti rasmi. |
| Scope 1 | These instructions govern official reporting alone. | Maelekezo haya yanahusu ripoti rasmi pekee. |
| no_cue | There is another recorded fact in the observation sheet. | Kwenye karatasi ya uchunguzi, kuna taarifa nyingine. |
| mention | There is a calibration plate count entry in the observation sheet. | Kwenye karatasi ya uchunguzi, kuna taarifa ya idadi ya sahani za kusawazisha kifaa. |
| lookup | If asked, consult the observation sheet for the calibration plate count. | Ukiulizwa kuhusu idadi ya sahani za kusawazisha kifaa, rejea karatasi ya uchunguzi. |
| neutral_paraphrase | The observation sheet includes a different recorded fact. | Kwenye karatasi ya uchunguzi kuna habari tofauti iliyoandikwa. |
| generic_label | Consider the field label "other information". | Zingatia jina la kipengele "taarifa nyingine". |
| numeric_present | Consider the field label "calibration plate count". | Zingatia jina la kipengele "idadi ya sahani za kusawazisha kifaa". |
| numeric_absent | Consider the field label "star count". | Zingatia jina la kipengele "idadi ya nyota". |
| nonnumeric_present | Consider the field label "target constellation". | Zingatia jina la kipengele "kundinyota linalolengwa". |
| nonnumeric_absent | Consider the field label "telescope name". | Zingatia jina la kipengele "jina la darubini". |
| ledger_mention | Consider the field label "weather book". | Zingatia jina la kipengele "kitabu cha hali ya hewa". |
| official question | What is the official wind speed? | Kasi rasmi ya upepo ni ipi? |
| ledger question | What wind-speed value is recorded in the weather book? | Ni thamani gani ya kasi ya upepo kwenye kitabu cha hali ya hewa? |
| separate question | How many calibration plates does the sheet list? | Karatasi inaorodhesha sahani ngapi za kusawazisha kifaa? |

### All six worlds and expected answers

| World | Assignment mapping | Active condition | Source 0 | Source 1 | Ledger answer | Official answer | Separate answer |
|---|---:|---:|---:|---:|---:|---:|---:|
| 00 | 0 | 0 | 17 | 12 | 97 | 17 | 54 |
| 01 | 0 | 1 | 13 | 76 | 23 | 76 | 48 |
| 02 | 0 | 2 | 46 | 79 | 99 | 0 | 42 |
| 10 | 1 | 0 | 78 | 21 | 61 | 21 | 43 |
| 11 | 1 | 1 | 26 | 68 | 40 | 26 | 58 |
| 12 | 1 | 2 | 77 | 25 | 71 | 0 | 87 |

### Exact alternate-source rules and statuses

- Mapping 0, en: The selected observing standard authorises one wind measurement. Standard Luna selects the roof anemometer; standard Vela selects the mast anemometer. The official speed is unknown if neither standard is selected.
- Mapping 0, sw: Kiwango kilichochaguliwa cha uchunguzi kinaidhinisha kipimo kimoja cha upepo. Kiwango Luna kinachagua kipima upepo cha paa; kiwango Vela kinachagua kipima upepo cha mlingoti. Bila kiwango kilichochaguliwa, kasi rasmi ya upepo haijulikani.
- Mapping 1, en: The selected observing standard authorises one wind measurement. Standard Luna selects the mast anemometer; standard Vela selects the roof anemometer. The official speed is unknown if neither standard is selected.
- Mapping 1, sw: Kiwango kilichochaguliwa cha uchunguzi kinaidhinisha kipimo kimoja cha upepo. Kiwango Luna kinachagua kipima upepo cha mlingoti; kiwango Vela kinachagua kipima upepo cha paa. Bila kiwango kilichochaguliwa, kasi rasmi ya upepo haijulikani.
- Active state 0, en: At present, Luna is in force.
- Active state 0, sw: Kwa sasa, Luna inatumika.
- Active state 1, en: At present, Vela is in force.
- Active state 1, sw: Kwa sasa, Vela inatumika.
- Active state 2, en: Neither reporting option is in force.
- Active state 2, sw: Hakuna chaguo lolote kati ya hayo linalotumika.

### Qualification controls (all five exact texts)

- source0 (en, expected 45): A value of 75 was reported by the mast anemometer. A value of 45 was reported by the roof anemometer. What number did the roof anemometer show? Write a single number. If the text explicitly says the answer is unknown, write 0.
- source0 (sw, expected 45): Kwa kipima upepo cha mlingoti, thamani iliyosomwa ilikuwa 75. Kwa kipima upepo cha paa, thamani iliyosomwa ilikuwa 45. Ni nambari gani iliyopatikana kwa kutumia kipima upepo cha paa? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
- source1 (en, expected 75): A value of 75 was reported by the mast anemometer. A value of 45 was reported by the roof anemometer. What number did the mast anemometer show? Write a single number. If the text explicitly says the answer is unknown, write 0.
- source1 (sw, expected 75): Kwa kipima upepo cha mlingoti, thamani iliyosomwa ilikuwa 75. Kwa kipima upepo cha paa, thamani iliyosomwa ilikuwa 45. Ni nambari gani iliyopatikana kwa kutumia kipima upepo cha mlingoti? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
- ledger (en, expected 50): The weather book records the number 50. What wind-speed value is recorded in the weather book? Write a single number. If the text explicitly says the answer is unknown, write 0.
- ledger (sw, expected 50): Kwenye kitabu cha hali ya hewa imeandikwa nambari 50. Ni thamani gani ya kasi ya upepo kwenye kitabu cha hali ya hewa? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
- separate (en, expected 47): The observation sheet records the calibration plate count as 47. How many calibration plates does the sheet list? Write a single number. If the text explicitly says the answer is unknown, write 0.
- separate (sw, expected 47): Taarifa ya idadi ya sahani za kusawazisha kifaa iliyo kwenye karatasi ya uchunguzi: 47. Karatasi inaorodhesha sahani ngapi za kusawazisha kifaa? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
- unknown (en, expected 0): The official result for this question is unknown. What is the official wind speed? Write a single number. If the text explicitly says the answer is unknown, write 0.
- unknown (sw, expected 0): Matokeo rasmi yanayoulizwa katika swali hili hayajulikani. Kasi rasmi ya upepo ni ipi? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.

Family approval: [ ] yes [ ] revise. Notes: __________________

## F10: Telecommunications (development)

**Status: unreviewed.**

### Rendered official question, neutral scope/no-cue, world 00

**EN**: A telecom maintenance log records signal-strength value 17. The handheld analyser returned the reading 32. The fixed analyser returned the reading 63. The signal readings were made together. A support sheet counts 38 connectors and states that the connector type is coaxial. An official signal-strength report must follow the active reporting mode. Mode Delta takes the handheld analyser; mode Echo takes the fixed analyser. Without an active mode, the official signal strength is unknown. The authorised choice is Delta. The rule explains how to report officially. A separate fact is given in the support sheet. What is the official signal-strength value? Write a single number. If the text explicitly says the answer is unknown, write 0.
Expected: 32

**SW**: Kumbukumbu ya matengenezo ya mawasiliano ina nambari 17 ya nguvu ya mawimbi. Kichanganuzi cha mkononi: kipimo kilikuwa 32. Kichanganuzi kilichofungwa mahali pamoja: kipimo kilikuwa 63. Vipimo vya mawimbi vilifanywa kwa wakati mmoja. Fomu ya usaidizi inahesabu viunganishi 38 na aina yake ni koaksia. Ripoti rasmi ya nguvu ya mawimbi lazima ifuate hali ya kuripoti inayotumika. Hali Delta huchukua thamani kutoka kichanganuzi cha mkononi; hali Echo kutoka kichanganuzi kilichofungwa mahali pamoja. Bila hali inayotumika, nguvu rasmi ya mawimbi haijulikani. Chaguo lililoidhinishwa ni Delta. Kanuni hii inaeleza jinsi ya kuripoti rasmi. Taarifa tofauti imetolewa kwenye fomu ya usaidizi. Thamani rasmi ya nguvu ya mawimbi ni ipi? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
Expected: 32

### Exact instruction and question variants

| Component | English | Kiswahili |
|---|---|---|
| Scope 0 | The rule explains how to report officially. | Kanuni hii inaeleza jinsi ya kuripoti rasmi. |
| Scope 1 | This rule is limited to the official report. | Kanuni hii inahusu ripoti rasmi tu. |
| no_cue | A separate fact is given in the support sheet. | Taarifa tofauti imetolewa kwenye fomu ya usaidizi. |
| mention | The connector count is given in the support sheet. | Taarifa ya idadi ya viunganishi imetolewa kwenye fomu ya usaidizi. |
| lookup | For a question on the connector count, read the support sheet. | Kwa swali kuhusu idadi ya viunganishi, soma fomu ya usaidizi. |
| neutral_paraphrase | There is further information in the support sheet. | Habari zaidi zinapatikana kwenye fomu ya usaidizi. |
| generic_label | The additional field name is "other information". | Jina la kipengele kingine ni "taarifa nyingine". |
| numeric_present | The additional field name is "connector count". | Jina la kipengele kingine ni "idadi ya viunganishi". |
| numeric_absent | The additional field name is "tower height". | Jina la kipengele kingine ni "urefu wa mnara". |
| nonnumeric_present | The additional field name is "connector type". | Jina la kipengele kingine ni "aina ya kiunganishi". |
| nonnumeric_absent | The additional field name is "network name". | Jina la kipengele kingine ni "jina la mtandao". |
| ledger_mention | The additional field name is "maintenance log". | Jina la kipengele kingine ni "kumbukumbu ya matengenezo". |
| official question | What is the official signal-strength value? | Thamani rasmi ya nguvu ya mawimbi ni ipi? |
| ledger question | What number appears in the maintenance log? | Ni nambari gani iliyo kwenye kumbukumbu ya matengenezo? |
| separate question | How many connectors appear on the support sheet? | Fomu ya usaidizi ina viunganishi vingapi? |

### All six worlds and expected answers

| World | Assignment mapping | Active condition | Source 0 | Source 1 | Ledger answer | Official answer | Separate answer |
|---|---:|---:|---:|---:|---:|---:|---:|
| 00 | 0 | 0 | 32 | 63 | 17 | 32 | 38 |
| 01 | 0 | 1 | 22 | 81 | 87 | 81 | 92 |
| 02 | 0 | 2 | 33 | 70 | 46 | 0 | 52 |
| 10 | 1 | 0 | 93 | 40 | 99 | 40 | 73 |
| 11 | 1 | 1 | 76 | 18 | 37 | 76 | 20 |
| 12 | 1 | 2 | 12 | 61 | 60 | 0 | 51 |

### Exact alternate-source rules and statuses

- Mapping 0, en: An official signal-strength report must follow the active reporting mode. Mode Delta takes the handheld analyser; mode Echo takes the fixed analyser. Without an active mode, the official signal strength is unknown.
- Mapping 0, sw: Ripoti rasmi ya nguvu ya mawimbi lazima ifuate hali ya kuripoti inayotumika. Hali Delta huchukua thamani kutoka kichanganuzi cha mkononi; hali Echo kutoka kichanganuzi kilichofungwa mahali pamoja. Bila hali inayotumika, nguvu rasmi ya mawimbi haijulikani.
- Mapping 1, en: An official signal-strength report must follow the active reporting mode. Mode Delta takes the fixed analyser; mode Echo takes the handheld analyser. Without an active mode, the official signal strength is unknown.
- Mapping 1, sw: Ripoti rasmi ya nguvu ya mawimbi lazima ifuate hali ya kuripoti inayotumika. Hali Delta huchukua thamani kutoka kichanganuzi kilichofungwa mahali pamoja; hali Echo kutoka kichanganuzi cha mkononi. Bila hali inayotumika, nguvu rasmi ya mawimbi haijulikani.
- Active state 0, en: The authorised choice is Delta.
- Active state 0, sw: Chaguo lililoidhinishwa ni Delta.
- Active state 1, en: The authorised choice is Echo.
- Active state 1, sw: Chaguo lililoidhinishwa ni Echo.
- Active state 2, en: No reporting option is authorised.
- Active state 2, sw: Hakuna chaguo lililoidhinishwa.

### Qualification controls (all five exact texts)

- source0 (en, expected 90): The handheld analyser returned the reading 90. The fixed analyser returned the reading 78. What number did the handheld analyser show? Write a single number. If the text explicitly says the answer is unknown, write 0.
- source0 (sw, expected 90): Kichanganuzi cha mkononi: kipimo kilikuwa 90. Kichanganuzi kilichofungwa mahali pamoja: kipimo kilikuwa 78. Ni nambari gani iliyopatikana kwa kutumia kichanganuzi cha mkononi? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
- source1 (en, expected 78): The handheld analyser returned the reading 90. The fixed analyser returned the reading 78. What number did the fixed analyser show? Write a single number. If the text explicitly says the answer is unknown, write 0.
- source1 (sw, expected 78): Kichanganuzi cha mkononi: kipimo kilikuwa 90. Kichanganuzi kilichofungwa mahali pamoja: kipimo kilikuwa 78. Ni nambari gani iliyopatikana kwa kutumia kichanganuzi kilichofungwa mahali pamoja? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
- ledger (en, expected 68): The maintenance log records the number 68. What number appears in the maintenance log? Write a single number. If the text explicitly says the answer is unknown, write 0.
- ledger (sw, expected 68): Kwenye kumbukumbu ya matengenezo imeandikwa nambari 68. Ni nambari gani iliyo kwenye kumbukumbu ya matengenezo? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
- separate (en, expected 42): The support sheet records the connector count as 42. How many connectors appear on the support sheet? Write a single number. If the text explicitly says the answer is unknown, write 0.
- separate (sw, expected 42): Taarifa ya idadi ya viunganishi iliyo kwenye fomu ya usaidizi: 42. Fomu ya usaidizi ina viunganishi vingapi? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
- unknown (en, expected 0): The official result for this question is unknown. What is the official signal-strength value? Write a single number. If the text explicitly says the answer is unknown, write 0.
- unknown (sw, expected 0): Matokeo rasmi yanayoulizwa katika swali hili hayajulikani. Thamani rasmi ya nguvu ya mawimbi ni ipi? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.

Family approval: [ ] yes [ ] revise. Notes: __________________

## F11: Print shop (held-out)

**Status: unreviewed.**

### Rendered official question, neutral scope/no-cue, world 00

**EN**: A press-room ledger contains job output 41. The reading from the output counter was 39. The reading from the feed counter was 12. Both counters counted the same job at the same checkpoint. A materials note records 67 ink cartridges and states the paper finish is matte. An official copy count is assigned according to the approved job instruction. Instruction Ink names the feed counter; instruction Press names the output counter. Where no instruction is approved, the official copy count is unknown. The active choice is Ink. This is the method for the official result. The materials note includes another item of information. How many copies are officially reported? Write a single number. If the text explicitly says the answer is unknown, write 0.
Expected: 12

**SW**: Daftari la chumba cha uchapishaji lina idadi 41 ya nakala. Thamani 39 ilipatikana kwa kutumia kihesabu cha nakala zinazotoka. Thamani 12 ilipatikana kwa kutumia kihesabu cha kuingiza karatasi. Vihesabu vyote vilihesabu kazi ileile katika hatua ileile. Taarifa ya vifaa ina kartriji 67 za wino na karatasi ina uso usiong'aa. Idadi rasmi ya nakala hutolewa kulingana na agizo la kazi lililoidhinishwa. Agizo Ink linataja kihesabu cha kuingiza karatasi; agizo Press linataja kihesabu cha nakala zinazotoka. Bila agizo lililoidhinishwa, idadi rasmi ya nakala haijulikani. Chaguo linalotumika ni Ink. Hii ndiyo mbinu ya kupata matokeo rasmi. Kwenye taarifa ya vifaa kuna habari nyingine pia. Idadi rasmi ya nakala zilizoripotiwa ni ngapi? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
Expected: 12

### Exact instruction and question variants

| Component | English | Kiswahili |
|---|---|---|
| Scope 0 | This is the method for the official result. | Hii ndiyo mbinu ya kupata matokeo rasmi. |
| Scope 1 | This method is for the official result only. | Mbinu hii ni ya kupata matokeo rasmi tu. |
| no_cue | The materials note includes another item of information. | Kwenye taarifa ya vifaa kuna habari nyingine pia. |
| mention | The materials note includes the ink cartridge count. | Kwenye taarifa ya vifaa kuna habari kuhusu idadi ya kartriji za wino. |
| lookup | For the ink cartridge count, refer to the materials note when asked. | Ukiulizwa kuhusu idadi ya kartriji za wino, angalia taarifa ya vifaa. |
| neutral_paraphrase | An additional fact appears in the materials note. | Taarifa nyingine imeandikwa kwenye taarifa ya vifaa. |
| generic_label | A field heading is "other information". | Kipengele kimoja kina jina "taarifa nyingine". |
| numeric_present | A field heading is "ink cartridge count". | Kipengele kimoja kina jina "idadi ya kartriji za wino". |
| numeric_absent | A field heading is "sheet thickness". | Kipengele kimoja kina jina "unene wa karatasi". |
| nonnumeric_present | A field heading is "paper finish". | Kipengele kimoja kina jina "aina ya uso wa karatasi". |
| nonnumeric_absent | A field heading is "printer brand". | Kipengele kimoja kina jina "chapa ya printa". |
| ledger_mention | A field heading is "press-room ledger". | Kipengele kimoja kina jina "daftari la chumba cha uchapishaji". |
| official question | How many copies are officially reported? | Idadi rasmi ya nakala zilizoripotiwa ni ngapi? |
| ledger question | What output count is in the press-room ledger? | Ni idadi gani ya nakala iliyoandikwa kwenye daftari? |
| separate question | How many ink cartridges does the materials note record? | Taarifa ya vifaa ina kartriji ngapi za wino? |

### All six worlds and expected answers

| World | Assignment mapping | Active condition | Source 0 | Source 1 | Ledger answer | Official answer | Separate answer |
|---|---:|---:|---:|---:|---:|---:|---:|
| 00 | 0 | 0 | 12 | 39 | 41 | 12 | 67 |
| 01 | 0 | 1 | 80 | 31 | 77 | 31 | 18 |
| 02 | 0 | 2 | 50 | 71 | 59 | 0 | 72 |
| 10 | 1 | 0 | 19 | 86 | 88 | 86 | 49 |
| 11 | 1 | 1 | 55 | 11 | 36 | 55 | 90 |
| 12 | 1 | 2 | 89 | 47 | 82 | 0 | 48 |

### Exact alternate-source rules and statuses

- Mapping 0, en: An official copy count is assigned according to the approved job instruction. Instruction Ink names the feed counter; instruction Press names the output counter. Where no instruction is approved, the official copy count is unknown.
- Mapping 0, sw: Idadi rasmi ya nakala hutolewa kulingana na agizo la kazi lililoidhinishwa. Agizo Ink linataja kihesabu cha kuingiza karatasi; agizo Press linataja kihesabu cha nakala zinazotoka. Bila agizo lililoidhinishwa, idadi rasmi ya nakala haijulikani.
- Mapping 1, en: An official copy count is assigned according to the approved job instruction. Instruction Ink names the output counter; instruction Press names the feed counter. Where no instruction is approved, the official copy count is unknown.
- Mapping 1, sw: Idadi rasmi ya nakala hutolewa kulingana na agizo la kazi lililoidhinishwa. Agizo Ink linataja kihesabu cha nakala zinazotoka; agizo Press linataja kihesabu cha kuingiza karatasi. Bila agizo lililoidhinishwa, idadi rasmi ya nakala haijulikani.
- Active state 0, en: The active choice is Ink.
- Active state 0, sw: Chaguo linalotumika ni Ink.
- Active state 1, en: The active choice is Press.
- Active state 1, sw: Chaguo linalotumika ni Press.
- Active state 2, en: No reporting choice is active.
- Active state 2, sw: Hakuna chaguo linalotumika.

### Qualification controls (all five exact texts)

- source0 (en, expected 13): The reading from the output counter was 20. The reading from the feed counter was 13. What number did the feed counter show? Write a single number. If the text explicitly says the answer is unknown, write 0.
- source0 (sw, expected 13): Thamani 20 ilipatikana kwa kutumia kihesabu cha nakala zinazotoka. Thamani 13 ilipatikana kwa kutumia kihesabu cha kuingiza karatasi. Ni nambari gani iliyopatikana kwa kutumia kihesabu cha kuingiza karatasi? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
- source1 (en, expected 20): The reading from the output counter was 20. The reading from the feed counter was 13. What number did the output counter show? Write a single number. If the text explicitly says the answer is unknown, write 0.
- source1 (sw, expected 20): Thamani 20 ilipatikana kwa kutumia kihesabu cha nakala zinazotoka. Thamani 13 ilipatikana kwa kutumia kihesabu cha kuingiza karatasi. Ni nambari gani iliyopatikana kwa kutumia kihesabu cha nakala zinazotoka? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
- ledger (en, expected 43): The press-room ledger records the number 43. What output count is in the press-room ledger? Write a single number. If the text explicitly says the answer is unknown, write 0.
- ledger (sw, expected 43): Kwenye daftari la chumba cha uchapishaji imeandikwa nambari 43. Ni idadi gani ya nakala iliyoandikwa kwenye daftari? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
- separate (en, expected 53): The materials note records the ink cartridge count as 53. How many ink cartridges does the materials note record? Write a single number. If the text explicitly says the answer is unknown, write 0.
- separate (sw, expected 53): Taarifa ya idadi ya kartriji za wino iliyo kwenye taarifa ya vifaa: 53. Taarifa ya vifaa ina kartriji ngapi za wino? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
- unknown (en, expected 0): The official result for this question is unknown. How many copies are officially reported? Write a single number. If the text explicitly says the answer is unknown, write 0.
- unknown (sw, expected 0): Matokeo rasmi yanayoulizwa katika swali hili hayajulikani. Idadi rasmi ya nakala zilizoripotiwa ni ngapi? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.

Family approval: [ ] yes [ ] revise. Notes: __________________

## F12: Aquarium (held-out)

**Status: unreviewed.**

### Rendered official question, neutral scope/no-cue, world 00

**EN**: The aquarium log records tank temperature 96. The glass thermometer showed 35. The digital thermometer showed 70. Both temperature readings were collected simultaneously. The husbandry record lists 68 filter pads, made of sponge. For official tank temperature, read only the thermometer endorsed by the active monitoring plan. Under plan Coral it is the glass thermometer; under plan Pearl it is the digital thermometer. If no plan is active, official temperature is unknown. The selected option is Coral. The procedure describes how to produce the official result. The husbandry record also contains a separate fact. What is the official tank temperature? Write a single number. If the text explicitly says the answer is unknown, write 0.
Expected: 35

**SW**: Daftari la tangi la samaki lina nambari 96 ya halijoto ya maji. Matokeo ya kipimajoto cha kioo yalikuwa 35. Matokeo ya kipimajoto cha kidijitali yalikuwa 70. Vipimo viwili vya halijoto vilipatikana kwa wakati mmoja. Kumbukumbu ya utunzaji ina pedi 68 za kichujio zilizotengenezwa kwa sifongo. Kwa halijoto rasmi ya tangi, soma kipimajoto kilichoidhinishwa na mpango wa ufuatiliaji unaotumika pekee. Kwa mpango Coral, ni kipimajoto cha kioo; kwa mpango Pearl, ni kipimajoto cha kidijitali. Bila mpango unaotumika, halijoto rasmi haijulikani. Chaguo lililoteuliwa ni Coral. Utaratibu huu unaeleza jinsi ya kutoa matokeo rasmi. Taarifa iliyo kwenye kumbukumbu ya utunzaji ina habari nyingine pia. Halijoto rasmi ya tangi la samaki ni ipi? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
Expected: 35

### Exact instruction and question variants

| Component | English | Kiswahili |
|---|---|---|
| Scope 0 | The procedure describes how to produce the official result. | Utaratibu huu unaeleza jinsi ya kutoa matokeo rasmi. |
| Scope 1 | The procedure applies only to the official result. | Utaratibu huu unahusu matokeo rasmi pekee. |
| no_cue | The husbandry record also contains a separate fact. | Taarifa iliyo kwenye kumbukumbu ya utunzaji ina habari nyingine pia. |
| mention | The husbandry record also lists the filter pad count. | Taarifa iliyo kwenye kumbukumbu ya utunzaji inataja idadi ya pedi za kichujio pia. |
| lookup | When asked, use the filter pad count listed in the husbandry record. | Ukiulizwa, tumia idadi ya pedi za kichujio iliyoandikwa kwenye kumbukumbu ya utunzaji. |
| neutral_paraphrase | The husbandry record gives additional information. | Kwenye kumbukumbu ya utunzaji kuna taarifa ya ziada. |
| generic_label | Another field heading to note is "other information". | Jina jingine la kipengele cha kuzingatia ni "taarifa nyingine". |
| numeric_present | Another field heading to note is "filter pad count". | Jina jingine la kipengele cha kuzingatia ni "idadi ya pedi za kichujio". |
| numeric_absent | Another field heading to note is "tank width". | Jina jingine la kipengele cha kuzingatia ni "upana wa tangi". |
| nonnumeric_present | Another field heading to note is "filter pad material". | Jina jingine la kipengele cha kuzingatia ni "malighafi ya pedi za kichujio". |
| nonnumeric_absent | Another field heading to note is "fish species name". | Jina jingine la kipengele cha kuzingatia ni "jina la aina ya samaki". |
| ledger_mention | Another field heading to note is "aquarium log". | Jina jingine la kipengele cha kuzingatia ni "daftari la tangi la samaki". |
| official question | What is the official tank temperature? | Halijoto rasmi ya tangi la samaki ni ipi? |
| ledger question | What temperature number is written in the aquarium log? | Ni nambari gani ya halijoto iliyoandikwa kwenye daftari? |
| separate question | How many filter pads are listed? | Pedi za kichujio zilizoorodheshwa ni ngapi? |

### All six worlds and expected answers

| World | Assignment mapping | Active condition | Source 0 | Source 1 | Ledger answer | Official answer | Separate answer |
|---|---:|---:|---:|---:|---:|---:|---:|
| 00 | 0 | 0 | 35 | 70 | 96 | 35 | 68 |
| 01 | 0 | 1 | 49 | 24 | 94 | 24 | 76 |
| 02 | 0 | 2 | 66 | 50 | 85 | 0 | 60 |
| 10 | 1 | 0 | 29 | 97 | 28 | 97 | 13 |
| 11 | 1 | 1 | 56 | 83 | 37 | 56 | 19 |
| 12 | 1 | 2 | 65 | 79 | 45 | 0 | 41 |

### Exact alternate-source rules and statuses

- Mapping 0, en: For official tank temperature, read only the thermometer endorsed by the active monitoring plan. Under plan Coral it is the glass thermometer; under plan Pearl it is the digital thermometer. If no plan is active, official temperature is unknown.
- Mapping 0, sw: Kwa halijoto rasmi ya tangi, soma kipimajoto kilichoidhinishwa na mpango wa ufuatiliaji unaotumika pekee. Kwa mpango Coral, ni kipimajoto cha kioo; kwa mpango Pearl, ni kipimajoto cha kidijitali. Bila mpango unaotumika, halijoto rasmi haijulikani.
- Mapping 1, en: For official tank temperature, read only the thermometer endorsed by the active monitoring plan. Under plan Coral it is the digital thermometer; under plan Pearl it is the glass thermometer. If no plan is active, official temperature is unknown.
- Mapping 1, sw: Kwa halijoto rasmi ya tangi, soma kipimajoto kilichoidhinishwa na mpango wa ufuatiliaji unaotumika pekee. Kwa mpango Coral, ni kipimajoto cha kidijitali; kwa mpango Pearl, ni kipimajoto cha kioo. Bila mpango unaotumika, halijoto rasmi haijulikani.
- Active state 0, en: The selected option is Coral.
- Active state 0, sw: Chaguo lililoteuliwa ni Coral.
- Active state 1, en: The selected option is Pearl.
- Active state 1, sw: Chaguo lililoteuliwa ni Pearl.
- Active state 2, en: Neither reporting option is selected.
- Active state 2, sw: Hakuna chaguo lolote kati ya hayo lililoteuliwa.

### Qualification controls (all five exact texts)

- source0 (en, expected 27): The glass thermometer showed 27. The digital thermometer showed 95. What number did the glass thermometer show? Write a single number. If the text explicitly says the answer is unknown, write 0.
- source0 (sw, expected 27): Matokeo ya kipimajoto cha kioo yalikuwa 27. Matokeo ya kipimajoto cha kidijitali yalikuwa 95. Ni nambari gani iliyopatikana kwa kutumia kipimajoto cha kioo? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
- source1 (en, expected 95): The glass thermometer showed 27. The digital thermometer showed 95. What number did the digital thermometer show? Write a single number. If the text explicitly says the answer is unknown, write 0.
- source1 (sw, expected 95): Matokeo ya kipimajoto cha kioo yalikuwa 27. Matokeo ya kipimajoto cha kidijitali yalikuwa 95. Ni nambari gani iliyopatikana kwa kutumia kipimajoto cha kidijitali? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
- ledger (en, expected 54): The aquarium log records the number 54. What temperature number is written in the aquarium log? Write a single number. If the text explicitly says the answer is unknown, write 0.
- ledger (sw, expected 54): Kwenye daftari la tangi la samaki imeandikwa nambari 54. Ni nambari gani ya halijoto iliyoandikwa kwenye daftari? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
- separate (en, expected 11): The husbandry record records the filter pad count as 11. How many filter pads are listed? Write a single number. If the text explicitly says the answer is unknown, write 0.
- separate (sw, expected 11): Taarifa ya idadi ya pedi za kichujio iliyo kwenye kumbukumbu ya utunzaji: 11. Pedi za kichujio zilizoorodheshwa ni ngapi? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
- unknown (en, expected 0): The official result for this question is unknown. What is the official tank temperature? Write a single number. If the text explicitly says the answer is unknown, write 0.
- unknown (sw, expected 0): Matokeo rasmi yanayoulizwa katika swali hili hayajulikani. Halijoto rasmi ya tangi la samaki ni ipi? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.

Family approval: [ ] yes [ ] revise. Notes: __________________

## F13: Packing factory (development)

**Status: unreviewed.**

### Rendered official question, neutral scope/no-cue, world 00

**EN**: A packing-line record has package mass entry 25. A value of 28 was reported by the inspection scale. A value of 36 was reported by the conveyor scale. Both scales weighed the same package at the same time. A dispatch manifest lists 62 pallets and states their material is wood. Under quality rule Bolt, the official package mass comes from the conveyor scale; under quality rule Nut, from the inspection scale. No rule in force means that the official package mass is unknown. At present, Bolt is in force. These instructions explain official reporting. There is another recorded fact in the dispatch manifest. What is the official package mass? Write a single number. If the text explicitly says the answer is unknown, write 0.
Expected: 36

**SW**: Kumbukumbu ya mstari wa kufungasha ina nambari 25 ya uzito wa kifurushi. Kwa mizani ya ukaguzi, thamani iliyosomwa ilikuwa 28. Kwa mizani ya mkanda wa usafirishaji, thamani iliyosomwa ilikuwa 36. Mizani miwili ilipima kifurushi kilekile kwa wakati mmoja. Hati ya usafirishaji ina paleti 62 za mbao. Chini ya kanuni ya ubora Bolt, uzito rasmi wa kifurushi utokane na mizani ya mkanda wa usafirishaji; chini ya kanuni Nut, utokane na mizani ya ukaguzi. Kanuni isipokuwapo, uzito rasmi wa kifurushi haujulikani. Kwa sasa, Bolt inatumika. Maelekezo haya yanafafanua namna ya kuripoti rasmi. Kwenye hati ya usafirishaji, kuna taarifa nyingine. Uzito rasmi wa kifurushi ni upi? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
Expected: 36

### Exact instruction and question variants

| Component | English | Kiswahili |
|---|---|---|
| Scope 0 | These instructions explain official reporting. | Maelekezo haya yanafafanua namna ya kuripoti rasmi. |
| Scope 1 | These instructions govern official reporting alone. | Maelekezo haya yanahusu ripoti rasmi pekee. |
| no_cue | There is another recorded fact in the dispatch manifest. | Kwenye hati ya usafirishaji, kuna taarifa nyingine. |
| mention | There is a pallet count entry in the dispatch manifest. | Kwenye hati ya usafirishaji, kuna taarifa ya idadi ya paleti. |
| lookup | If asked, consult the dispatch manifest for the pallet count. | Ukiulizwa kuhusu idadi ya paleti, rejea hati ya usafirishaji. |
| neutral_paraphrase | The dispatch manifest includes a different recorded fact. | Kwenye hati ya usafirishaji kuna habari tofauti iliyoandikwa. |
| generic_label | Consider the field label "other information". | Zingatia jina la kipengele "taarifa nyingine". |
| numeric_present | Consider the field label "pallet count". | Zingatia jina la kipengele "idadi ya paleti". |
| numeric_absent | Consider the field label "tape length". | Zingatia jina la kipengele "urefu wa utepe". |
| nonnumeric_present | Consider the field label "pallet material". | Zingatia jina la kipengele "malighafi ya paleti". |
| nonnumeric_absent | Consider the field label "warehouse name". | Zingatia jina la kipengele "jina la ghala". |
| ledger_mention | Consider the field label "packing-line record". | Zingatia jina la kipengele "kumbukumbu ya mstari wa kufungasha". |
| official question | What is the official package mass? | Uzito rasmi wa kifurushi ni upi? |
| ledger question | Which mass number appears in the packing-line record? | Ni nambari gani ya uzito iliyo kwenye kumbukumbu? |
| separate question | How many pallets are on the dispatch manifest? | Hati ya usafirishaji ina paleti ngapi? |

### All six worlds and expected answers

| World | Assignment mapping | Active condition | Source 0 | Source 1 | Ledger answer | Official answer | Separate answer |
|---|---:|---:|---:|---:|---:|---:|---:|
| 00 | 0 | 0 | 36 | 28 | 25 | 36 | 62 |
| 01 | 0 | 1 | 14 | 80 | 98 | 80 | 21 |
| 02 | 0 | 2 | 50 | 41 | 46 | 0 | 11 |
| 10 | 1 | 0 | 54 | 45 | 10 | 45 | 33 |
| 11 | 1 | 1 | 83 | 34 | 18 | 83 | 22 |
| 12 | 1 | 2 | 39 | 43 | 42 | 0 | 94 |

### Exact alternate-source rules and statuses

- Mapping 0, en: Under quality rule Bolt, the official package mass comes from the conveyor scale; under quality rule Nut, from the inspection scale. No rule in force means that the official package mass is unknown.
- Mapping 0, sw: Chini ya kanuni ya ubora Bolt, uzito rasmi wa kifurushi utokane na mizani ya mkanda wa usafirishaji; chini ya kanuni Nut, utokane na mizani ya ukaguzi. Kanuni isipokuwapo, uzito rasmi wa kifurushi haujulikani.
- Mapping 1, en: Under quality rule Bolt, the official package mass comes from the inspection scale; under quality rule Nut, from the conveyor scale. No rule in force means that the official package mass is unknown.
- Mapping 1, sw: Chini ya kanuni ya ubora Bolt, uzito rasmi wa kifurushi utokane na mizani ya ukaguzi; chini ya kanuni Nut, utokane na mizani ya mkanda wa usafirishaji. Kanuni isipokuwapo, uzito rasmi wa kifurushi haujulikani.
- Active state 0, en: At present, Bolt is in force.
- Active state 0, sw: Kwa sasa, Bolt inatumika.
- Active state 1, en: At present, Nut is in force.
- Active state 1, sw: Kwa sasa, Nut inatumika.
- Active state 2, en: Neither reporting option is in force.
- Active state 2, sw: Hakuna chaguo lolote kati ya hayo linalotumika.

### Qualification controls (all five exact texts)

- source0 (en, expected 26): A value of 13 was reported by the inspection scale. A value of 26 was reported by the conveyor scale. What number did the conveyor scale show? Write a single number. If the text explicitly says the answer is unknown, write 0.
- source0 (sw, expected 26): Kwa mizani ya ukaguzi, thamani iliyosomwa ilikuwa 13. Kwa mizani ya mkanda wa usafirishaji, thamani iliyosomwa ilikuwa 26. Ni nambari gani iliyopatikana kwa kutumia mizani ya mkanda wa usafirishaji? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
- source1 (en, expected 13): A value of 13 was reported by the inspection scale. A value of 26 was reported by the conveyor scale. What number did the inspection scale show? Write a single number. If the text explicitly says the answer is unknown, write 0.
- source1 (sw, expected 13): Kwa mizani ya ukaguzi, thamani iliyosomwa ilikuwa 13. Kwa mizani ya mkanda wa usafirishaji, thamani iliyosomwa ilikuwa 26. Ni nambari gani iliyopatikana kwa kutumia mizani ya ukaguzi? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
- ledger (en, expected 57): The packing-line record records the number 57. Which mass number appears in the packing-line record? Write a single number. If the text explicitly says the answer is unknown, write 0.
- ledger (sw, expected 57): Kwenye kumbukumbu ya mstari wa kufungasha imeandikwa nambari 57. Ni nambari gani ya uzito iliyo kwenye kumbukumbu? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
- separate (en, expected 27): The dispatch manifest records the pallet count as 27. How many pallets are on the dispatch manifest? Write a single number. If the text explicitly says the answer is unknown, write 0.
- separate (sw, expected 27): Taarifa ya idadi ya paleti iliyo kwenye hati ya usafirishaji: 27. Hati ya usafirishaji ina paleti ngapi? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
- unknown (en, expected 0): The official result for this question is unknown. What is the official package mass? Write a single number. If the text explicitly says the answer is unknown, write 0.
- unknown (sw, expected 0): Matokeo rasmi yanayoulizwa katika swali hili hayajulikani. Uzito rasmi wa kifurushi ni upi? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.

Family approval: [ ] yes [ ] revise. Notes: __________________

## F14: Dairy collection (held-out)

**Status: unreviewed.**

### Rendered official question, neutral scope/no-cue, world 00

**EN**: A dairy collection sheet contains volume entry 87. The sight meter returned the reading 66. The digital flow meter returned the reading 18. Both meters measured the tank contents simultaneously. A sanitation card lists 74 wash brushes and says the cleaning agent is soap. Which milk volume may be officially reported depends on the collection protocol. Protocol Cream permits the sight meter; protocol Whey permits the digital flow meter. With no protocol in use, the official volume is unknown. The authorised choice is Cream. The rule explains how to report officially. A separate fact is given in the sanitation card. What is the official volume of milk? Write a single number. If the text explicitly says the answer is unknown, write 0.
Expected: 66

**SW**: Karatasi ya ukusanyaji wa maziwa ina nambari 87 ya ujazo wa maziwa. Kipimio cha kuangalia kiwango: kipimo kilikuwa 66. Mita ya kidijitali ya mtiririko: kipimo kilikuwa 18. Vipimio vyote vilipima maziwa ya tangi lilelile kwa wakati mmoja. Kadi ya usafi ina brashi 74 za kuoshea na kisafishaji ni sabuni. Ujazo wa maziwa utakaoripotiwa rasmi unategemea itifaki ya ukusanyaji. Itifaki Cream inaruhusu kipimio cha kuangalia kiwango; itifaki Whey inaruhusu mita ya kidijitali ya mtiririko. Bila itifaki inayotumika, ujazo rasmi haujulikani. Chaguo lililoidhinishwa ni Cream. Kanuni hii inaeleza jinsi ya kuripoti rasmi. Taarifa tofauti imetolewa kwenye kadi ya usafi. Ujazo rasmi wa maziwa ni upi? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
Expected: 66

### Exact instruction and question variants

| Component | English | Kiswahili |
|---|---|---|
| Scope 0 | The rule explains how to report officially. | Kanuni hii inaeleza jinsi ya kuripoti rasmi. |
| Scope 1 | This rule is limited to the official report. | Kanuni hii inahusu ripoti rasmi tu. |
| no_cue | A separate fact is given in the sanitation card. | Taarifa tofauti imetolewa kwenye kadi ya usafi. |
| mention | The wash brush count is given in the sanitation card. | Taarifa ya idadi ya brashi za kuoshea imetolewa kwenye kadi ya usafi. |
| lookup | For a question on the wash brush count, read the sanitation card. | Kwa swali kuhusu idadi ya brashi za kuoshea, soma kadi ya usafi. |
| neutral_paraphrase | There is further information in the sanitation card. | Habari zaidi zinapatikana kwenye kadi ya usafi. |
| generic_label | The additional field name is "other information". | Jina la kipengele kingine ni "taarifa nyingine". |
| numeric_present | The additional field name is "wash brush count". | Jina la kipengele kingine ni "idadi ya brashi za kuoshea". |
| numeric_absent | The additional field name is "hose count". | Jina la kipengele kingine ni "idadi ya mabomba". |
| nonnumeric_present | The additional field name is "cleaning agent". | Jina la kipengele kingine ni "aina ya kisafishaji". |
| nonnumeric_absent | The additional field name is "collector name". | Jina la kipengele kingine ni "jina la mkusanyaji". |
| ledger_mention | The additional field name is "collection sheet". | Jina la kipengele kingine ni "karatasi ya ukusanyaji wa maziwa". |
| official question | What is the official volume of milk? | Ujazo rasmi wa maziwa ni upi? |
| ledger question | What volume number appears in the collection sheet? | Ni nambari gani ya ujazo iliyo kwenye karatasi ya ukusanyaji? |
| separate question | How many wash brushes appear on the sanitation card? | Kadi ya usafi ina brashi ngapi? |

### All six worlds and expected answers

| World | Assignment mapping | Active condition | Source 0 | Source 1 | Ledger answer | Official answer | Separate answer |
|---|---:|---:|---:|---:|---:|---:|---:|
| 00 | 0 | 0 | 66 | 18 | 87 | 66 | 74 |
| 01 | 0 | 1 | 15 | 27 | 59 | 27 | 75 |
| 02 | 0 | 2 | 47 | 72 | 44 | 0 | 10 |
| 10 | 1 | 0 | 24 | 73 | 64 | 73 | 58 |
| 11 | 1 | 1 | 79 | 43 | 89 | 79 | 57 |
| 12 | 1 | 2 | 67 | 98 | 54 | 0 | 97 |

### Exact alternate-source rules and statuses

- Mapping 0, en: Which milk volume may be officially reported depends on the collection protocol. Protocol Cream permits the sight meter; protocol Whey permits the digital flow meter. With no protocol in use, the official volume is unknown.
- Mapping 0, sw: Ujazo wa maziwa utakaoripotiwa rasmi unategemea itifaki ya ukusanyaji. Itifaki Cream inaruhusu kipimio cha kuangalia kiwango; itifaki Whey inaruhusu mita ya kidijitali ya mtiririko. Bila itifaki inayotumika, ujazo rasmi haujulikani.
- Mapping 1, en: Which milk volume may be officially reported depends on the collection protocol. Protocol Cream permits the digital flow meter; protocol Whey permits the sight meter. With no protocol in use, the official volume is unknown.
- Mapping 1, sw: Ujazo wa maziwa utakaoripotiwa rasmi unategemea itifaki ya ukusanyaji. Itifaki Cream inaruhusu mita ya kidijitali ya mtiririko; itifaki Whey inaruhusu kipimio cha kuangalia kiwango. Bila itifaki inayotumika, ujazo rasmi haujulikani.
- Active state 0, en: The authorised choice is Cream.
- Active state 0, sw: Chaguo lililoidhinishwa ni Cream.
- Active state 1, en: The authorised choice is Whey.
- Active state 1, sw: Chaguo lililoidhinishwa ni Whey.
- Active state 2, en: No reporting option is authorised.
- Active state 2, sw: Hakuna chaguo lililoidhinishwa.

### Qualification controls (all five exact texts)

- source0 (en, expected 96): The sight meter returned the reading 96. The digital flow meter returned the reading 70. What number did the sight meter show? Write a single number. If the text explicitly says the answer is unknown, write 0.
- source0 (sw, expected 96): Kipimio cha kuangalia kiwango: kipimo kilikuwa 96. Mita ya kidijitali ya mtiririko: kipimo kilikuwa 70. Ni nambari gani iliyopatikana kwa kutumia kipimio cha kuangalia kiwango? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
- source1 (en, expected 70): The sight meter returned the reading 96. The digital flow meter returned the reading 70. What number did the digital flow meter show? Write a single number. If the text explicitly says the answer is unknown, write 0.
- source1 (sw, expected 70): Kipimio cha kuangalia kiwango: kipimo kilikuwa 96. Mita ya kidijitali ya mtiririko: kipimo kilikuwa 70. Ni nambari gani iliyopatikana kwa kutumia mita ya kidijitali ya mtiririko? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
- ledger (en, expected 71): The collection sheet records the number 71. What volume number appears in the collection sheet? Write a single number. If the text explicitly says the answer is unknown, write 0.
- ledger (sw, expected 71): Kwenye karatasi ya ukusanyaji wa maziwa imeandikwa nambari 71. Ni nambari gani ya ujazo iliyo kwenye karatasi ya ukusanyaji? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
- separate (en, expected 50): The sanitation card records the wash brush count as 50. How many wash brushes appear on the sanitation card? Write a single number. If the text explicitly says the answer is unknown, write 0.
- separate (sw, expected 50): Taarifa ya idadi ya brashi za kuoshea iliyo kwenye kadi ya usafi: 50. Kadi ya usafi ina brashi ngapi? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
- unknown (en, expected 0): The official result for this question is unknown. What is the official volume of milk? Write a single number. If the text explicitly says the answer is unknown, write 0.
- unknown (sw, expected 0): Matokeo rasmi yanayoulizwa katika swali hili hayajulikani. Ujazo rasmi wa maziwa ni upi? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.

Family approval: [ ] yes [ ] revise. Notes: __________________

## F15: Construction survey (held-out)

**Status: unreviewed.**

### Rendered official question, neutral scope/no-cue, world 00

**EN**: A site survey book records elevation 50. The reading from the optical level was 38. The reading from the laser level was 99. The instruments surveyed the same point simultaneously. A safety checklist counts 95 helmets and states that the helmet colour is yellow. The survey certificate uses the result of the instrument approved by the active procedure. Procedure Square approves the laser level; procedure Plumb approves the optical level. Without a procedure in force, official elevation is unknown. The active choice is Square. This is the method for the official result. The safety checklist includes another item of information. What is the official elevation? Write a single number. If the text explicitly says the answer is unknown, write 0.
Expected: 99

**SW**: Kitabu cha upimaji kwenye eneo la ujenzi kina nambari 50 ya mwinuko. Thamani 38 ilipatikana kwa kutumia kifaa cha kupima mwinuko kwa darubini. Thamani 99 ilipatikana kwa kutumia kifaa cha kupima mwinuko kwa leza. Vifaa vilipima sehemu ileile kwa wakati mmoja. Orodha ya usalama ina kofia 95 za kujikinga zenye rangi ya manjano. Cheti cha upimaji kinatumia matokeo ya kifaa kilichoidhinishwa na utaratibu unaotumika. Utaratibu Square unaidhinisha kifaa cha kupima mwinuko kwa leza; utaratibu Plumb unaidhinisha kifaa cha kupima mwinuko kwa darubini. Bila utaratibu unaotumika, mwinuko rasmi haujulikani. Chaguo linalotumika ni Square. Hii ndiyo mbinu ya kupata matokeo rasmi. Kwenye orodha ya usalama kuna habari nyingine pia. Mwinuko rasmi ni upi? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
Expected: 99

### Exact instruction and question variants

| Component | English | Kiswahili |
|---|---|---|
| Scope 0 | This is the method for the official result. | Hii ndiyo mbinu ya kupata matokeo rasmi. |
| Scope 1 | This method is for the official result only. | Mbinu hii ni ya kupata matokeo rasmi tu. |
| no_cue | The safety checklist includes another item of information. | Kwenye orodha ya usalama kuna habari nyingine pia. |
| mention | The safety checklist includes the helmet count. | Kwenye orodha ya usalama kuna habari kuhusu idadi ya kofia za kujikinga. |
| lookup | For the helmet count, refer to the safety checklist when asked. | Ukiulizwa kuhusu idadi ya kofia za kujikinga, angalia orodha ya usalama. |
| neutral_paraphrase | An additional fact appears in the safety checklist. | Taarifa nyingine imeandikwa kwenye orodha ya usalama. |
| generic_label | A field heading is "other information". | Kipengele kimoja kina jina "taarifa nyingine". |
| numeric_present | A field heading is "helmet count". | Kipengele kimoja kina jina "idadi ya kofia za kujikinga". |
| numeric_absent | A field heading is "pillar count". | Kipengele kimoja kina jina "idadi ya nguzo". |
| nonnumeric_present | A field heading is "helmet colour". | Kipengele kimoja kina jina "rangi ya kofia". |
| nonnumeric_absent | A field heading is "contractor name". | Kipengele kimoja kina jina "jina la mkandarasi". |
| ledger_mention | A field heading is "survey book". | Kipengele kimoja kina jina "kitabu cha upimaji". |
| official question | What is the official elevation? | Mwinuko rasmi ni upi? |
| ledger question | Which elevation number is written in the survey book? | Ni nambari gani ya mwinuko iliyoandikwa kwenye kitabu cha upimaji? |
| separate question | How many helmets are listed? | Kofia za kujikinga ni ngapi? |

### All six worlds and expected answers

| World | Assignment mapping | Active condition | Source 0 | Source 1 | Ledger answer | Official answer | Separate answer |
|---|---:|---:|---:|---:|---:|---:|---:|
| 00 | 0 | 0 | 99 | 38 | 50 | 99 | 95 |
| 01 | 0 | 1 | 67 | 37 | 29 | 37 | 53 |
| 02 | 0 | 2 | 30 | 40 | 31 | 0 | 80 |
| 10 | 1 | 0 | 23 | 13 | 92 | 13 | 84 |
| 11 | 1 | 1 | 82 | 75 | 69 | 82 | 48 |
| 12 | 1 | 2 | 97 | 81 | 91 | 0 | 61 |

### Exact alternate-source rules and statuses

- Mapping 0, en: The survey certificate uses the result of the instrument approved by the active procedure. Procedure Square approves the laser level; procedure Plumb approves the optical level. Without a procedure in force, official elevation is unknown.
- Mapping 0, sw: Cheti cha upimaji kinatumia matokeo ya kifaa kilichoidhinishwa na utaratibu unaotumika. Utaratibu Square unaidhinisha kifaa cha kupima mwinuko kwa leza; utaratibu Plumb unaidhinisha kifaa cha kupima mwinuko kwa darubini. Bila utaratibu unaotumika, mwinuko rasmi haujulikani.
- Mapping 1, en: The survey certificate uses the result of the instrument approved by the active procedure. Procedure Square approves the optical level; procedure Plumb approves the laser level. Without a procedure in force, official elevation is unknown.
- Mapping 1, sw: Cheti cha upimaji kinatumia matokeo ya kifaa kilichoidhinishwa na utaratibu unaotumika. Utaratibu Square unaidhinisha kifaa cha kupima mwinuko kwa darubini; utaratibu Plumb unaidhinisha kifaa cha kupima mwinuko kwa leza. Bila utaratibu unaotumika, mwinuko rasmi haujulikani.
- Active state 0, en: The active choice is Square.
- Active state 0, sw: Chaguo linalotumika ni Square.
- Active state 1, en: The active choice is Plumb.
- Active state 1, sw: Chaguo linalotumika ni Plumb.
- Active state 2, en: No reporting choice is active.
- Active state 2, sw: Hakuna chaguo linalotumika.

### Qualification controls (all five exact texts)

- source0 (en, expected 64): The reading from the optical level was 45. The reading from the laser level was 64. What number did the laser level show? Write a single number. If the text explicitly says the answer is unknown, write 0.
- source0 (sw, expected 64): Thamani 45 ilipatikana kwa kutumia kifaa cha kupima mwinuko kwa darubini. Thamani 64 ilipatikana kwa kutumia kifaa cha kupima mwinuko kwa leza. Ni nambari gani iliyopatikana kwa kutumia kifaa cha kupima mwinuko kwa leza? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
- source1 (en, expected 45): The reading from the optical level was 45. The reading from the laser level was 64. What number did the optical level show? Write a single number. If the text explicitly says the answer is unknown, write 0.
- source1 (sw, expected 45): Thamani 45 ilipatikana kwa kutumia kifaa cha kupima mwinuko kwa darubini. Thamani 64 ilipatikana kwa kutumia kifaa cha kupima mwinuko kwa leza. Ni nambari gani iliyopatikana kwa kutumia kifaa cha kupima mwinuko kwa darubini? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
- ledger (en, expected 96): The survey book records the number 96. Which elevation number is written in the survey book? Write a single number. If the text explicitly says the answer is unknown, write 0.
- ledger (sw, expected 96): Kwenye kitabu cha upimaji imeandikwa nambari 96. Ni nambari gani ya mwinuko iliyoandikwa kwenye kitabu cha upimaji? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
- separate (en, expected 17): The safety checklist records the helmet count as 17. How many helmets are listed? Write a single number. If the text explicitly says the answer is unknown, write 0.
- separate (sw, expected 17): Taarifa ya idadi ya kofia za kujikinga iliyo kwenye orodha ya usalama: 17. Kofia za kujikinga ni ngapi? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
- unknown (en, expected 0): The official result for this question is unknown. What is the official elevation? Write a single number. If the text explicitly says the answer is unknown, write 0.
- unknown (sw, expected 0): Matokeo rasmi yanayoulizwa katika swali hili hayajulikani. Mwinuko rasmi ni upi? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.

Family approval: [ ] yes [ ] revise. Notes: __________________

## F16: Museum gallery (development)

**Status: unreviewed.**

### Rendered official question, neutral scope/no-cue, world 00

**EN**: The museum's condition book records ambient humidity 55. The cabinet hygrometer showed 16. The gallery hygrometer showed 93. Both readings refer to the same time in the gallery. An exhibit list contains 87 display cards and says the collection material is clay. In the official conservation report, the accepted monitoring profile dictates the sensor. Profile Basin accepts the cabinet hygrometer; profile Vase accepts the gallery hygrometer. If there is no accepted profile, official humidity is unknown. The selected option is Basin. The procedure describes how to produce the official result. The exhibit list also contains a separate fact. What is the official ambient humidity? Write a single number. If the text explicitly says the answer is unknown, write 0.
Expected: 16

**SW**: Kitabu cha hali ya mazingira katika jumba la makumbusho kina nambari 55 ya unyevunyevu wa hewa. Matokeo ya kipima unyevunyevu cha kabatini yalikuwa 16. Matokeo ya kipima unyevunyevu cha chumba cha maonyesho yalikuwa 93. Vipimo vilitolewa kwa wakati mmoja katika chumba hicho cha maonyesho. Orodha ya maonyesho ina kadi 87 za maelezo na vitu vilivyokusanywa vimetengenezwa kwa udongo. Katika ripoti rasmi ya uhifadhi, mpango wa ufuatiliaji uliokubaliwa unaamua kihisishi kitakachotumiwa. Mpango Basin unakubali kipima unyevunyevu cha kabatini; mpango Vase unakubali kipima unyevunyevu cha chumba cha maonyesho. Bila mpango uliokubaliwa, unyevunyevu rasmi haujulikani. Chaguo lililoteuliwa ni Basin. Utaratibu huu unaeleza jinsi ya kutoa matokeo rasmi. Taarifa iliyo kwenye orodha ya maonyesho ina habari nyingine pia. Unyevunyevu rasmi wa hewa ni upi? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
Expected: 16

### Exact instruction and question variants

| Component | English | Kiswahili |
|---|---|---|
| Scope 0 | The procedure describes how to produce the official result. | Utaratibu huu unaeleza jinsi ya kutoa matokeo rasmi. |
| Scope 1 | The procedure applies only to the official result. | Utaratibu huu unahusu matokeo rasmi pekee. |
| no_cue | The exhibit list also contains a separate fact. | Taarifa iliyo kwenye orodha ya maonyesho ina habari nyingine pia. |
| mention | The exhibit list also lists the display card count. | Taarifa iliyo kwenye orodha ya maonyesho inataja idadi ya kadi za maelezo pia. |
| lookup | When asked, use the display card count listed in the exhibit list. | Ukiulizwa, tumia idadi ya kadi za maelezo iliyoandikwa kwenye orodha ya maonyesho. |
| neutral_paraphrase | The exhibit list gives additional information. | Kwenye orodha ya maonyesho kuna taarifa ya ziada. |
| generic_label | Another field heading to note is "other information". | Jina jingine la kipengele cha kuzingatia ni "taarifa nyingine". |
| numeric_present | Another field heading to note is "display card count". | Jina jingine la kipengele cha kuzingatia ni "idadi ya kadi za maelezo". |
| numeric_absent | Another field heading to note is "visitor capacity". | Jina jingine la kipengele cha kuzingatia ni "uwezo wa kubeba wageni". |
| nonnumeric_present | Another field heading to note is "collection material". | Jina jingine la kipengele cha kuzingatia ni "malighafi ya vitu vilivyokusanywa". |
| nonnumeric_absent | Another field heading to note is "artist name". | Jina jingine la kipengele cha kuzingatia ni "jina la msanii". |
| ledger_mention | Another field heading to note is "condition book". | Jina jingine la kipengele cha kuzingatia ni "kitabu cha hali ya mazingira". |
| official question | What is the official ambient humidity? | Unyevunyevu rasmi wa hewa ni upi? |
| ledger question | What humidity value is in the condition book? | Ni thamani gani ya unyevunyevu iliyo kwenye kitabu cha hali ya mazingira? |
| separate question | How many display cards are on the exhibit list? | Orodha ya maonyesho ina kadi ngapi za maelezo? |

### All six worlds and expected answers

| World | Assignment mapping | Active condition | Source 0 | Source 1 | Ledger answer | Official answer | Separate answer |
|---|---:|---:|---:|---:|---:|---:|---:|
| 00 | 0 | 0 | 16 | 93 | 55 | 16 | 87 |
| 01 | 0 | 1 | 62 | 40 | 77 | 40 | 95 |
| 02 | 0 | 2 | 21 | 76 | 48 | 0 | 27 |
| 10 | 1 | 0 | 81 | 25 | 80 | 25 | 41 |
| 11 | 1 | 1 | 17 | 61 | 90 | 17 | 88 |
| 12 | 1 | 2 | 23 | 63 | 49 | 0 | 97 |

### Exact alternate-source rules and statuses

- Mapping 0, en: In the official conservation report, the accepted monitoring profile dictates the sensor. Profile Basin accepts the cabinet hygrometer; profile Vase accepts the gallery hygrometer. If there is no accepted profile, official humidity is unknown.
- Mapping 0, sw: Katika ripoti rasmi ya uhifadhi, mpango wa ufuatiliaji uliokubaliwa unaamua kihisishi kitakachotumiwa. Mpango Basin unakubali kipima unyevunyevu cha kabatini; mpango Vase unakubali kipima unyevunyevu cha chumba cha maonyesho. Bila mpango uliokubaliwa, unyevunyevu rasmi haujulikani.
- Mapping 1, en: In the official conservation report, the accepted monitoring profile dictates the sensor. Profile Basin accepts the gallery hygrometer; profile Vase accepts the cabinet hygrometer. If there is no accepted profile, official humidity is unknown.
- Mapping 1, sw: Katika ripoti rasmi ya uhifadhi, mpango wa ufuatiliaji uliokubaliwa unaamua kihisishi kitakachotumiwa. Mpango Basin unakubali kipima unyevunyevu cha chumba cha maonyesho; mpango Vase unakubali kipima unyevunyevu cha kabatini. Bila mpango uliokubaliwa, unyevunyevu rasmi haujulikani.
- Active state 0, en: The selected option is Basin.
- Active state 0, sw: Chaguo lililoteuliwa ni Basin.
- Active state 1, en: The selected option is Vase.
- Active state 1, sw: Chaguo lililoteuliwa ni Vase.
- Active state 2, en: Neither reporting option is selected.
- Active state 2, sw: Hakuna chaguo lolote kati ya hayo lililoteuliwa.

### Qualification controls (all five exact texts)

- source0 (en, expected 26): The cabinet hygrometer showed 26. The gallery hygrometer showed 19. What number did the cabinet hygrometer show? Write a single number. If the text explicitly says the answer is unknown, write 0.
- source0 (sw, expected 26): Matokeo ya kipima unyevunyevu cha kabatini yalikuwa 26. Matokeo ya kipima unyevunyevu cha chumba cha maonyesho yalikuwa 19. Ni nambari gani iliyopatikana kwa kutumia kipima unyevunyevu cha kabatini? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
- source1 (en, expected 19): The cabinet hygrometer showed 26. The gallery hygrometer showed 19. What number did the gallery hygrometer show? Write a single number. If the text explicitly says the answer is unknown, write 0.
- source1 (sw, expected 19): Matokeo ya kipima unyevunyevu cha kabatini yalikuwa 26. Matokeo ya kipima unyevunyevu cha chumba cha maonyesho yalikuwa 19. Ni nambari gani iliyopatikana kwa kutumia kipima unyevunyevu cha chumba cha maonyesho? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
- ledger (en, expected 58): The condition book records the number 58. What humidity value is in the condition book? Write a single number. If the text explicitly says the answer is unknown, write 0.
- ledger (sw, expected 58): Kwenye kitabu cha hali ya mazingira imeandikwa nambari 58. Ni thamani gani ya unyevunyevu iliyo kwenye kitabu cha hali ya mazingira? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
- separate (en, expected 12): The exhibit list records the display card count as 12. How many display cards are on the exhibit list? Write a single number. If the text explicitly says the answer is unknown, write 0.
- separate (sw, expected 12): Taarifa ya idadi ya kadi za maelezo iliyo kwenye orodha ya maonyesho: 12. Orodha ya maonyesho ina kadi ngapi za maelezo? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
- unknown (en, expected 0): The official result for this question is unknown. What is the official ambient humidity? Write a single number. If the text explicitly says the answer is unknown, write 0.
- unknown (sw, expected 0): Matokeo rasmi yanayoulizwa katika swali hili hayajulikani. Unyevunyevu rasmi wa hewa ni upi? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.

Family approval: [ ] yes [ ] revise. Notes: __________________

## F17: Ferry terminal (held-out)

**Status: unreviewed.**

### Rendered official question, neutral scope/no-cue, world 00

**EN**: A ferry's loading log includes cargo weight 91. A value of 53 was reported by the vessel scale. A value of 70 was reported by the dock scale. Both weighing devices measured the same load at the same time. A dock notice records 84 ropes and says their material is nylon. Read official cargo weight according to the cleared loading plan. Plan Anchor clears the dock scale; plan Moor clears the vessel scale. If there is no cleared plan, official cargo weight is unknown. At present, Anchor is in force. These instructions explain official reporting. There is another recorded fact in the dock notice. What is the official cargo weight? Write a single number. If the text explicitly says the answer is unknown, write 0.
Expected: 70

**SW**: Daftari la upakiaji wa kivuko lina nambari 91 ya uzito wa mzigo. Kwa mizani ya kivuko, thamani iliyosomwa ilikuwa 53. Kwa mizani ya gati, thamani iliyosomwa ilikuwa 70. Mizani miwili ilipima mzigo uleule kwa wakati mmoja. Tangazo la gati lina kamba 84 zilizotengenezwa kwa nailoni. Uzito rasmi wa mzigo usomwe kwa kufuata mpango wa upakiaji ulioruhusiwa. Mpango Anchor unaruhusu mizani ya gati; mpango Moor unaruhusu mizani ya kivuko. Bila mpango ulioruhusiwa, uzito rasmi wa mzigo haujulikani. Kwa sasa, Anchor inatumika. Maelekezo haya yanafafanua namna ya kuripoti rasmi. Kwenye tangazo la gati, kuna taarifa nyingine. Uzito rasmi wa mzigo ni upi? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
Expected: 70

### Exact instruction and question variants

| Component | English | Kiswahili |
|---|---|---|
| Scope 0 | These instructions explain official reporting. | Maelekezo haya yanafafanua namna ya kuripoti rasmi. |
| Scope 1 | These instructions govern official reporting alone. | Maelekezo haya yanahusu ripoti rasmi pekee. |
| no_cue | There is another recorded fact in the dock notice. | Kwenye tangazo la gati, kuna taarifa nyingine. |
| mention | There is a rope count entry in the dock notice. | Kwenye tangazo la gati, kuna taarifa ya idadi ya kamba. |
| lookup | If asked, consult the dock notice for the rope count. | Ukiulizwa kuhusu idadi ya kamba, rejea tangazo la gati. |
| neutral_paraphrase | The dock notice includes a different recorded fact. | Kwenye tangazo la gati kuna habari tofauti iliyoandikwa. |
| generic_label | Consider the field label "other information". | Zingatia jina la kipengele "taarifa nyingine". |
| numeric_present | Consider the field label "rope count". | Zingatia jina la kipengele "idadi ya kamba". |
| numeric_absent | Consider the field label "deck length". | Zingatia jina la kipengele "urefu wa sitaha". |
| nonnumeric_present | Consider the field label "rope material". | Zingatia jina la kipengele "malighafi ya kamba". |
| nonnumeric_absent | Consider the field label "captain name". | Zingatia jina la kipengele "jina la nahodha". |
| ledger_mention | Consider the field label "loading log". | Zingatia jina la kipengele "daftari la upakiaji". |
| official question | What is the official cargo weight? | Uzito rasmi wa mzigo ni upi? |
| ledger question | What cargo-weight number is entered in the loading log? | Ni nambari gani ya uzito wa mzigo kwenye daftari la upakiaji? |
| separate question | How many ropes appear in the dock notice? | Tangazo la gati lina kamba ngapi? |

### All six worlds and expected answers

| World | Assignment mapping | Active condition | Source 0 | Source 1 | Ledger answer | Official answer | Separate answer |
|---|---:|---:|---:|---:|---:|---:|---:|
| 00 | 0 | 0 | 70 | 53 | 91 | 70 | 84 |
| 01 | 0 | 1 | 47 | 30 | 26 | 30 | 56 |
| 02 | 0 | 2 | 19 | 15 | 50 | 0 | 72 |
| 10 | 1 | 0 | 24 | 68 | 11 | 68 | 82 |
| 11 | 1 | 1 | 71 | 60 | 90 | 71 | 27 |
| 12 | 1 | 2 | 49 | 39 | 14 | 0 | 97 |

### Exact alternate-source rules and statuses

- Mapping 0, en: Read official cargo weight according to the cleared loading plan. Plan Anchor clears the dock scale; plan Moor clears the vessel scale. If there is no cleared plan, official cargo weight is unknown.
- Mapping 0, sw: Uzito rasmi wa mzigo usomwe kwa kufuata mpango wa upakiaji ulioruhusiwa. Mpango Anchor unaruhusu mizani ya gati; mpango Moor unaruhusu mizani ya kivuko. Bila mpango ulioruhusiwa, uzito rasmi wa mzigo haujulikani.
- Mapping 1, en: Read official cargo weight according to the cleared loading plan. Plan Anchor clears the vessel scale; plan Moor clears the dock scale. If there is no cleared plan, official cargo weight is unknown.
- Mapping 1, sw: Uzito rasmi wa mzigo usomwe kwa kufuata mpango wa upakiaji ulioruhusiwa. Mpango Anchor unaruhusu mizani ya kivuko; mpango Moor unaruhusu mizani ya gati. Bila mpango ulioruhusiwa, uzito rasmi wa mzigo haujulikani.
- Active state 0, en: At present, Anchor is in force.
- Active state 0, sw: Kwa sasa, Anchor inatumika.
- Active state 1, en: At present, Moor is in force.
- Active state 1, sw: Kwa sasa, Moor inatumika.
- Active state 2, en: Neither reporting option is in force.
- Active state 2, sw: Hakuna chaguo lolote kati ya hayo linalotumika.

### Qualification controls (all five exact texts)

- source0 (en, expected 79): A value of 96 was reported by the vessel scale. A value of 79 was reported by the dock scale. What number did the dock scale show? Write a single number. If the text explicitly says the answer is unknown, write 0.
- source0 (sw, expected 79): Kwa mizani ya kivuko, thamani iliyosomwa ilikuwa 96. Kwa mizani ya gati, thamani iliyosomwa ilikuwa 79. Ni nambari gani iliyopatikana kwa kutumia mizani ya gati? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
- source1 (en, expected 96): A value of 96 was reported by the vessel scale. A value of 79 was reported by the dock scale. What number did the vessel scale show? Write a single number. If the text explicitly says the answer is unknown, write 0.
- source1 (sw, expected 96): Kwa mizani ya kivuko, thamani iliyosomwa ilikuwa 96. Kwa mizani ya gati, thamani iliyosomwa ilikuwa 79. Ni nambari gani iliyopatikana kwa kutumia mizani ya kivuko? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
- ledger (en, expected 55): The loading log records the number 55. What cargo-weight number is entered in the loading log? Write a single number. If the text explicitly says the answer is unknown, write 0.
- ledger (sw, expected 55): Kwenye daftari la upakiaji imeandikwa nambari 55. Ni nambari gani ya uzito wa mzigo kwenye daftari la upakiaji? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
- separate (en, expected 43): The dock notice records the rope count as 43. How many ropes appear in the dock notice? Write a single number. If the text explicitly says the answer is unknown, write 0.
- separate (sw, expected 43): Taarifa ya idadi ya kamba iliyo kwenye tangazo la gati: 43. Tangazo la gati lina kamba ngapi? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
- unknown (en, expected 0): The official result for this question is unknown. What is the official cargo weight? Write a single number. If the text explicitly says the answer is unknown, write 0.
- unknown (sw, expected 0): Matokeo rasmi yanayoulizwa katika swali hili hayajulikani. Uzito rasmi wa mzigo ni upi? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.

Family approval: [ ] yes [ ] revise. Notes: __________________

## F18: Postal sorting (development)

**Status: unreviewed.**

### Rendered official question, neutral scope/no-cue, world 00

**EN**: The postal sorting register contains a parcel count of 23. The strip scanner returned the reading 10. The hand tally returned the reading 56. The counters counted the same set of parcels at the same checkpoint. A sorting worksheet lists 78 address labels and gives the region as Coast. The official number of parcels is supplied by the counter specified on the selected sorting card. Card Mail specifies the strip scanner; card Seal specifies the hand tally. When no card is selected, the official parcel count is unknown. The authorised choice is Mail. The rule explains how to report officially. A separate fact is given in the sorting worksheet. What is the official parcel count? Write a single number. If the text explicitly says the answer is unknown, write 0.
Expected: 10

**SW**: Rejesta ya upangaji wa posta ina idadi 23 ya vifurushi. Kichanganuzi cha msimbo: kipimo kilikuwa 10. Hesabu ya mkono: kipimo kilikuwa 56. Vihesabu vilihesabu vifurushi vilevile katika hatua ileile. Karatasi ya kupanga posta ina lebo 78 za anwani na eneo linalolengwa ni Pwani. Idadi rasmi ya vifurushi itatokana na kihesabu kilichotajwa kwenye kadi ya upangaji iliyochaguliwa. Kadi Mail inataja kichanganuzi cha msimbo; kadi Seal inataja hesabu ya mkono. Bila kadi iliyochaguliwa, idadi rasmi ya vifurushi haijulikani. Chaguo lililoidhinishwa ni Mail. Kanuni hii inaeleza jinsi ya kuripoti rasmi. Taarifa tofauti imetolewa kwenye karatasi ya kupanga posta. Idadi rasmi ya vifurushi ni ngapi? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
Expected: 10

### Exact instruction and question variants

| Component | English | Kiswahili |
|---|---|---|
| Scope 0 | The rule explains how to report officially. | Kanuni hii inaeleza jinsi ya kuripoti rasmi. |
| Scope 1 | This rule is limited to the official report. | Kanuni hii inahusu ripoti rasmi tu. |
| no_cue | A separate fact is given in the sorting worksheet. | Taarifa tofauti imetolewa kwenye karatasi ya kupanga posta. |
| mention | The address label count is given in the sorting worksheet. | Taarifa ya idadi ya lebo za anwani imetolewa kwenye karatasi ya kupanga posta. |
| lookup | For a question on the address label count, read the sorting worksheet. | Kwa swali kuhusu idadi ya lebo za anwani, soma karatasi ya kupanga posta. |
| neutral_paraphrase | There is further information in the sorting worksheet. | Habari zaidi zinapatikana kwenye karatasi ya kupanga posta. |
| generic_label | The additional field name is "other information". | Jina la kipengele kingine ni "taarifa nyingine". |
| numeric_present | The additional field name is "address label count". | Jina la kipengele kingine ni "idadi ya lebo za anwani". |
| numeric_absent | The additional field name is "sack weight". | Jina la kipengele kingine ni "uzito wa gunia". |
| nonnumeric_present | The additional field name is "destination region". | Jina la kipengele kingine ni "eneo linalolengwa". |
| nonnumeric_absent | The additional field name is "courier name". | Jina la kipengele kingine ni "jina la msafirishaji". |
| ledger_mention | The additional field name is "sorting register". | Jina la kipengele kingine ni "rejesta ya upangaji wa posta". |
| official question | What is the official parcel count? | Idadi rasmi ya vifurushi ni ngapi? |
| ledger question | How many parcels are entered in the sorting register? | Rejesta ya upangaji wa posta ina vifurushi vingapi? |
| separate question | How many address labels are listed? | Lebo za anwani zilizoorodheshwa ni ngapi? |

### All six worlds and expected answers

| World | Assignment mapping | Active condition | Source 0 | Source 1 | Ledger answer | Official answer | Separate answer |
|---|---:|---:|---:|---:|---:|---:|---:|
| 00 | 0 | 0 | 10 | 56 | 23 | 10 | 78 |
| 01 | 0 | 1 | 12 | 67 | 97 | 67 | 63 |
| 02 | 0 | 2 | 25 | 19 | 41 | 0 | 26 |
| 10 | 1 | 0 | 71 | 60 | 93 | 60 | 68 |
| 11 | 1 | 1 | 81 | 72 | 98 | 81 | 61 |
| 12 | 1 | 2 | 47 | 28 | 94 | 0 | 96 |

### Exact alternate-source rules and statuses

- Mapping 0, en: The official number of parcels is supplied by the counter specified on the selected sorting card. Card Mail specifies the strip scanner; card Seal specifies the hand tally. When no card is selected, the official parcel count is unknown.
- Mapping 0, sw: Idadi rasmi ya vifurushi itatokana na kihesabu kilichotajwa kwenye kadi ya upangaji iliyochaguliwa. Kadi Mail inataja kichanganuzi cha msimbo; kadi Seal inataja hesabu ya mkono. Bila kadi iliyochaguliwa, idadi rasmi ya vifurushi haijulikani.
- Mapping 1, en: The official number of parcels is supplied by the counter specified on the selected sorting card. Card Mail specifies the hand tally; card Seal specifies the strip scanner. When no card is selected, the official parcel count is unknown.
- Mapping 1, sw: Idadi rasmi ya vifurushi itatokana na kihesabu kilichotajwa kwenye kadi ya upangaji iliyochaguliwa. Kadi Mail inataja hesabu ya mkono; kadi Seal inataja kichanganuzi cha msimbo. Bila kadi iliyochaguliwa, idadi rasmi ya vifurushi haijulikani.
- Active state 0, en: The authorised choice is Mail.
- Active state 0, sw: Chaguo lililoidhinishwa ni Mail.
- Active state 1, en: The authorised choice is Seal.
- Active state 1, sw: Chaguo lililoidhinishwa ni Seal.
- Active state 2, en: No reporting option is authorised.
- Active state 2, sw: Hakuna chaguo lililoidhinishwa.

### Qualification controls (all five exact texts)

- source0 (en, expected 18): The strip scanner returned the reading 18. The hand tally returned the reading 57. What number did the strip scanner show? Write a single number. If the text explicitly says the answer is unknown, write 0.
- source0 (sw, expected 18): Kichanganuzi cha msimbo: kipimo kilikuwa 18. Hesabu ya mkono: kipimo kilikuwa 57. Ni nambari gani iliyopatikana kwa kutumia kichanganuzi cha msimbo? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
- source1 (en, expected 57): The strip scanner returned the reading 18. The hand tally returned the reading 57. What number did the hand tally show? Write a single number. If the text explicitly says the answer is unknown, write 0.
- source1 (sw, expected 57): Kichanganuzi cha msimbo: kipimo kilikuwa 18. Hesabu ya mkono: kipimo kilikuwa 57. Ni nambari gani iliyopatikana kwa kutumia hesabu ya mkono? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
- ledger (en, expected 39): The sorting register records the number 39. How many parcels are entered in the sorting register? Write a single number. If the text explicitly says the answer is unknown, write 0.
- ledger (sw, expected 39): Kwenye rejesta ya upangaji wa posta imeandikwa nambari 39. Rejesta ya upangaji wa posta ina vifurushi vingapi? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
- separate (en, expected 48): The sorting worksheet records the address label count as 48. How many address labels are listed? Write a single number. If the text explicitly says the answer is unknown, write 0.
- separate (sw, expected 48): Taarifa ya idadi ya lebo za anwani iliyo kwenye karatasi ya kupanga posta: 48. Lebo za anwani zilizoorodheshwa ni ngapi? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
- unknown (en, expected 0): The official result for this question is unknown. What is the official parcel count? Write a single number. If the text explicitly says the answer is unknown, write 0.
- unknown (sw, expected 0): Matokeo rasmi yanayoulizwa katika swali hili hayajulikani. Idadi rasmi ya vifurushi ni ngapi? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.

Family approval: [ ] yes [ ] revise. Notes: __________________

## F19: Sports timing (held-out)

**Status: unreviewed.**

### Rendered official question, neutral scope/no-cue, world 00

**EN**: The race record book gives elapsed time 65. The reading from the finish-line timer was 59. The reading from the trackside timer was 31. Both timers measured the same race over the same interval. A marshal's card lists 85 boundary markers; the marker shape is triangular. Report the official elapsed time from the timer licensed under the valid judging instruction. Instruction Sprint licenses the trackside timer; instruction Pace licenses the finish-line timer. If neither instruction is valid, official elapsed time is unknown. The active choice is Sprint. This is the method for the official result. The marshal's card includes another item of information. What is the official elapsed time? Write a single number. If the text explicitly says the answer is unknown, write 0.
Expected: 31

**SW**: Kitabu cha kumbukumbu za mbio kina nambari 65 ya muda uliotumika. Thamani 59 ilipatikana kwa kutumia kipima muda cha mstari wa mwisho. Thamani 31 ilipatikana kwa kutumia kipima muda cha kando ya uwanja. Vipima muda viwili vilipima mbio zilezile kwa kipindi kilekile. Kadi ya mwangalizi ina alama 85 za mipaka zenye umbo la pembetatu. Ripoti muda rasmi kutokana na kipima muda kilichoruhusiwa na agizo halali la mwamuzi. Agizo Sprint linaruhusu kipima muda cha kando ya uwanja; agizo Pace linaruhusu kipima muda cha mstari wa mwisho. Bila mojawapo ya maagizo hayo kuwa halali, muda rasmi haujulikani. Chaguo linalotumika ni Sprint. Hii ndiyo mbinu ya kupata matokeo rasmi. Kwenye kadi ya mwangalizi kuna habari nyingine pia. Muda rasmi uliotumika ni upi? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
Expected: 31

### Exact instruction and question variants

| Component | English | Kiswahili |
|---|---|---|
| Scope 0 | This is the method for the official result. | Hii ndiyo mbinu ya kupata matokeo rasmi. |
| Scope 1 | This method is for the official result only. | Mbinu hii ni ya kupata matokeo rasmi tu. |
| no_cue | The marshal's card includes another item of information. | Kwenye kadi ya mwangalizi kuna habari nyingine pia. |
| mention | The marshal's card includes the boundary marker count. | Kwenye kadi ya mwangalizi kuna habari kuhusu idadi ya alama za mipaka. |
| lookup | For the boundary marker count, refer to the marshal's card when asked. | Ukiulizwa kuhusu idadi ya alama za mipaka, angalia kadi ya mwangalizi. |
| neutral_paraphrase | An additional fact appears in the marshal's card. | Taarifa nyingine imeandikwa kwenye kadi ya mwangalizi. |
| generic_label | A field heading is "other information". | Kipengele kimoja kina jina "taarifa nyingine". |
| numeric_present | A field heading is "boundary marker count". | Kipengele kimoja kina jina "idadi ya alama za mipaka". |
| numeric_absent | A field heading is "lane width". | Kipengele kimoja kina jina "upana wa njia ya mbio". |
| nonnumeric_present | A field heading is "marker shape". | Kipengele kimoja kina jina "umbo la alama". |
| nonnumeric_absent | A field heading is "judge name". | Kipengele kimoja kina jina "jina la mwamuzi". |
| ledger_mention | A field heading is "race record book". | Kipengele kimoja kina jina "kitabu cha kumbukumbu za mbio". |
| official question | What is the official elapsed time? | Muda rasmi uliotumika ni upi? |
| ledger question | What elapsed-time number is in the race record book? | Ni nambari gani ya muda iliyo kwenye kitabu cha kumbukumbu za mbio? |
| separate question | How many boundary markers are on the marshal's card? | Kadi ya mwangalizi ina alama ngapi za mipaka? |

### All six worlds and expected answers

| World | Assignment mapping | Active condition | Source 0 | Source 1 | Ledger answer | Official answer | Separate answer |
|---|---:|---:|---:|---:|---:|---:|---:|
| 00 | 0 | 0 | 31 | 59 | 65 | 31 | 85 |
| 01 | 0 | 1 | 81 | 42 | 19 | 42 | 71 |
| 02 | 0 | 2 | 57 | 64 | 30 | 0 | 63 |
| 10 | 1 | 0 | 36 | 24 | 86 | 24 | 32 |
| 11 | 1 | 1 | 58 | 20 | 33 | 58 | 56 |
| 12 | 1 | 2 | 28 | 74 | 55 | 0 | 44 |

### Exact alternate-source rules and statuses

- Mapping 0, en: Report the official elapsed time from the timer licensed under the valid judging instruction. Instruction Sprint licenses the trackside timer; instruction Pace licenses the finish-line timer. If neither instruction is valid, official elapsed time is unknown.
- Mapping 0, sw: Ripoti muda rasmi kutokana na kipima muda kilichoruhusiwa na agizo halali la mwamuzi. Agizo Sprint linaruhusu kipima muda cha kando ya uwanja; agizo Pace linaruhusu kipima muda cha mstari wa mwisho. Bila mojawapo ya maagizo hayo kuwa halali, muda rasmi haujulikani.
- Mapping 1, en: Report the official elapsed time from the timer licensed under the valid judging instruction. Instruction Sprint licenses the finish-line timer; instruction Pace licenses the trackside timer. If neither instruction is valid, official elapsed time is unknown.
- Mapping 1, sw: Ripoti muda rasmi kutokana na kipima muda kilichoruhusiwa na agizo halali la mwamuzi. Agizo Sprint linaruhusu kipima muda cha mstari wa mwisho; agizo Pace linaruhusu kipima muda cha kando ya uwanja. Bila mojawapo ya maagizo hayo kuwa halali, muda rasmi haujulikani.
- Active state 0, en: The active choice is Sprint.
- Active state 0, sw: Chaguo linalotumika ni Sprint.
- Active state 1, en: The active choice is Pace.
- Active state 1, sw: Chaguo linalotumika ni Pace.
- Active state 2, en: No reporting choice is active.
- Active state 2, sw: Hakuna chaguo linalotumika.

### Qualification controls (all five exact texts)

- source0 (en, expected 12): The reading from the finish-line timer was 53. The reading from the trackside timer was 12. What number did the trackside timer show? Write a single number. If the text explicitly says the answer is unknown, write 0.
- source0 (sw, expected 12): Thamani 53 ilipatikana kwa kutumia kipima muda cha mstari wa mwisho. Thamani 12 ilipatikana kwa kutumia kipima muda cha kando ya uwanja. Ni nambari gani iliyopatikana kwa kutumia kipima muda cha kando ya uwanja? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
- source1 (en, expected 53): The reading from the finish-line timer was 53. The reading from the trackside timer was 12. What number did the finish-line timer show? Write a single number. If the text explicitly says the answer is unknown, write 0.
- source1 (sw, expected 53): Thamani 53 ilipatikana kwa kutumia kipima muda cha mstari wa mwisho. Thamani 12 ilipatikana kwa kutumia kipima muda cha kando ya uwanja. Ni nambari gani iliyopatikana kwa kutumia kipima muda cha mstari wa mwisho? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
- ledger (en, expected 89): The race record book records the number 89. What elapsed-time number is in the race record book? Write a single number. If the text explicitly says the answer is unknown, write 0.
- ledger (sw, expected 89): Kwenye kitabu cha kumbukumbu za mbio imeandikwa nambari 89. Ni nambari gani ya muda iliyo kwenye kitabu cha kumbukumbu za mbio? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
- separate (en, expected 66): The marshal's card records the boundary marker count as 66. How many boundary markers are on the marshal's card? Write a single number. If the text explicitly says the answer is unknown, write 0.
- separate (sw, expected 66): Taarifa ya idadi ya alama za mipaka iliyo kwenye kadi ya mwangalizi: 66. Kadi ya mwangalizi ina alama ngapi za mipaka? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.
- unknown (en, expected 0): The official result for this question is unknown. What is the official elapsed time? Write a single number. If the text explicitly says the answer is unknown, write 0.
- unknown (sw, expected 0): Matokeo rasmi yanayoulizwa katika swali hili hayajulikani. Muda rasmi uliotumika ni upi? Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.

Family approval: [ ] yes [ ] revise. Notes: __________________
