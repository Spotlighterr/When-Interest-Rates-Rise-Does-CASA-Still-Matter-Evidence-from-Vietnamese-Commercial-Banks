# CASA Phase 2 execution status — 2 December 2026

## Authorization and scope

The researcher authorized end-to-end Phase 2 execution: lawful source acquisition,
accounting audit, data preparation, Stata execution, robustness, research writing,
and a replication package. Preserve the registered title and all v3 handoff files.
No empirical findings may be written before validated data and real outputs exist.

## Access confirmed in this session

- All 73 original files were inspected, including all regular members of 18 ZIPs.
  PDF text was compared with DOCX counterparts; both course screenshots viewed.
- Original package manifest: 72 checked files, zero hash mismatches.
- Local Git checkpoint created before new work; repository has no configured remote.
- Public original TCB Q2/Q3 2022 and VPB Q3 2022 PDFs downloaded successfully.
- Python 3.13 and Git are available. A project-specific environment is installed and
  pinned; the default Python 3.14 installation has incomplete standard-library paths.
- Stata 17 was not found in PATH, Program Files, Downloads, Local/Programs or the
  inspected D:/Another and D:/Data paths. The researcher clarified they are only now
  downloading it. Do not inherit the old claim that it was already locally installed.
- Researcher clarified FiinPro access starts on Saturday 5 December 2026 and is
  exclusively through UltraViewer. No authenticated FiinPro data were queried here.
  No guarantee has been made about agent control of the remote desktop.

## Original-file contradictions

- Workbook v4 expense_feasibility_queue still says VPB Q3 report not found, while its
  source_inventory sheet and the separate queue CSV say it was located.
- Execution-status DOCX describes absence of Stata in the old builder environment;
  that is not a current-machine test.
- Teacher says AI disclosure was absent in the reviewed copy; saved corrected
  TCHE442 proposal contains it. Which version was submitted remains unverified.
- Deadline screenshot contains “tối chủ nhật tuần này”, not a literal 22 November
  date or proof that the teacher acknowledged the individual's submission.
- Historical bank_panel annual values are old claims awaiting bank-PDF verification.

## Current acquisition findings

TCB Q2 and Q3 PDFs contain extractable text. The original PDF reconfirms Note 26:
6M deposit expense 3,553,426 and 9M deposit expense 5,757,423 VND million. The
difference is 2,203,997, but the counterparty scope remains unresolved. Q2 Note 19
contains corporate/individual deposit breakdowns. VPB Q2/Q3 scanned reports were
OCRed locally and the relevant original page images checked visually: 6M expense
5,732,302 and 9M expense 9,260,797 VND million, giving Q3 flow 3,528,495. VPB scope
also remains unknown. There are 28 immutable transcribed lines and four pilot
bank-quarters; Python integrity and arithmetic checks pass. MB website requests reset or time out;
no MB Q3 original source has yet been downloaded in this session.

The original v6 do-file is unchanged. A targeted v7 candidate addresses input
conversion, negative-flow handling and empty endpoint paths. It remains unexecuted;
see `docs/STATA_V7_REVIEW_2026-12-02.md`. The runtime detector ran and returned
`NOT_FOUND`; no Stata calculation or regression ran.

## Next execution sequence

1. Finish the TCB/VPB Q2/Q3 accounting audit and obtain MB original reports.
2. Record raw line-level values, publication dates, notes, printed/PDF pages, units,
   counterparty scope and transformation lineage; keep missing fields missing.
3. Check pilot comparability and feasibility before expanding the bank-quarter panel.
4. Test installed Stata in isolation when available; preserve actual exit codes/logs.
5. Run inference only after model-specific data gates pass. Write report Results from
   actual estimates, not the preanalysis manuscript or promised sample size.

No regression or final Phase 2 report is complete.
