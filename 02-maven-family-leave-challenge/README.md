# Investing in Maternity Leave: How Paid Time Off Can Help Your Business Keep Talent

🏆 **Finalist — [Maven Family Leave Challenge](https://mavenanalytics.io/challenges/maven-family-leave-challenge) by Maven Analytics (March–April 2023)**
🎥 [Live finalist presentation & winner selection (YouTube)](https://www.youtube.com/watch?v=x5JAC5EsUwQ&list=PLGAnLqlBhx1HR3ZdSIyIWo7lkD1Fdrokj&index=21)

**Tools:** Power BI · Excel · external data research

![Animated magazine header](images/02_animated_header.gif)

<img src="images/01_infographic.jpg" alt="Maternity leave infographic" width="720">

---

## The challenge

The role: a data visualization specialist at an online business journal. The journal was preparing a Women's History Month article about parental leave policies, and the task was to create a visual or infographic to go with it.

The dataset: crowdsourced parental leave data for **1,601 companies**, with paid and unpaid maternity and paternity leave in weeks.

## My approach: think like the journal's editor

Before opening Power BI, I answered a few questions:

1. **Who reads business magazines?** Business owners, investors and top managers.
2. **What do they want from an article?** Practical takeaways that affect their business and their money.

So the visual had to answer a business question, not just show "who offers more weeks". I designed the piece as a page of my own fictional magazine, **Maven Businessweek** ("Where Knowledge Means Business"), and wrote the article myself.

**Finding the business angle.** The challenge dataset alone could not show why leave policy matters to a business. So I added external data on **employee turnover and average salary by industry** (BLS, workforce.com, Zippia, Becker's Hospital Review). Because the article was for Women's History Month, I focused on **paid maternity leave** in the industries where **women make up most of the workforce:** Healthcare, Educational Services and Finance.

## Key findings

- On average, companies offer **11 weeks** of paid maternity leave, and **97%** of employers offer some paid maternity leave. US federal law requires only 12 weeks of *unpaid* leave.
- **Healthcare** (≈76% women) offers **8 weeks**, 27% below the overall average.
- **Hospitals & Clinics** are the weakest sub-industry: an average of **5 weeks**, 55% below the overall average. **42%** of hospitals in the data offer less than 4 weeks.
- **Educational Services** (10 weeks) is close to the average, and **Finance** (13 weeks) is above it.
- **Hospitals & Clinics** also have the **highest staff turnover** of the sub-industries compared: 26% a year, against 10–19% for the others. Industry reports estimate that turnover costs the average hospital millions of dollars a year.

**Conclusion of the article:** paid maternity leave is not the only driver of turnover. Salary, management and work-life balance matter too. But this simple analysis shows a link between short paid leave and high turnover. Replacing an employee can cost half to twice their annual salary, so reviewing maternity leave policy is a business decision, not only an HR one.

## Design

- Built entirely in **Power BI** as one long page laid out like a magazine article: headline, lead paragraph, charts placed within the text, and a byline.
- **Animated header** with a market ticker (an animated GIF background) to make it feel like a real online business journal.
- **Minimal, editorial chart style:** grey bars for context, one highlight color for the point of each chart, a dotted line for the overall average, and direct labels instead of axes.
- Text and numbers follow a single story: from the overall average, to industries with mostly female workforces, to the sub-industry with a problem, to the business cost.

## Data preparation

- Split `Industry` into **industry and sub-industry**, cleaned the N/A values and averaged leave weeks by sub-industry (Excel / Power Query)
- Built small summary tables for each focus industry, plus one table with turnover and salary by sub-industry, linked by sub-industry in the model
- Collected external turnover and salary data by industry and matched it to the dataset's sub-industries

## Repository contents

```
├── README.md
├── images/      the infographic and the animated header
├── report/      Power BI file (.pbix)
└── data/
    ├── parental_leave.csv                    original Maven dataset
    ├── data_dictionary.csv
    ├── model_*.csv                           summary tables used in the report
    ├── healthcare_subindustry_summary.csv
    └── industry_salary_turnover_external.csv external turnover & salary data
```

## Sources of external data

- U.S. Bureau of Labor Statistics — [bls.gov](https://www.bls.gov/)
- [Workforce.com — employee turnover statistics](https://workforce.com/news/7-statistics-on-employee-turnover-in-2022-every-hr-manager-should-be-aware-of)
- [Zippia — employee turnover statistics by industry](https://www.zippia.com/advice/employee-turnover-statistics/)
- [Becker's Hospital Review — hospitals average 100% staff turnover every 5 years](https://www.beckershospitalreview.com/finance/hospitals-average-100-percent-staff-turnover-every-5-years-heres-what-that-costs.html)

---

*Data: Maven Analytics, Parental Leave dataset (crowdsourced, user-reported). Design, research and article: Oleksandr Shestakov.*
