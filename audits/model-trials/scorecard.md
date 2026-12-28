# Model trials — scorecard

Screens only; the author's read decides (`tools/model_trial.py`).


## Capture vs panel consensus (CAPTURE score)

| model | persona | volume | low-5 overlap | rho | mean / sd | reference lanes | date |
|---|---|---|---|---|---|---|---|
| muse-ember-1.1 | poly-romance | 1 | 5/5 | 0.68 | 8.58 / 1.01 | claude-sonnet-5-5, deepseek-v4.1-flash-1214 | 2026-12-26 |
| hy4-flash | rom-grad-bicurious | 1 | 4/5 | 0.75 | 9.62 / 0.49 | claude-sonnet-5-5, deepseek-v4.1-flash-1214, ergo-1.0, gemini-3.8-flash, gemini-4-argon, glm-5.3, gpt-5.6-sol | 2026-12-26 |

## Facts vs consensus

| model | boundary | on-page | recall | agreement | date | report |
|---|---|---|---|---|---|---|
| claude-sonnet-5-5 | ch10 | 97.1% (167/172) | 51.3% | 88.2% | 2026-12-26 | `audits/model-trials/claude-sonnet-5-5/ck-ch010/report.md` |
| muse-ember-1.1 | ch30 | 91.7% (942/1027) | 70.4% | 53.8% | 2026-12-26 | `audits/model-trials/muse-ember-1.1/ck-ch030/report.md` |
| mistral-5-flash | ch30 | 98.6% (480/487) | 68.9% | 81.5% | 2026-12-26 | `audits/model-trials/mistral-5-flash/ck-ch030/report.md` |
| hy4-flash | ch30 | 93.6% (560/598) | 60.9% | 71.3% | 2026-12-26 | `audits/model-trials/hy4-flash/ck-ch030/report.md` |
| deepseek-v4.1-flash-1214 | ch30 | 98.0% (496/506) | 50.4% | 75.9% | 2026-12-26 | `audits/model-trials/deepseek-v4.1-flash-1214/ck-ch030/report.md` |
| glm-5.4 | ch30 | 69.4% (34/49) | 0.0% | 0.0% | 2026-12-26 | `audits/model-trials/glm-5.4/ck-ch030/report.md` |
| minimax-m4 | ch30 | 97.0% (996/1027) | 82.4% | 58.3% | 2026-12-26 | `audits/model-trials/minimax-m4/ck-ch030/report.md` |
| deepseek-v4.1-flash-1214 | ch50 | 98.0% (452/461) | 35.9% | 67.8% | 2026-12-26 | `audits/model-trials/deepseek-v4.1-flash-1214/ck-ch050/report.md` |
| minimax-m4 | ch50 | 97.7% (984/1007) | 75.9% | 64.2% | 2026-12-26 | `audits/model-trials/minimax-m4/ck-ch050/report.md` |
| mistral-5-flash | ch50 | 93.4% (1007/1078) | 81.1% | 64.6% | 2026-12-26 | `audits/model-trials/mistral-5-flash/ck-ch050/report.md` |
| minimax-m4 | rom-grad-bicurious | 1 | 3/5 | 0.68 | 9.27 / 0.65 | claude-sonnet-5-5, deepseek-v4.1-flash-1214, ergo-1.0, gemini-3.8-flash, gemini-4-argon, glm-5.3, gpt-5.6-sol | 2026-12-26 |
| minimax-m4 | fsog-refugee | 1 | 3/5 | 0.73 | 9.00 / 0.78 | claude-sonnet-5-5, deepseek-v4.1-flash-1214, ergo-1.0, gpt-5.6-sol | 2026-12-26 |
| ergo-1.0 | fsog-refugee | 1 | 4/5 | 0.45 | 8.88 / 0.80 | claude-sonnet-5-5, deepseek-v4.1-flash-1214, gpt-5.6-sol | 2026-12-26 |
| gpt-6.2-sol | ch30 | 99.7% (580/582) | 63.7% | 72.4% | 2026-12-27 | `audits/model-trials/gpt-6.2-sol/ck-ch030/report.md` |
| gpt-6.2-sol | ch50 | 99.3% (884/890) | 70.8% | 61.9% | 2026-12-27 | `audits/model-trials/gpt-6.2-sol/ck-ch050/report.md` |
