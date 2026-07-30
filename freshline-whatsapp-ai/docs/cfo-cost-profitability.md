# Freshline WhatsApp Ordering
## CFO Cost And Profitability Note

**Prepared by:** Rohini Patil — AI Architect  

### Purpose
This note provides a planning-level monthly cost and profitability view for the
Freshline WhatsApp ordering stack.

It assumes:
- the current live Freshline architecture
- a **50% voice-message mix**
- no major change in infrastructure shape
- revenue economics modeled through scenario assumptions

All figures below are **USD** and should be treated as management planning
estimates, not invoice-exact accounting values.

## 1. What Is Included

### Included in platform cost
- Azure Container App for the backend
- Azure Container App for the ops dashboard
- Azure PostgreSQL
- Azure Functions + Blob Storage overhead
- WhatsApp / Twilio messaging cost
- Azure OpenAI orchestration cost
- Whisper + extra LLM processing for voice notes

### Not included
- delivery fleet cost
- warehouse labor / picker wages
- payment gateway fees
- customer support payroll
- marketing / sales acquisition cost
- finance overhead, rent, or corporate G&A

## 2. Cost Assumptions

### Fixed monthly platform cost
- Backend hosting: included
- Dashboard hosting: included
- Postgres: included
- Functions / Blob overhead: included

**Estimated fixed monthly total:** **$85**

### Variable cost assumptions
- Base text-only message cost: **$0.012 per message**
- Additional voice surcharge: **$0.020 per voice message**
- Voice share assumed: **50%**

Therefore:

`blended variable cost per message = 0.012 + (0.50 x 0.020) = $0.022`

## 3. Monthly Platform Cost By Message Volume

| Monthly messages | Fixed infra | Variable messaging + AI | Total monthly cost | Effective cost / message |
|---|---:|---:|---:|---:|
| 1,000 | $85 | $22 | $107 | $0.107 |
| 5,000 | $85 | $110 | $195 | $0.039 |
| 10,000 | $85 | $220 | $305 | $0.031 |
| 50,000 | $85 | $1,100 | $1,185 | $0.024 |

### Readout
- At low volume, fixed Azure cost dominates.
- At higher volume, the stack becomes more efficient on a per-message basis.
- Even with a heavy voice-note mix, the platform cost remains modest relative
  to typical B2B food order gross profit.

## 4. Profitability Framework

Because profitability depends on Freshline commercial performance, the model
uses three scenarios.

### Commercial scenarios

| Scenario | Avg order value | Gross margin | Messages per order | Gross profit per order | Platform cost per order | Contribution per order | Breakeven orders / month |
|---|---:|---:|---:|---:|---:|---:|---:|
| Conservative | $28 | 18% | 10 | $5.04 | $0.22 | $4.82 | 18 |
| Base | $34 | 22% | 8 | $7.48 | $0.18 | $7.30 | 12 |
| Upside | $42 | 26% | 6 | $10.92 | $0.13 | $10.79 | 8 |

### Formula

`contribution per order = (average order value x gross margin %) - (messages per order x $0.022)`

`breakeven orders per month = fixed monthly platform cost / contribution per order`

## 5. Base Case Profitability By Volume

Base case assumptions:
- average order value = **$34**
- gross margin = **22%**
- messages per order = **8**

| Monthly messages | Orders / month | Gross profit | Platform cost | Net contribution |
|---|---:|---:|---:|---:|
| 1,000 | 125 | $935 | $107 | $828 |
| 5,000 | 625 | $4,675 | $195 | $4,480 |
| 10,000 | 1,250 | $9,350 | $305 | $9,045 |
| 50,000 | 6,250 | $46,750 | $1,185 | $45,565 |

## 6. CFO Takeaways

1. The Freshline WhatsApp ordering stack is **not infrastructure-heavy** at the
   current scale assumptions. Even with a 50% voice mix, monthly platform cost
   remains low in absolute terms.

2. The platform becomes materially more efficient as message volume scales:
   from roughly **$0.107/message** at 1k messages to about **$0.024/message**
   at 50k messages.

3. Under reasonable B2B grocery order economics, the system is highly likely to
   be **contribution-positive** well before large scale.

4. The biggest financial drivers are **commercial**, not technical:
   - average order value
   - gross margin
   - number of messages required to complete one order
   - proportion of voice notes

5. If Freshline wants tighter financial control, the next best step is to track:
   - average messages per order
   - voice vs text mix
   - average order value
   - gross margin by order cohort

## 7. Recommended Next Finance Step

To turn this from a planning estimate into a board-ready unit economics model,
Freshline should add a monthly KPI pack that reports:
- orders
- messages
- messages per order
- voice share
- average order value
- gross margin
- platform cost
- contribution after platform cost

That would let finance compare **actuals vs this planning model** each month.
