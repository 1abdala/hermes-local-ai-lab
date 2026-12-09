# Manual check of summaries and replies

The automatic rubric (`benchmark/scoring.py`) checks whether key facts are *present*. It cannot
tell when the model states something *false*. So every summary and reply below was also read
against its input, and marked "usable as is" only if it contains no false statement and does
what was asked. Full answers are in [`examples.md`](examples.md).

## Summaries (5 each)

| Case | Local qwen2.5:1.5b | Cloud claude-opus-5-5 |
|---|---|---|
| S1 Library hours | ✗ says hours "extended to 24 hours" (really 8 AM-2 AM); typo "10:0 PM" | ✓ |
| S2 Scholarship | ✓ correct, but 68 words (limit 60) | ✓ |
| S3 Lecture cancelled | ✗ "attendance will be taken for the *cancelled* lecture" (it is for the replacement) | ✓ |
| S4 Exam venue | ✓ | ✓ |
| S5 Training briefing | ✓ | ✓ |
| **Usable as is** | **3/5** | **5/5** |

Rubric scores for S1 and S3 were 0.88 and 1.00: the facts were present, but S1 and S3 also
contain a false statement. This is the main limit of keyword rubrics.

## Replies (5 each)

| Case | Local qwen2.5:1.5b | Cloud claude-opus-5-5 |
|---|---|---|
| R1 Confirm lecture | ✓ (asks them to record it, instead of asking whether it will be) | ✓ |
| R2 Interview slot | ✗ "I am excited to join Kestrel Analytics": sounds like accepting a job, not an interview | ✓ |
| R3 Group mate | ✓ but not signed | ✓ |
| R4 Library fine | ✓ | ✓ |
| R5 Placement status | ✗ addressed to "Hi Alex" (the sender is the coordinator) and talks about the coordinator in the third person | ✓ |
| **Usable as is** | **3/5** | **5/5** |

## Structured tasks (scored automatically, exact)

- **Deadlines, local:** E2 failed both relative dates ("this Friday" → 15 Dec instead of
  11 Dec; "two weeks from today" → 22 Dec instead of 23 Dec). E5 also listed the internship
  *start* date as a deadline. JSON was valid in 5/5 (wrapped in a Markdown code fence, which the
  parser accepts).
- **Urgency, local:** labelled **all five emails "high"**, including a club newsletter
  (reason given: "the newsletter is missing important information about the upcoming event").
  Its 2/5 correct answers are the two emails that really were high, so this is no better than
  always answering "high".
- **Cloud:** 10/10 exact.
