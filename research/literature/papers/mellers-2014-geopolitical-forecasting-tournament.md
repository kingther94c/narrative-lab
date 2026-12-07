# Psychological Strategies for Winning a Geopolitical Forecasting Tournament

- **Citation:** Barbara Mellers, Lyle Ungar, Jonathan Baron, Jaime Ramos, Burcu Gurcay, Katrina
  Fincher, Sydney E. Scott, Don Moore, Pavel Atanasov, Samuel A. Swift, Terry Murray, Eric Stone
  and Philip E. Tetlock (2014). Psychological Science 25(5), 1106-1115 (volume and pages from a
  bibliographic record in search results; the copy read is the publisher's proof, paginated 1
  to 10). DOI 10.1177/0956797614524255.
- **Link:** https://doi.org/10.1177/0956797614524255 (PDF read:
  https://escholarship.org/uc/item/4rg4n9vr)
- **Stream:** 15b, forecasting evaluation (S3)
- **Verified against source:** yes, 2026-11-27. PDF text extracted with macOS PDFKit: pages 1
  to 9 of 10 (abstract, method, results, Table 1, discussion). Figures 1 to 4 by caption and
  axis labels only, so the bar heights (standardised Brier scores, resolution scores) were not
  read. The supplement was not opened.

## Question
In a real forecasting tournament, do three interventions improve the accuracy of people's
probability judgements: training in probabilistic reasoning, working in teams, and grouping the
best performers together?

## Data
- Good Judgment Project, IARPA tournament, two years: September 2011 to April 2012 and June 2012
  to April 2013. 199 geopolitical outcomes; 85 and 114 questions closed and were scored. Most
  questions binary. Questions stayed open 102 days on average (2 to 418).
- Year 1 began with 2,246 participants (1,593 in the survey conditions, about 177 per condition);
  Year 2 with 1,648. Entry required a bachelor's degree and a two-hour test battery.
- Forecasters chose their questions and could update at will.

## Method
- **Random assignment.** Year 1: training (none, scenario, probability) crossed with group
  influence (independent, shown the distribution of others' forecasts, team). Year 2: training
  (none, probability) crossed with independent or team, plus one non-random condition: the top
  2% of Year 1 (60 people) placed in five elite teams, the "superforecasters".
- **Training.** About 45 minutes at the start of the year. Probability training: use reference
  classes; average several estimates; extrapolate; avoid overconfidence, confirmation bias and
  base-rate neglect.
- **Scoring.** The original Brier score, the sum of squared errors over both outcomes, so 0 to
  2; twice the 0-to-1 form used elsewhere in this stream. Averaged over days and questions.
  Scores were standardised within question because people chose their questions.
- **Decomposition.** Calibration and resolution by binning (Murphy and Winkler 1987).

## Outcome variable and horizon
Brier score over the life of each question, about three months on average.

## Result
Empirical findings.
- **Training helped and lasted.** Year 1: F(2, 1586) = 14.29, p < .001; probability training
  beat scenario training, which beat none. Year 2: F(1, 882) = 19.12, p < .001.
- **Teaming helped more.** Year 1: F(2, 1586) = 60.68; teams beat forecasters shown the crowd's
  beliefs, who beat independent forecasters. Year 2: F(1, 882) = 62.76.
- **Sizes (Table 1; Brier 0 to 2; forecasts made in the first week, the middle two weeks and
  the last week of questions open at least a month), Year 2:**

  | Condition | First week | Middle | Last week |
  |---|---|---|---|
  | Individuals, no training | 0.46 | 0.39 | 0.26 |
  | Individuals, probability training | 0.42 | 0.36 | 0.24 |
  | Teams, no training | 0.38 | 0.32 | 0.16 |
  | Teams, probability training | 0.40 | 0.28 | 0.16 |
  | Superforecasters | 0.25 | 0.19 | 0.07 |

- **Both calibration and resolution improved** under training, teaming and tracking. The
  authors: "superforecasters' accuracy was in large part due to their greater resolution".
- **Forecasters were overconfident,** less so with training. Calibration was worst at forecasts
  of 100%, which the authors attribute to forecasts not being updated.
- **Engagement differed sharply.** Superforecasters made 7.8 forecasts per question against 1.4
  to 1.6 for others, and answered 95 questions against 61 for regular teams.
- **The effects are not explained by timing.** Training and teaming stayed significant with the
  date of the first forecast and the number of updates as covariates.
- **Aggregation was separate.** The best algorithm weighted forecasters, discounted old
  forecasts and "extremized" the aggregate; reported in other papers (Baron et al. 2014;
  Satopää et al. 2014).

## Look-ahead and memorisation
Not applicable: forecasts were made before the outcomes existed.

## What it settles for us
- **Sizes for the human interventions that RQ3's methods imitate.** In the first week of a
  question, probability training cut the Brier score of individuals by about 9% (0.46 to 0.42),
  teaming by about 17% (0.46 to 0.38), and the selected elite were 46% below untrained
  individuals (our arithmetic from Table 1). Chang et al. (2016, triaged) put the training
  effect at 6 to 11% over four years.
- **What the elite did differently was mostly effort and updating,** five times as many
  forecasts per question. The model analogue is more compute and more information per question,
  not a better instruction. This is why S3's design compares every method with an ensemble of
  plain forecasts at equal cost.
- **Selection is not an intervention.** The superforecaster condition was not randomised. In S3
  the analogue is choosing the best prompt or arm on development data; its test-set advantage
  will include regression to the mean unless the choice is frozen first.
- **The decomposition reported here (calibration and resolution both improved) was later
  re-read by the same group as mostly noise reduction** (`satopaa-2021`). S3 should report both
  decompositions, since they answer different questions.

## Limits
- Scores are on the 0-to-2 scale and standardised within question for the tests; raw levels
  depend on which questions people chose.
- The binned decomposition used unequal ad hoc bins; no interval is given for its parts.
- The tracking condition confounds selection, teaming with other elite forecasters, a title and
  much higher engagement.
- Year 2's no-training group included people given scenario training in Year 1, which the
  authors say works against finding a training effect.
