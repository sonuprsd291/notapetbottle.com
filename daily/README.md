# Daily page optimisation batches
Plan and status: "Action Plan" tab of the NAPB SEO Sheet.
1. Prep (read-only): edit `daily/prep-ids.json`, push. Raw content, HFCM list -> branch `wp-daily-prep`.
2. Write `daily/gen/batchNN.py` (helpers in `common.py`), output `daily/batch-NN/` incl. `batch.json`, push (no live effect).
3. Post Current -> Proposed and an approval card.
4. ONLY after approval: push `daily/apply.json` = `{"batch": "daily/batch-NN/batch.json"}`. This publishes. Results and backups -> branch `backup-pages`, `daily/batch-NN/`.
5. Check the live pages, update Action Plan status and Keyword Review column K.
