# Preprocessing

How a raw NetFlow record becomes the 89 numbers the models read. The training pipeline is
`notebooks/01_preprocessing.ipynb` (and `02_data_balancing.ipynb` for the balancing step).
The app does the same transformation for one flow in `detector/preprocess.py`.

## The data

- **NF-BoT-IoT-v2**: 30,420,086 NetFlow records with 43 columns (41 flow features, a binary `Label` and the `Attack` type).
- No duplicate rows were found, so none were removed.
- Five classes: Benign, DDoS, DoS, Reconnaissance, Theft.

## From 41 raw fields to 89 features

| Step | What happens | Features |
|------|--------------|---------:|
| 1. TCP flags | `TCP_FLAGS`, `CLIENT_TCP_FLAGS` and `SERVER_TCP_FLAGS` are bit masks. Each is split into six 0/1 columns (FIN, SYN, RST, PSH, ACK, URG), e.g. `FLOW_SYN`, `CLIENT_ACK`. The raw masks are dropped. | 18 |
| 2. Validity flags | In the dataset `0` often means "not applicable". For `ICMP_TYPE`, `ICMP_IPV4_TYPE`, `DNS_QUERY_ID`, `DNS_QUERY_TYPE`, `DNS_TTL_ANSWER` and `FTP_COMMAND_RET_CODE` we add `<name>_VALID` = 1 when the value is not 0. The raw columns are kept too. | 6 (+6 raw) |
| 3. Log transform | `log1p` on 15 heavy-tailed columns (bytes, packets, durations, per-second bytes, throughput, retransmissions). They become `LOG_<name>`. | 15 |
| 4. Derived features | `RETRANSMIT_IN_RATIO` and `RETRANSMIT_OUT_RATIO` (retransmitted bytes / bytes, 0 when bytes are 0), `FLOW_PKT_SIZE_GAP` (longest - shortest packet) and `IP_PKT_LEN_GAP` (max - min IP length). | 4 |
| 5. Protocol | `PROTOCOL` is one-hot encoded: TCP (6), UDP (17), ICMP (1), IGMP (2), ICMPv6 (58). | 5 |
| 6. Application protocol | `L7_PROTO` keeps its **15 most frequent** values as one-hot columns; every other value goes to one "other" column (`-1`). | 16 |
| 7. Ports | Source and destination ports are bucketed: **well_known** 0-1023, **registered** 1024-49151, **ephemeral** 49152-65535. Each is one-hot encoded. | 6 |
| 8. Kept as they are | TTLs, packet lengths, TCP window sizes and packet-size histogram counts (not transformed, only scaled). | 13 |
| 9. Scaling | See below. | |

**Total: 89 features.** The exact list and order is saved in `artifacts/feature_names.json`.

## Scaling

Scalers were **fitted on the training split only** and then applied to validation and test, so no information leaks
from the test set.

| Scaler | Columns | Why |
|--------|---------|-----|
| `RobustScaler` (median / IQR) | 15: TTLs, packet lengths, TCP window sizes, packet-size histograms, the two gap features | values with outliers |
| `StandardScaler` | 17: the 15 `LOG_*` columns and the two retransmission ratios | roughly bell-shaped after `log1p` |
| none | 57: 0/1 flags, one-hot columns, validity flags and the raw protocol-specific fields | already 0/1 or categorical |

## Train / validation / test split

A **stratified 70 / 15 / 15** split, so every class keeps the same share in each part:

| Split | Rows |
|-------|-----:|
| Train | 21,294,060 |
| Validation | 4,563,013 |
| Test | 4,563,013 |

## The classes are very unbalanced

| Class | Training rows | Share |
|-------|--------------:|------:|
| DDoS | 9,996,181 | 46.9 % |
| DoS | 9,551,540 | 44.9 % |
| Reconnaissance | 1,654,112 | 7.8 % |
| Benign | 90,606 | 0.43 % |
| Theft | 1,621 | 0.008 % |

## Balancing (Notebook 2)

Only the **training** split is balanced. Validation and test keep the real distribution, so the scores are honest.

| Class | Before | After | How |
|-------|-------:|------:|-----|
| DDoS | 9,996,181 | 9,000,000 | real rows removed (no synthetic data) |
| DoS | 9,551,540 | 8,999,998 | real rows removed |
| Reconnaissance | 1,654,112 | 1,654,112 | unchanged |
| Benign | 90,606 | 3,000,000 | **2,909,394 synthetic rows** made with a TVAE |
| Theft | 1,621 | 50,000 | **48,379 synthetic rows** made with a TVAE |

The synthetic rows were checked: a classifier trained to tell real from synthetic scored an AUC of 0.669 for Benign
and 0.783 for Theft, both below the 0.85 warning level, so the synthetic rows are hard to tell from real ones.
Even so, most Benign and Theft rows the models saw in training are synthetic, which is a limitation worth remembering.

## The same transformation inside the app

`detector/preprocess.py` repeats these steps for any raw flow using the saved files in `artifacts/`, so a flow typed
into the website is transformed exactly like the training data. A few details:

- Missing columns in an uploaded CSV are treated as `0`, and the app warns when columns are missing.
- An `L7_PROTO` value outside the top 15 goes to the "other" column.
- `L7_PROTO` values are matched at float32 precision (the training column is named `L7PROTO_5.125999927520752`,
  not `L7PROTO_5`).
- Some ports in the dataset are stored as negative numbers. They fall in no port bucket (all port columns are 0),
  the same as in training.
- `tests/test_preprocess.py` checks the output against the Notebook 1 reference code, and
  `tests/test_preprocess_edge.py` covers the edge cases above.
