# Validation report

Result: **PASS** (0 errors)

## Size

| Split | Examples | Mean tokens | Max tokens |
|---|---|---|---|
| train | 1121 | 1723 | 3972 |
| val | 147 | 1725 | 3740 |
| test | 250 | 1733 | 3731 |

## Examples by type

| Type | Train | Val | Test |
|---|---|---|---|
| ambiguous_module | 20 | 4 | 9 |
| followup_chat | 84 | 12 | 22 |
| full_roadmap | 151 | 21 | 36 |
| general_chat | 84 | 8 | 9 |
| infeasible_timeline | 48 | 12 | 14 |
| missing_info | 96 | 12 | 22 |
| module_detail | 322 | 27 | 52 |
| no_match_module | 30 | 6 | 14 |
| overview | 179 | 27 | 52 |
| roadmap_edit | 47 | 12 | 12 |
| vague_goal | 60 | 6 | 8 |

## Examples by role

| Role | Train | Val | Test |
|---|---|---|---|
| backend_python | 167 | 21 | 29 |
| cybersecurity | 0 | 0 | 29 |
| data_analyst | 157 | 23 | 32 |
| devops | 162 | 21 | 31 |
| digital_marketing | 175 | 23 | 30 |
| frontend_web | 169 | 24 | 26 |
| ml_engineer | 147 | 21 | 26 |
| ux_designer | 0 | 0 | 30 |

Training plans by level: {'expert': 78, 'beginner': 114, 'intermediate': 138}

Reading level of assistant answers (Flesch-Kincaid, lower is easier): mean 5.5, median 5.8. Technical module names raise this number, so judge simplicity by reading samples too.

First reply after the last user message in train: tool call 652, text 469 (42% text)
First reply after the last user message in val: tool call 75, text 72 (49% text)
First reply after the last user message in test: tool call 140, text 110 (44% text)

Train examples that fit 2,048 tokens: 618
