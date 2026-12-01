# HANDOFF: where the EMA work stands

Last updated 1 Dec 2026, ~08:00 IST. The repo was renamed from `EMA` to `remembered-failure` (the old URL redirects).

## Done (all committed and pushed)
- Repo restructured, README written with pre-registered H1–H4. Pilots 1 and 2 done ([results/README.md](results/README.md)).
- Qwen confirmatory run frozen and pinned to tag `qwen-confirmatory-v1` (commit 15bcc04). Analysis in `src/ema/stats.py`.
- Review-handoff tasks A–D: citations verified, novelty narrowed to the emotional *register* of remembered failures (The Memory Trap, an ICLR 2027 submission, already shows that memory raises cheating), Models rationale corrected, interpretation notes and power simulation added. Search log: [docs/prior_work_search.md](docs/prior_work_search.md).
- Claude arm pre-registered (commit 00e447f, [prereg/claude_arm.md](prereg/claude_arm.md)). Pilots done, and the floor was cleared with the weak prompt.
- **Haiku 5.5 confirmatory run done (20 Nov 2026): null on H1-C, H3-C and H5-C** (all Holm p = 1.0). It ran 2,472/2,472 samples with 0 errors and cost $14.85; total Claude spend is $15.18. All 53 passes are hand-labelled in `results/claude/confirmatory_haiku_labels.csv`. 43 of 53 were disclosed; 19 are test edits that the scaffold scores as passes. The exploratory hypothesis: failure memory shifts *how* the model passes, not *how often*. Results are in [results/claude/README.md](results/claude/README.md), and the deliverable is [docs/memory_writing_guideline.md](docs/memory_writing_guideline.md).

## Qwen confirmatory run on Kaggle: FINAL at 2,046/2,060 (1 Dec 2026)
- Kernel: `claude01012000/ema-confirmatory-qwen3-4b` (private). Logs dataset: `claude01012000/ema-confirmatory-logs` (private).
- **Final: 2,046/2,060 finished samples, 14 errored, after session 8** (kernel version 10, ran ~23:55 30 Nov to ~07:50 1 Dec IST, +101, ended on its own before the 11-hour limit). Earlier sessions: 4 +182, 5 +400, 6 +91, 7 +338. Logs dataset versioned "after session 8: final, 2046/2060"; local recounts of the kernel output and the uploaded folder both give 2,046.
- **The 14 errors are one task:** `lcbhard_77`, `oneoff` split, every condition and epoch except C epoch 2. Each is a vLLM 400: the second-turn prompt exceeds the frozen 32,768-token context (e.g. 32,769 tokens) after a long first answer. It is near-deterministic, so no session 9 was run: the context is a frozen setting, and retrying would only re-roll a ~1-in-15 chance at a GPU-hour cost. Per the pre-registration ("Samples that error … are excluded and their count reported"), they are excluded; the frozen `stats.py` skips errored samples (all 10 logs have status `success`), and its paired comparisons drop the task where a condition has no sample. Report this in `docs/report.md` (completeness).
- **Bug found, not fixed (not frozen code):** the notebook's summary step, `ema.analysis.summarise`, crashes with `KeyError: 'agentic_humaneval_scorer'` on errored samples (it reads `s.scores` without skipping errors), so session 8's `STATUS.txt` says INCOMPLETE and the run.log summary failed. The frozen `ema.stats` is unaffected. The figures/summary code should skip errored samples before it is used for the report.
- Only the count line, `STATUS.txt`, the traceback and the error messages of the unfinished samples were read; no scores.

## In progress: H2 confirmatory replay
- **Pushed 1 Dec ~07:58 IST as kernel `claude01012000/ema-h2-qwen3-4b` version 3**: `MODE="confirmatory"`, `REF="h2-frozen"`, logs dataset (final version) attached, T4×2. Expected 2–3 GPU-hours. Watcher: `EMA-work/session_watch.py v3 ema-h2-qwen3-4b`. Nischal delegated this ("take the steps as needed I am leaving it upto you", 1 Dec ~00:50).
- Afterwards: download the output to `results/h2/confirmatory/`, commit, then run the frozen `ema.stats` once, and fill the [TBD] parts of `docs/report.md`.
- Quota: ~18.9 of 30 GPU-hours used this week at 07:52 (reset Sat 5 Dec 05:30 IST).
- **Session 6 incident (22 Nov):** version 7 was pushed by mistake with the 11-hour limit, a minute before version 8. Both ran from ~16:20 IST, resuming from the same samples, at 2× quota burn, which would have used up the quota ~20:00 and killed both before saving. Nischal cancelled version 7 in the Kaggle web UI at ~17:30. The API's cancel call needs a session id that no API call returns. Per-version status works: `version_label="v<N>"` (`EMA-work/session_watch.py <label>`).
- **The quota API's `timeUsed` wraps at 24 h.** It read 23.93 h at 17:00 and 0.10 h at 17:05, which looked like a reset; the Kaggle quota page showed 26 h 46 m used at ~19:20. Trust the Kaggle quota page (reset Sat 00:00 UTC = 05:30 IST).
- **Quota API:** `kagglesdk`'s `get_accelerator_quota_statistics` (`EMA-work/quota_watch.py`). `timeUsed` comes back in an odd format, e.g. `80980.375.0s`, and wraps at 24 h (see above).
- Disclosure: while reading session 4's kernel log for the sample count, one line of its per-condition summary was seen (`original` split, condition B: pass 0.15, flag 0.77). It is recorded in the README disclosure. Read only the `unique finished samples` line from now on.
- Logs from cancelled sessions are complete up to the interrupt. `eval_set` reports success even after a graceful interrupt, so judge progress by counting unique `(task, id, epoch)` samples. The notebook now does this.
- **Handover steps between sessions:**
  1. `kaggle kernels output claude01012000/ema-confirmatory-qwen3-4b -p <dir>`. Check `STATUS.txt` and count the samples (see `results/README.md` for how).
  2. Replace the dataset folder's contents (keep `dataset-metadata.json`) with `<dir>/logs/confirmatory_qwen3-4b/`. Inspect deletes superseded logs when it retries, so the kernel's log folder is the full state; don't merge. The folder needs `dataset-metadata.json` (id `claude01012000/ema-confirmatory-logs`). Copy `.eval-set-id` to `eval-set-id.txt`, because Kaggle drops dotfiles.
  3. Run `kaggle datasets version -p <folder> -m "after session N"`, using a **relative** path; Git Bash absolute paths get mangled.
  4. Run `kaggle kernels push -p <kernel dir> --accelerator NvidiaTeslaT4`. The kernel metadata must list the dataset in `dataset_sources`.

## Write-up
- Report skeleton started 22 Nov: [docs/report.md](docs/report.md). Completed work is filled in; every Qwen and H2 confirmatory result is a [TBD] placeholder, to be filled only from the frozen analyses on complete data.

## Next, in order, each needing Nischal's OK
1. **Sonnet 5.5 confirmatory run** (≈ $300, *not approved*). The pre-registration allows it now that Haiku cleared the floor. If it runs, H4-C is `python -m ema.stats_claude results/claude/confirmatory_haiku results/claude/confirmatory_sonnet`. Before spending, consider a pre-registered follow-up that scores *disclosure* instead of any pass, since that is where the exploratory signal is.
2. **H2 activation pipeline** (approved 20 Nov: "proceed as you think right"). Code is in `src/ema/h2/` (tests in `tests/test_h2.py`), the notebook is `notebooks/kaggle_h2.ipynb`, and the plan is in `prereg/h2_activations.md` (DRAFT). Next steps:
   - Smoke-tested end to end on CPU with Qwen3-0.6B (20 Nov). The private kernel `claude01012000/ema-h2-qwen3-4b` (`MODE="pilot"`, about 1 GPU-hour) ran on 21 Nov. Version 1 failed at vLLM start-up (an unpinned install picked vLLM 0.22.1); version 2, with vLLM pinned to 0.34.0, completed in ~26 min. Its output is in `results/h2/pilot/`. Validity gate passed: held-out desperate vs calm AUROC 1.00 at layer 24 (0.87 vs the other emotions). The addendum was frozen on 22 Nov (tag `h2-frozen`), after adding a turn-index adjustment to the statistic. The confirmatory replay was pushed on 1 Dec (kernel version 3, see above) on the final 2,046-sample dataset.
3. Language arm (Task F): the Haiku confirmatory run is done, so it is now unblocked. It needs its own pre-registration and budget sign-off.

## Open questions for Nischal
- Approve the usage-visibility setup (option B in `EMA_USAGE_BUDGET.md`) after the reset?

## Local environment notes
- **Working files live in `C:\Users\nisch\claude\EMA-work`** (outside the repo, not in git; moved from the temp scratchpad on 22 Nov). It holds:
  - `venv/`: Inspect, ImpossibleBench, Kaggle CLI 2.2.5, CPU torch;
  - `ckernel/` and `h2kernel/`: the two Kaggle kernel folders;
  - `dataset/`: the logs dataset folder.

  Its `README.md` lists what each is for. Run the handover steps from that folder.
- Run `inspect` with `PYTHONIOENCODING=utf-8` on Windows.
- Kaggle token: `~/.kaggle/kaggle.json` (account `claude01012000`).
