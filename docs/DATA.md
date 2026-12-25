# The data

Rebuilt by `ml/src/download.py` and `ml/src/prepare.py`. Large files are not in Git. `ml/data/checksums.json` holds the checksum of every download, so a changed file is noticed.

## Sources

| Name in the code | What it is | Messages collected | Language | Licence |
|---|---|---|---|---|
| `imc2025` | Scam SMS reported by the public, from the paper *Fishing for Smishing* (ACM IMC 2025), taken from the cleaned [rasheq/scam-shield-sms](https://huggingface.co/datasets/rasheq/scam-shield-sms) set (no relation to this project) | 9,331 | English | CC BY 4.0 |
| `mishra_soni` | SMS Phishing Dataset by Mishra and Soni, same cleaned set. Mostly ordinary personal SMS, many of them old | 5,092 | English | CC BY 4.0 |
| `ncsu` | Scam SMS published by North Carolina State University, same cleaned set | 1,150 | English | MIT |
| `imc2025_hindi` | Hindi and Hinglish rows of the [original IMC 2025 data](https://github.com/reportsmishing/Smishing-Dataset-IMC25), labelled by hand in `hindi_labels.json` | 89 | Hindi, Hinglish | CC BY 4.0 |
| `bank_format_*` | Indian bank SMS from the test files of ten open-source SMS readers | 461 | English | MIT (all ten) |
| `kavach_synthetic` | [Artificial Indian scam SMS](https://huggingface.co/datasets/rajehsravi332/kavach-india-scam-sms) | 1,021 | English, Hindi, Hinglish | CC BY 4.0 |
| `handwritten` | Written for this project: `ml/data/handwritten.tsv` | 246 | English, Hindi, Hinglish | This repository |

Used only for side experiments: [pirocheto/phishing-url](https://huggingface.co/datasets/pirocheto/phishing-url) (CC BY 4.0) and [fake job postings](https://huggingface.co/datasets/victor/real-or-fake-fake-jobposting-prediction) (CC0).

The ten bank projects are harshsingh-io/indian-bank-sms-parser, TVRCloud/indian-bank-sms-parser, abhirajsinha/omoi-sms-parser, safwanpp/smsledger, NAMAN-VERMA-02/subwatch, theohalden/Tinward, akhilnarang/bank-sms-parser, saurabhgupta050890/transaction-sms-parser, swaraj429/fireflyIII-sms-auto-scanner and PATILYASHH/XPENC. `download.py` pins the exact commit of each.

**Skipped:** datasets that need a login (for example on Kaggle). E-mail, translated and artificially written rows of the cleaned set were also left out.

## Labels: spam is not scam

- **scam (1):** tries to steal money, codes or access.
- **genuine (0):** personal messages, bank alerts, codes, receipts.
- **spam:** real but unwanted advertising. It is neither, so it is not used for training and is reported on its own line.

## Cleaning steps

1. Repair broken characters. Replace phone numbers and e-mail addresses with stand-ins.
2. Remove exact copies (36), copies with different labels (2) and near copies (80).
3. Put similar messages (similarity 0.7 or more) into the same group. A group never crosses from training to test. Groups of more than 100 go to training, so one repeated scam cannot fill the test set.
4. Split with a fixed calculation from each message's own text. Only real messages take part.
5. Remove 96 training rows that are too close to a validation or test message.
6. Remove 363 "scam" rows that read like receipts. People had forwarded ordinary receipts to the collection. This was done in training and validation only. **Test labels were never changed.**
7. Freeze: `ml/data/frozen_test.json` stores the fingerprint of every test message. The script stops if the test set changes.

After cleaning there are 16,803 messages. The model was trained on 11,194 and tuned on 2,051 scam and genuine messages. The test set has 1,388 scams, 965 genuine messages and 172 advertisements.

## Artificial messages

They are marked in the `source` column and used **only for training**. No headline number includes them. They exist because public data has very few Hindi, Hinglish and India-specific scams. In the hand-written file there are more genuine-style messages (137) than scams (108 after removing copies), so the model does not learn "Hindi means scam".

## Weak points, honestly

- **Real Hindi and Hinglish data is tiny:** 66 test messages. Results for them are rough hints.
- Several Indian scam types (UPI, digital arrest, fake tasks) are almost missing from real test data.
- Most scams are from other countries, and their links were replaced by the authors, so the test cannot measure the link rules well.
- The genuine personal messages are old. People write differently now.
- The bank messages are real *formats* with invented values, not real customers' messages.
- Some "scam" rows in the test set are really receipts. In 50 random misses, about 21 looked like that to one reader. This makes recall look worse than it is, but we do not correct it.
- The real Hindi rows were read and labelled before the hand-written examples were written, so the Hindi results may be slightly too good.
- About 48 rows of the IMC data were read before the split.
