# Human reference samples

This study used the released human span annotations from the RAGTruth QA test split. The repository revision, raw file URLs and digests, source IDs, response IDs and JSONL row numbers for each draw are in [ragtruth-sources.json](ragtruth-sources.json). It contains metadata only. [Primary study, sections 3.3–3.4](https://aclanthology.org/2024.acl-long.585/) · [Original corpus](https://github.com/ParticleMedia/RAGTruth/tree/c103204b9ce28d6bbad859304bf30de72b8ed8fe)

Every response was independently reviewed by two annotators. A reviewed response with an explicit empty label array counts as USABLE for factual support. A response with one or more human marks counts as UNSUPPORTED if every mark is an evident conflict or evident baseless information, exactly matches its response character offsets, and lacks true implicit_true and due_to_null flags. Ineligible or missing annotation data supplies no gold label. The protocol does not grade material omissions or check independent world truth. The generated answers are the model's work; the span annotations are the human contribution.

Join the two JSONL files on source_id. Keep QA/MARCO test responses marked good with a nonempty question, 1–2,000 characters in the full passage string and 50–800 in the full answer. For draw N, sort the eligible rows by the hexadecimal SHA-256 digest of the UTF-8 string formed by concatenating `ragtruth-human-vN|` and the response ID, breaking ties by numeric response ID. Visit in order, skipping a taken source or a full stratum. The blind card ID is H plus the first 12 hex digits of SHA-256 of `ragtruth-card-vN|` concatenated with the response ID.

| Draw | Salt version | Clean / defective | Additional exclusions |
| --- | --- | --- | --- |
| Initial | v1 | 6 / 6 | One response per source |
| Fresh sample after rubric revision | v2 | 6 / 6 | All initial source IDs |
| Final independent-source sample | v3 | 15 / 15 | All prior response, source and card IDs, plus duplicates in questions, packets or answers across either previous constructed or human bank and among selected cards |

For v3, compare text within the corresponding field after Unicode casefolding and removing every non-alphanumeric character. The preparer of v3 had seen earlier aggregate results and the first example label pair per stage/cohort while checking the public metadata schema. The fixed selection algorithm reads identifiers, card text and original human annotation labels, with no access to earlier predictions, errors or rationales. Each draw uses different original sources; the rubric development retest reuses the initial draw.

The underlying QA passages originate from MS MARCO. Check its noncommercial research terms and obtain source data from the upstream providers. The release does not redistribute their original passages or the generated QA answers. [RAGTruth repository license](https://github.com/ParticleMedia/RAGTruth/blob/c103204b9ce28d6bbad859304bf30de72b8ed8fe/LICENSE) · [MS MARCO terms](https://microsoft.github.io/msmarco/Notice.html)
