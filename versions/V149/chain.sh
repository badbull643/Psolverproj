cd /home/claude/v105dev
python3 check_equiv.py > equiv_codegen.log 2>&1
python3 dev_run.py encodings_T /home/claude/v104work/dev runs/T_r2 --budget 90 > runs_T_r2.log 2>&1
