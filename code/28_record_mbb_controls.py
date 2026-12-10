"""MB controls from visually reviewed consolidated balance sheets.

The two prior-year-end comparative columns are explicitly retained as such.
Existing Q2/Q3 2022 and Q4 2024 controls are preserved without duplication.
"""
import json
from transcription import record_images

SPECS=[
 ('2020Q4','2020Q4','YEARPATH_MIRROR',3,'unnumbered','III.5',494982162,298296983),
 ('2021Q1','2021Q1','YEARPATH_MIRROR',3,'unnumbered','III.5',510957496,324007375),
 ('2021Q2','2021Q2','YEARPATH_MIRROR',3,'unnumbered','III.5',523334486,331146972),
 ('2021Q3','2021Q3','YEARPATH_MIRROR',3,'unnumbered','III.5',555594688,336426387),
 ('2021Q4','2021Q4','YEARPATH_MIRROR',3,'unnumbered','III.5',607140419,363554778),
 ('2022Q1','2022Q1','YEARPATH_MIRROR',3,'unnumbered','III.5',649039794,415549473),
 ('2022Q4','2023Q1','EXCHANGE_MIRROR',3,'unnumbered','III.5',728532373,460574482),
 ('2023Q1','2023Q1','EXCHANGE_MIRROR',3,'unnumbered','III.5',760761405,481386268),
 ('2023Q2','2023Q2','HOSE_REVIEWED',8,6,'10',806237587,518071328),
 ('2023Q3','2023Q3','EXCHANGE_MIRROR',3,'unnumbered','III.5',815880535,536301777),
 ('2023Q4','2024Q2','EXCHANGE_MIRROR',10,6,'10',944953640,611048830),
 ('2024Q1','2024Q1','EXCHANGE_ARCHIVE',3,'unnumbered','III.5',900647141,615316724),
 ('2024Q2','2024Q2','EXCHANGE_MIRROR',10,6,'10',988604894,673799059),
 ('2024Q3','2024Q3','EXCHANGE_MIRROR',3,'unnumbered','III.5',1028819208,702019545),
]


def main():
    count=0
    for observed,reported,kind,page,printed,note,assets,loans in SPECS:
        assert assets>loans>0
        specs=[('total_assets_mn',f'{assets:,}','TỔNG TÀI SẢN CÓ',page,printed,'B02 statement'),
               ('gross_loans_mn',f'{loans:,}','Cho vay khách hàng trước dự phòng rủi ro',page,printed,note)]
        count+=len(record_images(f'MBB_{reported}_{kind}',specs,f'MBB_controls_{observed}',
                    observation_period=observed if observed!=reported else None))
    print(json.dumps(dict(new_main_lines=count,comparative_quarters=2)))


if __name__=='__main__':main()
