# The Efficiency Paradox — SME Operations Analytics

A runnable Python case study showing why **utilisation/activity is not the same as throughput, profitability or resource efficiency**. The example is an Irish professional-services firm.

## Run locally

Python 3.10+.

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows: .venv\Scripts\activate
pip install -r requirements.txt
python run_analysis.py
```

Outputs are written to `outputs/`: KPI summary, stage bottleneck table and three charts. The input data is generated reproducibly in `data/` on first run; no external download is required.

## What it demonstrates

- A three-stage workflow with unequal processing capacity and a queue at the constraint.
- Employee time split between value-adding work, administration, waiting and rework.
- Throughput, lead time, work-in-progress, rework rate and avoidable-hours estimates.
- A simple counterfactual: reclaim a share of avoidable time and estimate potential additional capacity.

## Data provenance — read this before interpreting

The included workflow data is **synthetic**, generated for demonstration. It is not a survey of Irish firms and does not establish that a typical Irish SME has these waste rates. All rates, stage capacities, hourly costs and energy-per-assignment coefficients are illustrative assumptions.

For external context and future calibration:
1. Eurostat Structural Business Statistics: https://ec.europa.eu/eurostat/databrowser/view/sbs_sc_ovw/default/table?lang=en — enterprise counts, turnover, value added, personnel costs and employment by NACE activity/size.
2. CSO Business Energy Use: https://www.cso.ie/en/statistics/energy/businessenergyuse/ — Irish business energy use and expenditure by sector.
3. Eurostat Labour productivity: https://ec.europa.eu/eurostat — use value added and hours worked where the selected series supports both.

Public macro datasets support sector context; they do **not** contain employee-level administration, handoff delays or rework. Those require anonymised operational records from a participating business.

## Interpretation

The counterfactual is a capacity scenario, not guaranteed revenue, cash savings or emissions reductions. Released hours only create economic value if demand exists and management converts capacity into billable delivery, quality, sales or reduced cost. Energy impact is not calculated unless actual metered data and a defensible allocation method are supplied.

## Suggested next step

Replace generated records with anonymised assignment-level timestamps and time codes, then calibrate stage capacity, labour cost and energy inputs. Keep confidential client and employer data out of GitHub.
