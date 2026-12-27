# What a parcel match gets wrong in Norfolk

**A parcel number can connect different jobs.** A review of 2,874 distinct Norfolk permit numbers issued from September through November 2026 found 27,751 possible permit and inspection pairs when records were joined on the parcel identifier alone. Of those, 23,927 pairs had different permit numbers. The remaining 3,824 pairs agreed on the permit number.

These are event pairs, not 27,751 jobs. Two permits on one site may be related to the same project. A common parcel does not prove that an inspection applies to the specific permit under review.

## How this changes a contractor's check

In this sample, use the issuing jurisdiction and the permit number to identify the job before checking the parcel, inspection scope and outstanding steps. Preserve the trade component. An approved step alone is insufficient to establish final acceptance of an entire project, permission to occupy a site or payment.

A second counting issue affects dashboards. There were 452 permits with both a plan review and an inspection in the selected data. A direct join of all corresponding reviews to all inspections produced 3,152 combinations. Count each event stream separately before reporting a count of permits.

## Reproduce the arithmetic offline

Run `python3 -I -B replay.py` in this folder. The public [frequency table](data/permit_frequency.csv) groups the data into 457 combinations of counts. Each row tells how many permits had the stated counts. It contains no listing, permit or parcel identifiers.

For each row let p be the number of permits, i the number of inspections on the same permit, s the number of inspections on the same parcel and r the number of plan reviews on that permit.

| Measure | Sum across frequency rows | Result |
|---|---|---:|
| Issued permit numbers | p | 2,874 |
| Matching permit and inspection pairs | p times i | 3,824 |
| Parcel-only pairs | p times s | 27,751 |
| Different permit numbers | p times (s minus i) | 23,927 |
| Permit numbers with both streams | p when i and r are positive | 452 |
| All review and inspection combinations | p times i times r | 3,152 |

The subtraction is valid here because a separate check on the source rows found that every exact permit match also agreed on parcel. That condition is data-dependent. Retest it on each new extract. These counts measure potential linkage errors under an overly broad rule. They do not assert that the city, a contractor or a software vendor made those errors.

## Public sources and time limits

City of Norfolk, Virginia, Open Data Portal. Observations checked 27 December 2026. [The date filters and count requests](data/source_windows.json) describe the three extracts. The current endpoints may return revised results.

- [Permits](https://data.norfolk.gov/d/fahm-yuh4). Issue date from September 1 through November 30, 2026. The 2,874 distinct permit numbers spanned 1,869 parcel identifiers.
- [Inspections](https://data.norfolk.gov/d/ihzr-5x5n). At least one request, scheduled or completion date from September 1 through December 26, 2026, and a permit number present. The extract contained 9,160 rows, including inspections on permits outside the issue cohort.
- [Plan reviews](https://data.norfolk.gov/d/dhk3-hr4y). Due or completed from January 1 through December 26, 2026. The 12,887 source rows include other applications.

Within the jurisdiction, compare permit numbers as exact identifiers. For reviews compare the permit number against the permit or land-use application reference. Count same-parcel inspections separately. The source has specialized status values and an event can occur outside a selected window. Absence from the window is inconclusive. No contractor names, private files or individual property records are needed to replay the table.
