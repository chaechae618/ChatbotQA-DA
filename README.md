<div align="center">

# 💊 Medical Chatbot Answers under an LLM Judge

### 4,000 answers about medicines, four chatbots, one judge: where do they go wrong, and for whom?

<img src="https://img.shields.io/badge/GPT--4%20Turbo-judge-412991?style=for-the-badge&logo=openai&logoColor=white" alt="GPT-4 Turbo judge"> <img src="https://img.shields.io/badge/Models-4%20LLMs-0EA5E9?style=for-the-badge" alt="Models 4 LLMs"> <img src="https://img.shields.io/badge/Answers-about%204%2C000-16A34A?style=for-the-badge" alt="Answers about 4,000"> <img src="https://img.shields.io/badge/Hongik-AIA%20Lab-0369A1?style=for-the-badge" alt="Hongik AIA Lab">

[Journey](docs/JOURNEY.md)

</div>

| 🎯 Problem | 🛠️ What I built | 📈 Result |
|:--|:--|:--|
| People ask chatbots how to take their medicines, and a wrong dose or interaction has a direct cost | Questions and expert answers from public drug labels, answers from ChatGPT, Claude, LLaMA2 and Clova, and a rubric-based GPT-4 Turbo judge | Dosage questions were the largest and most important failure area<br>Re-reading found four limits, including a judge never checked against humans |

| | |
|---|---|
| Where | Artificial Intelligence Application (AIA) Lab, Hongik University, research intern |
| When | March to June 2024, during the 2024 AIA Lab internship |
| My role | Question set and answer collection, judge criteria, analysis and reporting |
| Related | Evaluation design here carried into [SeoulFit](https://github.com/chaechae618/seoulfit) and [M2M](https://github.com/chaechae618/M2M) |

## 📌 Overview

An evaluation of about **4,000 chatbot answers to medication questions**.
The answers came from four LLM variants (ChatGPT, Claude, LLaMA2, Clova) and were graded by GPT-4 Turbo acting as a judge.
The judge compared each answer against expert reference answers built from public drug label data.
The study looked for which question types fail most, how the models differ, and whether answers suit three special user groups: older adults, children and adolescents.

The main findings were:
- Dosage ("how do I take it") questions were the largest and most important category.
- LLaMA2 gave the most complete answers, while ChatGPT was strongest on depth and appropriateness.
- No model handled questions from adolescents suitably.

The judge code from 2024 was not kept.
`judge/` is a **labelled rebuild** of it, with the checks the original analysis lacked.

## 💡 Why this exists

> 👵 *"Can I take this cold medicine with my blood pressure pills?" asked on behalf of a parent, typed into a general chatbot.*

By 2024 people were already asking chatbots how to take their medicines. A wrong answer about a dose, an interaction or pregnancy has a direct cost, and a question asked for a child or an older parent needs a different answer from one for a healthy adult.

The lab wanted to know where these answers go wrong before building anything medical on top of an LLM. Grading 4,000 answers by hand was not feasible. Letting an LLM grade them was, if it graded against a **trusted reference** rather than its own knowledge.

**The question:** which question types, models and user groups get the weakest answers?

## 🏗️ Architecture

```mermaid
%%{init: {"htmlLabels": false}}%%
flowchart LR
    DL[("💊 Public drug label data")]:::store --> T["🧩 10 question templates"]:::rule
    T --> QA["❓ Questions plus<br/>expert reference answers"]:::input
    QA --> M1["🤖 ChatGPT"]:::ai
    QA --> M2["🤖 Claude"]:::ai
    QA --> M3["🤖 LLaMA2"]:::ai
    QA --> M4["🤖 Clova"]:::ai
    M1 & M2 & M3 & M4 --> J{"⚖️ GPT-4 Turbo judge<br/>reference plus rubric"}:::rule
    QA --> J
    J --> S["📊 Scores by question type,<br/>model and user group"]:::out
    classDef input fill:#FFF3E0,stroke:#FB8C00,stroke-width:2px,color:#E65100
    classDef ai fill:#EDE7F6,stroke:#7E57C2,stroke-width:2px,color:#4527A0
    classDef rule fill:#E8F5E9,stroke:#43A047,stroke-width:2px,color:#1B5E20
    classDef store fill:#E3F2FD,stroke:#1E88E5,stroke-width:2px,color:#0D47A1
    classDef out fill:#FCE4EC,stroke:#D81B60,stroke-width:2px,color:#880E4F
    classDef warn fill:#FFEBEE,stroke:#E53935,stroke-width:2px,color:#B71C1C
    classDef hw fill:#ECEFF1,stroke:#546E7A,stroke-width:2px,color:#263238
```

## 🧭 Design decisions

| Decision | Alternative we rejected | Why |
|---|---|---|
| Generate questions from drug label records using 10 templates (product name, equivalent product, prohibited combination, age, efficacy, general information, ingredients in Korean and English, pregnancy, usage) | Collect real user questions | Every templated question has an exact reference answer, and the question types are balanced by construction |
| Batch collection with retry (5 tries) and a 40 s timeout | Manual chat sessions | Thousands of calls must survive rate limits and overloads without skipping questions silently |
| Pharmacist system prompt that asks for Korean answers and forbids "consult your doctor" filler | The default assistant prompt | The study measures content. Boilerplate hedges would make every answer look equally safe. A deployed system would restore them |
| GPT-4 Turbo as judge, given the reference answer | Human graders for everything, or a judge without a reference | Humans do not scale to 4,000 answers. A judge without a reference grades its own beliefs |
| Rubric: accuracy, completeness, clarity, depth (1 to 5), plus suitability for the asking group | One overall score | Separate criteria show why an answer fails. Suitability isolates the special-population problem |
| Slice by question type, model and user group | One leaderboard | The practical question is where to fix first, not who wins |

## 🚀 Quick start

```bash
pip install openai pandas pytest
python -m pytest -q tests                                  # 10 tests, no API calls
OPENAI_API_KEY=... python -m judge.llm_judge answers.jsonl judged.jsonl
```

Each input line holds `question`, `reference`, `answer`, `model`, `question_type` and `user_group`.
`judge/analysis.py` turns the judged file into tables, and runs the checks described below.
The 2024 answer and reference files are not in this repository.
`collection/answer_collection.ipynb` shows how the answers were collected.

## 📊 Evaluation

### What the 2024 analysis found

| Slice | Finding |
|---|---|
| Question type | Usage (dosage) questions were the largest group and the first place to improve; importance ran usage > interaction > efficacy |
| Model | LLaMA2 gave the most complete answers; ChatGPT scored best on depth and appropriateness; a combined style was recommended |
| Older adults | LLaMA2 33% |
| Children | ChatGPT 33% |
| Adolescents | 0% for every model |

### What re-reading the analysis showed

I re-read the notebooks for this README, and four points limit how far the table above carries:

1. **The age figures are model counts, not answer rates.** The age-group notebook could no longer find its source files. It rebuilds the chart from values typed in from an earlier graph, a 3 x 4 coverage matrix in which each model covers exactly one age group and none covers adolescents. Read that way, "33%" means one of three models, not a third of many answers. That is a much weaker statement than it looks.
2. **Sample sizes differ and are not shown.** One comparison loads 59 LLaMA2 answers next to 200 each from ChatGPT and Clova. With no n per cell, a percentage cannot be judged. One out of three has a 95% interval of 6% to 79%.
3. **One model was compared in another language.** LLaMA2 answered in English. The translation step failed in the saved run (the translation library returned an unawaited coroutine), so length and readability statistics put English text next to Korean.
4. **The judge was never checked.** There is no human-labelled sample to measure agreement. GPT-4 Turbo also graded answers from its own family, so self-preference cannot be ruled out.

### How the rebuild addresses these

| Problem | Check in `judge/analysis.py` |
|---|---|
| Rates without n | `suitability_table` reports n and a Wilson 95% interval for every cell |
| Unverified judge | `cohen_kappa` against a human-labelled sample of "suitable" decisions |
| Self-preference | `same_family_gap`: mean score of the judge's model family minus the others |
| Verbosity reward | `length_bias`: Spearman correlation between answer length and completeness score |
| Malformed judge output | `parse_judgement` rejects out-of-range or missing fields; one retry, then the item is recorded as an error, never guessed |

The tests use stub clients and made-up fixtures, so they check the code paths, not the 2024 results.

## 🔭 What came next

The study's conclusion was that free answers were not reliable enough, especially for dosage and special populations.
Within the same internship, the lab moved from measuring the problem to reducing it.
It built a LangChain-based RAG pipeline that answers from the drug label records themselves.
My part there was data consistency: I identified and resolved 687 entity mismatches in the pipeline's retrieval data, so that the records it retrieves agree with each other.

Evaluation stayed with me.
The habit of grading against a reference, slicing by the cases that matter and asking how many samples sit behind a number became the evaluation frameworks of my later projects.
SeoulFit evaluates constraint violations in generated travel plans, and M2M evaluates mentoring answers.

Roadmap:
1. Re-judge the stored answers with the rebuilt code, and report every cell with its n and interval.
2. Label 200 answers by hand and report the judge's agreement before trusting any table.
3. Judge LLaMA2 in a consistent language, either by translating reliably or by judging all models in English.
4. Score RAG answers against free answers with the same judge, to measure what grounding bought.

## 🗂️ Repository layout

```
collection/answer_collection.ipynb   batch answer collection with retry and timeout
analysis/eda.ipynb                   2024 exploratory analysis and charts
judge/rubric.py                      criteria, user groups, question types (rebuild)
judge/llm_judge.py                   prompt, JSON validation, judge runner (rebuild)
judge/analysis.py                    tables with n and intervals, judge checks (rebuild)
tests/test_judge.py                  10 tests with stub clients
prototype/                           early FastAPI and Streamlit chatbot sketches
docs/JOURNEY.md                      how the study and its evaluation evolved
```

## 🧠 What I learned

An LLM judge is itself a model, and it needs its own evaluation.
A percentage without a denominator is not a finding.
Writing this up two years later made both points concrete: the most quoted line of the original analysis most likely meant one model out of three.
