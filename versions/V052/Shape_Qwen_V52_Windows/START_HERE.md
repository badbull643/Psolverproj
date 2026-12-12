# V52 · Qwen chooses measurements

Extract the whole ZIP into a **new folder**. Keep the V51 folder untouched. Use the same Python environment and exact Qwen2.5 7B model that worked for V51. This package downloads nothing. There is no Ollama server call or new installation.

## Run on Windows

1. Run **01_OFFLINE_AUDIT.cmd**. The arithmetic and runner checks use Python alone.
2. Run **02_LIVE_CHECK.cmd**. Expect verified digit IDs, contexts, replay and reset. If a check fails, keep the message and stop before the study.
3. Run **03_DISCOVER.cmd**. This performs 48 short attempts on 24 records, with up to 12 controlled digits per attempt. Send **private_v52/DISCOVERY_RESULTS_V52.zip** back for analysis.
4. **04_OPTIONAL_STRESS.cmd** adds a separate eight-attempt experiment on four distinct development tables where a conventional greedy solver missed the optimum. It is useful for detecting possible gains where the main conventional baseline has no headroom. Send **private_stress_v52/STRESS_RESULTS_V52.zip** separately. The launcher renames this file at the end.

Both runs score automatically. No grade sheet or step 05 is required. The optional stress cases were chosen after seeing conventional results. Keep them separate.

The launcher checks the previous Python at D:\ShapeOfProblem\venv\Scripts\python.exe and then a sibling .venv. If asked, enter the full path to the original working python.exe. A missing llama_cpp usually means the wrong interpreter. You can set QWEN_PYTHON and QWEN_GGUF in Command Prompt before starting the commands in that window. The backend must be llama-cpp-python 0.3.4. GPU defaults to −1. For a separate CPU run set QWEN_GPU=0 in a fresh folder. Never pool repeated attempts.

If interrupted, rerun the same command with unchanged settings. Saved attempts are checked and skipped. An error during a study attempt is recorded as a failure. Resolve its cause before continuing. A completed run can be re-exported without repeating inference. Keep the private run folders intact.

## What is the question?

The sender knows four bits x0, x1, x2, x3. The receiver must give any allowed answer for that state. Construct a small fixed list of yes/no observations so that every group getting the same observations has a common answer. A list of possible answers is shown for each of the 16 states. There is no supplied solution.

Each measurement is generated as three single digit tokens i, j, k. Repeating the index with k=0 selects a raw bit. For i less than j the operators 0 through 4 are XOR, AND, OR, first AND NOT second, second AND NOT first. Both modes enforce the syntax and prohibit repeats. The obligation controller also requires the proposed signal to distinguish members of one unresolved conflict. It never sees the correct length or winning expressions during token selection. Generation ends on sufficiency or after four measurements. A separate program computes the optimal length and checks the decoder.

## Try your own table without Qwen

With Python 3.12 in this folder run the following commands.

```
python qwen52.py solve --input example.json
python qwen52.py solve --input example.json --kind deep
python derive.py example.json
```

A table is a JSON list of 16 integers in order 0000 through 1111. Encode sets by adding 1 for label 0, 2 for label 1, 4 for label 2 and 8 for label 3. Thus 5 allows labels 0 and 2. Empty entries are unsupported. Copy the example to a new name before editing. The default solver tests all 34 basic signals. The deep option tests up to two measurements using a larger grammar. The exploratory derive command constructs a one-bit truth table on at most three coordinates, or reports null. Table entries follow binary order on the returned inputs. Decoder positions give the labels for zero and one.

To verify returned files offline use `python qwen52.py review` or `python stress.py review` from the same directory. An optional --input path points at another copy of the ZIP. Review writes a CSV next to it. Optimality and validity are distinct. With the first lost measurement recorded, no completion could still match the minimum given the measurements already committed.
