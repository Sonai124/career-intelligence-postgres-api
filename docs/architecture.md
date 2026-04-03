# Architecture Notes

This project intentionally bridges several themes:

1. **Existing resume analyzer experience**  
   The earlier app handled resume parsing, TF-IDF/cosine similarity, FastAPI, and Docker.

2. **Scientific / research engineering background**  
   The schema borrows ideas from experiment tracking:
   - versioned resume inputs
   - repeatable match runs
   - normalized feature tables
   - analytics views
   - scoring history

3. **Quantum / systems profile**  
   The seed jobs focus on:
   - quantum networking
   - quantum software / QEC
   - ML benchmarking
   - backend experiment data platforms
   - NLP-backed job intelligence

## Design goals

- show strong SQL fundamentals
- make job matching reproducible
- expose explainable scoring
- separate ingestion from reporting
- preserve history for trend analysis

## Data flow

```text
resume markdown/pdf -> parse -> extract skills -> resume_versions + resume_skill_mentions
jobs csv -> normalize -> companies + role_families + job_postings + job_skill_requirements
matching -> match_runs + job_matches + match_skill_gaps
analytics -> SQL views/materialized views
product surface -> FastAPI + Streamlit
```