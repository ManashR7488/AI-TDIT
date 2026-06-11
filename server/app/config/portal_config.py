PORTAL_REGISTRY = [

# -------------------------
# CENTRAL
# -------------------------

{
    "name": "CPPP",
    "url": "https://eprocure.gov.in/eprocure/app",
    "priority": 1,
    "strategy": "multi_step_filter",
    "has_captcha": True,
    "pagination": "next_button"
},

{
    "name": "GeM",
    "url": "https://bidplus.gem.gov.in",
    "priority": 2,
    "strategy": "multi_step_filter",
    "has_captcha": False,
    "pagination": "infinite_scroll"
},

{
    "name": "IREPS Railways",
    "url": "https://www.ireps.gov.in",
    "priority": 3,
    "strategy": "search_form",
    "has_captcha": True,
    "pagination": "page_numbers"
},

{
    "name": "CPWD",
    "url": "https://cpwd.gov.in",
    "priority": 4,
    "strategy": "table_scan",
    "has_captcha": False,
    "pagination": "page_numbers"
},

{
    "name": "NHAI",
    "url": "https://nhai.gov.in",
    "priority": 5,
    "strategy": "listing_scan",
    "has_captcha": False,
    "pagination": "page_numbers"
},

# -------------------------
# ODISHA
# -------------------------

{
    "name": "Odisha Govt Tender Portal",
    "url": "https://odisha.gov.in/en/tenders",
    "priority": 6,
    "strategy": "table_scan",
    "has_captcha": False,
    "pagination": "page_numbers"
},

{
    "name": "Odisha eProcurement",
    "url": "https://tendersodisha.gov.in",
    "priority": 7,
    "strategy": "multi_step_filter",
    "has_captcha": True,
    "pagination": "next_button"
},

{
    "name": "OCAC",
    "url": "https://www.ocac.in",
    "priority": 8,
    "strategy": "table_scan",
    "has_captcha": False,
    "pagination": "page_numbers"
},

{
    "name": "Odisha Smart City Bhubaneswar",
    "url": "https://bhubaneswarsmartcity.gov.in",
    "priority": 9,
    "strategy": "listing_scan",
    "has_captcha": False,
    "pagination": "none"
},

{
    "name": "Rourkela Smart City",
    "url": "https://rourkelasmartcity.com",
    "priority": 10,
    "strategy": "listing_scan",
    "has_captcha": False,
    "pagination": "none"
},

# -------------------------
# POWER
# -------------------------

{"name":"NTPC","url":"https://ntpctender.ntpc.co.in","priority":11,"strategy":"search_form","has_captcha":True,"pagination":"page_numbers"},
{"name":"POWERGRID","url":"https://www.powergrid.in","priority":12,"strategy":"search_form","has_captcha":False,"pagination":"page_numbers"},
{"name":"NHPC","url":"https://www.nhpcindia.com","priority":13,"strategy":"listing_scan","has_captcha":False,"pagination":"page_numbers"},
{"name":"THDC","url":"https://thdc.co.in","priority":14,"strategy":"listing_scan","has_captcha":False,"pagination":"page_numbers"},
{"name":"SJVN","url":"https://sjvn.nic.in","priority":15,"strategy":"listing_scan","has_captcha":False,"pagination":"page_numbers"},

# -------------------------
# TELECOM
# -------------------------

{"name":"BSNL","url":"https://www.bsnl.co.in","priority":16,"strategy":"search_form","has_captcha":False,"pagination":"page_numbers"},
{"name":"MTNL","url":"https://www.mtnl.in","priority":17,"strategy":"listing_scan","has_captcha":False,"pagination":"page_numbers"},
{"name":"RailTel","url":"https://railtelindia.com","priority":18,"strategy":"search_form","has_captcha":False,"pagination":"page_numbers"},

# -------------------------
# DEFENCE
# -------------------------

{"name":"BEL","url":"https://bel-india.in","priority":19,"strategy":"search_form","has_captcha":False,"pagination":"page_numbers"},
{"name":"HAL","url":"https://hal-india.co.in","priority":20,"strategy":"search_form","has_captcha":False,"pagination":"page_numbers"},
{"name":"BEML","url":"https://bemlindia.in","priority":21,"strategy":"search_form","has_captcha":False,"pagination":"page_numbers"},
{"name":"MDL","url":"https://mazagondock.in","priority":22,"strategy":"listing_scan","has_captcha":False,"pagination":"page_numbers"},
{"name":"GRSE","url":"https://grse.in","priority":23,"strategy":"listing_scan","has_captcha":False,"pagination":"page_numbers"},

# -------------------------
# OIL & GAS
# -------------------------

{"name":"IOCL","url":"https://iocl.com","priority":24,"strategy":"search_form","has_captcha":False,"pagination":"page_numbers"},
{"name":"BPCL","url":"https://bpcl.in","priority":25,"strategy":"search_form","has_captcha":False,"pagination":"page_numbers"},
{"name":"HPCL","url":"https://hindustanpetroleum.com","priority":26,"strategy":"search_form","has_captcha":False,"pagination":"page_numbers"},
{"name":"ONGC","url":"https://ongcindia.com","priority":27,"strategy":"search_form","has_captcha":False,"pagination":"page_numbers"},
{"name":"GAIL","url":"https://gailonline.com","priority":28,"strategy":"search_form","has_captcha":False,"pagination":"page_numbers"},

# -------------------------
# BANKING
# -------------------------

{"name":"SBI","url":"https://sbi.co.in","priority":29,"strategy":"listing_scan","has_captcha":False,"pagination":"page_numbers"},
{"name":"PNB","url":"https://pnbindia.in","priority":30,"strategy":"listing_scan","has_captcha":False,"pagination":"page_numbers"},
{"name":"Bank of Baroda","url":"https://bankofbaroda.in","priority":31,"strategy":"listing_scan","has_captcha":False,"pagination":"page_numbers"},

# -------------------------
# IT / DIGITAL
# -------------------------

{"name":"NIC","url":"https://nic.in","priority":32,"strategy":"listing_scan","has_captcha":False,"pagination":"none"},
{"name":"Digital India","url":"https://digitalindia.gov.in","priority":33,"strategy":"listing_scan","has_captcha":False,"pagination":"none"},
{"name":"NeGD","url":"https://negd.gov.in","priority":34,"strategy":"listing_scan","has_captcha":False,"pagination":"none"},

# -------------------------
# AIRPORTS / PORTS
# -------------------------

{"name":"AAI","url":"https://aai.aero","priority":35,"strategy":"search_form","has_captcha":False,"pagination":"page_numbers"},
{"name":"Paradip Port","url":"https://paradipport.gov.in","priority":36,"strategy":"listing_scan","has_captcha":False,"pagination":"page_numbers"},
{"name":"JNPA","url":"https://jnport.gov.in","priority":37,"strategy":"listing_scan","has_captcha":False,"pagination":"page_numbers"},

# -------------------------
# METRO
# -------------------------

{"name":"DMRC","url":"https://delhimetrorail.com","priority":38,"strategy":"search_form","has_captcha":False,"pagination":"page_numbers"},
{"name":"BMRCL","url":"https://english.bmrc.co.in","priority":39,"strategy":"listing_scan","has_captcha":False,"pagination":"page_numbers"},
{"name":"MMRDA","url":"https://mmrda.maharashtra.gov.in","priority":40,"strategy":"listing_scan","has_captcha":False,"pagination":"page_numbers"},

# -------------------------
# SMART CITIES
# -------------------------

{"name":"Pune Smart City","url":"https://punesmartcity.in","priority":41,"strategy":"listing_scan","has_captcha":False,"pagination":"none"},
{"name":"Surat Smart City","url":"https://suratsmartcity.com","priority":42,"strategy":"listing_scan","has_captcha":False,"pagination":"none"},
{"name":"Indore Smart City","url":"https://smartcityindore.org","priority":43,"strategy":"listing_scan","has_captcha":False,"pagination":"none"},

# -------------------------
# STATE EPROC PORTALS
# -------------------------

{"name":"Karnataka KPPP","url":"https://kppp.karnataka.gov.in","priority":44,"strategy":"multi_step_filter","has_captcha":True,"pagination":"page_numbers"},
{"name":"Gujarat nProcure","url":"https://nprocure.com","priority":45,"strategy":"multi_step_filter","has_captcha":True,"pagination":"page_numbers"},
{"name":"Telangana eProcurement","url":"https://tender.telangana.gov.in","priority":46,"strategy":"multi_step_filter","has_captcha":True,"pagination":"page_numbers"},
{"name":"Andhra Pradesh eProcurement","url":"https://apeprocurement.gov.in","priority":47,"strategy":"multi_step_filter","has_captcha":True,"pagination":"page_numbers"},
{"name":"Maharashtra MahaTender","url":"https://mahatenders.gov.in","priority":48,"strategy":"multi_step_filter","has_captcha":True,"pagination":"page_numbers"},
{"name":"Tamil Nadu Tenders","url":"https://tntenders.gov.in","priority":49,"strategy":"multi_step_filter","has_captcha":True,"pagination":"page_numbers"},
{"name":"Kerala eTender","url":"https://etenders.kerala.gov.in","priority":50,"strategy":"multi_step_filter","has_captcha":True,"pagination":"page_numbers"},
{"name":"Chhattisgarh eProc","url":"https://eproc.cgstate.gov.in","priority":51,"strategy":"multi_step_filter","has_captcha":True,"pagination":"page_numbers"},
{"name":"Rajasthan eProc","url":"https://eproc.rajasthan.gov.in","priority":52,"strategy":"multi_step_filter","has_captcha":True,"pagination":"page_numbers"},
{"name":"West Bengal eProc","url":"https://wbtenders.gov.in","priority":53,"strategy":"multi_step_filter","has_captcha":True,"pagination":"page_numbers"}

]