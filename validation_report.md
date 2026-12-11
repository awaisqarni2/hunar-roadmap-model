# Validation report

Result: **PASS** (0 errors)

## Size

| Split | Examples | Mean tokens | Max tokens |
|---|---|---|---|
| train | 772 | 2051 | 3972 |
| val | 108 | 1933 | 3740 |
| test | 183 | 1918 | 3731 |

## Examples by type

| Type | Train | Val | Test |
|---|---|---|---|
| ambiguous_module | 8 | 4 | 5 |
| full_roadmap | 151 | 21 | 36 |
| general_chat | 14 | 3 | 4 |
| infeasible_timeline | 18 | 6 | 8 |
| missing_info | 36 | 6 | 10 |
| module_detail | 322 | 27 | 52 |
| no_match_module | 12 | 6 | 8 |
| overview | 179 | 27 | 52 |
| roadmap_edit | 24 | 6 | 6 |
| vague_goal | 8 | 2 | 2 |

## Examples by role

| Role | Train | Val | Test |
|---|---|---|---|
| backend_python | 132 | 16 | 21 |
| cybersecurity | 0 | 0 | 27 |
| data_analyst | 118 | 18 | 23 |
| devops | 126 | 16 | 23 |
| digital_marketing | 136 | 18 | 21 |
| frontend_web | 130 | 19 | 17 |
| ml_engineer | 108 | 16 | 17 |
| ux_designer | 0 | 0 | 28 |

Training plans by level: {'beginner': 114, 'intermediate': 138, 'expert': 78}

Reading level of assistant answers (Flesch-Kincaid, lower is easier): mean 5.8, median 6.2. Technical module names raise this number, so judge simplicity by reading samples too.

Train examples that fit 2,048 tokens: 292
