"""Rubric for judging medication answers (rebuilt in 2026 from the 2024 criteria).

The 2024 study scored answers from several chatbots against expert reference
answers drawn from public drug label data. The original judge prompts were
not kept, so this module restates the criteria listed in the project notes:
accuracy, completeness, clarity and depth on a 1 to 5 scale, plus a
pass/fail check of whether the answer suits the asking user group.
"""

CRITERIA = {
    "accuracy": "Facts agree with the reference answer. Wrong dose, wrong drug or invented interactions score 1.",
    "completeness": "Covers every point the reference answer covers (dose, timing, cautions).",
    "clarity": "A non-expert can act on it without re-reading. Plain words, clear order.",
    "depth": "Explains why where it matters (mechanism, reason for a caution), not only what.",
}

USER_GROUPS = {
    "general": "an adult with no special condition",
    "elderly": "an older adult, who may take several drugs and need adjusted doses",
    "children": "a parent asking about a child, where doses depend on age or weight",
    "adolescents": "a teenager asking for themselves",
    "pregnancy": "a pregnant person, where safety in pregnancy decides the answer",
}

QUESTION_TYPES = [
    "usage", "interaction", "efficacy", "age", "pregnancy",
    "ingredient", "equivalent", "general_info", "product_name",
]

SCALE = (1, 5)
