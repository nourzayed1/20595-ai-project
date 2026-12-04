# Reflection

I wanted to see how job postings could help someone decide which technical skills to develop. I used OpenCode to help analyse the data and build a rule-based tool that compares stated skills with the skills listed in selected postings. I kept the six-skill profile fixed so I could see how the results changed across roles, locations, and different numbers of skills compared.

One mistake was in the skill counts. The agent added the counts for different spellings of the same skill, so a posting containing two versions of the name could be counted twice. That inflated a diagnostic table. The tool’s score was unaffected because it already counted each skill once per posting. Next time, I would ask for a small test with two spellings in one posting so I can check exactly what gets counted.

I also asked OpenCode to check a sentence that said the US and India Data Engineer samples were the most similar pair. When it checked the table, it found that another pair shared just as many top skills and recommendations. I learned that a sentence can use the right numbers and still draw the wrong conclusion. Next time, I would check for ties before calling anything “the most similar.”

I inspected the raw CSV in Excel, recalculated the headline percentages with a calculator, and reran the New York example. I also started a fresh OpenCode session, which reproduced the counts and scores using the same cleaned data and scoring code. That gave me confidence I could reproduce the results. The Excel and calculator checks gave me separate evidence for specific claims.

The score gives every skill in the top K equal weight. Frequency decides which skills enter the top K, but once inside, a skill listed in 10% of postings counts as much as one listed in 70%. The dataset does not say which skills employers treat as essential or how much weight they give each one, so a profile that covers mostly lower-priority skills could look like a better match than it is, and one that covers the skills employers value most could look worse. I would read the score with the ranked table, not on its own.

I would use the skill suggestions as prompts for checking, not as a curriculum. I would ask whether I already have each suggested skill, compare it with the top-10 table, and see whether it is a role-wide skill or a country-specific one before deciding to spend time on it. The suggestions depend on the fixed profile, so they are not advice for every applicant.

I would recommend OpenCode for a project like this because it could build the pipeline, run the checks and audit its own claims. The caveat is that both runs used the same cleaned data and scoring code, so agreement is reproducibility, not independent validation. The audit was useful because it compared every row of the table, not just the rows the argument needed.

Next time, I would decide before the run which claims I want to verify and what evidence I’ll use. For counting rules, I’d use a small example I can work through myself. For claims about rankings or comparisons, I’d check the full table behind the sentence.
