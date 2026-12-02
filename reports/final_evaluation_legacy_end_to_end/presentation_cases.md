# Presentation cases

Selection rule: first case in the fixed test order for each listed outcome, with duplicate cases removed. Examples do not estimate aggregate performance or isolate a causal effect of the Verifier.

## C49: False-alarm example

- **Fixed SQL**: status=stopped; full pass=False; detection=U-; cause=None; driver=None. [Report](../../runs/final_holdout_20261130/sql_playbook/C49/report.md) · [Queries](../../runs/final_holdout_20261130/sql_playbook/C49/queries.json) · [Events](../../runs/final_holdout_20261130/sql_playbook/C49/events.json)
- **Single agent**: status=completed; full pass=False; detection=FP; cause=category_return_spike; driver={'dimension': 'category', 'value': 'Shorts'}. [Report](../../runs/final_holdout_20261130/single_agent/C49/report.md) · [Queries](../../runs/final_holdout_20261130/single_agent/C49/queries.json) · [Events](../../runs/final_holdout_20261130/single_agent/C49/events.json)
- **Two agents**: status=failed_checks; full pass=False; detection=U-; cause=mix_shift; driver={'dimension': 'country', 'value': 'Belgium'}. [Report](../../runs/final_holdout_20261130/multi_agent/C49/report.md) · [Queries](../../runs/final_holdout_20261130/multi_agent/C49/queries.json) · [Events](../../runs/final_holdout_20261130/multi_agent/C49/events.json)

Recorded verifier reviews:

```json
[
  {
    "decision": "pass",
    "issues": [],
    "required_queries": []
  },
  {
    "decision": "pass",
    "issues": [],
    "required_queries": []
  }
]
```

## C05: Missed-anomaly example

- **Fixed SQL**: status=stopped; full pass=False; detection=U+; cause=None; driver=None. [Report](../../runs/final_holdout_20261130/sql_playbook/C05/report.md) · [Queries](../../runs/final_holdout_20261130/sql_playbook/C05/queries.json) · [Events](../../runs/final_holdout_20261130/sql_playbook/C05/events.json)
- **Single agent**: status=completed; full pass=False; detection=FN; cause=no_anomaly; driver=None. [Report](../../runs/final_holdout_20261130/single_agent/C05/report.md) · [Queries](../../runs/final_holdout_20261130/single_agent/C05/queries.json) · [Events](../../runs/final_holdout_20261130/single_agent/C05/events.json)
- **Two agents**: status=completed; full pass=False; detection=FN; cause=no_anomaly; driver=None. [Report](../../runs/final_holdout_20261130/multi_agent/C05/report.md) · [Queries](../../runs/final_holdout_20261130/multi_agent/C05/queries.json) · [Events](../../runs/final_holdout_20261130/multi_agent/C05/events.json)

Recorded verifier reviews:

```json
[
  {
    "decision": "pass",
    "issues": [],
    "required_queries": []
  }
]
```

## C12: Two-agent success where single-agent did not fully pass

- **Fixed SQL**: status=stopped; full pass=False; detection=U+; cause=None; driver=None. [Report](../../runs/final_holdout_20261130/sql_playbook/C12/report.md) · [Queries](../../runs/final_holdout_20261130/sql_playbook/C12/queries.json) · [Events](../../runs/final_holdout_20261130/sql_playbook/C12/events.json)
- **Single agent**: status=failed_checks; full pass=False; detection=U+; cause=channel_traffic_drop; driver={'dimension': 'traffic_source', 'value': 'Facebook'}. [Report](../../runs/final_holdout_20261130/single_agent/C12/report.md) · [Queries](../../runs/final_holdout_20261130/single_agent/C12/queries.json) · [Events](../../runs/final_holdout_20261130/single_agent/C12/events.json)
- **Two agents**: status=completed; full pass=True; detection=TP; cause=channel_traffic_drop; driver={'dimension': 'traffic_source', 'value': 'Facebook'}. [Report](../../runs/final_holdout_20261130/multi_agent/C12/report.md) · [Queries](../../runs/final_holdout_20261130/multi_agent/C12/queries.json) · [Events](../../runs/final_holdout_20261130/multi_agent/C12/events.json)

Recorded verifier reviews:

```json
[
  {
    "decision": "revise",
    "issues": [
      "Missing channel-level session data to confirm traffic drop (need get_sessions to pair revenue with sessions). The current results show per-channel revenue changes but do not prove a traffic/attribution drop without sessions data."
    ],
    "required_queries": [
      "get_sessions"
    ]
  },
  {
    "decision": "pass",
    "issues": [],
    "required_queries": []
  }
]
```

## C39: Single-agent success where two-agent did not fully pass

- **Fixed SQL**: status=stopped; full pass=False; detection=U+; cause=None; driver=None. [Report](../../runs/final_holdout_20261130/sql_playbook/C39/report.md) · [Queries](../../runs/final_holdout_20261130/sql_playbook/C39/queries.json) · [Events](../../runs/final_holdout_20261130/sql_playbook/C39/events.json)
- **Single agent**: status=completed; full pass=True; detection=TP; cause=country_cancel_spike; driver={'dimension': 'country', 'value': 'Japan'}. [Report](../../runs/final_holdout_20261130/single_agent/C39/report.md) · [Queries](../../runs/final_holdout_20261130/single_agent/C39/queries.json) · [Events](../../runs/final_holdout_20261130/single_agent/C39/events.json)
- **Two agents**: status=failed_checks; full pass=False; detection=U+; cause=mix_shift; driver={'dimension': 'country', 'value': 'Japan'}. [Report](../../runs/final_holdout_20261130/multi_agent/C39/report.md) · [Queries](../../runs/final_holdout_20261130/multi_agent/C39/queries.json) · [Events](../../runs/final_holdout_20261130/multi_agent/C39/events.json)

Recorded verifier reviews:

```json
[
  {
    "decision": "pass",
    "issues": [],
    "required_queries": []
  },
  {
    "decision": "pass",
    "issues": [],
    "required_queries": []
  }
]
```

## C09: Unresolved two-agent run

- **Fixed SQL**: status=stopped; full pass=False; detection=U+; cause=None; driver=None. [Report](../../runs/final_holdout_20261130/sql_playbook/C09/report.md) · [Queries](../../runs/final_holdout_20261130/sql_playbook/C09/queries.json) · [Events](../../runs/final_holdout_20261130/sql_playbook/C09/events.json)
- **Single agent**: status=completed; full pass=False; detection=TP; cause=channel_traffic_spike; driver={'dimension': 'traffic_source', 'value': 'Display'}. [Report](../../runs/final_holdout_20261130/single_agent/C09/report.md) · [Queries](../../runs/final_holdout_20261130/single_agent/C09/queries.json) · [Events](../../runs/final_holdout_20261130/single_agent/C09/events.json)
- **Two agents**: status=failed_checks; full pass=False; detection=U+; cause=no_anomaly; driver={'dimension': 'country', 'value': 'China'}. [Report](../../runs/final_holdout_20261130/multi_agent/C09/report.md) · [Queries](../../runs/final_holdout_20261130/multi_agent/C09/queries.json) · [Events](../../runs/final_holdout_20261130/multi_agent/C09/events.json)

Recorded verifier reviews:

```json
[
  {
    "decision": "pass",
    "issues": [],
    "required_queries": []
  },
  {
    "decision": "pass",
    "issues": [],
    "required_queries": []
  }
]
```
