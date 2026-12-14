"""Build a macro-free local review dashboard, with independent display values."""
from datetime import datetime
from pathlib import Path
import sys
import xlsxwriter
from daily33 import HERE, RESPONSES,packet


def build(path):
    with path.open("xb") as out:
        record=packet((HERE/"meeting.txt").read_text().strip())
        rows=record["inbox"]
        with xlsxwriter.Workbook(out,{"strings_to_formulas":False,"strings_to_urls":False}) as book:
            book.set_properties({"title":"Daily desk · synthetic practice","created":datetime(2026,4,8)})
            dark,teal,pale="#11363C","#16635F","#E4F0ED"
            title=book.add_format(dict(bold=True,font_size=17,bg_color=dark,font_color="white",valign="vcenter",indent=1))
            head=book.add_format(dict(bold=True,bg_color=teal,font_color="white",valign="vcenter",indent=1))
            cell=book.add_format(dict(font_color=dark,text_wrap=True,valign="vcenter",indent=1,bottom=1,bottom_color="#BCD3D0"))
            entry=book.add_format(dict(font_color="#164D80",bg_color="#E7F2FC",text_wrap=True,valign="vcenter",indent=1))
            number=book.add_format(dict(bold=True,font_size=22,font_color=teal,bg_color=pale,align="center",valign="vcenter"))

            def tab(name, caption, headers, widths):
                page=book.add_worksheet(name)
                page.hide_gridlines(2)
                page.set_landscape()
                page.fit_to_pages(1,1)
                page.set_tab_color(teal)
                page.set_row(0,40)
                page.merge_range(0,0,0,len(headers)-1,caption,title)
                page.set_row(2,26)
                page.write_row(2,0,headers,head)
                page.freeze_panes(3,1)
                for i,width in enumerate(widths):
                    page.set_column(i,i,width)
                return page

            board=tab("Today","Daily desk    /    April 8, 2026",["Measure","Count","Review before acting"],[26,17,66])
            mail=tab("Inbox","01    /    Case review",["Case","Status","Subject","AI label","Draft for review","Index"],[11,15,29,16,54,26])
            meeting=tab("Meeting","02    /    Minutes and evidence",["Kind","Original line","Start","End","Review queue"],[18,46,12,12,30])
            schedule=tab("Schedule","03    /    Calendar check    •    Dubai time",["Date","From","To","Busy from","Busy to","Decision"],[24,13,13,17,17,28])
            guide=tab("Guide","04    /    Practice reply library",["Route","Unsent reply"],[24,95])
            for i,(label,phrase) in enumerate(RESPONSES.items(),3):
                guide.set_row(i,48)
                guide.write_row(i,0,[label,phrase],cell)
            mail.write("A2","Blue cells are editable. Labels come from the original classifier run.",cell)
            for i,row in enumerate(rows,4):
                mail.set_row(i-1,74)
                mail.write(i-1,0,row["id"],cell)
                mail.write(i-1,1,row["status"],entry)
                mail.write(i-1,2,row["subject"],cell)
                mail.write(i-1,3,row["route"],entry)
                formula=f'=IF(B{i}="closed","Closed",IFERROR(VLOOKUP(D{i},Guide!$A$4:$B$6,2,0),"Manual review"))'
                mail.write_formula(i-1,4,formula,cell,row["draft"])
                mail.write_formula(i-1,5,f'="cases/"&D{i}&"/"&A{i}',cell,row["folder"])
            mail.data_validation("B4:B103",{"validate":"list","source":["open","closed"]})
            mail.data_validation("D4:D103",{"validate":"list","source":[*RESPONSES,"review"]})
            for i,ev in enumerate(record["minutes"]["evidence"],4):
                meeting.set_row(i-1,43)
                meeting.write(i-1,0,ev["kind"],entry)
                meeting.write_row(i-1,1,[ev["text"],*ev["span"]],cell)
                formula=f'=IF(A{i}="candidate","Confirm owner and date",IF(A{i}="restriction","Do not act","Read source"))'
                meeting.write_formula(i-1,4,formula,cell,{"candidate":"Confirm owner and date","restriction":"Do not act"}.get(ev["kind"],"Read source"))
            meeting.data_validation("A4:A7",{"validate":"list","source":["candidate","decision","review","restriction"]})
            schedule.set_row(3,48)
            schedule.write_row(3,0,["2026-04-10",10,11,9,11],entry)
            schedule.write_formula("F4",'=IF(OR(C4<=B4,E4<=D4),"Check times",IF(AND(B4<E4,D4<C4),"Conflict","Review only"))',cell,"Conflict")
            schedule.data_validation("B4:E4",{"validate":"integer","criteria":"between","minimum":0,"maximum":24})
            schedule.merge_range("A6:F6","One date, whole hours, one busy interval. No invitation or calendar write.",cell)
            board.write("A2","Synthetic review copy",cell)
            for i,(name,formula,value,hint) in enumerate([
                ("Open",'=COUNTIF(Inbox!B4:B103,"open")',record["totals"]["open"],"Read each proposed response in Inbox."),
                ("Closed",'=COUNTIF(Inbox!B4:B103,"closed")',record["totals"]["closed"],"Leave closed cases out of the reply queue."),
                ("Task candidates",'=COUNTIF(Meeting!A4:A7,"candidate")',len(record["minutes"]["tasks"]),"Open Meeting. Confirm the owner and exact date."),
                ("Conflicts",'=COUNTIF(Schedule!F4,"Conflict")',1,"Check Schedule before proposing another time.")],4):
                board.set_row(i-1,42)
                board.write(i-1,0,name,cell)
                board.write_formula(i-1,1,formula,number,value)
                board.write(i-1,2,hint,cell)
            board.merge_range("A9:C9","Practice   /   Change Inbox B4 to closed. Check both counts and the draft.",head)
            board.set_row(8,28)
            board.merge_range("A10:C10","No sends or bookings. Blue input cells allow a reviewer to test another outcome.",cell)
            board.set_row(9,29)
            board.set_zoom(90)


if __name__=="__main__":
    build(Path(sys.argv[1]))
