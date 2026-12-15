# Prompt 01: Learn Data Structures and Algorithms (DSA)

**Task:** Teach Data Structures and Algorithms (DSA) effectively—including a learning roadmap, core concepts/complexity, examples, and practice/problem-solving guidance.

## Weak prompt (before)
```
Teach me DSA.
(Also observed in Gemini before: "teach me dsa and give me practice problems")
```

## Improved prompt (after)
```
ROLE: Act as an experienced DSA instructor / tutor who coaches learners from beginner to intermediate level.
TASK: Teach Data Structures and Algorithms step by step (including a structured roadmap, Big-O time/space complexity, core data structures/patterns, examples, and practice problems).
CONTEXT: The learner has basic programming knowledge (such as loops, functions, lists/Python) and wants to build strong problem-solving and interview readiness.
INSTRUCTIONS / CONSTRAINTS:
- Explain concepts clearly using simple language and real-world analogies before technical definitions.
- Include step-by-step execution, code examples (such as in Python), time and space complexity (Big-O), and common pitfalls/edge cases.
- Provide practice problems or clear next steps rather than dumping everything without structure.
FORMAT / AUDIENCE / TONE:
- Structured with clear headings, bullet points, or comparison tables; encouraging, patient, and practical tone for a student/self-learner.
```

## Scores (1 to 5)
| Tool | Version | Relevance | Format | Tone | Accuracy |
|------|---------|-----------|--------|------|----------|
| ChatGPT | before | 4 | 4 | 4 | 4 |
| ChatGPT | after | 5 | 4 | 4 | 5 |
| Gemini | before | 4 | 4 | 4 | 4 |
| Gemini | after | 5 | 4 | 4 | 5 |
| Claude | before | 4 | 4 | 4 | 5 |
| Claude | after | 5 | 5 | 5 | 5 |

## Failure observed
* **Before prompts were underspecified:** Vague requests like `"Teach me DSA."` or `"teach me dsa and give me practice problems"` left pacing, starting point, programming language, and depth ambiguous.
* **ChatGPT (`before`):** Gave a high-level roadmap and started Lesson 1 (`D - Data...`), but without explicit constraints on depth, Python execution walkthroughs, or practice problems upfront.
* **Gemini (`before` & `after`):** `before` gave a clean Big-O scaling table ($n = 1,000,000$) and started a roadmap, though practice problems weren't immediately shown in the visible view; `after` zoomed straight into Sliding Window mechanics (fixed vs. dynamic, invariants, when it doesn't apply), which assumes some prior familiarity unless paired with a roadmap/starting point.
* **Claude (`before`):** Started directly with Big-O and clean Python examples (`first_item`, `find`), but without knowing your exact background, pace, or goal.

## Change made
* Added a structured prompt framework specifying **ROLE**, **TASK**, **CONTEXT**, **INSTRUCTIONS / CONSTRAINTS**, and **FORMAT / AUDIENCE / TONE**—clarifying learner background, step-by-step teaching format, analogies, Big-O complexity, code examples, and practice/problem-solving focus.

## Result after change
Improved

## Honest conclusion
Adding structure, context, and explicit teaching constraints noticeably improves how focused, tailored, and pedagogical the responses are across ChatGPT, Gemini, and Claude. However, each model still has subtle quirks: ChatGPT's `after` view shows the structured lesson plan outline rather than a full worked example yet, Gemini's `after` example jumps into an intermediate pattern (Sliding Window) rather than starting from square one, and Claude's `after` example focuses on Big-O and arrays with an analogy and table. Matching the starting topic in your `after` prompt to your exact current level gives the fairest apples-to-apples comparison.