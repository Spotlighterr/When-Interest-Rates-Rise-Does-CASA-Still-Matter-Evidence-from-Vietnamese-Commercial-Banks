"""Author the English 15-minute speaker notes and Vietnamese study companion."""
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'outputs/handoff/20261210_v1'

SLIDES=[
dict(title='When Interest Rates Rise, Does CASA Still Matter?',kind='cover',seconds=30,
notes='''OPENING - 30 seconds
Good morning. My name is Vu Duc Huy. This study asks whether Vietnamese commercial banks with more CASA before the 2022 interest-rate increases retained a funding-cost advantage and more non-term deposits. I use twenty banks and quarterly observations from 2021 to 2024. The central distinction is between having a lower funding-cost level and experiencing a smaller increase when rates rise.
TRANSITION: I will start with the question and the main answer.'''),
dict(title='A lower cost level does not establish stronger protection',kind='summary',seconds=45,
notes='''MAIN MESSAGE - 45 seconds
The paper provides a measurement-aware answer. Higher-CASA banks have lower average funding-cost levels in the descriptive data. However, the main regressions do not establish that their costs rose less or that their non-term balances were retained more strongly. The additional quarterly expense data also give different answers when I change the accounting measure. This is why the conclusion is cautious: the evidence describes associations, rather than a causal effect of CASA or monetary policy.
EMPHASIS: Lower levels and smaller changes are different claims.
TRANSITION: The motivation comes from the deposit-franchise literature.'''),
dict(title='From deposit-franchise theory to a Vietnamese bank panel',kind='literature',seconds=50,
notes='''LITERATURE AND GAP - 50 seconds
Drechsler, Savov, Schnabl and Wang connect the value of cheap deposit relationships with the risk of deposit departures. Earlier deposits-channel research explains why deposit rates and quantities may adjust differently when market rates change. My contribution is narrower than the foundation paper. I examine bank-quarter accounting evidence in Vietnam, using pre-event CASA exposure and both cost and quantity outcomes. I do not estimate a structural franchise value, depositor-level switching, or insured-versus-uninsured run risk. This boundary matters when comparing the results with the original paper.
TRANSITION: These ideas lead to two directional hypotheses.'''),
dict(title='Two directional hypotheses link funding costs and balances',kind='hypotheses',seconds=50,
notes='''HYPOTHESES - 50 seconds
CASA refers to current and savings accounts, although the operational non-term measures in these data are not uniformly savings-inclusive. Economically, a larger base of low-paid transactional deposits can lower the average cost of funding. H1 predicts that greater initial CASA is associated with a smaller subsequent cost increase, so the cost interaction should be negative. H2 predicts a smaller decline or stronger growth in non-term balances, so the log-balance interaction should be positive. These are separate predictions. A falling CASA ratio alone cannot prove that deposits left the bank.
TRANSITION: I next describe the sample supporting these tests.'''),
dict(title='Twenty banks contribute 320 quarterly observations',kind='sample',seconds=50,
notes='''SAMPLE AND DATA - 50 seconds
The estimation panel contains twenty commercial banks with branch operations, observed for sixteen quarters from 2021Q1 through 2024Q4. This gives three hundred and twenty bank-quarter observations. The collection inventory was broader, but VietABank did not meet the prespecified baseline-coverage rule. Agribank was excluded by the researcher's sample decision. Initial exposure is calculated from observed 2020 CASA ratios, requiring at least three valid quarters. FiinPro workbooks provide the main panel, and published statements support source and accounting checks. The number of audited workbook cells is not the regression sample size.
TRANSITION: The most important data issue is what each variable actually measures.'''),
dict(title='Four measures answer different accounting questions',kind='measurement',seconds=60,
notes='''MEASUREMENT - 60 seconds
The main cost variable is a provider-reported trailing-twelve-month average funding-cost proxy. Its coverage is broader than customer deposits, so I do not call it a customer-only quarterly deposit rate. The quantity outcome is the log of reported non-term customer deposits. The operational definition may differ across banks, particularly for non-term savings. The new quarterly NB151 series supplies deposit-interest expense amounts. Expense counterparty scope remains unresolved for nineteen banks. Finally, expense divided by average assets is an annualized accounting burden. Changing the denominator changes the economic question; it does not create an observed deposit price.
TRANSITION: The timing definitions also need to be interpreted carefully.'''),
dict(title='The episode includes tightening and early adjustment',kind='timeline',seconds=50,
notes='''EVENT WINDOWS - 50 seconds
There are three comparison windows. The reference window is 2021Q1 to 2022Q2. The episode window is 2022Q3 to 2023Q2, and the later window is 2023Q3 to 2024Q4. The State Bank increased policy rates in late September and again in October 2022. Rate cuts then began in March 2023. Therefore, the episode is not a period of uninterrupted tightening. It includes the initial shock and subsequent adjustment. I use these as operational accounting windows rather than clean policy experiments.
TRANSITION: The model compares exposure-related changes across these windows.'''),
dict(title='The model compares changes per ten percentage points of initial CASA',kind='model',seconds=65,
notes='''MODEL AND INFERENCE - 65 seconds
Exposure is the average reported CASA ratio in 2020, expressed in units of ten percentage points. Bank fixed effects absorb persistent differences in levels, and quarter fixed effects absorb shocks common to all banks. The two interaction coefficients describe exposure-related changes in the episode and later windows relative to the reference window. The baseline does not estimate a common aggregate policy effect because quarter effects absorb the shared time variation. I cluster inference by bank. With only twenty clusters, I also report null-imposed wild-cluster bootstrap p-values using Webb weights and nine thousand nine hundred and ninety-nine draws. These methods improve inference, but they cannot repair confounding or failed pretrends.
TRANSITION: First, consider the descriptive cost levels.'''),
dict(title='The descriptive CASA advantage is visible in cost levels',kind='levels',seconds=50,
notes='''DESCRIPTIVE COST LEVELS - 50 seconds
This chart divides banks once at the median of their 2020 CASA exposure, producing ten higher- and ten lower-exposure banks. In the reference window, the mean TTM cost proxy is about 3.318 percent for the higher-CASA group and 4.763 percent for the lower-CASA group. Both groups then experience higher costs. Their increases are about 0.344 and 0.236 percentage points in the episode window. The higher-CASA group still has a lower level, but that does not mean its increase is smaller. The chart is descriptive; the regression uses continuous exposure.
TRANSITION: The main estimates make that distinction explicit.'''),
dict(title='Main estimates do not establish funding or retention protection',kind='main_results',seconds=75,
notes='''MAIN RESULTS - 75 seconds
For H1, the episode interaction is positive 0.0881 percentage points per ten-percentage-point difference in baseline CASA. The wild-bootstrap p-value is 0.318. Its sign is opposite to H1's negative prediction, but the estimate is imprecise. I therefore do not claim a statistically established positive cost penalty, and I do not claim a protective effect. For H2, the coefficient is positive 0.0250 log points, which corresponds to approximately 2.53 percent. Its wild-bootstrap p-value is 0.424. The sign is consistent with stronger balances, but the evidence is insufficient to establish that relationship. Insignificance does not prove that the true effects are exactly zero.
TRANSITION: The CASA-share result answers a different question.'''),
dict(title='A falling CASA share is not the same as a deposit outflow',kind='ratio',seconds=45,
notes='''RATIO VERSUS QUANTITY - 45 seconds
The secondary CASA-share interaction is negative 1.364 percentage points in the episode window, with a wild-bootstrap p-value of 0.057. The later interaction is also negative. I treat this evidence as exploratory. The ratio can fall because term deposits grow more quickly, even if non-term balances increase. Reported CASA definitions also vary. Consequently, the ratio result cannot substitute for the absolute balance test, and it cannot identify how much of a cost change comes from composition rather than repricing within deposit categories.
TRANSITION: Quarterly expense information adds useful evidence, but the measurement distinction remains.'''),
dict(title='Quarterly expense results depend on the accounting measure',kind='quarterly',seconds=75,
notes='''QUARTERLY EXTENSION - 75 seconds
The new exports provide three hundred and twenty positive quarterly expense observations. Controlling for average customer plus interbank deposits, the log-expense interaction is positive 0.0660, with a wild-bootstrap p-value of 0.082. This is about 6.82 percent as a conditional expense association. In contrast, the annualized expense-to-assets interaction is negative 0.1075 percentage points, with a wild-bootstrap p-value of 0.048. That negative estimate loses significance when I exclude eight bank-years with quarterly-sum versus annual discrepancies: it becomes about negative 0.0779, with p equal to 0.123. These outcomes are not interchangeable deposit rates. Contemporary volume controls also make the estimates conditional associations rather than total causal effects.
TRANSITION: Pre-event diagnostics are an additional reason for caution.'''),
dict(title='Cost differences already existed before the episode',kind='diagnostics',seconds=75,
notes='''PRE-EVENT DIAGNOSTICS - 75 seconds
The event-study plot compares each quarter with 2022Q2. The confidence intervals shown here use conventional bank-clustered inference. For the TTM cost outcome, the joint test of five pre-event interactions gives a p-value of 0.0078. A pre-period placebo with an artificial break also rejects zero, with p equal to 0.0275. This means exposure-related cost dynamics were already present before the actual episode. The quarterly log-expense and burden specifications also show pretrend problems. For log balances, the pretrend p-value is 0.160, but failure to reject is not proof of parallel trends. These diagnostics prevent a causal interpretation of the cost interaction.
TRANSITION: I also check how sensitive the results are to alternative specifications and accounting scope.'''),
dict(title='Sensitivity checks qualify the result; STB illustrates scope matching',kind='robustness',seconds=60,
notes='''ROBUSTNESS AND ACCOUNTING EXAMPLE - 60 seconds
The paper considers alternative 2021 exposure, year-on-year transformations, lagged controls, leave-one-bank-out estimates, definition-sensitive exclusions, and reconciliation exclusions. The baseline conclusion remains that robust protection is not established; the additional cost results depend on the chosen measure and sample. The Sacombank illustration matches all-deposit expense with customer plus interbank deposit balances over half-years. Its annualized accounting costs rise from about 3.6031 percent in 2022H1 to 6.3710 percent in 2023H1, then fall to 3.7675 percent in 2024H2. This is a single-bank accounting illustration, not a customer-only rate or a twenty-bank causal result.
TRANSITION: I will finish by stating what remains unidentified.'''),
dict(title='The missing mechanism requires more specific data',kind='limits',seconds=60,
notes='''LIMITATIONS AND NEXT DATA - 60 seconds
Three limits are central. First, non-term definitions and deposit-expense scope are not fully comparable across banks. Second, the small bank sample, pre-event dynamics, the SCB episode and corporate-bond stress limit causal identification. Third, the proposed composition-versus-repricing decomposition requires realized rates for non-term and other deposits, together with compatible average balances. Those inputs are not available across the panel. Comparable corporate-deposit shares are also missing. More observations alone would not solve an unclear numerator or supply missing category prices. The conclusion states that these design requirements remain unmet.
TRANSITION: Here is the final answer to the research question.'''),
dict(title="CASA's level advantage is visible; resilience is not robustly established",kind='conclusion',seconds=60,
notes='''CONCLUSION - 60 seconds
My final answer has three parts. Higher initial CASA is associated with lower funding-cost levels in the descriptive data. The main bank-quarter regressions do not establish a smaller cost increase or stronger balance retention during the episode. The quarterly extension shows that conclusions depend on accounting scope, normalization and reconciliation choices. The paper therefore contributes a documented comparison of observable bank funding indicators, while remaining explicit about what those indicators cannot identify. I would strengthen the study with comparable deposit-category rates, average balances and depositor-composition data, together with a stronger identification strategy. Thank you. I am happy to discuss the measurement definitions, the pretrend evidence, or the numerical interpretation.
FINAL REMINDER: Do not describe the findings as proof that CASA has no value.'''),
]
assert len(SLIDES)==16 and sum(s['seconds'] for s in SLIDES)==900
for i,s in enumerate(SLIDES,1):s['number']=i;s['notes_language']='English'
(OUT/'presentation_content.json').write_text(json.dumps(SLIDES,ensure_ascii=False,indent=2),encoding='utf-8')

GUIDE='''# Tài liệu học và bảo vệ bài nghiên cứu CASA

Đề tài: When Interest Rates Rise, Does CASA Still Matter? Evidence from Vietnamese Commercial Banks

Tác giả: Vũ Đức Huy. Môn TCHE442(2627-HK1)GD2.2. Nhóm 2, nộp cá nhân.

Tài liệu này giải thích bằng tiếng Việt nội dung của bản báo cáo đã chốt. Các số kết quả lấy từ báo cáo, CSV kết quả và log R đã chạy. Ví dụ giả định được ghi rõ là minh họa, không phải dữ liệu của ngân hàng. Lời nhắc thuyết trình trong PowerPoint được viết bằng tiếng Anh theo yêu cầu của bạn.

## 1. Nếu chỉ có năm phút để ôn

Câu hỏi của bài: ngân hàng Việt Nam có CASA cao trước đợt tăng lãi suất năm 2022 có giữ được lợi thế chi phí vốn và lượng tiền gửi không kỳ hạn tốt hơn không?

Câu trả lời phải nhớ: nhóm CASA cao có chi phí vốn bình quân thấp hơn trong số liệu mô tả. Tuy nhiên, điều đó không đồng nghĩa chi phí của họ tăng ít hơn khi lãi suất thay đổi. Hồi quy chính chưa xác lập được sự bảo vệ về chi phí hay khả năng giữ số dư tiền gửi. Các thước đo chi phí bổ sung cho kết luận khác nhau, và kiểm định trước sự kiện ngăn cách diễn giải nhân quả.

Sáu mốc cần thuộc: 20 ngân hàng; 320 quan sát; mẫu 2021Q1-2024Q4; CASA nền là trung bình năm 2020; episode là 2022Q3-2023Q2; kết quả H1 là +0.0881 điểm phần trăm với wild p=0.318, H2 là +0.0250 log với wild p=0.424.

Ba giới hạn không được nói thiếu: chi phí TTM không phải lãi suất tiền gửi khách hàng riêng từng quý; không đủ dữ liệu để phân rã cơ cấu so với tái định giá; chưa có kiểm soát tỷ trọng tiền gửi doanh nghiệp tương thích. Đây là các yêu cầu thiết kế chưa giải quyết được, không phải những phần đã hoàn thành dưới một tên khác.

Câu trả lời tiếng Anh ngắn: Higher-CASA banks have lower observed funding-cost levels, but the evidence does not robustly establish smaller cost increases or stronger balance retention during the episode.

## 2. Đọc đề tài theo ngôn ngữ thông thường

Ngân hàng nhận tiền gửi, huy động các nguồn vốn khác rồi dùng vốn để cho vay và đầu tư. Ngân hàng phải trả chi phí để huy động vốn. CASA thường gắn với tiền trong tài khoản thanh toán và các khoản tiết kiệm có thể rút linh hoạt, thường được trả lãi thấp hơn tiền gửi có kỳ hạn. Nhiều tiền gửi giá rẻ có thể làm chi phí vốn bình quân thấp hơn.

Khi lãi suất thị trường tăng, khách hàng có thể chuyển tiền sang tiền gửi kỳ hạn hoặc sang ngân hàng khác để có lợi tức cao hơn. Do đó, lợi thế CASA vừa có thể tạo đệm chi phí, vừa có thể bị bào mòn bởi điều chỉnh cơ cấu tiền gửi. Bài nghiên cứu hỏi xem ngân hàng có CASA nền cao có thực sự chống chịu tốt hơn trong diễn biến đó hay không.

Hai ví dụ MINH HỌA, không phải số liệu ngân hàng: ngân hàng A có chi phí vốn từ 3% lên 4%, ngân hàng B từ 5% lên 5.5%. A vẫn rẻ hơn B ở cuối kỳ, nhưng mức tăng của A là 1 điểm phần trăm, lớn hơn mức tăng 0.5 điểm của B. Vì vậy, không thể nhìn mức chi phí thấp rồi kết luận A chống chịu tốt hơn.

Trong bài, chi phí vốn là biến đo lường kế toán. Bài không theo dõi quyết định từng người gửi tiền và không ước lượng giá trị kinh tế đầy đủ của quan hệ tiền gửi.

## 3. Bài nền và khoảng trống nghiên cứu

Bài nền là Deposit Franchise Runs của Drechsler, Savov, Schnabl và Wang, công bố trên The Journal of Finance năm 2026, tập 81 số 3, trang 1573-1617. Ý tưởng quan trọng là quan hệ tiền gửi giá rẻ có giá trị, nhưng giá trị ấy có thể suy yếu khi người gửi tiền rút hoặc chuyển tiền.

Không nói bài CASA đã lặp lại toàn bộ mô hình cấu trúc của bài nền. Bài nền phân biệt các nhóm tiền gửi và cơ chế rút tiền trong bối cảnh dữ liệu của họ. Bài Việt Nam sử dụng báo cáo kế toán theo ngân hàng-quý. Không có dữ liệu người gửi tiền cá nhân, không có phân biệt được bảo hiểm/không được bảo hiểm tương đương, và không tính trực tiếp giá trị franchise.

Nghiên cứu Deposits Channel of Monetary Policy năm 2017 là cầu nối gần hơn với cơ chế lãi suất tiền gửi và lượng tiền gửi. Nghiên cứu Banking on Deposits năm 2021 giúp giải thích quan hệ giữa huy động rẻ và rủi ro lãi suất. Các nghiên cứu Việt Nam về CASA, lượng tiền gửi và truyền dẫn lãi suất tạo bối cảnh trong nước.

Khoảng trống của bài gồm ba ý: có cơ sở quốc tế về quan hệ tiền gửi giá rẻ; bối cảnh Việt Nam năm 2022 có cú sốc lãi suất và áp lực tài chính đồng thời; cần đối chiếu CASA trước sự kiện với cả chi phí và số dư tiền gửi, sử dụng định nghĩa đo lường minh bạch. Không tuyên bố là bài đầu tiên tuyệt đối trên thế giới hay tại Việt Nam.

Đóng góp thực tế của bài là bộ so sánh có nguồn, chỉ tiêu chi phí và lượng, kiểm định chẩn đoán, cùng phân tích nhạy cảm với phạm vi kế toán. Kết quả chưa cho phép khẳng định cơ chế giá rẻ hay nhân quả chính sách.

## 4. Hai giả thuyết H1 và H2

H1 dự đoán ngân hàng có CASA nền cao sẽ có mức tăng chi phí vốn nhỏ hơn trong cửa sổ episode. Nếu biến phụ thuộc là chi phí vốn và phơi nhiễm CASA tăng theo chiều dương, hệ số tương tác dự đoán phải âm.

H2 dự đoán ngân hàng có CASA nền cao sẽ có số dư tiền gửi không kỳ hạn giảm ít hơn hoặc tăng nhiều hơn. Nếu biến phụ thuộc là log số dư, hệ số dự đoán phải dương.

H1 và H2 không phải cùng một phép thử. Có thể thấy chi phí thấp nhưng số dư không bền; cũng có thể giữ số dư bằng cách trả lãi cao hơn. Bài xem xét cả hai để không chỉ nhìn một phía của câu chuyện huy động.

Không đổi H2 thành câu chung chung ngân hàng CASA cao có biến động khác, vì câu ấy không có dự đoán dấu rõ. Khi bị hỏi kết quả có ủng hộ H2 không, cần phân biệt dấu dương phù hợp với giả thuyết và bằng chứng thống kê đủ mạnh. Trong bài, điều thứ hai chưa có.

## 5. Mẫu nghiên cứu và phạm vi quan sát

Mẫu hồi quy chính có 20 ngân hàng thương mại có hoạt động chi nhánh. Một ngân hàng có ứng dụng hoặc chiến lược số vẫn là ngân hàng thương mại có chi nhánh; không tự loại TPBank vì có định vị công nghệ. Agribank đã được loại theo quyết định chọn mẫu. VietABank không được đưa vào hồi quy vì không đạt quy tắc số quý CASA nền hợp lệ.

Danh sách 20 ngân hàng: ABB, ACB, BID, BVB, CTG, EIB, HDB, LPB, MBB, MSB, NAB, OCB, SHB, SSB, STB, TCB, TPB, VCB, VIB, VPB. BVB là BVBank, không phải BaoViet Bank. Mã ngân hàng được giữ nhất quán trong dữ liệu dù tên thương mại có thể thay đổi.

Mỗi ngân hàng có 16 quý trong 2021-2024. Tổng số quan sát hồi quy chính là 20 * 16 = 320. Mẫu này cân bằng theo hai chiều ngân hàng và quý. Dữ liệu năm 2020 dùng để tính phơi nhiễm nền. Các kỳ hỗ trợ, kỳ năm và ngân hàng bị loại có thể xuất hiện trong file đầu vào đầy đủ, nhưng không phải đều thuộc 320 quan sát ước lượng.

Phơi nhiễm nền dùng trung bình CASA năm 2020, yêu cầu ít nhất ba quý hợp lệ. Không thay giá trị thiếu bằng 0. Không tự đưa một ngân hàng trở lại mẫu bằng cách dựng quan sát còn thiếu.

Vì sao không chọn mẫu ngẫu nhiên? Mẫu phụ thuộc vào tính quan sát được và khả năng chuẩn hóa dữ liệu. Ngân hàng có công bố tốt có thể khác ngân hàng không quan sát được. Do đó, kết quả không tự động đại diện cho toàn hệ thống ngân hàng Việt Nam.

## 6. Nguồn dữ liệu, truy vết và các con số dễ nhầm

Nguồn bảng chính là các file xuất FiinPro có giấy phép sử dụng của người nghiên cứu. Báo cáo tài chính và tài liệu chính thức hỗ trợ đối chiếu nguồn, phạm vi, đơn vị và cách ghi nhận. Nguồn dữ liệu chuẩn không có nghĩa mọi biến tự động đúng với câu hỏi kinh tế mà ta muốn hỏi.

1,600 ô kiểm tra ban đầu = 20 ngân hàng * 20 quý của 2020-2024 * 4 trường dữ liệu. 6,600 ô đầu vào mới = 20 ngân hàng * 30 cột kỳ của 2019-2024 * 11 trường. Các cột kỳ gồm quý và cột năm. Đây là số ô nguồn cần kiểm tra, không phải số quan sát độc lập của hồi quy.

Đơn vị nguồn nhiều dòng là triệu VND. Khi trình bày nghìn tỷ VND, phải chia một triệu đơn vị triệu VND. Hệ số chi phí vốn dùng điểm phần trăm; hệ số log không có cùng đơn vị với tỷ lệ phần trăm.

Giữ dữ liệu gốc bất biến, dữ liệu chuẩn hóa riêng, phép tính riêng và đầu ra mô hình riêng. Một giá trị cần biết ngân hàng, kỳ, báo cáo hợp nhất hay riêng lẻ, trang, đơn vị và biến đổi đã thực hiện. Không ghép tùy tiện báo cáo hợp nhất với báo cáo riêng lẻ.

Khi bị hỏi FiinPro có sai không, trả lời: không có kết luận chung như vậy. Vấn đề chính là định nghĩa nhà cung cấp có thể rộng hơn biến kinh tế ta muốn dùng; một số dòng cần đối chiếu nguồn để biết phạm vi. Bài giữ giá trị nguồn, ghi ranh giới đo lường và kiểm tra độ nhạy.

## 7. CASA khái niệm và CASA quan sát được

Khái niệm kinh tế ưu tiên là tổng tiền gửi không kỳ hạn của khách hàng, gồm các thành phần tiết kiệm không kỳ hạn khi nguồn tách được. Tuy nhiên, dữ liệu vận hành không có cùng mức phân tách cho mọi ngân hàng. Vì vậy, bài gọi dòng NB121 là reported non-term deposits, không bảo đảm đó là một tổng CASA rộng hoàn toàn đồng nhất.

ACB, HDB và EIB là các trường hợp nhạy cảm với định nghĩa, trong đó tiền gửi tài khoản và tiền gửi tiết kiệm không kỳ hạn có thể được phân loại khác. Bài thực hiện kiểm tra loại các trường hợp đó, nhưng việc loại ba ngân hàng không chứng nhận 17 ngân hàng còn lại có định nghĩa hoàn hảo.

NB123 là tổng tiền gửi tiết kiệm, không phải riêng tiết kiệm không kỳ hạn. Không được cộng toàn bộ NB123 vào tử số CASA. NB124 là tiền gửi ký quỹ, NB125 là tiền gửi mục đích đặc biệt. Không đổi hai nhãn đó thành loại tiền gửi khác để khớp một công thức mong muốn.

CASA share là một tỷ số: tử số tiền gửi không kỳ hạn chia tổng tiền gửi khách hàng theo phạm vi tương ứng. Sự thay đổi tỷ số có thể đến từ cả tử số và mẫu số.

Ví dụ MINH HỌA: tiền gửi không kỳ hạn tăng từ 100 lên 110, tổng tiền gửi tăng từ 500 lên 600. Tỷ lệ giảm từ 20% xuống 18.33% dù số dư không kỳ hạn tăng 10%. Do đó, CASA share giảm không đủ chứng minh tiền gửi không kỳ hạn đã chảy ra.

## 8. Bốn biến kết quả và câu hỏi mà mỗi biến trả lời

| Biến | Đơn vị | Dùng để hỏi gì | Không được gọi thành gì |
| TTM funding-cost proxy | %; hệ số tính bằng điểm phần trăm | Mức chi phí tài trợ bình quân rộng do nhà cung cấp tính | Lãi suất tiền gửi khách hàng riêng từng quý |
| Log reported non-term deposits | Log số dư triệu VND | Số dư không kỳ hạn quan sát được thay đổi tương đối thế nào | Luồng rút tiền của từng khách hàng |
| Log quarterly deposit-interest expense | Log số tiền chi phí quý | Số tiền chi phí thay đổi thế nào, có điều kiện theo quy mô huy động | Lãi suất khách hàng nếu chưa khớp phạm vi và mẫu số |
| Expense / average assets burden | % quy năm; hệ số điểm phần trăm | Gánh nặng chi phí kế toán so với quy mô tài sản | Giá tiền gửi thuần túy |

TTM nghĩa là trailing twelve months, tức 12 tháng trượt. Hai quý TTM liền nhau có phần thời gian chồng lấn. Vì thế, chỉ tiêu này làm mượt phản ứng và có thể ghi nhận tác động trễ. Không đọc một điểm TTM ở 2023Q2 như chỉ có giao dịch phát sinh trong riêng quý đó.

NB151 là dòng chi phí lãi tiền gửi theo quý trong dữ liệu mới. Dữ liệu có 320 giá trị dương cho mẫu chính. Phạm vi đối tác vẫn chưa xác nhận rõ cho 19 ngân hàng. Với STB, nguồn hỗ trợ phạm vi gồm tiền gửi khách hàng và các tổ chức tín dụng khác. Do đó, cũng không gọi STB là chi phí tiền gửi khách hàng thuần.

IS26 có thể là chi phí ghi dấu âm trong nguồn, NB151 là dòng dương. Dấu nguồn và biến chi phí chuẩn hóa phải tách rõ. Việc đổi thành độ lớn chi phí cho phân tích cần có trường biến đổi, không được nói nguồn gốc đã báo số dương nếu thực tế báo dấu âm.

Gánh nặng chi phí quý so với tài sản = 400 * chi phí quý / tài sản bình quân. Hệ số 400 gồm 100 để biểu diễn phần trăm và 4 để quy năm theo xấp xỉ kế toán. Đây không phải một lãi suất tiền gửi thực nhận.

## 9. Dòng tiền quý, số lũy kế và tồn kho

Số dư tiền gửi cuối quý là tồn kho tại một thời điểm. Chi phí lãi là dòng phát sinh trong một khoảng thời gian. Không lấy chi phí lũy kế 9 tháng rồi gọi đó là chi phí riêng quý 3.

Nếu phạm vi và năm tài chính khớp, có thể tính Q2 = 6M lũy kế - Q1; Q3 = 9M - 6M; Q4 = FY - 9M. Chỉ làm khi kỳ lũy kế trước là kỳ liền trước trong cùng năm. Không lấy một kỳ của năm khác hoặc một phạm vi khác để trừ.

Dữ liệu mới có 8 trong 80 ngân hàng-năm mà tổng số quý khác số năm. Không tự phân bổ chênh lệch ngược vào các quý để ép khớp. Bài giữ giá trị nguồn, gắn cờ và chạy mẫu loại các ngân hàng-năm đó. Chưa chứng minh nguyên nhân kế toán cụ thể cho mọi chênh lệch.

Sau khi loại 8 ngân hàng-năm, mẫu còn 288 quan sát thay vì 320. Phép tính là 320 - 8*4 = 288. Đây là mẫu kiểm tra độ nhạy, không thay thế im lặng cho mẫu chính.

## 10. Vì sao cửa sổ episode không phải tăng lãi suất liên tục

CASA nền: năm 2020. Cửa sổ tham chiếu: 2021Q1-2022Q2. Cửa sổ episode: 2022Q3-2023Q2. Cửa sổ later: 2023Q3-2024Q4.

SBV tăng lãi suất vào cuối tháng 9/2022 và tiếp tục vào tháng 10/2022. Đợt giảm bắt đầu từ tháng 3/2023. Vì vậy, episode chứa cả giai đoạn thắt chặt cuối năm 2022 và phản ứng/điều chỉnh ban đầu năm 2023. Đây là định nghĩa cửa sổ vận hành để so sánh dữ liệu, không phải một chuỗi chính sách thuần nhất được nhận dạng riêng.

Nói episode-window association sẽ chính xác hơn nói tác động nhân quả của toàn bộ đợt tăng lãi suất. Tên đề tài được giữ theo câu hỏi nghiên cứu, nhưng cách diễn giải kết quả phải phản ánh đúng cửa sổ thực tế.

## 11. Mô hình: đọc từng thành phần

Y_it = alpha_i + lambda_t + beta_1*(E_i*Episode_t) + beta_2*(E_i*Later_t) + u_it

i là ngân hàng, t là quý. Y_it lần lượt là một biến kết quả trong các mô hình riêng. alpha_i là hiệu ứng cố định ngân hàng. lambda_t là hiệu ứng cố định quý. E_i là tỷ lệ CASA trung bình năm 2020, chia 10 để một đơn vị phơi nhiễm tương ứng 10 điểm phần trăm CASA.

Episode_t bằng 1 trong 2022Q3-2023Q2, Later_t bằng 1 trong 2023Q3-2024Q4. Cửa sổ còn lại là cơ sở so sánh. Hai hệ số beta không phải mức chi phí vốn hay mức tiền gửi tại một ngân hàng cụ thể; chúng mô tả chênh lệch trong thay đổi gắn với mức phơi nhiễm nền.

Hiệu ứng cố định ngân hàng hấp thụ khác biệt bền vững theo ngân hàng, chẳng hạn mô hình kinh doanh hoặc mạng lưới ổn định. Hiệu ứng cố định quý hấp thụ cú sốc chung trong cùng quý. Nhưng nếu cú sốc SCB tác động khác nhau theo cơ cấu khách hàng của từng ngân hàng, hiệu ứng quý không tự loại được phần khác biệt ấy.

E_i không đổi theo thời gian nên phần riêng E_i bị hấp thụ bởi hiệu ứng ngân hàng. Biến episode chung cũng bị hiệu ứng quý hấp thụ. Phần tương tác còn đo được vì nó thay đổi theo cả ngân hàng và thời gian.

Nếu CASA nền cao hơn 5 điểm phần trăm, chênh lệch E là 0.5 đơn vị; mức chênh lệch dự báo của tương tác bằng 0.5*beta. Ví dụ MINH HỌA từ hệ số H1: 5 điểm CASA tương ứng 0.0441 điểm chi phí vốn theo ước lượng điểm. Đây là diễn giải hệ số, không phải dự báo chắc chắn hoặc hiệu ứng nhân quả.

Các kiểm soát bổ sung như log tài sản trễ, LDR hay equity/assets được chạy riêng trong kiểm tra độ nhạy. Không nói mô hình baseline đã kiểm soát tất cả biến đó nếu bảng baseline không có. Các biến cùng thời điểm trong mô hình chi phí bổ sung có thể là kết quả của cú sốc, nên không diễn giải như phép nhận dạng tổng tác động chính sách.

## 12. Sai số chuẩn, khoảng tin cậy và hai loại p-value

Các quý của cùng ngân hàng có thể liên quan với nhau. Sai số chuẩn theo cụm ngân hàng cho phép phụ thuộc trong cùng cụm thay vì giả định 320 dòng hoàn toàn độc lập. Tuy nhiên chỉ có 20 cụm, nên suy luận mẫu nhỏ cần cẩn trọng.

Bài báo cáo cả suy luận bank-clustered thông thường và wild-cluster bootstrap với 9,999 lần rút, trọng số Webb, áp đặt giả thuyết không. Hai p-value có thể khác vì cách xấp xỉ phân phối và hiệu chỉnh khác nhau. Không chọn loại p nhỏ hơn cho từng dòng để tạo câu chuyện đẹp hơn.

Khoảng tin cậy là khoảng bất định theo phương pháp đã dùng, không phải bảo đảm rằng 95% ngân hàng sẽ có hệ số nằm trong khoảng. Khoảng của H1 baseline là khoảng -0.0396 đến +0.2159 điểm phần trăm theo suy luận cụm thông thường, có chứa 0.

p=0.318 không có nghĩa có 31.8% xác suất giả thuyết không đúng. Ý nghĩa là, dưới giả thuyết không và phương pháp kiểm định, dữ liệu cực đoan ít nhất như quan sát không hiếm đến mức bác bỏ theo các ngưỡng thường dùng.

Ba p-value pretrend 2021Q1-Q3 là 0.000646; 0.004632; 0.009457. Đây là p-value cụm thông thường từ mô hình R đã lưu, không phải wild-bootstrap p-value. Chúng khớp với t(19), fixest 0.14.2, K.fixef=nonnested, df.K=31. Đừng nhầm ba kiểm định riêng với kiểm định đồng thời năm tương tác trước sự kiện.

## 13. Cách đọc Bảng 1 và các đồ thị mô tả

Trung bình chỉ tiêu TTM trong mẫu chính là khoảng 4.43%, độ lệch chuẩn 1.12 điểm phần trăm. CASA báo cáo trung bình khoảng 17.65%. Phơi nhiễm CASA năm 2020 có trung bình khoảng 15.65% trên 20 ngân hàng. Ba trung bình này có số lượng đơn vị quan sát và ý nghĩa khác nhau.

Đồ thị chia ngân hàng cố định theo trung vị CASA 2020: mười ngân hàng CASA nền cao và mười ngân hàng thấp. Không chia lại nhóm ở mỗi quý. Nếu thay nhóm liên tục, sự thay đổi nhóm sẽ lẫn với thay đổi kết quả.

Trong cửa sổ cơ sở, mean TTM cost của nhóm cao là 3.318%, nhóm thấp là 4.763%. Trong episode, các mức tương ứng khoảng 3.662% và 4.999%. Nhóm cao vẫn rẻ hơn về mức, nhưng mức tăng khoảng 0.344 điểm lớn hơn mức tăng 0.236 điểm của nhóm thấp.

Không lấy trực tiếp chênh lệch hai nhóm chia tùy tiện thành hệ số hồi quy. Đồ thị dùng chia nhóm để dễ nhìn; hồi quy dùng CASA nền liên tục và hiệu ứng cố định. Hai phép trình bày hỗ trợ nhau nhưng không phải cùng công thức.

Hình 3 là tương quan mô tả thay đổi chi phí và tăng trưởng số dư giữa các ngân hàng. Không đọc một chấm như hành vi của từng khách hàng, và không từ một đám mây điểm suy ra quan hệ nhân quả.

## 14. Cách đọc Bảng 2: kết quả H1 và H2

| Kết quả chính | Hệ số episode | Wild p-value | Cách nói đúng |
| Chi phí TTM | +0.0881 điểm phần trăm | 0.318 | Chưa hỗ trợ dự đoán chi phí tăng ít hơn; chưa xác lập một mức tăng lớn hơn có ý nghĩa |
| Log số dư không kỳ hạn | +0.0250 log point | 0.424 | Dấu dương phù hợp H2, nhưng chưa đủ bằng chứng thống kê cho sự bảo vệ số dư |
| CASA share | -1.3644 điểm phần trăm | 0.0573 | Bằng chứng thứ cấp, mang tính gợi ý; không thay cho kiểm định số dư |

Mọi hệ số trên đều là cho chênh lệch CASA nền 10 điểm phần trăm và so với cửa sổ tham chiếu. Không nói chi phí vốn tăng 8.81%: 0.0881 là điểm phần trăm, tương đương khoảng 8.81 điểm cơ bản khi quy đổi đơn vị tỷ lệ, không phải mức tăng phần trăm tương đối.

Với mô hình log, đổi sang phần trăm bằng 100*(exp(beta)-1). exp(0.0249984)-1 cho khoảng 2.53%. Không nói 0.025 log point bằng 25% hay 0.025%.

H1 dự đoán dấu âm nhưng ước lượng điểm dương. Vì p lớn và khoảng tin cậy có cả giá trị âm, không được kết luận đã chứng minh CASA cao làm tăng chi phí mạnh hơn. H2 có dấu dương nhưng p lớn, nên không được kết luận đã chứng minh giữ tiền gửi tốt hơn. Câu kết luận chung là chưa xác lập được bảo vệ vững.

Hệ số later của TTM khoảng +0.1070 với wild p=0.511; later của log số dư khoảng -0.0227 với p=0.607. Đây cũng không phải bằng chứng chắc chắn về hướng tác động. Không kể riêng các dấu thuận ý rồi bỏ qua bất định.

## 15. Bảng 3: ví dụ kế toán STB

STB có nguồn cho phép khớp chi phí tiền gửi với tổng tiền gửi khách hàng và tiền gửi tổ chức tín dụng khác. Đây là khớp phạm vi all-deposit, không phải khách hàng-only. Ví dụ kéo dài qua mười nửa năm của 2020-2024.

Chi phí quy năm cho nửa năm = 200 * chi phí sáu tháng / bình quân tiền gửi đầu-cuối nửa năm. Hệ số 200 gồm 100 để tính phần trăm và 2 để quy năm. H2 của một năm được tính từ số năm kiểm toán trừ H1 soát xét khi cùng năm và cùng phạm vi.

Các điểm minh họa trong bài: 2022H1 khoảng 3.6031%, 2023H1 khoảng 6.3710%, 2024H2 khoảng 3.7675%. Dãy số minh họa chu kỳ chi phí tăng rồi giảm. Không dùng ba điểm của một ngân hàng để kết luận về nhân quả trên 20 ngân hàng.

So sánh tồn kho đầu-cuối kỳ khớp không chứng minh tuyệt đối mọi dòng chi phí giữa kỳ chưa từng được điều chỉnh hồi tố. Giữ đúng ranh giới bằng chứng trong bài, không mở rộng từ một phép kiểm tra hẹp thành chứng nhận toàn bộ báo cáo.

## 16. Bảng 4: dữ liệu chi phí quý bổ sung

Mô hình log chi phí có kiểm soát tổng tiền gửi khách hàng cộng liên ngân hàng cho hệ số episode +0.06599, wild p=0.08211. Quy đổi khoảng 6.82% cho chênh lệch 10 điểm CASA nền. Đây là liên hệ có điều kiện của số tiền chi phí, không phải mức chênh lệch lãi suất khách hàng.

Nếu chỉ kiểm soát tiền gửi khách hàng, hệ số episode khoảng +0.07394 với wild p=0.02830. Số có ý nghĩa thống kê này không biến tử số chưa rõ phạm vi thành chi phí khách hàng-only. Mẫu số khác làm câu hỏi khác, đồng thời kiểm soát cùng thời điểm có thể nằm trên đường phản ứng sau cú sốc.

Mô hình gánh nặng chi phí/tài sản cho hệ số episode -0.10752 điểm phần trăm quy năm, wild p=0.04760. Khi loại 8 ngân hàng-năm chênh lệch quý/năm, còn 288 quan sát, hệ số khoảng -0.07795 với wild p=0.12321. Kết quả âm mất ý nghĩa theo ngưỡng thông thường.

Mô hình log chi phí sau cùng phép loại cho khoảng +0.07500, wild p=0.05181. Đừng chỉ giữ dòng p=0.0476 rồi nói phát hiện bảo vệ vững. Dấu, độ lớn, ý nghĩa và câu hỏi đo lường đều phải được đối chiếu.

Chi phí/tài sản có thể giảm vì tài sản hoặc cấu trúc bảng cân đối thay đổi, ngay cả khi giá tiền gửi không giảm. Chi phí trên quy mô huy động và chi phí trên tài sản không phải hai thước đo thay thế hoàn hảo.

## 17. Bảng 5: các kiểm tra độ nhạy

Phơi nhiễm 2021 kiểm tra phụ thuộc vào chọn năm nền 2020. Nhưng 2021 gần sự kiện hơn và có thể đã chứa điều chỉnh trước sự kiện, nên không phải nguồn biến thiên ngoại sinh mới.

Biến đổi năm-so-năm giúp giảm ảnh hưởng mùa vụ và thay đổi câu hỏi về mức tăng so với cùng kỳ. Nó không biến một quan hệ quan sát thành thực nghiệm ngẫu nhiên.

Kiểm soát log tài sản trễ, LDR và equity/assets xem xét khác biệt quy mô và bảng cân đối. Nếu một kiểm soát thiếu dữ liệu, mẫu có thể còn 319 thay vì 320. Sự thay đổi số dòng phải được nói rõ.

Leave-one-bank-out lần lượt loại từng ngân hàng để xem kết quả có bị một ngân hàng chi phối không. Một số hệ số thay đổi không chứng minh ngân hàng đó là nguyên nhân của hiện tượng. Không lựa chọn mẫu thuận lợi nhất sau khi nhìn kết quả.

Loại ACB, HDB, EIB để kiểm tra nhạy cảm định nghĩa cho 17 ngân hàng và 272 quan sát. Kết quả không chứng nhận mọi định nghĩa còn lại là tương đồng tuyệt đối. Mẫu chính vẫn được trình bày đầy đủ, không bị thay thế âm thầm.

Loại 8 ngân hàng-năm chênh lệch quý/năm là kiểm tra sự phụ thuộc vào những trường hợp cần đối soát. Không tự sửa số liệu các quý bằng phép phân bổ chưa có nguồn.

## 18. Bảng 6 và Hình 2: chẩn đoán trước sự kiện

Event study dùng 2022Q2 làm quý tham chiếu. Nó ước lượng tương tác CASA nền với từng quý, chứ không phải một đường lợi nhuận tích lũy hoặc một mô hình dự báo.

Kiểm định đồng thời năm tương tác của 2021Q1-2022Q1 cho chi phí TTM có F=4.41456, p=0.0077646. Điều đó cho thấy động thái chi phí gắn với CASA đã khác trước episode. Placebo dùng riêng giai đoạn trước thật, giả định một điểm gãy tại 2021Q4, cũng cho p=0.0275.

Ba ví dụ tương tác 2021Q1-Q3 có hệ số -0.1550, -0.1148, -0.0955, cùng p-value cụm lần lượt 0.000646, 0.004632, 0.009457. Những con số này đã được kiểm tra với mô hình R gốc và phép tính t(19).

Với log số dư, p pretrend=0.1605 và p placebo=0.7065. Không phát hiện khác biệt trước theo phép thử này, nhưng mẫu nhỏ và độ chính xác hạn chế. Không bác bỏ không đồng nghĩa đã chứng minh xu hướng song song.

Trong phần chi phí quý, pretrend của log chi phí có p=0.0267; burden có p khoảng 0.000000108. Placebo tương ứng khoảng 0.6442 và 0.0164. Các kết quả này tiếp tục giới hạn cách diễn giải nhân quả, dù một số hệ số episode có p nhỏ.

Vì sao wild bootstrap không sửa được pretrend? Bootstrap cải thiện xấp xỉ phân phối sai số kiểm định trong cấu trúc mẫu nhỏ. Nó không tạo ra giả định nhận dạng đúng và không loại được cú sốc bị bỏ sót.

## 19. Vì sao chưa phân rã được cơ cấu và tái định giá

Chi phí tiền gửi khách hàng có thể viết, ở dạng đơn giản, thành tỷ trọng tiền gửi không kỳ hạn nhân lãi suất thực hiện của nhóm đó, cộng tỷ trọng còn lại nhân lãi suất thực hiện của nhóm còn lại. Khi chi phí bình quân thay đổi, một phần có thể do tỷ trọng các nhóm thay đổi, một phần do mức lãi thực hiện trong từng nhóm thay đổi.

Muốn lượng hóa hai phần cần lãi suất thực hiện theo nhóm tiền gửi và trọng số số dư bình quân có cùng phạm vi. Trong dữ liệu của bài, không có các thành phần đó một cách tương thích trên 20 ngân hàng. Có CASA cuối kỳ và một chỉ tiêu TTM rộng không đủ để giải ngược duy nhất hai mức lãi suất nhóm.

Không thay bằng trần lãi suất SBV, bảng lãi niêm yết, lãi suất quảng cáo hoặc lãi cuối năm. Các số đó không phải giá thực hiện cho cả ngân hàng-quý. Cũng không lấy số dư lãi phải trả thay chi phí lãi đã phát sinh.

Nếu bị hỏi bài đã đáp ứng yêu cầu phân rã của thầy chưa, trả lời thẳng: chưa; bài đưa ra đồng nhất thức và nêu rõ điều kiện dữ liệu còn thiếu, chứ chưa thực nghiệm hóa cơ chế. Đây là giới hạn thiết kế quan trọng nhất, đã công khai ở kết luận.

## 20. Những yếu tố gây nhiễu và giới hạn nhân quả

SCB, áp lực trái phiếu doanh nghiệp, tỷ giá, cấu trúc khách hàng và chiến lược nguồn vốn có thể đồng thời ảnh hưởng CASA và chi phí. Nếu chúng khác nhau giữa ngân hàng, một hiệu ứng cố định quý chung không đủ xử lý.

CASA nền được chọn trước episode giúp tránh dùng tỷ lệ cùng kỳ làm biến giải thích trực tiếp, nhưng không biến CASA thành biến ngẫu nhiên. Mô hình kinh doanh, cơ cấu khách hàng và quản trị thanh khoản có thể liên quan với cả CASA 2020 lẫn diễn biến về sau.

Tiền gửi doanh nghiệp có thể biến động khác tiền gửi cá nhân. Chưa có tỷ trọng doanh nghiệp tương thích cho toàn mẫu, nên không đo được cơ chế này. Không nói fixed effects đã thay thế chính xác biến cơ cấu doanh nghiệp.

Mẫu 20 ngân hàng nhỏ và được chọn theo khả năng quan sát. Mức bất định cao, các biến đo lường khác nhau, pretrend chi phí không đạt. Các lý do này bổ sung cho nhau; không phải chỉ cần thêm một p-value đẹp là hết hạn chế.

## 21. Cách giải thích kết luận và đóng góp

Không nói CASA vô giá trị. Bài vẫn thấy lợi thế về mức chi phí trong dữ liệu mô tả và có cơ sở kinh tế về tiền gửi giá rẻ. Điều chưa chứng minh là CASA nền cao bảo vệ ngân hàng khỏi mức tăng chi phí hoặc giúp duy trì số dư mạnh hơn trong episode theo thiết kế hiện có.

Không nói toàn bộ H1/H2 đã được chứng minh hoặc bác bỏ tuyệt đối. H1 có dấu ước lượng điểm trái dự đoán nhưng bất định lớn; H2 có dấu đúng dự đoán nhưng chưa đủ bằng chứng. Cách kết luận đúng là chưa có bằng chứng vững theo các thước đo và kiểm tra hiện có.

Đóng góp của bài nằm ở việc đối chiếu chi phí và số dư, công khai các định nghĩa, có dữ liệu thực và kiểm định đã chạy, kiểm tra ảnh hưởng của phạm vi kế toán. Phần chưa hoàn thiện cơ chế được nói rõ thay vì gán tên cơ chế cho một biến tổng hợp.

Nếu làm tiếp, ưu tiên dữ liệu lãi suất thực hiện theo loại tiền gửi, số dư bình quân tương ứng, phạm vi chi phí khách hàng-only và cơ cấu người gửi tiền. Sau đó mới xem xét thiết kế nhận dạng mạnh hơn, thêm ngân hàng hoặc thời kỳ.

## 22. Hai mươi câu phản biện cần tập trả lời

1. Vì sao chọn CASA 2020? Để cố định một mức phơi nhiễm trước episode và tránh dùng CASA cùng kỳ có thể bị chính cú sốc ảnh hưởng. Đây vẫn không phải biến ngoại sinh.

2. Vì sao cần ít nhất ba quý? Để trung bình năm có độ bao phủ tối thiểu theo quy tắc đã định. Không dựng quý thiếu để đưa ngân hàng vào mẫu.

3. Vì sao chỉ 20 ngân hàng? Giới hạn khả năng quan sát và chuẩn hóa. Bài không tự nhận đại diện ngẫu nhiên cho cả hệ thống.

4. TPBank có phải ngân hàng số cần loại không? Không theo quy tắc mẫu này: TPBank là ngân hàng thương mại có hoạt động chi nhánh; ứng dụng số không phải tiêu chí loại.

5. Vì sao chi phí thấp mà H1 không được hỗ trợ? Vì H1 kiểm tra mức tăng chi phí gắn với CASA, không phải chỉ so sánh mức chi phí tại một thời điểm.

6. p=0.318 có chứng minh không có quan hệ không? Không. Nó nói dữ liệu và phép thử chưa đủ để bác bỏ giả thuyết không theo các ngưỡng thường dùng.

7. +0.025 log đọc thế nào? Khoảng 2.53% cho chênh lệch CASA nền 10 điểm, so với cửa sổ tham chiếu, có điều kiện theo mô hình; không phải 25%.

8. -1.364 điểm CASA có nghĩa đã rút bấy nhiêu tiền không? Không. Đó là tỷ số, có thể thay đổi vì mẫu số hoặc định nghĩa.

9. TTM có phải số quý không? Là chỉ tiêu 12 tháng trượt, có chồng lấn giữa quý; không phải riêng dòng phát sinh của một quý.

10. Vì sao dùng bootstrap? Vì số cụm chỉ 20; cần kiểm tra suy luận mẫu nhỏ. Nó không sửa được nhận dạng hay biến đo sai.

11. Vì sao pretrend quan trọng? Vì nếu các ngân hàng đã khác động thái trước episode, không thể gán chênh lệch sau đó riêng cho sự kiện.

12. H2 pretrend không có ý nghĩa có chứng minh xu hướng song song không? Không; chỉ chưa phát hiện vi phạm theo phép thử, với độ chính xác hạn chế.

13. Vì sao mẫu log chi phí dương mà burden âm? Hai mẫu số và câu hỏi kế toán khác nhau. Tài sản và quy mô huy động có thể cùng thay đổi.

14. Vì sao không gọi NB151 là customer-only? Vì nhãn tổng chưa xác nhận phạm vi đối tác cho 19 ngân hàng; STB cho thấy phạm vi gồm cả tiền gửi liên ngân hàng.

15. Có dùng lãi suất trần thay giá thực hiện được không? Không. Trần và niêm yết không đo được lãi thực trả cho cả ngân hàng-quý.

16. Có thể dùng một tỷ số CASA và tổng chi phí để suy ra hai lãi suất nhóm không? Không có nghiệm duy nhất nếu thiếu thành phần và trọng số tương thích.

17. Vì sao loại 8 ngân hàng-năm? Để kiểm tra độ nhạy với các chênh lệch tổng quý so với số năm đã gắn cờ; không khẳng định đã biết nguyên nhân mọi chênh lệch.

18. Thêm tiền gửi doanh nghiệp có giải quyết hết không? Có thể giúp kiểm soát cơ cấu, nhưng không tự sửa pretrend, phạm vi chi phí hay nhận dạng.

19. Bài đã chạy bằng Stata chưa? Kết quả trong gói được thực thi bằng R. Không tuyên bố Stata đã chạy khi không có log Stata thật.

20. Điểm yếu lớn nhất còn lại là gì? Cơ chế phân rã chưa nhận dạng và kiểm soát doanh nghiệp chưa có; cùng với pretrend và đo lường, chúng giới hạn kết luận nhân quả.

## 23. Những câu tiếng Anh có thể dùng khi trả lời

On interpretation: I distinguish a lower funding-cost level from a smaller increase in funding cost.

On insignificance: The estimate is imprecise; failure to reject does not establish a zero effect.

On measurement: This is a broad funding-cost proxy, not a customer-only quarterly deposit rate.

On the quantity outcome: A lower CASA share does not necessarily imply a decline in the absolute non-term balance.

On identification: The cost pretrends and concurrent banking shocks prevent a causal interpretation.

On decomposition: Realized deposit-category rates and compatible average balances are required; the available aggregates do not identify that decomposition.

On scope: The STB illustration uses matching all-deposit numerator and denominator coverage; it is not a customer-only rate.

On contribution: The study provides a documented, measurement-aware comparison of bank funding indicators in Vietnam.

## 24. Học theo thứ tự nào và dùng bộ file ra sao

Lượt một: đọc mục 1, 4, 8, 14, 18, 19, 21. Tự nói câu trả lời nghiên cứu trong 60 giây, không nhìn tài liệu.

Lượt hai: đọc mô hình và tự đổi hệ số theo đơn vị. Tập phân biệt percent, percentage point và log point. Tự giải thích ví dụ tỷ lệ CASA giảm dù số dư tăng.

Lượt ba: mở PDF bài nộp, đối chiếu Bảng 2, Bảng 4, Bảng 6 và phụ lục. Chỉ cần nắm số then chốt và lý do kết luận thận trọng; không cần học thuộc mọi hệ số.

Lượt bốn: mở PowerPoint, dùng Slide Show với Presenter View. Notes của mỗi trang là lời nhắc tiếng Anh, gồm thời lượng, nội dung cần nói và câu chuyển trang. Notes không xuất hiện trên màn chiếu thông thường. Nếu chỉ có một màn hình, mở khung Notes trong chế độ chỉnh sửa để tập trước.

Lượt năm: bấm giờ thuyết trình 15 phút. Dành thời gian nhiều hơn cho định nghĩa biến, Bảng 2 và pretrend. Nếu quá giờ, rút phần liệt kê ngân hàng và mô tả bài nền; không cắt phần giới hạn để làm kết quả có vẻ chắc hơn.

Bản PDF báo cáo là bản in/nộp chuẩn. Word là bản chỉnh sửa được, có thể ngắt trang khác LaTeX. Excel chứa dữ liệu và kết quả để tra. Gói tái lập giữ các tên đường dẫn kỹ thuật cần thiết để chạy code; không đổi hàng loạt tên cột, tên CSV hay script bên trong mà không cập nhật tham chiếu.

Để đối soát p-value pretrend, đọc READ_ME_PVALUES và CSV xác minh trong gói. Để tái chạy hồi quy, dùng R và các dependency đã mô tả. 320 quan sát chính, 9,999 bootstrap draws và cách chuẩn hóa biến phải được giữ đúng.

## 25. Nguồn đối chiếu của tài liệu học

Nguồn chính là bản báo cáo CASA v31, các bảng model_coefficients.csv, wild_bootstrap_pvalues.csv, pretrend_tests.csv, group_quarter_trends.csv, group_regime_means.csv trong lần chạy nền đã lưu; các bảng quarterly expense và wild bootstrap 9,999 lần; bảng STB half-year cùng audit nguồn. Tên gói bàn giao đã đổi để thuận tiện nộp, còn mã định danh nguồn và đường dẫn kỹ thuật được bảo toàn trong gói tái lập.

Các diễn giải ở tài liệu này không bổ sung một kết quả hồi quy mới. Nếu cần trả lời chi tiết số khác, tra đúng dòng kết quả và đơn vị thay vì suy đoán từ hình hoặc nhớ gần đúng.
'''
(OUT/'study_guide_vi.md').write_text(GUIDE,encoding='utf-8')
print(json.dumps(dict(slides=len(SLIDES),estimated_seconds=sum(s['seconds'] for s in SLIDES),notes_language='English',study_guide_words=len(GUIDE.split())),indent=2))
