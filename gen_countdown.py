import re
CDN='https://cdn.jsdelivr.net/gh/hvacdistevents/hvac-events-css@'
H='12bc56d';E='12f6223';C='c15fa99'
EVENT='https://events.blackthorn.io/en/301FgTI7/2027-annual-conference-and-trade-show-lancaster-or-31127-31227-4a7AjyHYlF/overview'
ROOM='https://hvacdist.jotform.com/263433733798974'
FN='{!conference360__Attendee__c.conference360__First_Name__c}'
head=open('confirmation-email-2027-salesforce-body.html').read()
style=re.search(r'<style>.*?</style>',head,re.S).group(0)
HF="font:%s Oswald,'Arial Narrow',Arial,sans-serif"
def h2(t): return f'''<tr><td bgcolor="#ffffff" class="pad" style="background:#ffffff;padding:28px 40px 4px 40px;"><h2 class="h" style="margin:0 0 4px 0;font:700 24px/1.2 Oswald,'Arial Narrow',Arial,sans-serif;letter-spacing:.03em;text-transform:uppercase;color:#004987;">{t}</h2><table role="presentation" width="60" cellpadding="0" cellspacing="0" border="0"><tr><td height="3" bgcolor="#d4af6a" style="font-size:0;line-height:0;">&nbsp;</td></tr></table></td></tr>'''
def p(t,pad='12px 40px 4px 40px'): return f'<tr><td bgcolor="#ffffff" class="pad" style="background:#ffffff;padding:{pad};"><p class="b" style="margin:0;font:400 16px/1.6 Roboto,Arial,sans-serif;color:#1c2635;">{t}</p></td></tr>'
def card(title,body): return f'<tr><td bgcolor="#ffffff" class="pad" style="background:#ffffff;padding:10px 40px 0 40px;"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr><td bgcolor="#f3f5f8" style="background:#f3f5f8;border-left:4px solid #d4af6a;padding:14px 18px;"><p class="b" style="margin:0 0 3px 0;font:700 14px/1.3 Roboto,Arial,sans-serif;color:#0b2540;">{title}</p><p class="b" style="margin:0;font:400 15px/1.55 Roboto,Arial,sans-serif;color:#1c2635;">{body}</p></td></tr></table></td></tr>'
def btn(href,gif,w,hh,alt,align='center'): return f'<tr><td bgcolor="#ffffff" class="pad btn" align="{align}" style="background:#ffffff;padding:18px 40px 6px 40px;"><a href="{href}" target="_blank"><img src="{CDN}{E}/{gif}" width="{w}" height="{hh}" alt="{alt}" style="display:block;border:0;"></a></td></tr>'
def intro(kicker,title,body): return f'''<tr><td bgcolor="#ffffff" class="pad" style="background:#ffffff;padding:30px 40px 6px 40px;"><p class="h" style="margin:0 0 6px 0;font:700 13px/1 Oswald,'Arial Narrow',Arial,sans-serif;letter-spacing:.22em;text-transform:uppercase;color:#b8924a;">{kicker}</p><h1 class="h" style="margin:0 0 14px 0;font:700 32px/1.1 Oswald,'Arial Narrow',Arial,sans-serif;text-transform:uppercase;color:#004987;">{title}</h1><p class="b" style="margin:0;font:400 16px/1.6 Roboto,Arial,sans-serif;color:#1c2635;">{body}</p></td></tr>'''
def sched(rows): 
    r=''.join(f'<tr><td class="time h" width="150" valign="top" style="padding:7px 0 7px 14px;font:700 14px/1.4 Oswald,\'Arial Narrow\',Arial,sans-serif;letter-spacing:.05em;color:#004987;white-space:nowrap;">{a}</td><td class="b desc" valign="top" style="padding:7px 0;font:400 15px/1.45 Roboto,Arial,sans-serif;color:#1c2635;">{b}</td></tr>' for a,b in rows)
    return f'<tr><td bgcolor="#ffffff" class="pad" style="background:#ffffff;padding:14px 40px 4px 40px;"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="border-left:3px solid #d4af6a;">{r}</table></td></tr>'
def build(num,rows,pre):
    top=f'''<tr><td height="18" style="font-size:0;line-height:0;">&nbsp;</td></tr><tr><td bgcolor="#00305a" style="background:#00305a;border-radius:14px 14px 0 0;overflow:hidden;"><a href="{EVENT}" target="_blank"><img class="hero" src="{CDN}{H}/confirmation-hero-2027.gif" width="600" height="188" alt="HVAC Distributors 40th Annual Conference and Trade Show. March 11-12, Lancaster Marriott." style="display:block;width:100%;height:auto;border:0;"></a></td></tr><tr><td bgcolor="#00305a" style="background:#00305a;line-height:0;font-size:0;"><img src="{CDN}{C}/countdown-{num}-2027.gif" width="600" height="130" alt="{ {'38':'38 days','14':'14 days','3':'3 days','0':'Today'}[num]} to go" style="display:block;width:100%;height:auto;border:0;"></td></tr>'''
    foot='''<tr><td bgcolor="#00305a" class="pad" style="background:#00305a;padding:26px 40px;border-radius:0 0 14px 14px;"><p class="h" style="margin:0 0 8px 0;font:700 14px/1.3 Oswald,'Arial Narrow',Arial,sans-serif;letter-spacing:.14em;text-transform:uppercase;color:#d4af6a;">See you in Lancaster</p><p class="b" style="margin:0 0 10px 0;font:400 14px/1.6 Roboto,Arial,sans-serif;color:#cfe1f2;">Questions? Email <a href="mailto:marketing@hvacdist.com" style="color:#ffffff;font-weight:700;">marketing@hvacdist.com</a> or call 717-719-0083.</p><p class="b" style="margin:0;font:400 12px/1.6 Roboto,Arial,sans-serif;color:#8cc3ee;">HVAC Distributors, Inc. &middot; 2 Old Market Street &middot; Mount Joy, PA 17552<br>1987&ndash;2027 &middot; 40 Years of Partners for Success</p></td></tr><tr><td height="28" style="font-size:0;line-height:0;">&nbsp;</td></tr>'''
    body=f'''{style}<div style="display:none;max-height:0;overflow:hidden;opacity:0;color:#f3f5f8;font-size:1px;line-height:1px;">{pre}</div><table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" bgcolor="#f3f5f8" style="background:#f3f5f8;"><tr><td align="center" style="padding:0 10px;"><table role="presentation" class="wrap" width="600" cellpadding="0" cellspacing="0" border="0" style="width:600px;max-width:600px;">{top}{rows}{foot}</table></td></tr></table>'''
    return body
VIEW=btn(EVENT,'btn-view-2027.gif',280,52,'View the event page')
ROOMB=btn(ROOM,'btn-room-2027.gif',220,50,'Request a room','left')
PARK="Use the <strong>Penn Square Garage, 24 S Duke Street</strong>. It connects to the hotel on Level 2. Take a ticket at the gate, and if you're staying with us, ask the front desk to validate it at check-in."
E={}
E['38']=(f"Room requests close February 8. Here's what's on for March 11-12.",
 intro('Countdown: 38 days',f'{FN}, your room deadline is a week out.',"March 11-12 is coming up fast. If you're staying Thursday night, send us your room request by <strong>February 8</strong> and our team will take care of the rest.")
 +ROOMB+h2('A quick look at the two days')
 +sched([('Thursday','Check-in and trade show open at 3:00 PM, welcome reception, dinner and the 2026 Dealer Awards, then the 40-year social'),('Friday','Breakfast in the trade show, Dr. Anirban Basu\'s economy keynote, two rounds of breakouts, closing lunch and grand prize drawing')])
 +VIEW+card('Bringing a teammate?','Everyone attending needs their own registration. Send them the event page and they can sign up in a minute.'))
E['14']=("Two weeks out: the keynote, the breakouts and where to park.",
 intro('Countdown: 14 days',f'Two weeks to go, {FN}.',"Here's your game plan so there are no surprises when you get to Lancaster.")
 +h2('Friday keynote')+p("Dr. Anirban Basu walks through what the 2027 economy means for our business. It's the one session we'd tell everyone to be in the room for.")
 +h2('Pick your breakouts')+p('Two rounds Friday morning: Recruiting and Retaining, AI Part 1 or the Amana Advantage at 10:30, then AI Part 2, Acquisitions and Expansion or DDDP at 11:30. You can pick when you get there.')
 +h2('Parking')+p(PARK)+VIEW+card('Still need a room?','The February 8 request deadline has passed. Email <a href="mailto:marketing@hvacdist.com" style="color:#004987;font-weight:700;">marketing@hvacdist.com</a> and we\'ll see what we can do.'))
E['3']=("Three days out: arrival time, parking and what to bring.",
 intro('Countdown: 3 days',f"Almost time, {FN}.","Thursday afternoon you'll walk into the Lancaster Marriott at Penn Square. A short checklist before you go:")
 +card('When to arrive','Check-in, the networking lounge and the trade show open at <strong>3:00 PM Thursday, March 11</strong>. The welcome reception starts at 5:00.')
 +card('Where to park',PARK)
 +card('Bring','Your phone with this email or your registration, business cards, and an appetite. Dinner and the Dealer Awards start at 6:00 PM.')
 +card("Can't make it?",'Reply to this email or write <a href="mailto:marketing@hvacdist.com" style="color:#004987;font-weight:700;">marketing@hvacdist.com</a> so we can release your spot.')
 +VIEW)
E['0']=("Check-in opens at 3:00 PM at the Lancaster Marriott.",
 intro("Today's the day",f'See you this afternoon, {FN}.','Doors open at <strong>3:00 PM</strong> at the Lancaster Marriott at Penn Square, 25 S Queen Street. Park in the Penn Square Garage, 24 S Duke Street, and take Level 2 into the hotel.')
 +h2('Tonight')+sched([('3:00&ndash;5:00 PM','Check-in, networking lounge and trade show opens'),('5:00&ndash;6:00 PM','Welcome reception and vendor fair'),('6:00&ndash;7:30 PM','Dinner and 2026 Dealer Awards'),('7:30 PM','Evening social: 40 Years of Partners for Success')])
 +card('Tomorrow','Breakfast in the trade show at 8:00 AM, and Dr. Basu\'s keynote at 9:00.')+VIEW)
import json
for k,(pre,rows) in E.items():
    b=build(k,rows,pre)
    open(f'countdown-{k}-2027-salesforce-body.html','w').write(b)
    print(k,len(b))
