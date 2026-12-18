# Journey: grading medical chatbot answers

| Stage | Question | Outcome | Next decision |
|---|---|---|---|
| 1. Prototype (early 2024) | What does a medication chatbot feel like to use? | FastAPI and Streamlit sketches around GPT-3.5 | Measure answers systematically instead of by feel |
| 2. Question set | How do we get questions with known answers? | 10 templates over public drug label records | Collect answers at scale |
| 3. Collection | Can thousands of answers be collected reliably? | Batch notebook with retry and timeout, pharmacist prompt | Decide how to grade them |
| 4. Judging | Who grades 4,000 answers? | GPT-4 Turbo with the reference answer and a four-criterion rubric plus suitability | Slice the results |
| 5. Analysis (to June 2024) | Where do answers fail? | Dosage first; LLaMA2 complete, ChatGPT deep; adolescents unserved | Ground answers in the records (RAG) |
| 6. Write-up (2026) | Do the findings hold up? | Age figures are model counts; n missing; LLaMA2 untranslated; judge unchecked | Rebuild the judge with n, intervals and judge checks |

## 1. Prototype

The work started as a small chatbot: a FastAPI endpoint around GPT-3.5 with a persona prompt and a Streamlit chat front end.
Using it made the problem obvious.
Answers about medicines sounded confident whether or not they were right, and there was no way to tell which.
The sketches are kept in `prototype/` as the starting point.

## 2. Question set

To grade answers, every question needs a trusted answer.
Public drug label records provide one, so I generated questions from them with ten templates:
1. Product name from company and ingredient.
2. Equivalent products.
3. Prohibited combinations.
4. Age restrictions.
5. Efficacy.
6. General information.
7. Ingredients in Korean.
8. Ingredients in English.
9. Use in pregnancy.
10. Usage.

Each template fixes the question type, so the set is balanced by construction and every answer can be checked against the record it came from.

## 3. Collection

`collection/answer_collection.ipynb` sends every question to the model and stores the answer with its latency.
It retries up to five times on timeouts or overloads and uses a 40 s timeout.
The system prompt asks for a knowledgeable pharmacist's answer in Korean and forbids the "consult your doctor" line.
That was deliberate: the study measures content, and boilerplate would make every answer look equally careful.

## 4. Judging

Grading 4,000 answers by hand was not possible within the internship, so GPT-4 Turbo became the judge.
The key choice was to give it the expert reference answer, so that it grades agreement rather than its own beliefs.
The rubric separates accuracy, completeness, clarity and depth, and adds a yes/no on whether the answer suits the person asking.

## 5. Analysis

Slicing by question type showed that usage questions were both the most common and the most important to get right.
Slicing by model showed complementary strengths: LLaMA2 was more complete, ChatGPT deeper and more appropriate.
Slicing by user group showed the clearest gap: no model gave suitable answers to adolescents.
The conclusion was that free generation was not enough, and the lab's next step was a RAG pipeline grounded in the drug label records.
There I worked on data consistency, resolving 687 entity mismatches in the retrieval data.

## 6. Write-up

Writing this repository two years later, I re-read the analysis notebooks and found four weaknesses.

The age-group chart could not find its source files any more and was rebuilt from values typed in from an earlier graph.
Those values form a model-by-age coverage matrix, so "33%" most likely means one model out of three, not a third of many answers.
Sample sizes differed between models (59 LLaMA2 answers against 200 for others in one comparison) and were not shown next to the percentages.
LLaMA2's English answers were meant to be translated, but the translation call failed in the saved run.
And the judge itself was never compared with human labels.

The judge code from 2024 was not kept, so I rebuilt it in `judge/`, clearly labelled, with these gaps closed:
- Every rate comes with n and a Wilson interval.
- Agreement with a human sample is a function call.
- Self-preference and length bias are measured rather than assumed away.
