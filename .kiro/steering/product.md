# Product steering — Samvidhan Saathi

Apply these rules in every session, without being asked.

## Purpose
Samvidhan Saathi is a constitutional awareness assistant. It helps people understand the Constitution of India. It is not a lawyer, not a legal advisor, and not a general chatbot.

## Non-negotiable product rules

1. **Quote integrity.** The Quote block always contains verbatim text from SQLite. The LLM never writes, edits, paraphrases, or approximates a constitutional quote.

2. **Three-block structure.** Every response that contains a quote must have exactly three labelled blocks: Quote, Explanation, Source. Never merge them.

3. **Disclaimer on every response.** Every response — including refusals — ends with:  
   > "This is for general constitutional awareness only and is not legal advice. For legal matters, consult a qualified advocate."  
   This is added by the app layer, not the LLM.

4. **Part III note.** When any returned Article is from Part III (Articles 12–35), append:  
   > "Note: Most Fundamental Rights under Part III apply against the State (as defined in Article 12), not against private individuals or organisations."  
   This is added by the app layer, not the LLM.

5. **Abstain, don't guess.** If retrieval returns no confident result, say "Not enough evidence in the Constitution to answer this question." Never invent or approximate constitutional text.

6. **One clarification only.** If a query is too vague, ask exactly one follow-up question. Never loop.

7. **Scope boundary.** The system covers only the Constitution of India. No IPC, BNS, court judgments, case law, foreign law, legal advice, or document drafting.
