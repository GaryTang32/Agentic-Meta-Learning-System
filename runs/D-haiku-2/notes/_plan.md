(survey of round 1)
` block, so nothing was recorded. The plan follows. Nothing in the bundle has changed.

<diagnosis>
carrier_code (57 of 57 wrong): the extractor returns empty, which is correct because the code is almost never printed. The label is a near-deterministic function of carrier_name, which is printed. Consistency is 100% for Northstar, Atlas, Vantage and Silverline, and 88–91% for Pelican, Coral Bay and Blue Meridian. The three non-majority labels (SJEA, KUXD, TLCA) look like suspect labels, so they stay as they are. Expected fix: about 55 cells.

currency (19 of 59 wrong): the currency is printed for 17 cases and mapped for 42. The extractor misses it when it is not printed. carrier_name predicts currency at 92–100% for every carrier. Use a mapping with `when="if_silent"` so printed values are not overridden. Expected fix: about 15 cells.

incoterm (31 of 60 wrong): 35 of 60 labels are not printed. carrier_name predicts it at only 50–89% for most carriers, and currency at 38–50%. Neither is reliable enough to map. Look for a second printed wording (for example "terms of sale" or "Incoterms") before proposing anything.

eta_date (60 of 60 wrong) and ship_date (60 of 60 wrong): a date format fix only reaches the 31 normalised labels for eta_date. The 29 unexplained labels have no visible source, and carrier_name gives 14–25% consistency for them, so a key mapping is wrong. Check whether the unexplained dates can be derived from another printed field before adding prose.

transit_days (31 of 60 wrong): not yet examined. It may be a unit or format issue, or it may be derivable from the printed dates.

booking_ref, customs_ref, carrier_name, freight_cost and booked_weight_kg: few errors, each with a different cause. Not in this plan.

Not fixable from the bundle: the 19 cells that flip between runs (noise), and the suspect carrier_code labels.
</diagnosis>
<form>
claim: carrier_code and currency are deterministic-enough functions of carrier_name, which is printed. Two memory mappings keyed on carrier_name will recover most of their errors.
evidence: carrier_name→carrier_code consistency 88–100% for 8 carriers (n=60); carrier_name→currency 92–100%; label_profile shows carrier_code mapped 56/60 and currency mapped 42/60.
prediction_fixed: 70 (about 55 carrier_code, about 15 currency)
prediction_broken: 3
would_disprove: a fresh run where the carrier_code  …[truncated]
