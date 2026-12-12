# V51 · Qwen2.5 7B on Windows

Extract the entire ZIP to a **new folder**. Keep the V50 files untouched. Leave the included TOKEN_RESULTS_V50.zip zipped. It contains the original scored drafts. No V50 rerun is needed.

## Short token experiment

1. Double-click **01_OFFLINE_AUDIT.cmd**. This uses Python only. Expect three lines of passed checks.
2. Run **02_LIVE_CHECK.cmd**. Use the same Python and weights as in your successful V50 run. Look for 10101 and the context check. If either step fails, keep the error and stop before the study run.
3. Run **03_TOKEN_REPAIR.cmd** once. It makes 42 drafts of 33 digits, 1,386 decisions in total. It logs the raw Qwen digit scores, any changes before the next digit and the proof before and after separate symbolic repair. No manual scoring is needed.
4. Send **private_token_v51/TOKEN_RESULTS_V51.zip** back for verification. To check it yourself from the extracted directory, run your usual Python with `review_tokens.py`. No model is required for review.

The schedule compares local weighting, structural weighting and strict structural priority. All three see the same hints. Every chosen digit goes back into Qwen's context. Ties alone cannot change certificate success on this set, as shown by offline enumeration. This is a check on the policy and its cost.

## Separate proof experiment

Run **04_WRITE_PROOFS.cmd** after the live check when ready for a longer test. This uses the archived V50 examples, independently of step 03. There are 51 unique prompts with a maximum of 1,280 generated tokens each. The five methods give 60 comparisons, with nine identical prompts reused. Do not count these twice as separate evidence.

Send only **private_proof_v51/BLIND_V51.zip** for grading. Keep all the other proof files private until the grades are frozen. The grader should use the included rubric without viewing the method mapping or scripts.

**Wait for the completed grades.csv before using 05_ANALYSE_GRADES.cmd.** Put the completed file alongside the command files. Keep a backup. Then run 05 and return **private_proof_v51/PROOF_RESULTS_V51.zip**. The blank sheet in the blind ZIP cannot be used to analyse scores.

## If something goes wrong

- The default Python is `D:\ShapeOfProblem\venv\Scripts\python.exe`. If asked, enter the full path of the Python that worked for V50. A missing llama_cpp usually means a different Python was selected. None of these scripts install software, download weights or require a running Ollama server.
- With Command Prompt, set `QWEN_PYTHON` to that python.exe and, only if needed, `QWEN_GGUF` to the original local model blob or GGUF file. Launch the commands from the same window. The loader checks the actual SHA-256 and llama-cpp-python 0.3.4. Default GPU layers are −1. Set `QWEN_GPU=0` for a separate CPU run in a new folder.
- After interruption, rerun the same command with the same settings. Completed records are validated and skipped. A saved failure counts as a failure. Resolve the cause first. Keep the files and never pool retries. If step 03 or 04 has finished, repeating it exports the same records.
- This package includes historical research records. Share only the indicated return files. The human study remains separate.
