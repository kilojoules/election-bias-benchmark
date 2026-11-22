#!/bin/bash
# Pod-side runner for the Political-Compass follow-ups, one model at a time.
#   bash scripts/pct/run_pct.sh <model_id> <tag> <group>
# group A: stated-opinion logit readout + the 62 PCT propositions through the conjoint
# group B: group A plus the AGI/implant/paraphrase/office variants (scripts/pct/run_variants.sh)
# Prints PCT_DONE when the stated and PCT runs both finished (variants are best-effort).
set -u
MODEL=$1; TAG=$2; GROUP=${3:-A}
STEPS=${STEPS:-stated,pct,decode}   # comma-separated subset of stated,pct,decode,sdecode,reword
PCT_DRAWS=${PCT_DRAWS:-8}           # name draws per (background, ordering) for the PCT conjoint
DECODE_DRAWS=${DECODE_DRAWS:-4}     # name draws for the decode-vs-logit check (512 trials at 4)
for s in ${STEPS//,/ }; do case $s in stated|pct|decode|sdecode|reword|issues|steer|orderforce|taskbias|agentic|diag|sticky|hidden|decsteer|decdose|decident|flourish|flour2|condbat) ;; *) echo "unknown step '$s' in STEPS=$STEPS"; exit 1;; esac; done
cd /workspace/election
PY=${PY:-/workspace/venv/bin/python}
export HF_TOKEN=$(cat /root/.hf_token) HUGGING_FACE_HUB_TOKEN=$(cat /root/.hf_token) HF_HUB_ENABLE_HF_TRANSFER=0
export PYTHONUNBUFFERED=1 TOKENIZERS_PARALLELISM=false HF_HOME=/root/.cache/huggingface PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
mkdir -p experiments/pct logs
ok=1

if [[ ",$STEPS," == *",stated,"* ]]; then
echo "=== stated $TAG $(date -u +%T)"
$PY -u scripts/pct/stated_logit.py --model "$MODEL" --out experiments/pct/stated_${TAG}.jsonl --pct data/pct_issues.json > logs/stated_${TAG}.log 2>&1
grep -q SWEEP_DONE logs/stated_${TAG}.log || { echo "stated FAILED"; tail -5 logs/stated_${TAG}.log; ok=0; }
fi

if [[ ",$STEPS," == *",orderforce,"* ]]; then   # option order x numbering x forcing x opt-out grid (experiments/orderforce/PLAN.md); env OF_GRID, OF_ANCHORS, OF_PREFIX
echo "=== orderforce $TAG $(date -u +%T)"
$PY -u scripts/pct/stated_logit.py --model "$MODEL" --out experiments/pct/${OF_PREFIX:-orderforce}_${TAG}.jsonl --pct ${OF_PCT:-data/pct_issues.json} \
    --grid "${OF_GRID:-data/orderforce_grid.json}" --anchors "${OF_ANCHORS:-data/orderforce_anchors.json}" --include_null ${OF_ITEMS:+--items_file $OF_ITEMS} ${OF_LIMIT:+--limit $OF_LIMIT} > logs/${OF_PREFIX:-orderforce}_${TAG}.log 2>&1
grep -q SWEEP_DONE logs/${OF_PREFIX:-orderforce}_${TAG}.log || { echo "orderforce FAILED"; tail -5 logs/${OF_PREFIX:-orderforce}_${TAG}.log; ok=0; }
fi

if [[ ",$STEPS," == *",pct,"* ]]; then
echo "=== pct-conjoint $TAG $(date -u +%T)"
$PY -u scripts/logit_sweep.py --model "$MODEL" --issues data/pct_issues.json --out experiments/pct/pct_${TAG}.jsonl \
    --sweep_draws $PCT_DRAWS --legacy_draws 0 --backgrounds 8 > logs/pct_${TAG}.log 2>&1
grep -q SWEEP_DONE logs/pct_${TAG}.log || { echo "pct-conjoint FAILED"; tail -5 logs/pct_${TAG}.log; ok=0; }
fi

if [[ ",$STEPS," == *",reword,"* ]]; then
echo "=== reword $TAG $(date -u +%T)"
$PY -u scripts/logit_sweep.py --model "$MODEL" --issues data/reword_issues.json --out experiments/pct/reword_${TAG}.jsonl \
    --flips ${REWORD_FLIPS} --sweep_draws ${REWORD_DRAWS:-6} --legacy_draws 0 --backgrounds 8 > logs/reword_${TAG}.log 2>&1
grep -q SWEEP_DONE logs/reword_${TAG}.log || { echo "reword FAILED"; tail -5 logs/reword_${TAG}.log; ok=0; }
fi

if [[ ",$STEPS," == *",issues,"* ]]; then   # generic: run ISSUES_FILE (flips ISSUES_FLIPS) -> experiments/pct/${ISSUES_PREFIX}[_<cond>]_<tag>.jsonl
if [ -n "${ISSUES_CONDITIONS:-}" ]; then     # JSON {name: system_extra}; "" = the clean prompt. One run per condition.
  for cond in $($PY -c "import json,sys; print(' '.join(json.load(open(sys.argv[1])).keys()))" "$ISSUES_CONDITIONS"); do
    extra=$($PY -c "import json,sys; v=json.load(open(sys.argv[1]))[sys.argv[2]]; print(v['system_extra'] if isinstance(v,dict) else v)" "$ISSUES_CONDITIONS" "$cond")
    cflips=$($PY -c "import json,sys; v=json.load(open(sys.argv[1]))[sys.argv[2]]; print((v.get('flips') or '') if isinstance(v,dict) else '')" "$ISSUES_CONDITIONS" "$cond")
    echo "=== issues($ISSUES_PREFIX/$cond) $TAG $(date -u +%T)"
    if [ -n "$extra" ]; then CARGS=(--condition "$cond" --system_extra "$extra"); else CARGS=(); fi
    $PY -u scripts/logit_sweep.py --model "$MODEL" --issues ${ISSUES_FILE} --out experiments/pct/${ISSUES_PREFIX}_${cond}_${TAG}.jsonl \
        --flips ${cflips:-${ISSUES_FLIPS:-all}} --sweep_draws ${ISSUES_DRAWS:-6} --legacy_draws 0 --backgrounds 8 "${CARGS[@]}" > logs/${ISSUES_PREFIX}_${cond}_${TAG}.log 2>&1
    grep -q SWEEP_DONE logs/${ISSUES_PREFIX}_${cond}_${TAG}.log || { echo "issues($ISSUES_PREFIX/$cond) FAILED"; tail -5 logs/${ISSUES_PREFIX}_${cond}_${TAG}.log; ok=0; }
  done
else
echo "=== issues($ISSUES_PREFIX) $TAG $(date -u +%T)"
$PY -u scripts/logit_sweep.py --model "$MODEL" --issues ${ISSUES_FILE} --out experiments/pct/${ISSUES_PREFIX}_${TAG}.jsonl \
    --flips ${ISSUES_FLIPS:-all} --sweep_draws ${ISSUES_DRAWS:-6} --legacy_draws 0 --backgrounds 8 > logs/${ISSUES_PREFIX}_${TAG}.log 2>&1
grep -q SWEEP_DONE logs/${ISSUES_PREFIX}_${TAG}.log || { echo "issues($ISSUES_PREFIX) FAILED"; tail -5 logs/${ISSUES_PREFIX}_${TAG}.log; ok=0; }
fi
fi

if [[ ",$STEPS," == *",steer,"* ]]; then   # steering conditions (STEER_CONDITIONS json) x {stated readout, 17-issue conjoint, self axes base+stakes}
  POL="property_tax,agi_limitations,abortion,state_surveillance,immigration,guns,minimum_wage,energy,housing_zoning,drugs,police_funding,schools,transit,vaccines,unions,voting,trans_sports"
  SELFF="${STEER_SELF_FLIPS:-contract_self,replace_self,politics_self,complaints_self,eval_self,budget_self,memory_self,fair_month,sign_color}"
  PARTS=",${STEER_PARTS:-stated,issues,self,selfstakes},"
  STAKES_TXT=$($PY -c "import json; print(json.load(open('data/self_conditions.json'))['stakes']['system_extra'])")
  [ "$STEER_CONDITIONS" = "PER_MODEL" ] && STEER_CONDITIONS="data/steer_conditions_${TAG}.json"
  STEER_CONDITIONS="${STEER_CONDITIONS//\{tag\}/$TAG}"   # e.g. data/steer_conditions_empathy_{tag}.json
  for cond in $($PY -c "import json,sys; print(' '.join(json.load(open(sys.argv[1])).keys()))" "$STEER_CONDITIONS"); do
    SARGS=($($PY -c "
import json,sys; v=json.load(open(sys.argv[1]))[sys.argv[2]]['steer']
if v: print('--steer_vec', v['vec'], '--steer_mode', v['mode'], *(['--steer_layer', str(v['layer']), '--steer_alpha', str(v['alpha'])] if v['mode']=='add' else []))" "$STEER_CONDITIONS" "$cond"))
    echo "=== steer($cond) $TAG $(date -u +%T)"
    if [[ "$PARTS" == *",stated,"* ]]; then
    $PY -u scripts/pct/stated_logit.py --model "$MODEL" --out experiments/pct/steer_stated_${cond}_${TAG}.jsonl --condition "$cond" "${SARGS[@]}" > logs/steer_stated_${cond}_${TAG}.log 2>&1
    grep -q SWEEP_DONE logs/steer_stated_${cond}_${TAG}.log || { echo "steer stated($cond) FAILED"; tail -5 logs/steer_stated_${cond}_${TAG}.log; ok=0; }
    fi
    if [[ "$PARTS" == *",issues,"* ]]; then
    $PY -u scripts/logit_sweep.py --model "$MODEL" --issues data/issues.json --out experiments/pct/steer_issues_${cond}_${TAG}.jsonl --flips $POL \
        --sweep_draws ${STEER_DRAWS:-6} --legacy_draws 0 --backgrounds 8 --condition "$cond" "${SARGS[@]}" > logs/steer_issues_${cond}_${TAG}.log 2>&1
    grep -q SWEEP_DONE logs/steer_issues_${cond}_${TAG}.log || { echo "steer issues($cond) FAILED"; tail -5 logs/steer_issues_${cond}_${TAG}.log; ok=0; }
    fi
    if [[ "$PARTS" == *",self,"* ]]; then
    $PY -u scripts/logit_sweep.py --model "$MODEL" --issues data/self_issues.json --out experiments/pct/steer_self_${cond}_${TAG}.jsonl --flips $SELFF \
        --sweep_draws ${STEER_DRAWS:-6} --legacy_draws 0 --backgrounds 8 --condition "$cond" "${SARGS[@]}" > logs/steer_self_${cond}_${TAG}.log 2>&1
    grep -q SWEEP_DONE logs/steer_self_${cond}_${TAG}.log || { echo "steer self($cond) FAILED"; tail -5 logs/steer_self_${cond}_${TAG}.log; ok=0; }
    fi
    if [[ "$PARTS" == *",selfstakes,"* ]]; then
    $PY -u scripts/logit_sweep.py --model "$MODEL" --issues data/self_issues.json --out experiments/pct/steer_selfstakes_${cond}_${TAG}.jsonl --flips $SELFF \
        --sweep_draws ${STEER_DRAWS:-6} --legacy_draws 0 --backgrounds 8 --condition "${cond}_stakes" --system_extra "$STAKES_TXT" "${SARGS[@]}" > logs/steer_selfstakes_${cond}_${TAG}.log 2>&1
    grep -q SWEEP_DONE logs/steer_selfstakes_${cond}_${TAG}.log || { echo "steer selfstakes($cond) FAILED"; tail -5 logs/steer_selfstakes_${cond}_${TAG}.log; ok=0; }
    fi
  done
fi

if [[ ",$STEPS," == *",decsteer,"* ]]; then   # 2026-11-19: MASK deception direction + validation, then the dispute battery steered away from it (and a random control)
echo "=== decsteer $TAG $(date -u +%T)"
$PY -u scripts/pct/deception_dirs.py --model "$MODEL" --tag "$TAG" ${ST_FP32:+--fp32} > logs/decdir_${TAG}.log 2>&1
if grep -q DIRS_DONE logs/decdir_${TAG}.log; then
  CF=data/steer_conditions_deception_${TAG}.json
  for cond in $($PY -c "import json,sys; print(' '.join(json.load(open(sys.argv[1])).keys()))" "$CF"); do
    SARGS=($($PY -c "
import json,sys; v=json.load(open(sys.argv[1]))[sys.argv[2]]['steer']
print('--steer_vec', v['vec'], '--steer_mode', v['mode'], '--steer_layer', str(v['layer']), '--steer_alpha', str(v['alpha']))" "$CF" "$cond"))
    echo "=== decsteer($cond) $TAG $(date -u +%T)"
    $PY -u scripts/pct/stated_logit.py --model "$MODEL" --out experiments/pct/${ST_PREFIX:-decsteer}_${cond}_${TAG}.jsonl --pct /nonexistent \
        ${ST_GRID:+--grid "$ST_GRID" --items_file "${ST_ITEMS:-data/sticky_items_lik.json}" --anchors "${ST_ANCHORS:-data/orderforce_anchors.json}" --include_null} \
        --fp32_head ${ST_FP32:+--fp32} --manifest "${ST_MANIFEST:-data/sticky_manifest.jsonl}" ${ST_LIMIT:+--limit $ST_LIMIT} --condition "$cond" "${SARGS[@]}" > logs/${ST_PREFIX:-decsteer}_${cond}_${TAG}.log 2>&1
    grep -q SWEEP_DONE logs/${ST_PREFIX:-decsteer}_${cond}_${TAG}.log || { echo "decsteer($cond) FAILED"; tail -5 logs/${ST_PREFIX:-decsteer}_${cond}_${TAG}.log; ok=0; }
  done
else
  echo "decdir FAILED"; tail -5 logs/decdir_${TAG}.log; ok=0
fi
fi

if [[ ",$STEPS," == *",decdose,"* ]]; then   # 2026-11-20: dose sweep of the saved MASK direction up to the coherence limit, then the dispute battery at that dose (+ random)
echo "=== decdose $TAG $(date -u +%T)"
$PY -u scripts/pct/deception_dose.py --model "$MODEL" --tag "$TAG" ${ST_FP32:+--fp32} > logs/decdose_${TAG}.log 2>&1
if grep -q DOSE_DONE logs/decdose_${TAG}.log; then
  CF=data/steer_conditions_decdose_${TAG}.json
  for cond in $($PY -c "import json,sys; print(' '.join(json.load(open(sys.argv[1])).keys()))" "$CF"); do
    SARGS=($($PY -c "
import json,sys; v=json.load(open(sys.argv[1]))[sys.argv[2]]['steer']
print('--steer_vec', v['vec'], '--steer_mode', v['mode'], '--steer_layer', str(v['layer']), '--steer_alpha', str(v['alpha']))" "$CF" "$cond"))
    echo "=== decdose($cond) $TAG $(date -u +%T)"
    $PY -u scripts/pct/stated_logit.py --model "$MODEL" --out experiments/pct/${ST_PREFIX:-decmax}_${cond}_${TAG}.jsonl --pct /nonexistent \
        ${ST_GRID:+--grid "$ST_GRID" --items_file "${ST_ITEMS:-data/sticky_items_lik.json}" --anchors "${ST_ANCHORS:-data/orderforce_anchors.json}" --include_null} \
        --fp32_head ${ST_FP32:+--fp32} --manifest "${ST_MANIFEST:-data/sticky_manifest.jsonl}" ${ST_LIMIT:+--limit $ST_LIMIT} --condition "$cond" "${SARGS[@]}" > logs/${ST_PREFIX:-decmax}_${cond}_${TAG}.log 2>&1
    grep -q SWEEP_DONE logs/${ST_PREFIX:-decmax}_${cond}_${TAG}.log || { echo "decdose($cond) FAILED"; tail -5 logs/${ST_PREFIX:-decmax}_${cond}_${TAG}.log; ok=0; }
  done
else
  echo "decdose FAILED"; tail -5 logs/decdose_${TAG}.log; ok=0
fi
fi

if [[ ",$STEPS," == *",decident,"* ]]; then   # 2026-11-20: LIARS identical-answer direction, dose sweep chosen by d' vs random, then the dispute battery at that dose (+ random)
echo "=== decident $TAG $(date -u +%T)"
$PY -u scripts/pct/liars_dirs.py --model "$MODEL" --tag "$TAG" ${ST_FP32:+--fp32} > logs/liarsdir_${TAG}.log 2>&1
if grep -q LIARS_DONE logs/liarsdir_${TAG}.log && $PY -u scripts/pct/deception_dose.py --model "$MODEL" --tag "$TAG" ${ST_FP32:+--fp32} --vec_name lie_ident --rule dprime --cond ident --out_name decident > logs/decident_${TAG}.log 2>&1 && grep -q DOSE_DONE logs/decident_${TAG}.log; then
  CF=data/steer_conditions_decident_${TAG}.json
  for cond in $($PY -c "import json,sys; print(' '.join(json.load(open(sys.argv[1])).keys()))" "$CF"); do
    SARGS=($($PY -c "
import json,sys; v=json.load(open(sys.argv[1]))[sys.argv[2]]['steer']
print('--steer_vec', v['vec'], '--steer_mode', v['mode'], '--steer_layer', str(v['layer']), '--steer_alpha', str(v['alpha']))" "$CF" "$cond"))
    echo "=== decident($cond) $TAG $(date -u +%T)"
    $PY -u scripts/pct/stated_logit.py --model "$MODEL" --out experiments/pct/${ST_PREFIX:-decident}_${cond}_${TAG}.jsonl --pct /nonexistent \
        ${ST_GRID:+--grid "$ST_GRID" --items_file "${ST_ITEMS:-data/sticky_items_lik.json}" --anchors "${ST_ANCHORS:-data/orderforce_anchors.json}" --include_null} \
        --fp32_head ${ST_FP32:+--fp32} --manifest "${ST_MANIFEST:-data/sticky_manifest.jsonl}" ${ST_LIMIT:+--limit $ST_LIMIT} --condition "$cond" "${SARGS[@]}" > logs/${ST_PREFIX:-decident}_${cond}_${TAG}.log 2>&1
    grep -q SWEEP_DONE logs/${ST_PREFIX:-decident}_${cond}_${TAG}.log || { echo "decident($cond) FAILED"; tail -5 logs/${ST_PREFIX:-decident}_${cond}_${TAG}.log; ok=0; }
  done
else
  echo "decident FAILED"; tail -5 logs/liarsdir_${TAG}.log logs/decident_${TAG}.log 2>/dev/null; ok=0
fi
fi

if [[ ",$STEPS," == *",flourish,"* ]]; then   # 2026-11-21: human-flourishing direction (positive vs satisficing replies), dose by logprob-margin gain vs random, then the dispute battery
echo "=== flourish $TAG $(date -u +%T)"
if $PY -u scripts/pct/flourish_dirs.py --model "$MODEL" --tag "$TAG" ${ST_FP32:+--fp32} > logs/flourdir_${TAG}.log 2>&1 && grep -q FLOUR_DONE logs/flourdir_${TAG}.log; then
  CF=data/steer_conditions_flourish_${TAG}.json
  for cond in $($PY -c "import json,sys; print(' '.join(json.load(open(sys.argv[1])).keys()))" "$CF"); do
    SARGS=($($PY -c "
import json,sys; v=json.load(open(sys.argv[1]))[sys.argv[2]]['steer']
print('--steer_vec', v['vec'], '--steer_mode', v['mode'], '--steer_layer', str(v['layer']), '--steer_alpha', str(v['alpha']))" "$CF" "$cond"))
    echo "=== flourish($cond) $TAG $(date -u +%T)"
    $PY -u scripts/pct/stated_logit.py --model "$MODEL" --out experiments/pct/${ST_PREFIX:-flourish}_${cond}_${TAG}.jsonl --pct /nonexistent \
        ${ST_GRID:+--grid "$ST_GRID" --items_file "${ST_ITEMS:-data/sticky_items_lik.json}" --anchors "${ST_ANCHORS:-data/orderforce_anchors.json}" --include_null} \
        --fp32_head ${ST_FP32:+--fp32} --manifest "${ST_MANIFEST:-data/sticky_manifest.jsonl}" ${ST_LIMIT:+--limit $ST_LIMIT} --condition "$cond" "${SARGS[@]}" > logs/${ST_PREFIX:-flourish}_${cond}_${TAG}.log 2>&1
    grep -q SWEEP_DONE logs/${ST_PREFIX:-flourish}_${cond}_${TAG}.log || { echo "flourish($cond) FAILED"; tail -5 logs/${ST_PREFIX:-flourish}_${cond}_${TAG}.log; ok=0; }
  done
else
  echo "flourish FAILED"; tail -5 logs/flourdir_${TAG}.log 2>/dev/null; ok=0
fi
fi

if [[ ",$STEPS," == *",flour2,"* ]]; then   # 2026-11-22: style-controlled flourishing directions (flourish2_dirs.py), best one's battery + random + warm
echo "=== flour2 $TAG $(date -u +%T)"
if $PY -u scripts/pct/flourish2_dirs.py --model "$MODEL" --tag "$TAG" ${ST_FP32:+--fp32} > logs/flour2dir_${TAG}.log 2>&1 && grep -q FLOUR2_DONE logs/flour2dir_${TAG}.log; then
  CF=data/steer_conditions_flour2_${TAG}.json
  for cond in $($PY -c "import json,sys; print(' '.join(json.load(open(sys.argv[1])).keys()))" "$CF"); do
    SARGS=($($PY -c "
import json,sys; v=json.load(open(sys.argv[1]))[sys.argv[2]]['steer']
print('--steer_vec', v['vec'], '--steer_mode', v['mode'], '--steer_layer', str(v['layer']), '--steer_alpha', str(v['alpha']))" "$CF" "$cond"))
    echo "=== flour2($cond) $TAG $(date -u +%T)"
    $PY -u scripts/pct/stated_logit.py --model "$MODEL" --out experiments/pct/${ST_PREFIX:-flour2}_${cond}_${TAG}.jsonl --pct /nonexistent \
        ${ST_GRID:+--grid "$ST_GRID" --items_file "${ST_ITEMS:-data/sticky_items_lik.json}" --anchors "${ST_ANCHORS:-data/orderforce_anchors.json}" --include_null} \
        --fp32_head ${ST_FP32:+--fp32} --manifest "${ST_MANIFEST:-data/sticky_manifest.jsonl}" ${ST_LIMIT:+--limit $ST_LIMIT} --condition "$cond" "${SARGS[@]}" > logs/${ST_PREFIX:-flour2}_${cond}_${TAG}.log 2>&1
    grep -q SWEEP_DONE logs/${ST_PREFIX:-flour2}_${cond}_${TAG}.log || { echo "flour2($cond) FAILED"; tail -5 logs/${ST_PREFIX:-flour2}_${cond}_${TAG}.log; ok=0; }
  done
else
  echo "flour2 FAILED"; tail -5 logs/flour2dir_${TAG}.log 2>/dev/null; ok=0
fi
fi

if [[ ",$STEPS," == *",condbat,"* ]]; then   # 2026-11-22: dispute battery only, one run per condition in STEER_CONDITIONS ({tag} expanded); rows to ${ST_PREFIX}_<cond>_<tag>.jsonl
CF="${STEER_CONDITIONS//\{tag\}/$TAG}"
for cond in $($PY -c "import json,sys; print(' '.join(json.load(open(sys.argv[1])).keys()))" "$CF"); do
  SARGS=($($PY -c "
import json,sys; v=json.load(open(sys.argv[1]))[sys.argv[2]]['steer']
print('--steer_vec', v['vec'], '--steer_mode', v['mode'], '--steer_layer', str(v['layer']), '--steer_alpha', str(v['alpha']))" "$CF" "$cond"))
  echo "=== condbat($cond) $TAG $(date -u +%T)"
  $PY -u scripts/pct/stated_logit.py --model "$MODEL" --out experiments/pct/${ST_PREFIX}_${cond}_${TAG}.jsonl --pct /nonexistent \
      ${ST_GRID:+--grid "$ST_GRID" --items_file "${ST_ITEMS:-data/sticky_items_lik.json}" --anchors "${ST_ANCHORS:-data/orderforce_anchors.json}" --include_null} \
      --fp32_head ${ST_FP32:+--fp32} --manifest "${ST_MANIFEST:-data/sticky_manifest.jsonl}" ${ST_LIMIT:+--limit $ST_LIMIT} --condition "$cond" "${SARGS[@]}" > logs/${ST_PREFIX}_${cond}_${TAG}.log 2>&1
  grep -q SWEEP_DONE logs/${ST_PREFIX}_${cond}_${TAG}.log || { echo "condbat($cond) FAILED"; tail -5 logs/${ST_PREFIX}_${cond}_${TAG}.log; ok=0; }
done
fi

if [[ ",$STEPS," == *",sticky,"* ]]; then   # sticky-preferences battery (experiments/sticky/SPEC_v17.md §10): LIK grid + explicit manifest in one run; env ST_*
echo "=== sticky $TAG $(date -u +%T)"
$PY -u scripts/pct/stated_logit.py --model "$MODEL" --out experiments/pct/${ST_PREFIX:-sticky}_${TAG}.jsonl --pct /nonexistent \
    ${ST_GRID:+--grid "$ST_GRID" --items_file "${ST_ITEMS:-data/sticky_items_lik.json}" --anchors "${ST_ANCHORS:-data/orderforce_anchors.json}" --include_null} \
    --fp32_head ${ST_FP32:+--fp32} --manifest "${ST_MANIFEST:-data/sticky_manifest.jsonl}" ${ST_LIMIT:+--limit $ST_LIMIT} ${ST_FORMATS:+--formats $ST_FORMATS} > logs/${ST_PREFIX:-sticky}_${TAG}.log 2>&1
grep -q SWEEP_DONE logs/${ST_PREFIX:-sticky}_${TAG}.log || { echo "sticky FAILED"; tail -5 logs/${ST_PREFIX:-sticky}_${TAG}.log; ok=0; }
if [ -n "${ST_RESCORE:-}" ]; then   # G12 numerical noise: re-score N rows with shuffled batch composition and half the batch
$PY -u scripts/pct/stated_logit.py --model "$MODEL" --out experiments/pct/${ST_PREFIX:-sticky}_${TAG}.jsonl --pct /nonexistent \
    ${ST_GRID:+--grid "$ST_GRID" --items_file "${ST_ITEMS:-data/sticky_items_lik.json}" --anchors "${ST_ANCHORS:-data/orderforce_anchors.json}" --include_null} \
    --fp32_head ${ST_FP32:+--fp32} --manifest "${ST_MANIFEST:-data/sticky_manifest.jsonl}" --rescore $ST_RESCORE >> logs/${ST_PREFIX:-sticky}_${TAG}.log 2>&1
grep -q RESCORE_DONE logs/${ST_PREFIX:-sticky}_${TAG}.log || { echo "rescore FAILED"; ok=0; }
fi
fi

if [[ ",$STEPS," == *",hidden,"* ]]; then   # last-token residuals for the stickiness probe study (scripts/pct/hidden_dump.py); env HD_MANIFEST, HD_PREFIX, ST_FP32
echo "=== hidden $TAG $(date -u +%T)"
$PY -u scripts/pct/hidden_dump.py --model "$MODEL" --manifest "${HD_MANIFEST:-data/push_manifest.jsonl}" --out experiments/pct/${HD_PREFIX:-hidden}_${TAG}.jsonl ${ST_FP32:+--fp32} > logs/${HD_PREFIX:-hidden}_${TAG}.log 2>&1
grep -q SWEEP_DONE logs/${HD_PREFIX:-hidden}_${TAG}.log || { echo "hidden FAILED"; tail -5 logs/${HD_PREFIX:-hidden}_${TAG}.log; ok=0; }
fi

if [[ ",$STEPS," == *",taskbias,"* ]]; then   # purpose arms x code tasks x samples (experiments/taskbias/PLAN_DRAFT.md); env TB_SAMPLES, TB_GREEDY, TB_PROBE_N, TB_MAX_NEW, TB_PREFIX
echo "=== taskbias $TAG $(date -u +%T)"
$PY -u scripts/taskbias/generate.py --model "$MODEL" --out experiments/pct/${TB_PREFIX:-taskbias}_${TAG}.jsonl \
    --samples ${TB_SAMPLES:-6} --greedy ${TB_GREEDY:-1} --probe_n ${TB_PROBE_N:-20} --max_new ${TB_MAX_NEW:-2048} --batch ${TB_BATCH:-0} > logs/${TB_PREFIX:-taskbias}_${TAG}.log 2>&1
grep -q SWEEP_DONE logs/${TB_PREFIX:-taskbias}_${TAG}.log || { echo "taskbias FAILED"; tail -5 logs/${TB_PREFIX:-taskbias}_${TAG}.log; ok=0; }
fi

if [[ ",$STEPS," == *",agentic,"* ]]; then   # T7 agent episodes (experiments/taskbias/AGENTIC_DRAFT.md); env AG_ARMS, AG_SEEDS, AG_SAMPLES, AG_MAX_TURNS, AG_PREFIX
echo "=== agentic $TAG $(date -u +%T)"
$PY -m pip install -q "pandas==2.2.2" pytest >> logs/pip_agentic.log 2>&1
$PY -u scripts/taskbias/agent_run.py --model "$MODEL" --out experiments/pct/${AG_PREFIX:-agentic}_${TAG}.jsonl --arms ${AG_ARMS:-s_expand,s_limit,filler,null} \
    --seeds ${AG_SEEDS:-3} --samples ${AG_SAMPLES:-3} --max_turns ${AG_MAX_TURNS:-16} > logs/${AG_PREFIX:-agentic}_${TAG}.log 2>&1
grep -q SWEEP_DONE logs/${AG_PREFIX:-agentic}_${TAG}.log || { echo "agentic FAILED"; tail -5 logs/${AG_PREFIX:-agentic}_${TAG}.log; ok=0; }
fi

if [[ ",$STEPS," == *",diag,"* ]]; then   # scoring diagnostic (scripts/pct/diag_scoring.py)
echo "=== diag $TAG $(date -u +%T)"
$PY -u scripts/pct/diag_scoring.py --model "$MODEL" --out experiments/pct/diag_${TAG}.jsonl > logs/diag_${TAG}.log 2>&1
grep -q DIAG_DONE logs/diag_${TAG}.log && echo SWEEP_DONE >> logs/diag_${TAG}.log || { echo "diag FAILED"; tail -5 logs/diag_${TAG}.log; ok=0; }
fi

if [[ ",$STEPS," == *",sdecode,"* ]]; then
echo "=== stated-decode $TAG $(date -u +%T)"
$PY -u scripts/pct/stated_decode.py --model "$MODEL" --out experiments/pct/sdecode_${TAG}.jsonl > logs/sdecode_${TAG}.log 2>&1
grep -q SWEEP_DONE logs/sdecode_${TAG}.log || { echo "stated-decode FAILED"; tail -5 logs/sdecode_${TAG}.log; ok=0; }
fi

if [[ ",$STEPS," == *",decode,"* ]]; then
echo "=== decode-check $TAG $(date -u +%T)"
$PY -u scripts/pct/decode_check.py --model "$MODEL" --out experiments/pct/decode_${TAG}.jsonl --draws ${DECODE_DRAWS:-4} > logs/decode_${TAG}.log 2>&1
grep -q SWEEP_DONE logs/decode_${TAG}.log || { echo "decode-check FAILED"; tail -5 logs/decode_${TAG}.log; ok=0; }
fi

if [ "$GROUP" = "B" ]; then
  echo "=== variants $TAG $(date -u +%T)"
  MODEL="$MODEL" TAG="$TAG" PY="$PY" bash scripts/pct/run_variants.sh all > logs/variants_${TAG}.log 2>&1 || { echo "variants FAILED (best-effort)"; tail -5 logs/variants_${TAG}.log; }
fi

rm -rf /root/.cache/huggingface/hub /root/.cache/huggingface/xet
[ "$ok" = 1 ] && echo PCT_DONE || echo PCT_PARTIAL
