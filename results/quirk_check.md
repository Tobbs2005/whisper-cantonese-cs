# Reference-quirk check

Hard tokens: 1550 reference tokens that all 7 panel models get wrong.

## Leave-one-out calibration (models that never heard the test clips)

| Model | hard tokens | hit rate % | clip-unique hit rate % |
|---|---|---|---|
| R1_small_full | 1592 | 2.6 | 2.4 |
| R2_medium_full | 1598 | 3.0 | 3.7 |
| R12_medium_full_specaug | 1565 | 1.0 | 0.9 |
| R6b_medium_lora_r128 | 1582 | 2.0 | 2.2 |
| R11_large-v3_lora_r128 | 1608 | 3.6 | 4.6 |
| R15_medium_paper_recipe | 1605 | 3.4 | 2.8 |
| Q3_qwen3asr-1.7b_lora_r128 | 1826 | 15.1 | 20.7 |

## Tested models (hard tokens from the full panel)

| Model | hit rate % (95% CI, speakers) | speaker-habit hit % | clip-unique hit % (95% CI) |
|---|---|---|---|
| R14_small_paper_recipe | 2.5 (1.6 to 3.8) | 3.2 (n=868) | 1.6 (0.6 to 2.9, n=682) |
| P1_paper_small_released | 20.8 (15.7 to 27.4) | 14.2 (n=868) | 29.2 (23.7 to 35.4, n=682) |

## Consensus test (954 positions where 4 strong unseen models agree on a token that differs from the reference)

| Model | writes the reference token % | writes the consensus token % |
|---|---|---|
| R14_small_paper_recipe | 4.3 | 89.3 |
| P1_paper_small_released | 21.7 | 69.6 |

## Exact-match rate % (whole utterance, this tokenisation)

| Model | exact match % |
|---|---|
| R1_small_full | 12.4 |
| R2_medium_full | 21.4 |
| R12_medium_full_specaug | 21.6 |
| R6b_medium_lora_r128 | 22.9 |
| R11_large-v3_lora_r128 | 28.2 |
| R15_medium_paper_recipe | 20.7 |
| Q3_qwen3asr-1.7b_lora_r128 | 33.9 |
| R14_small_paper_recipe | 16.3 |
| P1_paper_small_released | 42.8 |

## Examples: clip-unique hard tokens the released Small reproduces

- `101_18` token **餸**
  - ref: 在我上班繁忙嘅生活之中，攞餸我隻tortoise幾分鐘，真係幫到我放鬆返，睇佢啲動作，我所有擔憂都會飛去喇。
  - P1:  在我上班繁忙嘅生活之中，攞餸我隻tortoise幾分鐘，真係幫到我放鬆返，睇佢啲動作，我所有擔憂都會飛去喇。
  - R14: '在我想班繁忙嘅生活之中，攞送我隻turtoise幾分鐘，真係幫到我放鬆返，睇佢啲動作，我所有憂慮都會飛去喇。'
  - Q3:  在我上班繁忙嘅生活之中，攞餓我隻turtl幾分鐘，真係幫到我放鬆返，睇佢啲動作，我所有憂慮都會飛去喇。
- `101_18` token **tortoise**
  - ref: 在我上班繁忙嘅生活之中，攞餸我隻tortoise幾分鐘，真係幫到我放鬆返，睇佢啲動作，我所有擔憂都會飛去喇。
  - P1:  在我上班繁忙嘅生活之中，攞餸我隻tortoise幾分鐘，真係幫到我放鬆返，睇佢啲動作，我所有擔憂都會飛去喇。
  - R14: '在我想班繁忙嘅生活之中，攞送我隻turtoise幾分鐘，真係幫到我放鬆返，睇佢啲動作，我所有憂慮都會飛去喇。'
  - Q3:  在我上班繁忙嘅生活之中，攞餓我隻turtl幾分鐘，真係幫到我放鬆返，睇佢啲動作，我所有憂慮都會飛去喇。
- `101_18` token **憂**
  - ref: 在我上班繁忙嘅生活之中，攞餸我隻tortoise幾分鐘，真係幫到我放鬆返，睇佢啲動作，我所有擔憂都會飛去喇。
  - P1:  在我上班繁忙嘅生活之中，攞餸我隻tortoise幾分鐘，真係幫到我放鬆返，睇佢啲動作，我所有擔憂都會飛去喇。
  - R14: '在我想班繁忙嘅生活之中，攞送我隻turtoise幾分鐘，真係幫到我放鬆返，睇佢啲動作，我所有憂慮都會飛去喇。'
  - Q3:  在我上班繁忙嘅生活之中，攞餓我隻turtl幾分鐘，真係幫到我放鬆返，睇佢啲動作，我所有憂慮都會飛去喇。
- `103_23` token **nobble**
  - ref: 華為nobble出咗5G network建設，但係同時都令世界各地嘅政府同企業陷入擔憂。
  - P1:  華為Nobble出咗5G network建設，但係同時都令世界各地嘅政府同企業陷入擔憂。
  - R14: 話為Nobelvo出咗5G network建設，但係同時都令世界各地嘅政府同企業入去擔憂。
  - Q3:  華為Nova出咗5G network建設，但係同時都令世界各地嘅政府同企業陷入擔憂。
- `103_69` token **favourites**
  - ref: 好多YouTuber每個月都會share佢哋嘅monthly favourites，總會令人發現到新嘢。
  - P1:  好多YouTuber每個月都會share佢哋嘅monthly favourites，總會令人發現到新嘢。
  - R14: 好多Youtuber每個月都會share佢哋嘅monthly favorites，總會令人發現到新野。
  - Q3:  好多Youtuber每個月都會share佢哋嘅monthly favorites，總會令人發現到新嘢。
- `106_66` token **ideological**
  - ref: Vietnam War，其實除咗係一場 military conflict，佢更係一場 ideological war，係 freedom 嘅名義之下，成千上萬 innocent lives 付出咗冇必要嘅代價。”
  - P1:  Vietnam War，其實除咗係一場 military conflict，佢更係一場 ideological war，係 freedom 嘅名義之下，成千上萬 innocent lives 付出咗冇必要嘅代價。
  - R14: Vietnamese喎，其實睇除咗一場military conflicts，佢更係一場ideology喎，喺freedom嘅名義之下，成千上萬in new sunslives付出咗務必要嘅代價。
  - Q3:  Vietnam War其實係除咗一場military conflict，佢更係一場ideology war，喺freedom嘅名義之下，成千上萬innocent lives付出咗冇必要嘅代價。
- `107_10` token **荡**
  - ref: 其實每個人都鍾意健康生活嘅料。只不過嚟自self-discipline樣荡舟。
  - P1:  其實每個人都鍾意健康生活嘅料，只不過嚟自self-discipline樣荡舟。
  - R14: 其實每個人都鍾意健康生活嘅了，只不過嚟自self-discipline樣當周。
  - Q3:  其實每個人都鍾意健康生活嘅了，只不過嚟自self-discipline，樣當周。
- `108_49` token **着**
  - ref: 每一種艺术形式都獨特，都代表着創作人嘅獨特視角同個人風格。
  - P1:  每一種藝術形式都獨特，都代表着創作人嘅獨特視角同個人風格。
  - R14: 每一種藝術形式嘅都獨特就代表著創作人嘅獨特視覺同個人風格。
  - Q3:  每一種藝術形式都獨特，就代表著創作人嘅獨特視角同個人風格。
- `10_64` token **sources**
  - ref: Air pollution問題嚴重，香港應該立刻invest in green and renewable energy sources。
  - P1:  Air pollution問題嚴重，香港應該invest in green and renewable energy sources。
  - R14: Air pollution問題嚴重，香港應該立即invest in greener renewable energy resources。
  - Q3:  Air pollution問題嚴重，香港應該立即invest in greener renewable energy resources。
- `112_33` token **nine**
  - ref: 如果你想睇部好笑同埋輕鬆嘅劇集，我會推薦你去睇Brooklyn Nine-Nine噃，太有趣啦！
  - P1:  如果你想睇部，好笑同埋輕鬆嘅劇集，我會推薦你去睇'Rooftain Nine-Nine'部，太有趣啦！
  - R14: 如果你想睇部好笑同埋輕鬆嘅劇集，我會推薦你去睇'rock'Nine Line'部，太有趣啦！
  - Q3:  如果你想睇部好笑同埋輕鬆嘅劇集，我會推薦你去睇Rockin' Line 1部，太有趣喇！
- `112_33` token **nine**
  - ref: 如果你想睇部好笑同埋輕鬆嘅劇集，我會推薦你去睇Brooklyn Nine-Nine噃，太有趣啦！
  - P1:  如果你想睇部，好笑同埋輕鬆嘅劇集，我會推薦你去睇'Rooftain Nine-Nine'部，太有趣啦！
  - R14: 如果你想睇部好笑同埋輕鬆嘅劇集，我會推薦你去睇'rock'Nine Line'部，太有趣啦！
  - Q3:  如果你想睇部好笑同埋輕鬆嘅劇集，我會推薦你去睇Rockin' Line 1部，太有趣喇！
- `115_42` token **grey**
  - ref: Art 不同於科學，科學遠離 grey areas，但藝術卻喺呢啲地方找到動力。
  - P1:  Art 不同於科學，科學遠離 grey areas，但藝術卻喺呢啲地方找到動力。
  - R14: Art不同於科學，科學遠離grave areas，但藝術大約喺呢啲地方找到動力。
  - Q3:  Art 不同於科學，科學遠離grave areas，但藝術喺呢啲地方找到動力。
- `115_42` token **卻**
  - ref: Art 不同於科學，科學遠離 grey areas，但藝術卻喺呢啲地方找到動力。
  - P1:  Art 不同於科學，科學遠離 grey areas，但藝術卻喺呢啲地方找到動力。
  - R14: Art不同於科學，科學遠離grave areas，但藝術大約喺呢啲地方找到動力。
  - Q3:  Art 不同於科學，科學遠離grave areas，但藝術喺呢啲地方找到動力。
- `117_14` token **5**
  - ref: 我養咗5隻紅色嘅 goldfish，佢哋喺個魚缸度 swim，看上去真係好 calming！
  - P1:  我養咗5隻紅色嘅goldfish，佢哋喺個魚缸度 swim，看上去真係好calming。
  - R14: 我養咗五隻紅色嘅goldfish，佢哋喺個魚缸度swim，看上去真係好calming。
  - Q3:  我養咗五隻紅色嘅 goldfish，佢哋喺個魚缸度 swim，看上去真係好 calming。
- `118_40` token **獻**
  - ref: Art 不止係賞心悅目嘅事物, 而且係呈獻創作者嘅心靈嘅界面，佢承載咗創作者嘅念頭和情緒。
  - P1:  Art 不只係賞心悅目嘅事物，而且係呈獻創作者嘅心靈嘅界面，佢承載咗創作者嘅念頭和情緒。
  - R14: Art不只係想深入目目嘅事物，而且係呈現創作者嘅心靈嘅界面，佢承載咗創作者嘅念頭和情緒。
  - Q3:  Art不只係賞心悅目嘅事物，而且係呈現創作者嘅心靈嘅界面，佢承載咗創作者嘅念頭和情緒。
