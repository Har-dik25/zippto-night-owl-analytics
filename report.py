"""Typeset the reviewed v1.1 findings and the generated SQL answer table."""
from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.lib.utils import simpleSplit
from reportlab.lib.colors import HexColor
import csv

ink="#123040"
teal="#00766E"
rust="#BB452D"
muted="#49616D"
pale="#EBF5F2"
white="#FFFFFF"
c=Canvas("Zippto-Night-Owl-Report.pdf",pagesize=(600,840))
c.setTitle("Zippto | The economics of midnight delivery")
def box(x,y,w,h,color):
    c.setFillColor(HexColor(color))
    c.rect(x,840-y-h,w,h,stroke=0,fill=1)
def line(x,y,s,size=11,color=ink,bold=False,right=False,font=None):
    font=font or ("Helvetica-Bold" if bold else "Helvetica")
    c.setFont(font,size)
    c.setFillColor(HexColor(color))
    w=stringWidth(s,font,size)
    assert (x-w>=0 if right else x+w<=596),s
    (c.drawRightString if right else c.drawString)(x,840-y,s)
def start(i,section,title):
    global y
    box(0,0,600,6,teal)
    line(40,39,"ZIPPTO   /   NIGHT OWL",10,teal,True)
    line(560,39,section.upper(),10,muted,True,True)
    line(40,87,title,24,ink,True)
    box(40,790,520,1,"#C9DBD9")
    line(40,810,"ZIPPTO"+"    /    28 SEP - 22 NOV 2026     /     IST     /     INR",8,muted,True)
    line(560,810,f"{i:02d}    /    07",9,teal,True,True)
    y=117
def para(s,sz=11,color=ink):
    global y
    for t in simpleSplit(s,"Helvetica",sz,518):
        line(40,y,t,sz,color)
        y+=sz*1.39
    y+=9
def heading(s):
    global y
    y+=7
    line(40,y,s,14,teal,True)
    y+=22
def grid(header,rows,widths,h=24,sz=10):
    global y
    for i,row in enumerate([header]+rows):
        x=40
        box(x,y-15,520,h,ink if i==0 else (pale if i%2 else "#F6F8F9"))
        for j,(s,w) in enumerate(zip(row,widths)):
            assert stringWidth(s,"Helvetica-Bold",sz)<=w-6,s
            line(x+w-7 if j else x+7,y,str(s),sz,white if not i else ink,i==0 or not j,j>0)
            x+=w
        y+=h
    y+=10
def finish():
    print(c.getPageNumber(),y)
    assert y<803
    c.showPage()

start(1,"CFO memo     /     decision","End the blanket waiver. Narrow the pilot.")
para("Restore the INR 25 night fee. Keep a paid test in Bengaluru and Mumbai. Consolidate overnight coverage in Gurugram and Hyderabad where shifts can be saved, then review four weeks of contribution and service levels before expanding.",13)
box(40,y-4,520,76,ink)
for x,num,label in [(55,"-631,513","NIGHT CONTRIBUTION"),(233,"+14.855%","ORDERS / USER LIFT"),(403,"-12.48","CM / USER EFFECT")]:
    line(x,y+28,num,21,white,True)
    line(x,y+51,label,8,"#ACE1CF",True)
y+=103
heading("01    Store costs exceed what orders bring in")
para("A delivery generates INR 48.71 after rider and packaging costs. Each carries INR 70.23 in store costs. All four cities lose money at night. Gurugram and Hyderabad together account for INR 529,276, or 84% of the loss.")
heading("02    The waiver buys frequency at a loss")
para("Free delivery generated 0.097 extra night orders per assignee over eight weeks. Night contribution fell INR 12.48 per assignee (95% interval -14.16 to -10.80). Even including daytime orders, contribution fell INR 7.47 per user.")
heading("03    Repeat is high, but the extra demand faded")
para("85.72% of night buyers returned during the window. The randomized weekly lift fell from 0.029 orders per user in week one to essentially zero in week eight. Conversion rose just 0.35 percentage points, with a confidence interval spanning zero.")
heading("Decision rule and downside")
para("Keep a shift if rolling four-week contribution after store costs is positive. At the control basket and fee, roughly 38 deliveries cover INR 2,300. Monitor on-time delivery and refund share against today's 80.31% and 2.72%. Reverse consolidation if lost demand or slower deliveries outweigh savings.")
para("Only the fee was randomized. Closing a shift may displace profitable orders if staffing costs are committed. Test coverage by matched store catchments and measure total contribution, including daytime substitution and retention after the offer ends.",10,muted)
finish()

start(2,"Operations     /     cost bridge","A volume problem after midnight")
para("Customers placed 29,343 of 173,726 delivered orders during night hours since launch. The table follows the supplied cost sheet. Each amount is INR per delivery.",11)
grid(["Unit economics","Night","Day"],[
["Gross basket","475.08","575.30"],["Less discount","10.84","11.73"],["Delivery fee collected","11.58","15.00"],["Revenue = 22% x (basket - discount) + fee","113.71","138.99"],["Less rider","58.00","34.81"],["Less packaging","7.00","7.00"],["Less overnight store","70.23","0.00"],["Contribution","-21.52","+97.17"]],[300,110,110],22)
heading("Four cities, very different gaps")
grid(["City","Night orders","Per shift","Night CM","Day CM","Night total"],[
["Bengaluru","10,070","45.0","-1.77","96.98","-17,816"],
["Mumbai","8,973","40.1","-9.41","97.14","-84,422"],
["Gurugram","5,239","23.4","-50.65","97.63","-265,380"],
["Hyderabad","5,061","22.6","-52.14","97.14","-263,896"]],[105,85,70,80,75,105])
para("Night and day CM are per order. Each city ran 224 store shifts. Only SBEN01 crossed zero, by INR 0.25 per order. At today's fee mix, 2,300 / 48.71 implies 48 whole orders to break even on one shift. Actual throughput was 32.75.",10.5)
heading("How costs enter the ledger")
para("The calendar includes 16 enabled stores x 56 nights = 896 shifts at INR 2,300, or INR 2,060,800. Each shift is divided among its own deliveries. No empty shifts occurred. The SQL retains an empty shift as expense with zero volume. Daytime has no additional store charge in the sheet.",10.5)
para("Refunds reduce net GMV. The specified revenue formula uses gross basket less discounts. Subtracting 22% of refunds as a sensitivity moves night CM to -24.36 and day CM to 94.88. The decision holds. See results/hr.csv for each city and hour.",10.5,muted)
finish()

start(3,"Growth     /     randomized offer","More orders, lower contribution")
para("The estimand is the eight-week effect of assignment to free night delivery. All 21,098 free and 20,902 control users enter, including 1,666 without any delivered order in 16 weeks.")
heading("Balance and compliance")
para("The exact 50:50 allocation test gives p=.341. City composition gives p=.492 by chi-square. Pre-launch orders averaged 3.408 vs 3.414 (p=.826), GMV 1,962 vs 1,973 (p=.534). All assignments date to 28 September. Every delivered night order paid the assigned fee, zero or INR 25. These checks cannot exclude unobserved imbalance.",10.5)
heading("Effects per assigned user unless marked")
def rows_for(indices):
    rows=[]
    for i in indices:
        v=effects[i]
        n=4 if i in [3,*range(13,22)] else 2
        fmt=lambda key:f"{float(v[key]):.{n}f}"
        p=float(v['p'])
        rows.append([v['metric'],fmt('free'),fmt('control'),fmt('difference'),fmt('low')+" to "+fmt('high'),"<.001" if p<.001 else f"{p:.3f}"])
    return rows
effects=list(csv.DictReader(open("results/experiment.csv")))
headers=["Outcome","Free","Control","Effect","95% interval","p"]
widths=[123,61,64,64,151,57]
grid(headers,rows_for(range(2,13)),widths,22,9.5)
para("Night conversion means any night order. Repeat here means two or more among all assigned users. Both use percentage points (pp). Orders per buyer conditions on conversion and can reflect selection. The primary frequency lift is 14.855% (log-ratio 95% interval 10.09% to 19.83%).",10)
para("Variable contribution excludes fixed capacity. For causal comparisons each assignee bears the same INR 49.07 of fixed costs. This holds the network constant. For accounting, store-night allocations give -32.91 per free order and -8.31 per control order. Shared shifts make those allocations dependent on other users' orders.",10)
para("Two-sided large-sample tests use independent user totals, arm-specific variances and 1.96 standard errors. AOV and other ratios use user-level delta-method errors. Secondary comparisons are exploratory, without multiplicity adjustment. Shared capacity could create spillovers.",10,muted)
finish()

start(4,"Durability     /     outlook","The weekly gap closed")
para("Night orders per assigned user, including zeros. The final contrast compares the average weekly gap in weeks 7-8 with weeks 1-2.")
for key,color,x in [('free',teal,55),('control',rust,185)]:
    line(x,y,key.upper(),9,color,True)
    pts=[(60+i*68,840-(y+112-(float(v[key])-.075)*2600)) for i,v in enumerate(effects[13:21])]
    c.setStrokeColor(HexColor(color))
    c.setFillColor(HexColor(color))
    c.setLineWidth(2)
    for a,b in zip(pts,pts[1:]): c.line(*a,*b)
    for i,(xx,yy) in enumerate(pts):
        c.circle(xx,yy,3,fill=1)
        if key=='free': line(xx-6,y+129,"W"+str(i+1),9,muted)
y+=149
grid(headers,rows_for(range(13,22)),widths,19,9.5)
para("The gap shrank by 0.0222 orders per user per week (paired within each customer, p<.001). This fits an initial novelty effect. Eight weeks with an active offer cannot tell us whether anyone retains the habit once the subsidy ends.",10.5)
heading("Does the habit extend into daytime?")
para("Night buyers placed 3.439 daytime orders each vs 3.437 among other assignees. Their pre-launch means were 3.454 and 3.399. These cohorts self-select. Random assignment to free delivery changed daytime orders by +0.033 (95% interval -0.026 to +0.091). Evidence of spillover is weak.",10.5)
heading("Four-week forecast under the same offer mix")
para("Plan for 3,570 orders in each week starting 23 Nov, 30 Nov, 7 Dec and 14 Dec, or 14,280 total. The last four weeks averaged 3,570 and ranged from 3,538 to 3,637. These are planning scenarios based on recent extremes.",10.5)
para("Across four rolling one-week tests, mean absolute error was 89 orders for this smoother vs 55 for the last week alone. The latter implies 14,152 over four weeks. Use the smoother for staffing stability. Reforecast after fee or coverage changes. There is too little history for seasonality.",10,muted)
finish()

start(5,"Integrity     /     audit trail","From raw rows to delivered orders")
para("The extract spans 3 August to 22 November 2026. Apply the UTC offset before assigning date, week, launch status or rider rate. Night is 00:00 inclusive through 04:00 exclusive IST.")
grid(["Operation","Before","Affected","After"],[
["Convert legacy_pos UTC to IST (+05:30)","340,249","102,224","340,249"],
["Use store city for 13 raw labels","340,249","102,359","340,249"],
["Keep one normalized event per order ID","340,249","3,702","336,547"],
["Remove tests","336,547","900","335,647"],
["Exclude cancellations","335,647","8,661","326,986"],
["Separate negative refunds","326,986","10,005","316,981"],
["Attach refund amount to original","316,981","10,005","316,981"],
["Restrict to launch onward","316,981","143,255","173,726"]],[265,85,85,85],24,10)
heading("Where a shortcut changes the result")
para("All Z suffixes match legacy_pos. Reading wall times literally would misclassify 17,710 raw rows by band and 201 by launch status. App times are already local. Store joins resolve BLR, Bangalore, Bombay, Gurgaon, Hyd, case and trailing spaces to four cities. Delivered customer and store cities agree.",10.5)
para("Only 1,133 extra rows are exact repeats. Once city and timestamp representations are normalized, all 3,702 extra IDs have identical event fields. There were 917 raw test flags, including 17 duplicates. The 900 unique tests comprise 870 delivered and 30 cancelled.",10.5)
para("Strip the -R suffix and attach the absolute credit to the original order. All 10,005 link, none exceed their basket. Use the original city and time. A refund never creates another delivery, rider charge or package. All deliveries have a valid on-time comparison, including ties as on time.",10.5)
heading("AI judgment and verification")
para("AI drafted the SQL and dashboard. Its first frequency query averaged nullable counts after a left join and skipped 1,666 inactive users. That gave 0.7758 vs 0.6786. Filtered counts now retain zeros. Cross-checking 15,754 / 21,098 and 13,589 / 20,902 gives 0.7467 vs 0.6501.",10.5)
para("Automated checks reconcile assignments, refunds, all 896 shift charges, and selected dashboard slices. The forecast and recommendation remain judgment calls.",10,muted)
finish()

answers=Path("results/answers.md").read_text(encoding="utf8").splitlines()[6:]
assert len(answers)==12
for page in range(2):
    start(6+page,"Answer table     /     DuckDB","Business questions  "+("01-06" if page==0 else "07-12"))
    para("Run clean.sql once before these queries. Monetary answers are in INR.",10,muted)
    for entry in answers[page*6:page*6+6]:
        _,q,a,sql,_=entry.split('|')
        box(40,y-13,520,20,pale)
        line(47,y,q,10,teal,True)
        y+=23
        for t in a.split("<br>"):
            line(47,y,t,11,ink,True)
            y+=15
        y+=2
        sql=sql.replace("<code>","").replace("</code>","").replace("&lt;","<")
        for t in simpleSplit(sql,"Courier",9,509):
            line(47,y,t,9,muted,font="Courier")
            y+=12
        y+=22
    finish()
c.save()

