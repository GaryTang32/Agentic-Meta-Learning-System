# A consultation, word for word

This is the first conversation between the trainer (Sonnet) and the senior (Opus) run with real models. It was a test of the mechanism, made in a scratch workspace on problem `shipments`, and it is not part of a scored run.

- **Setting.** The field `booked_weight_kg` had an empty card and 20 stable errors of 60. Its label follows the first version of the booking, while every other field follows the latest amendment.
- **How it was triggered.** The trainer does not ask unless it feels lost. In the same workspace it had just fixed `eta_date` in one turn without asking (+47 cells, accepted). For this test the workspace's own copy of the `trainer_consult` skill was edited to say "ask the senior once before your first proposal". That edit is the editable-skill feature in use.
- **What to look for.** Round 1 is a `grilling` round: the senior first checked the trainer's rule on extra cases itself, then asked six questions, each with a recommended answer. In round 2 it switched to `socratic-tutor`: one question, no hint. In round 3 the trainer withdrew a line it could not test, and had earlier pushed back on one of the senior's suggestions.
- **Outcome.** The proposal that followed fixed all 20 errors (+20.0 cells against a threshold of 2.0) and broke nothing. The senior wrote no edit. The consultation cost $0.36.

Printed by `amls consult --id C-0001`.

---

# C-0001 · round 2 · fixing booked_weight_kg (round 2)
Topic: booked_weight_kg plan

## Trainer · round 1
I'm stuck on booked_weight_kg, which has an empty card. 20 stable errors, all hinted wrong_candidate.

What I see in c0081, c0054 and c0083:
- Each case has several documents, an original confirmation plus one or more "Amendment N" documents, and each one prints its own "Gross weight".
- The extractor takes the weight from the latest amendment. That is the same rule that works for ship_date and freight_cost.
- The label is always the weight in the ORIGINAL confirmation, the document whose title has no "Amendment" and no "replaces the confirmation" line.
  - c0081: label 23100 is in doc1, the original. The extractor gave 24800 from Amendment 1.
  - c0054: label 5300 is in doc1, the original. The extractor gave 1400 from the amendment.
  - c0083: label 6100 is in doc4, the original, which is listed last. The extractor gave 11800 from Amendment 2, which is in doc1.

My plan:
1. Write a card for booked_weight_kg only. It would be a numbered procedure:
   - Ignore documents titled "Amendment".
   - Take "Gross weight" from the document with no "replaces the confirmation" line.
   - Strip the comma and the "kg".
2. Possibly add a pre tool that names the original document's gross weight. I would want to test it on all 13 listed cases first.

What I don't know:
- Whether the original always exists among the documents.
- Whether some labels follow a different rule. The 20 errors are only about a third of the 60 cells, so the rule may already hold on the other 40.
- Whether the weight rule differs by carrier_name. That is the approved memory key.

## Senior · round 1
Your rule held in the extra cases I opened. These are the decisions left before you run it.

❓ **Q1** - **Card or tool first**: You have 2 rounds left. You can ship the card alone now, or build the pre tool first and test it on the 13 cases.

➡️ Card alone first. Add the tool only if the run shows the extractor ignoring the card.

---

❓ **Q2** - **When no original is present**: You asked whether the original always exists. The card must say what to do when every document is an amendment. Either the card names a fallback, or the extractor guesses.

➡️ Yes, write an explicit fallback line, and choose it yourself. Tell me which document you would fall back to, and why.

---

❓ **Q3** - **Protecting the fields that use the latest amendment**: ship_date (E-0001, +64) and freight_cost depend on the extractor taking the latest amendment. Your card tells it to ignore amendments. You need to keep that instruction from reaching those fields, and you need a result that would show you whether it did.

➡️ Yes, keep every line scoped to booked_weight_kg only. Then treat any broken ship_date or freight_cost cell in the result as a failure of this change.

---

❓ **Q4** - **Dropping carrier_name as a key**: The crosstab shows nearly every case has its own weight. Before you answer, explain in one sentence why a crosstab on a field like this cannot show a carrier effect.

➡️ Yes, drop carrier_name for this field.

---

❓ **Q5** - **Prediction and disproof**: Give a number of cells fixed, and a number broken, across the 20 stable errors. Your past predictions came out 16.5 cells too low on average. Also name the result that would show your rule is wrong.

➡️ Yes, give a number above 13. Count a rule-is-wrong result as fewer than 8 of the 13 visible errors fixed, or 2 or more booked_weight_kg cells broken that are correct today.

---

❓ **Q6** - **The 5 amended cases already correct**: 5 of the 18 amended cases are not errors. A rival explanation would make your rule fail there. One way is that their original and amendment show the same weight, so they tell you nothing. Another is that their label follows the amendment.

➡️ Yes, hold the run until I pull those 5 cases next round, because one counter-example there changes the card. What would you write if one of their labels follows the amendment?

## Trainer · round 2
Q1: Agreed, card alone first. The extractor can only copy a number, so a pre tool is worth building only if the run shows it ignoring the card.

Q2: I'll write an explicit fallback. If every document says "replaces the confirmation", take the weight from the amendment with the lowest number, Amendment 1. It sits closest to the original, and the original's weight is probably the nearest value.
- I'm not falling back on "earliest issued date". In c0081 the amendment was issued 25 June and the original 3 July, so issue dates are unreliable. Only the "replaces the confirmation" line is a trustworthy marker.
- I don't know whether any all-amendment case exists. The run will show it.

Q3: Agreed. Every line will name booked_weight_kg and say that the "latest amendment" rule applies to the other fields, not to this one. Any broken ship_date or freight_cost cell counts as a failure of this change.

Q4: Agreed, drop carrier_name. A crosstab on a nearly unique field gives each key value its own label, so it shows no consistency whether or not a carrier effect exists. The weight is also a per-case quantity, and no carrier code can map to it.

Q5: I predict 15 of the 20 stable errors fixed and 1 correct cell broken. My past predictions ran low, so I'm going above 13. I'll count the rule as wrong if fewer than 8 of the 13 visible errors are fixed, or if 2 or more currently correct booked_weight_kg cells break.

Q6: I'll push back on holding the run. I can't see which 5 cases are correct, and the run tests them for me anyway. Two cases explain them:
- The original and the amendment print the same weight, so the rule changes nothing there.
- The label follows the amendment. I would add a card line only if something visible in the documents separates those cases, such as a different wording on the amendment line. Otherwise I'd treat them as suspect labels, per rule 3, and leave them alone.

I'll proceed to propose unless you see a flaw in this.

## Senior · round 2
Suppose none of the 40 visible cases is missing its original. Which result in your next run could tell you whether the Amendment 1 fallback line is right or wrong? Given that answer, what does the line cost you, and what does it buy?

## Trainer · round 3
Q1: No result in the next run can test the Amendment 1 fallback line. If no visible case lacks its original, the line never applies, so it can't move any cell, right or wrong. I haven't confirmed that premise by opening the other cases; the run will show it.

What the line costs:
- It uses part of the 1,800-character budget.
- It adds a branch ("if every document is an amendment...") that a small model may follow when it shouldn't. That could pull it toward Amendment 1 on cases that do have an original, which is exactly the failure I'm trying to prevent.
- Its content is a guess. I picked Amendment 1 because it is probably closest to the original, and I have no evidence for that.

What it buys: protection against a case that may not exist, and I can't check that protection.

So I'm withdrawing my Q2 answer. I'll drop the fallback line and keep the card to the single rule: take Gross weight from the document with no "Amendment" in its title and no "replaces the confirmation" line.

If a later run shows an all-amendment case among the errors, I'll add a fallback then, based on that case's label.

Prediction and disproof stay as before. I expect 15 of 20 stable errors fixed and 1 correct cell broken. The rule is wrong if fewer than 8 of the 13 visible errors are fixed, or if 2 or more correct booked_weight_kg cells break. Any broken ship_date or freight_cost cell also counts as a failure.

## Senior · round 3
(closed)
Settled:
Card alone first. "A pre tool is worth building only if the run shows it ignoring the card."
Drop carrier_name as a key for booked_weight_kg. "A crosstab on a nearly unique field gives each key value its own label, so it shows no consistency whether or not a carrier effect exists."
Scope every line to booked_weight_kg. "Every line will name booked_weight_kg and say that the 'latest amendment' rule applies to the other fields, not to this one."
"Any broken ship_date or freight_cost cell counts as a failure of this change."
Withdrew the Amendment 1 fallback. "I'll drop the fallback line and keep the card to the single rule: take Gross weight from the document with no 'Amendment' in its title and no 'replaces the confirmation' line."
"If a later run shows an all-amendment case among the errors, I'll add a fallback then, based on that case's label."
Do not use issue dates as a marker. "In c0081 the amendment was issued 25 June and the original 3 July, so issue dates are unreliable."
Do not hold the run for the 5 amended cases that are already correct. "I would add a card line only if something visible in the documents separates those cases... Otherwise I'd treat them as suspect labels, per rule 3, and leave them alone."
Prediction: "15 of 20 stable errors fixed and 1 correct cell broken."
Disproof: "The rule is wrong if fewer than 8 of the 13 visible errors are fixed, or if 2 or more correct booked_weight_kg cells break."

State:
Topic: training the extractor bundle, problem shipments. Consultation C-0001 covered booked_weight_kg, which had an empty card and 20 stable errors, all hinted wrong_candidate. The plan ends ready to propose.

Skill map (trainer)                          overall: ███████░░░ 58%
-----------------------------------------------------------------
reading error patterns / finding the rule  [██████░░░░] 3/5
  It found the original-vs-amendment pattern from 3 cases (c0081, c0054, c0083) without help.
cross-field interference                   [██████░░░░] 3/5
  It saw the ship_date and freight_cost risk only after I raised it. It then scoped the lines and set a failure condition itself.
untestable / speculative card lines        [██████░░░░] 3/5  <- taught this session
  It wrote a fallback with no evidence. One Socratic question was enough for it to withdraw the line and give a correct cost/benefit. This is one prompted check, so it is not yet independent.
key choice / crosstab interpretation       [██████░░░░] 3/5
  It explained correctly why a crosstab on a near-unique field cannot show a key effect. One check so far.
suspect labels vs exceptions               [██████░░░░] 3/5
  It applied rule 3 unprompted to hypothetical counter-examples and pushed back with a sound argument.
prediction & disproof calibration          [████░░░░░░] 2/5
  It gives numbers and disproof thresholds. Its past predictions ran 16.5 cells low on average. "Going above 13" is an adjustment, not an estimate built from counts. Check against the measured result.
-----------------------------------------------------------------

Misconceptions and habits I saw:
- It adds "just in case" branches with invented content: the Amendment 1 fallback, justified only by "probably closest". Corrected once. Re-test it unprompted later.
- It generalises from a single case. It called issue dates unreliable on the strength of c0081 alone. Its conclusion is plausible, but the evidence is thin.
- It answers "Agreed" to recommendations. In this session it did give a reason for each one, so it did not simply rubber-stamp them. Keep asking it to defend one answer.
- It states premises without checking them: "no visible case lacks the original" was left unconfirmed, and it said the run would show it.
- It cited a "1,800-character budget". I have not verified that figure, and the bundle is currently 2977 characters in total.

Covered in this session: choosing a card or a tool first, scoping lines to one field, dropping the carrier key, making a prediction and naming its disproof, the rival explanations for the 5 amended cases that are already correct, and the value of untestable lines.

Next consultation: open the booked_weight_kg experiment result and have it score its own 15/1 prediction. Check whether any ship_date or freight_cost cell broke. Re-test speculative lines and single-case generalisation without warning. Remaining fields with heavy errors: carrier_code 57/57, incoterm 30/60, transit_days 30/60, currency 19/59.

Closed by the senior after 3 round(s). Cost $0.36. Edit blocks removed by code: 0.
