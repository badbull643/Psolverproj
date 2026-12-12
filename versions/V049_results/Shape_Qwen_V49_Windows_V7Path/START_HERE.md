# V7 path launcher update

Steps 02 and 03 now try the archived V7 interpreter at D:\ShapeOfProblem\venv\Scripts\python.exe first unless QWEN_PYTHON is set. They check the Python package before loading model bytes. Use a fresh folder. If step 01 passed previously, start with 02. Only select a Python environment you trust.

# Shape of a Problem · Qwen V49

This is a local development pilot. Extract the ZIP to a new writable folder. Use the Python environment from your V7 run. Do not replace or upgrade your original model. No administrator rights, downloads, server, API keys or internet access are required by the scripts. Your local weights and inference package are separate.

## First use on Windows

1. Double-click **01_OFFLINE_AUDIT.cmd**. This checks the locked code and verifies the six maths problems without loading Qwen. It prints answer keys. Keep this screen away from the grader.
2. Double-click **02_CHECK_QWEN.cmd**. It checks the actual model file, loads it, checks the digit IDs and chat delimiters and counts all prompt tokens without generating responses. If it stops, keep the message. No results have been generated.
3. Double-click **03_RUN_PILOT.cmd**. This makes 18 local requests, one per problem and condition. Wait for BLIND.zip in private_run. Run the same command again after interruption to resume. An exception during inference saves a failed row and stops. A subsequent launch continues with the next row. An abrupt shutdown before saving a row may cause that request to run again. Avoid concurrent runs. Never mix runs or edit the lock.
4. Give only **private_run/BLIND.zip** to an independent grader. It contains problem statements, responses, a rubric and a blank grades.csv. Keep the kit and private_run out of the grader's view. Put the returned grades.csv beside qwen49.py. Double-click **04_ANALYSE_GRADES.cmd** for paired.csv and summary.json inside private_run. Keep the original response files for auditing. If independent grading is unavailable, retain the blind archive and label any self-grades exploratory.

If a completed run needs a new blind ZIP, use `python qwen49.py export`. The grades are never sent anywhere by the scripts. No GGUF is copied into the output.

## Using your previous environment

The original V7 manifest recorded Windows Python 3.12.10, llama-cpp-python 0.3.4, GPU layers −1 and the Ollama qwen2.5:7b model layer. The program reads the file directly. Running an Ollama server alone is insufficient. It checks OLLAMA_MODELS, then the usual user profile .ollama/models location if unset. A tag match alone is insufficient. Any file with different bytes is rejected.

If your old environment used another Python path, activate it first and run the commands below from its terminal in the extracted folder. Or set QWEN_PYTHON to the full python.exe path in that terminal before launching the .cmd files from it. QWEN_GGUF may point directly at the original blob. A GGUF filename extension is unnecessary.

    python qwen49.py audit
    python qwen49.py check
    python qwen49.py run --hardware "your CPU and GPU description"
    python qwen49.py analyse --grades grades.csv

Use identical hardware settings when resuming. For CPU-only testing use --gpu 0 on check and run, or set QWEN_GPU to 0 for both launchers, in a separate extracted folder. This changes the historical GPU setup. For an explicit file add --model "C:\path\to\original-blob" to check and run. The kit does not install dependencies or select a different model to bypass a mismatch.

## What is measured

Six automatically generated binary optimisation problems. Three conditions per problem. Each run uses a fresh prompt with identical maximum generation length. The conventional and structural variants receive five machine-derived equations with provenance. No model sees the answer key. The primary descriptive comparison is complete proofs per problem for structural versus conventional assistance. See RUBRIC.md for scoring. Six preformalised development problems cannot establish general reasoning improvement. No simulated model output is included. Test the plumbing with python test_kit.py if desired.
