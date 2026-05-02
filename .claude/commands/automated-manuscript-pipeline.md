# Automated Manuscript Editor Pipeline

Process a manuscript through a complete 11-agent editorial pipeline: 6 parallel analysis agents → synthesis → 3 sequential editing passes → final report.

## Usage

```
/automated-manuscript-pipeline <manuscript-path> [--output-dir <dir>]
```

## What it does

- **Step 1:** Load manuscript (supports .txt, .md, .docx)
- **Step 2:** Run 6 parallel analysis agents (storyline, character, cadence, dialogue, setting, market)
- **Step 3:** Synthesize analyses into master editorial brief
- **Step 4:** 3 sequential editing passes (developmental → line → copy)
- **Step 5:** Generate comprehensive timestamped editorial report

## Prerequisites

Before running, verify:

1. **API Key:** Check that `ANTHROPIC_API_KEY` is set in the environment
   - If not set, tell the user: "Please set your API key: `export ANTHROPIC_API_KEY=sk-ant-...`"
   - If set, proceed silently

2. **Manuscript file:** Verify the file at `$ARGUMENTS` exists
   - Use: `ls -lh "$ARGUMENTS"` to show file size
   - If file not found, stop and ask user for the correct path

3. **Word count:** Check manuscript has sufficient content
   - Use: `wc -w "$ARGUMENTS"`
   - If fewer than 500 words, warn: "This manuscript is very short (X words). Full analysis may be less detailed."

## Execution

Run the pipeline in the background:

```bash
cd /home/user/leotb
ANTHROPIC_API_KEY=$ANTHROPIC_API_KEY python main.py "$ARGUMENTS" 2>&1
```

**Important:** This takes 10-20 minutes for a 40,000-word manuscript. Use `run_in_background: true` in the Bash tool to avoid blocking.

## Output Summary

When complete, summarize the results:

1. **List all generated files** from `outputs/` directory:
   ```bash
   ls -lh /home/user/leotb/outputs/ | tail -20
   ```

2. **Show the editorial brief** (first 800 words):
   ```bash
   head -c 3000 /home/user/leotb/outputs/master_editorial_brief.txt
   ```

3. **Show the final report** (first 1000 words):
   ```bash
   ls -t /home/user/leotb/outputs/editorial_report_* | head -1 | xargs head -c 4000
   ```

4. **Summarize:** Tell the user:
   - Total files generated (6 analyses + synthesis + 3 edits + 1 report = 11 total)
   - File sizes for each generated document
   - Key highlights from the brief and report
   - Link to review full files in `outputs/` directory

## Error Handling

**If pipeline fails:**
- Check the error message from the Bash output
- Common issues:
  - `401 Unauthorized` → API key is invalid or revoked. Tell user to generate a fresh key
  - `FileNotFoundError` → Manuscript file path is incorrect
  - `InsufficientQuotaError` → Anthropic account has no credits. Tell user to add credits at console.anthropic.com/account/billing

**If pipeline times out:**
- Pipeline may still be running in the background. Wait 5 minutes and check `outputs/` for files

## After Completion

Suggest next steps to the user:
- Review the analysis files to understand manuscript strengths and weaknesses
- Examine the three edited versions (developmental, line, copy) to see progressive refinement
- Use the final report as a roadmap for revisions
- Optional: Create a GitHub issue to track manuscript edits
