Inputs: ~/Downloads/dev_logits_bundle (sha256 as in docs/evidence_v31/README.txt, re-checked 2027-01-02),
corpus data/external/ben10_chittagong/corpus_v2_v28.txt, tools/char_lm.py order 6 D 0.75, tools/lm_beam_decode.py (commit 733fff5).
Oracle-of-3 on dev_hyp_int8_beam_char6_a0.5_b0.5.json (evidence_v31): CER_cp top1 0.5001, oracle 0.4949; WER top1 0.8442, oracle 0.8332;
34/34 clips have 3 distinct hyps; best index counts [19,10,5]; median char distance hyp1-hyp2 = 2.
