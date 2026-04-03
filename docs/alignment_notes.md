# Alignment Notes

This build is tailored around a profile with:

- quantum networking and hybrid scheduling
- experiment automation and calibration workflows
- QAOA / QEC benchmarking
- distributed simulation and reproducibility
- FastAPI / Docker / backend architecture
- NLP-assisted resume analysis

## How that shaped the product

### 1. Existing resume analyzer -> upgraded to a real data product
The earlier resume analyzer already had:
- PDF parsing
- TF-IDF / cosine similarity
- FastAPI
- Docker

This repo upgrades that idea into a relational system with:
- PostgreSQL
- versioned resume inputs
- normalized skills tables
- role-family reporting
- score history
- analytics views

### 2. Research engineering background -> experiment-style schema
The schema borrows from research workflows:
- `resume_versions` acts like versioned experimental input
- `match_runs` acts like a repeatable benchmark run
- `job_matches` stores metrics
- `match_skill_gaps` stores analyzable error/gap rows
- analytics views summarize outcomes

### 3. Quantum + systems experience -> seed roles and skill catalog
The sample data includes role families for:
- quantum networking
- quantum software / QEC
- ML benchmarking
- backend experiment data platforms
- NLP-backed career intelligence

### 4. Coursework + publications -> stronger keyword coverage
The sample resume and roles intentionally include:
- programming and data structures
- numerical analysis
- quantum information processing
- advanced mathematical methods
- publications in hybrid quantum-classical networking and QKD-related themes

## Why this is a strong portfolio piece

It can be explained coherently in interviews:

> “I took a lightweight NLP resume analyzer and rebuilt it like a production analytics system.  
> I designed the schema, added migrations, normalized skill features, stored scoring history, wrote SQL reporting views, exposed the results through FastAPI, and containerized the whole stack.”

That story reads much stronger than “I made a similarity notebook.”