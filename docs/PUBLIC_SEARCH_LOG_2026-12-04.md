# Public-source search log — 4 December 2026

Search tool: connected public web search, followed by direct publisher/author/bank-site retrieval. No Scopus, Web of Science or authenticated Google Scholar session was used. This is a targeted continuation search, not an exhaustive systematic review.

| Query actually used | Purpose | Outcome |
|---|---|---|
| `site.vietcombank.com.vn "2022" "Chi phí lãi tiền gửi"` | Find explicit expense scope | Official 2022 annual-report note found; general expense label alone does not establish customer-only scope. No new VCB observations admitted. |
| `site.hdbank.com.vn "2022" "báo cáo tài chính" "quý 3"` | Locate event-quarter statements | Official IR landing identified; its public front-end API supplied the historical archive. |
| `site.hdbank.com.vn filetype:pdf "2022" "hợp nhất" "quý 3"` | Find direct official attachment | Sparse indexed results; official archive retrieval used instead of relying on guessed filenames. |
| `"báo cáo tài chính" "2022" "Trả lãi tiền gửi của khách hàng"` | Search for explicit customer counterparty wording | No adequate primary-source scope evidence accepted. |
| `"báo cáo tài chính" "2022" "chi phí lãi tiền gửi khách hàng"` | Same scope check with alternative label | No adequate primary-source scope evidence accepted. |
| `"Deposit Competition and Financial Fragility" pdf Egan` | Locate legitimate fifth full text | NBER conference manuscript retained, version dated March 2016; final AER metadata checked separately. |
| `"The effects of bank-specific" CASA pdf Nguyen` | Locate registered Vietnam CASA study | Publisher full text/PDF listed; direct full-text retrieval failed. Metadata/abstract evidence retained; no claim of full-text review. |

HDB archive endpoint: `https://hdbank.com.vn/api/investors/thong-tin-nha-dau-tu/bao-cao-tai-chinh`. No login, token or cookie was used. The site's own publicly distributed presentation decoder was reproduced, and both response bytes and decoded archive were retained with hashes. Thirty-one consolidated report variants were inventoried; twenty quarter/half-year/annual sources were selected for feasibility review, not final sample inclusion.
