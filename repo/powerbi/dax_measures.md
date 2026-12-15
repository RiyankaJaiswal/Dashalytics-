# Power BI build guide: data model and DAX measures

## 1. Load the star schema
Home > Get data > Text/CSV. Load all files in `powerbi/star_schema/`:
`fact_incidents.csv` and `dim_country`, `dim_attack_type`, `dim_industry`, `dim_source`, `dim_vuln`, `dim_defense`, `dim_year`.
Optional real-data page: `real_vcdb_by_year_action.csv`.

## 2. Relationships (Model view): all one-to-many, single direction, dimension -> fact
| From (one) | To (many) |
|---|---|
| dim_country[country_key] | fact_incidents[country_key] |
| dim_attack_type[attack_type_key] | fact_incidents[attack_type_key] |
| dim_industry[industry_key] | fact_incidents[industry_key] |
| dim_source[source_key] | fact_incidents[source_key] |
| dim_vuln[vuln_key] | fact_incidents[vuln_key] |
| dim_defense[defense_key] | fact_incidents[defense_key] |
| dim_year[year_key] | fact_incidents[year_key] |

Sort `dim_year[year]` ascending and mark it as a whole number, not a summarised field.

## 3. Measures (create in a table named `_Measures`)
```DAX
Incident Count = COUNTROWS(fact_incidents)

Total Loss ($M) = SUM(fact_incidents[loss_musd])

Avg Loss per Incident ($M) = DIVIDE([Total Loss ($M)], [Incident Count])

Total Affected Users (M) = DIVIDE(SUM(fact_incidents[users]), 1000000)

Avg Resolution (h) = AVERAGE(fact_incidents[resolution_h])

Loss Prior Year ($M) =
CALCULATE(
    [Total Loss ($M)],
    FILTER(ALL(dim_year), dim_year[year] = MAX(dim_year[year]) - 1)
)

Loss YoY % =
VAR cur = [Total Loss ($M)]
VAR prev = [Loss Prior Year ($M)]
RETURN DIVIDE(cur - prev, prev)

High-Loss Incidents = CALCULATE([Incident Count], fact_incidents[loss_musd] >= 75)

High-Loss Share % = DIVIDE([High-Loss Incidents], [Incident Count])

Loss per 1M Users ($M) = DIVIDE([Total Loss ($M)], [Total Affected Users (M)])

Attack Type Rank (by loss) =
RANKX(ALL(dim_attack_type[attack_type]), [Total Loss ($M)], , DESC, DENSE)

Share of Total Loss % =
DIVIDE([Total Loss ($M)], CALCULATE([Total Loss ($M)], ALL(fact_incidents)))
```

## 4. Suggested pages
1. **Overview**: cards (Incident Count, Total Loss, Avg Loss, Avg Resolution), slicers (Year, Country, Industry, Attack Type), loss by attack type, loss by year.
2. **Trends**: line chart of Total Loss and Loss YoY % by year, incident count by year.
3. **Industry and country**: matrix of industry by attack source, map or bar of loss by country, drill-through from country to incident details.
4. **Real-data comparison** (optional): from `real_vcdb_by_year_action.csv`, clustered column of real incidents by action category and year, with a text box explaining that the project dataset is synthetic.

## 5. Check your numbers
With no filters the dashboard should show **3,000** incidents and a total loss of about **151,479** ($M). If not, a relationship is wrong.
`tests/test_data.py` checks the same figures against the CSVs.
