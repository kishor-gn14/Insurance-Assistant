"""
scripts/seed_data.py  —  Comprehensive insurance knowledge base
Covers: health, auto (car + bike), life, home, travel, business
Domains: coverage, exclusions, claims, premiums, underwriting,
         riders, regulations, FAQs, comparisons
"""
import asyncio, sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import asyncpg
from app.config import config
from datetime import date

# ── Policies ──────────────────────────────────────────────────────────────────
POLICIES = [
    ("POL-2024-001","health","Ravi Kumar","ravi.kumar@email.com","9876543210",12000,500000,5000,date(2024,1,1),date(2024,12,31),"active"),
    ("POL-2024-005","health","Deepak Nair","deepak.n@email.com","9876543214",18000,750000,3000,date(2023,9,1),date(2024,8,31),"expired"),
    ("POL-2024-008","health","Anjali Verma","anjali.v@email.com","9876543217",14000,600000,4000,date(2024,5,1),date(2025,4,30),"active"),
    ("POL-2024-009","health","Pradeep Rao","pradeep.r@email.com","9876543220",22000,1000000,2000,date(2024,6,1),date(2025,5,31),"active"),

    ("POL-2024-002","auto","Priya Sharma","priya.s@email.com","9876543211",8500,200000,10000,date(2024,3,1),date(2025,2,28),"active"),
    ("POL-2024-006","auto","Meena Iyer","meena.i@email.com","9876543215",9000,250000,8000,date(2024,4,1),date(2025,3,31),"active"),

    ("POL-2024-010","bike","Arjun Das","arjun.das@email.com","9876543221",3200,80000,3000,date(2024,7,1),date(2025,6,30),"active"),
    ("POL-2024-011","bike","Kiran Bhat","kiran.b@email.com","9876543222",2800,60000,2500,date(2024,2,1),date(2025,1,31),"active"),

    ("POL-2024-003","life","Amit Singh","amit.singh@email.com","9876543212",25000,2000000,0,date(2023,6,1),date(2043,5,31),"active"),
    ("POL-2024-007","life","Suresh Menon","suresh.m@email.com","9876543216",30000,5000000,0,date(2020,1,1),date(2050,12,31),"active"),
    ("POL-2024-012","life","Nalini Krishnan","nalini.k@email.com","9876543223",18000,1500000,0,date(2022,3,1),date(2052,2,28),"active"),

    ("POL-2024-004","home","Sunita Patel","sunita.p@email.com","9876543213",15000,800000,15000,date(2024,2,1),date(2025,1,31),"active"),
    ("POL-2024-013","home","Vijay Nambiar","vijay.n@email.com","9876543224",12000,600000,10000,date(2024,1,1),date(2024,12,31),"active"),

    ("POL-2024-014","travel","Sonal Mehta","sonal.m@email.com","9876543225",4500,2000000,5000,date(2024,8,1),date(2024,8,31),"active"),

    ("POL-2024-015","business","Ramesh Gupta","ramesh.g@email.com","9876543226",85000,5000000,50000,date(2024,1,1),date(2024,12,31),"active"),
]

CLAIMS = [
    # policy_id matches the insertion order of POLICIES list above (1-indexed)
    ("CLM-2024-001","POL-2024-001", 1, "health","Hospitalization for appendix surgery",75000,65000,"approved",date(2024,3,15),date(2024,3,30),"All documents verified. Pre-authorization obtained."),
    ("CLM-2024-002","POL-2024-002", 5, "auto","Rear-end collision damage repair",45000,35000,"approved",date(2024,4,10),date(2024,4,25),"FIR filed. Garage estimate verified."),
    ("CLM-2024-003","POL-2024-001", 1, "health","Knee surgery and physiotherapy",120000,None,"under_review",date(2024,6,20),None,"Awaiting surgeon's discharge summary."),
    ("CLM-2024-004","POL-2024-004",12, "home","Water damage from burst pipe",35000,28000,"approved",date(2024,2,28),date(2024,3,15),"Plumber inspection report verified."),
    ("CLM-2024-005","POL-2024-006", 6, "auto","Windshield replacement",12000,10000,"approved",date(2024,5,5),date(2024,5,12),"Standard glass claim. Cashless processed."),
    ("CLM-2024-006","POL-2024-008", 3, "health","Cancer diagnosis treatment cycle 1",250000,None,"pending",date(2024,7,1),None,"Oncologist report pending. High-value claim escalated."),
    ("CLM-2024-007","POL-2024-010", 7, "bike","Accident damage to bike — front fork and fairing",18000,15000,"approved",date(2024,8,10),date(2024,8,22),"Police report and repair estimate verified."),
    ("CLM-2024-008","POL-2024-011", 8, "bike","Bike theft — total loss",60000,52000,"under_review",date(2024,9,1),None,"FIR filed. Non-traceable certificate awaited from police."),
    ("CLM-2024-009","POL-2024-014",14, "travel","Medical emergency abroad — hospitalization",180000,165000,"approved",date(2024,8,15),date(2024,8,28),"Hospital bills and discharge summary verified."),
    ("CLM-2024-010","POL-2024-013",13, "home","Fire damage to kitchen",90000,78000,"approved",date(2024,6,1),date(2024,6,20),"Fire brigade report and estimate verified."),
]

# ── Knowledge Base Documents ───────────────────────────────────────────────────
DOCS = [

    # ══════════════════════ HEALTH INSURANCE ══════════════════════════════════

    ("health", "Health Insurance — What Is Covered", """
HOSPITALIZATION COVER:
- Inpatient hospitalization for illness or injury requiring more than 24 hours admission
- Room rent, boarding, nursing expenses
- ICU / ICCU charges
- Surgeon, anaesthetist, medical practitioner fees
- Operation theatre charges
- Medicines, drugs, and consumables used during hospitalization
- Blood, oxygen, diagnostic imaging, lab charges

PRE AND POST HOSPITALIZATION:
- Pre-hospitalization: 30 days before admission (doctor visits, diagnostic tests)
- Post-hospitalization: 60 days after discharge (follow-up, medicines, physiotherapy)

DAY CARE PROCEDURES (no 24-hour admission required):
- Cataract surgery
- Dialysis
- Chemotherapy and radiation therapy
- Lithotripsy (kidney stone removal)
- Dental surgery due to accident
- Angiography, angioplasty
- Bone marrow transplant
- More than 540 listed day care procedures

ADDITIONAL BENEFITS:
- Ambulance charges up to ₹5,000 per hospitalization
- Organ donor expenses (surgery cost for donor)
- AYUSH treatments (Ayurveda, Yoga, Unani, Siddha, Homeopathy) at AYUSH hospitals
- Mental health treatment as per Mental Healthcare Act 2017
- Domiciliary hospitalization (home treatment if hospital admission not possible)
- Rehabilitation and pain management
- Bariatric surgery for morbid obesity (BMI > 40 or > 35 with comorbidities)

PREVENTIVE HEALTH CHECKUP:
- Annual health checkup for self and family members
- Usually up to ₹5,000 per year; does not reduce sum insured
    """, "coverage"),

    ("health", "Health Insurance — Waiting Periods Explained", """
INITIAL WAITING PERIOD:
- 30 days from policy start date for any illness-related claim
- Accident claims are covered from day 1 with no waiting period
- Applies to new policies; portability credits waiting period already served

PRE-EXISTING DISEASE (PED) WAITING PERIOD:
- PED: any condition diagnosed or treated in the 48 months before policy purchase
- Waiting period: 2 to 4 years depending on insurer and plan
- After waiting period, PED is covered like any other illness
- Common PEDs: diabetes, hypertension, thyroid, asthma, PCOD, heart disease

SPECIFIC DISEASE WAITING PERIOD (2 years):
- Hernia (all types)
- Hydrocele
- Cataract
- Benign prostate hypertrophy
- Sinusitis and related conditions
- Tonsils
- Joint replacement surgery
- Varicose veins and varicose ulcers
- Calculi — kidney, gallbladder, biliary tract
- Fibromyoma and uterine fibroids

MATERNITY WAITING PERIOD:
- 2 years for normal delivery and caesarean section
- Newborn cover from day 1 included in most policies
- Complications of maternity covered after waiting period

PORTABILITY CREDIT:
- When switching insurers, waiting period already completed is credited
- Continuous coverage without break is required for portability credit
    """, "waiting_periods"),

    ("health", "Health Insurance — Exclusions and What Is Not Covered", """
PERMANENT EXCLUSIONS (never covered):
- Cosmetic, aesthetic, or reconstructive surgery (unless due to accident or cancer)
- Obesity treatment, weight management programs (exception: morbid obesity surgery)
- Infertility, sub-fertility, assisted reproductive treatments (IVF, IUI, ICSI)
- Gender reassignment surgery
- Self-inflicted injuries, attempted suicide
- War, invasion, nuclear weapons, civil war, terrorism
- Experimental or investigational treatment not approved by medical authorities
- Dietary supplements, vitamins, tonics unless part of in-hospital treatment
- Unproven therapies, alternative medicine not at recognized AYUSH hospitals
- Vision correction — spectacles, contact lenses, refractive surgery (LASIK)
- Hearing aids and cochlear implants (unless part of acute accident treatment)
- Dental treatment other than injury treatment (fillings, root canal, dentures)

LIFESTYLE / SUBSTANCE EXCLUSIONS:
- Treatment arising from or aggravated by alcohol or drug use
- Rehabilitation for alcoholism, drug abuse, substance dependency
- Sexually transmitted diseases (STDs) in base plans; HIV/AIDS excluded in most base plans
- Injuries sustained while racing — motor, horse, water, air sports

TIME-BASED EXCLUSIONS:
- First 30 days: illness claims not covered
- First 1-2 years: specific listed diseases
- First 2-4 years: pre-existing diseases
- After PED waiting period ends: all pre-existing conditions fully covered

IMPORTANT DISCLOSURE RULE:
- All pre-existing diseases must be declared at policy purchase
- Concealment of PED voids the policy and leads to claim rejection
- Insurer can repudiate claim within 8 years of policy issue on grounds of fraud
    """, "exclusions"),

    ("health", "Health Insurance — Cashless and Reimbursement Claim Process", """
CASHLESS CLAIM PROCESS (Network Hospitals):
Step 1: Find a network hospital (check insurer app, website, or call TPA helpline)
Step 2: At hospital, go to the insurance / TPA help desk
Step 3: Show health card (digital or physical) and valid ID
Step 4: Hospital raises pre-authorization request to TPA
Step 5: TPA reviews and approves within 30 minutes (emergency) or 4 hours (planned)
Step 6: Get treated; hospital submits discharge summary to TPA
Step 7: TPA settles bill directly with hospital (deductible/co-pay paid by patient)

PLANNED HOSPITALIZATION:
- Intimate insurer at least 3 days before admission
- Get pre-authorization before admission
- Keeps process smooth and avoids cashless denial on admission day

EMERGENCY HOSPITALIZATION:
- Cashless can be requested even after emergency admission
- Intimate insurer within 24 hours of admission
- Pre-authorization will be processed retrospectively

REIMBURSEMENT CLAIM PROCESS (Any Hospital):
Step 1: Get treated and pay bills yourself
Step 2: Collect all original documents:
        • Hospital bills (itemized)
        • Discharge summary
        • All investigation reports (lab, X-ray, MRI, CT)
        • Doctor prescriptions and consultation notes
        • Pharmacy bills
        • Policy copy and ID proof
Step 3: File claim within 30 days of discharge
Step 4: Submit online (portal/app) or courier to TPA office
Step 5: TPA processes and settles within 7-15 working days after receiving complete documents
Step 6: Settlement credited to bank account linked to policy

CLAIM DENIAL AND APPEALS:
- If claim denied, insurer must provide written reason
- File appeal within 15 days of denial
- Escalate to IRDAI Bima Bharosa portal if dispute unresolved
- Insurance Ombudsman handles disputes up to ₹50 lakh

TPA CONTACT:
- TPA helpline must be available 24x7
- Available on policy schedule document and insurer website
    """, "claims"),

    ("health", "Health Insurance — Premiums, NCB, and Top-Up Plans", """
PREMIUM CALCULATION FACTORS:
- Age of insured (primary driver of premium)
- Sum insured chosen
- Pre-existing diseases disclosed
- City of residence (metro vs non-metro)
- Number of family members (individual vs floater)
- Add-on covers selected
- Policy term (annual, 2-year, 3-year)

APPROXIMATE PREMIUM RANGES (Individual, no PED):
Age 18-25, ₹5 lakh SI:    ₹5,000 - ₹8,000 per year
Age 26-35, ₹5 lakh SI:    ₹7,000 - ₹12,000 per year
Age 36-45, ₹5 lakh SI:    ₹12,000 - ₹18,000 per year
Age 46-55, ₹10 lakh SI:   ₹20,000 - ₹32,000 per year
Age 56-65, ₹10 lakh SI:   ₹30,000 - ₹50,000 per year
Senior (65+), ₹5 lakh SI: ₹45,000 - ₹80,000 per year

FAMILY FLOATER vs INDIVIDUAL:
- Family Floater: single sum insured shared by all members; cheaper
- Individual: separate sum insured per person; better for families with elderly parents
- Rule: if senior parents included, individual plans are better

NO CLAIM BONUS (NCB):
- 10-50% increase in sum insured for every claim-free year
- Some plans offer NCB up to 100% doubling the sum insured
- NCB is reset partially or fully on a claim; some plans protect NCB

TOP-UP AND SUPER TOP-UP:
- Top-up: kicks in after a single claim exceeds deductible
- Super Top-up: aggregates all claims in a year; kicks in when total crosses deductible
- Use base plan ₹5 lakh + super top-up ₹20 lakh for cost-effective high coverage

SECTION 80D TAX DEDUCTION:
- Self, spouse, children premiums: up to ₹25,000 deduction
- Parents below 60: additional ₹25,000 deduction
- Senior citizen parents: up to ₹50,000 deduction
- Maximum total deduction: ₹1,00,000 per year
    """, "premiums"),

    ("health", "Health Insurance — Riders and Add-On Covers", """
POPULAR HEALTH INSURANCE RIDERS AND ADD-ONS:

1. CRITICAL ILLNESS RIDER:
   - Lump sum payout on diagnosis of listed critical illnesses
   - Common list: cancer, heart attack, stroke, kidney failure, major organ transplant,
     coronary artery bypass, aorta graft surgery, primary pulmonary arterial hypertension,
     multiple sclerosis, motor neuron disease, coma, total blindness, deafness
   - Payout is independent of actual medical expenses
   - Can be used for income replacement, EMI payments, lifestyle adjustments

2. PERSONAL ACCIDENT RIDER:
   - Covers accidental death and permanent disability
   - Sum insured paid to nominee on accidental death
   - Partial disability: proportionate payout (e.g., loss of one limb = 50%)
   - Temporary total disability: weekly compensation

3. MATERNITY COVER:
   - Normal and caesarean delivery covered after 2-year waiting period
   - Newborn baby expenses covered from day 1 (vaccinations, treatment)
   - Some plans cover complications of pregnancy from day 1

4. OPD COVER (Out-Patient Department):
   - Covers doctor consultations, diagnostics, pharmacy without hospitalization
   - Useful for frequent doctor visitors
   - Usually has a fixed annual limit (₹5,000 - ₹20,000)

5. ROOM RENT WAIVER:
   - Removes the room rent sub-limit restriction
   - Without this, room rent limited to 1-2% of sum insured per day
   - Critical for high-cost hospitals in metro cities

6. CO-PAYMENT WAIVER:
   - Removes mandatory patient co-pay (usually 10-20% on senior plans)
   - Recommended for senior citizens to avoid out-of-pocket costs

7. INTERNATIONAL SECOND OPINION:
   - Online second opinion from international specialists
   - Available for critical illness diagnoses
    """, "riders"),

    ("health", "Health Insurance — IRDAI Regulations and Policyholder Rights", """
KEY IRDAI REGULATIONS FOR HEALTH INSURANCE:

STANDARDIZATION (effective 2020 onwards):
- Standard Health Insurance Product: Arogya Sanjeevani — mandatory for all insurers
- Standard terms for pre-existing diseases, waiting periods, exclusions
- No sub-limits on room rent in Arogya Sanjeevani

CLAIM SETTLEMENT:
- Cashless: insurer must respond to pre-auth within 1 hour for planned, 30 minutes for emergency
- Reimbursement: settled within 30 days of receiving all documents
- Deficiency notice: insurer must communicate missing documents within 15 days

POLICYHOLDER RIGHTS:
- Free look period: 15 days (30 days for distance marketing) to review and return policy
- Portability: right to port policy to another insurer without losing waiting period credit
- Grievance redressal: insurer must resolve complaints within 15 days
- Appeal: Insurance Ombudsman for disputes up to ₹50 lakh; free of cost
- IRDAI Bima Bharosa: online portal for complaints at bimabharosa.irdai.gov.in

MORATORIUM PERIOD:
- After 8 continuous years with same insurer, claim cannot be contested on PED grounds
- Protection against claim rejection for honest policyholders with long tenure

RENEWAL:
- Insurer cannot refuse renewal except on grounds of fraud or misrepresentation
- Premium may increase on renewal based on age band or claim experience
- Lifelong renewability is standard for most individual health plans

IRDAI INSURANCE REPOSITORY:
- All policies available digitally via Insurance Repository
- e-Insurance Account (eIA) stores all policies in one place
    """, "regulations"),

    ("health", "Health Insurance — FAQ for All Common Questions", """
Q: What is health insurance sum insured?
A: Maximum amount the insurer will pay for medical expenses in a policy year. It resets every year on renewal. Example: ₹5 lakh sum insured means insurer pays up to ₹5 lakh per year.

Q: What is a deductible or co-pay?
A: Deductible: fixed amount you pay before insurance kicks in. Co-pay: percentage of each claim you pay. Example: 10% co-pay on ₹1 lakh claim = you pay ₹10,000, insurer pays ₹90,000.

Q: What is the difference between individual and family floater plan?
A: Individual: each person has their own separate sum insured. Family Floater: one shared sum insured for the whole family. Floater is cheaper but riskier if multiple family members claim in the same year.

Q: My claim was rejected — what can I do?
A: Step 1: Get written rejection reason from insurer. Step 2: File a complaint with insurer's grievance cell (resolve in 15 days). Step 3: Escalate to IRDAI Bima Bharosa portal. Step 4: Approach Insurance Ombudsman for disputes up to ₹50 lakh. Process is free.

Q: Can I have two health insurance policies?
A: Yes. You can claim from multiple policies. Primary policy settles first; remaining balance can be claimed from secondary policy. Declare both policies at time of claim.

Q: What is an e-card or health card?
A: A digital or physical card provided by insurer/TPA with policy details, TPA helpline, and ID number. Used at network hospitals for cashless treatment.

Q: How do I increase my sum insured?
A: At renewal time, you can request sum insured enhancement. Medical tests may be required above certain age or sum insured threshold. NCB also automatically increases sum insured.

Q: Is AYUSH treatment covered?
A: Yes. Treatments in government-recognized AYUSH hospitals (Ayurveda, Yoga, Unani, Siddha, Homeopathy) are covered under IRDAI mandate since 2013.

Q: What happens to my policy if I lose my job?
A: Group health insurance from employer ends. You can individually port or convert to a retail policy. Do this without a break to preserve waiting period credits.

Q: What is a network hospital?
A: A hospital with a cashless arrangement with your TPA/insurer. List is on insurer website, app, or helpline. Non-network hospitals require reimbursement.
    """, "faq"),

    # ══════════════════════ BIKE / TWO-WHEELER INSURANCE ═════════════════════

    ("bike", "Bike Insurance — Complete Coverage Guide", """
TWO-WHEELER INSURANCE IN INDIA:

THIRD PARTY (TP) INSURANCE — MANDATORY BY LAW:
- Covers legal liability for injury or death to third parties
- Covers third-party property damage up to ₹1 lakh
- Compulsory under Motor Vehicles Act 1988
- Driving without valid TP insurance: fine ₹2,000 first offence, ₹4,000 repeat offence + imprisonment
- Premium is fixed by IRDAI (not negotiable)
- Long-term TP policy: 5-year mandatory for new bikes

COMPREHENSIVE INSURANCE (Own Damage + Third Party):
- Third party cover (mandatory) PLUS own damage cover for your bike
- Own damage covers:
  • Accidental damage (collision, overturning)
  • Fire, explosion, self-ignition
  • Theft of the bike or parts
  • Natural calamities: flood, earthquake, storm, hailstorm, landslide
  • Malicious act, riot, strike
  • Transit damage (truck, rail)

OWN DAMAGE (OD) PREMIUM FACTORS:
- IDV (Insured Declared Value) of the bike
- Bike age (depreciation reduces IDV each year)
- Engine cubic capacity (CC)
- City of registration (higher risk cities = higher premium)
- Claim history (No Claim Bonus lowers premium)

IDV AND DEPRECIATION:
Age 0-6 months:    IDV = 95% of ex-showroom price
Age 6-12 months:   IDV = 85%
Age 1-2 years:     IDV = 80%
Age 2-3 years:     IDV = 70%
Age 3-4 years:     IDV = 60%
Age 4-5 years:     IDV = 50%
Above 5 years:     IDV agreed between insurer and owner

PREMIUM ESTIMATE BY CC:
Up to 75 CC:       ₹1,200 - ₹2,000 per year (comprehensive)
75 CC to 150 CC:   ₹2,000 - ₹4,000 per year
150 CC to 350 CC:  ₹4,000 - ₹8,000 per year
350 CC and above:  ₹8,000 - ₹20,000 per year (premium bikes)
    """, "coverage"),

    ("bike", "Bike Insurance — Add-Ons and Riders", """
POPULAR BIKE INSURANCE ADD-ONS:

1. ZERO DEPRECIATION (Nil Depreciation / Bumper-to-Bumper):
   - Claim full repair/replacement cost without depreciation deductions
   - Without it: plastic parts depreciated at 50%, rubber at 50%, fibre at 30%
   - Best add-on for bikes less than 3 years old
   - Slightly higher premium but large savings at claim time

2. ROADSIDE ASSISTANCE (RSA):
   - 24x7 assistance for:
     • Flat tyre: wheel change or tyre inflation
     • Empty fuel tank: fuel delivery
     • Dead battery: jump start or battery replacement
     • Minor repairs on the spot
     • Towing to nearest garage (within 50 km typically)
     • Hotel accommodation if stranded far from home
   - Most useful for long-distance riders and touring bikes

3. ENGINE PROTECTION COVER:
   - Covers engine damage due to water ingression (flood/waterlogging)
   - Covers gearbox and differential damage
   - Standard OD does not cover engine damage due to owner's negligence
   - Highly recommended in flood-prone cities

4. CONSUMABLES COVER:
   - Covers cost of nuts, bolts, screws, oil, grease, bearings during repair
   - Standard OD excludes consumables; this fills the gap
   - Inexpensive add-on, typically ₹300-₹500 per year

5. PERSONAL ACCIDENT COVER FOR PILLION:
   - Mandatory PA cover for owner-driver is included in base policy (₹15 lakh)
   - Separate add-on required for pillion passenger
   - Covers accidental death and disability for pillion

6. RETURN TO INVOICE (RTI):
   - In case of total loss or theft: receive original invoice value instead of depreciated IDV
   - Bridges the gap between IDV and invoice price
   - Available only for bikes up to 3 years old

7. NCB PROTECTION COVER:
   - Protects your No Claim Bonus even after one claim per year
   - Without NCB protection: one claim resets NCB to 0%
   - Worth buying if you have accumulated 25%+ NCB
    """, "riders"),

    ("bike", "Bike Insurance — Claim Process", """
BIKE INSURANCE CLAIM PROCESS:

STEP 1 — IMMEDIATELY AFTER ACCIDENT/THEFT:
- Do not move the bike from accident spot if major damage
- Take multiple photographs of damage, vehicle position, surroundings
- For third-party injury: call ambulance and police
- For theft: file FIR at nearest police station within 24 hours
- Inform insurer / agent immediately (most have 24x7 claim helpline)

STEP 2 — DOCUMENT COLLECTION:
For Accident Claim:
  • FIR copy (if filed)
  • Driving licence of rider at time of accident
  • RC (Registration Certificate) of bike
  • Insurance policy copy
  • Estimate of repairs from garage
  • Photographs of damage

For Theft Claim:
  • FIR copy
  • Non-traceable certificate from police (issued after 90 days)
  • RC and all keys of bike
  • Policy document
  • RTO transfer paper (Form 28, 29, 30)

STEP 3 — SURVEYOR INSPECTION:
- Insurer appoints a licensed surveyor within 24-48 hours
- Surveyor inspects damage, verifies FIR, documents, driving licence
- Do not repair bike before surveyor inspection (claim may be rejected)
- Surveyor submits report to insurer

STEP 4 — REPAIR AND SETTLEMENT:
Cashless (at network garage):
  - Insurer pays garage directly
  - Pay deductible and non-admissible items yourself

Reimbursement (non-network garage):
  - Pay full repair bill
  - Submit bills + surveyor report + documents to insurer
  - Reimbursement within 7-15 working days

CLAIM REJECTION REASONS TO AVOID:
- Riding without valid driving licence
- Riding under influence of alcohol or drugs
- Using bike for commercial purposes (delivery) without commercial permit
- Expired policy at time of accident
- Not informing insurer within prescribed time
    """, "claims"),

    ("bike", "Bike Insurance — Exclusions", """
WHAT IS NOT COVERED IN BIKE INSURANCE:

STANDARD EXCLUSIONS:
- Normal wear and tear, mechanical or electrical breakdown
- Depreciation (unless zero-dep add-on purchased)
- Damage from own negligence (overloading, wrong fuel)
- Consequential loss (financial loss due to bike being off-road)
- Loss of accessories not declared at time of policy purchase
- Damage while bike used for purposes beyond permitted use (e.g., racing)
- Damage when rider has no valid driving licence
- Damage when rider is under influence of alcohol or drugs

ENGINE-SPECIFIC EXCLUSIONS (without Engine Protection add-on):
- Water ingression into engine (flooding, waterlogging)
- Hydrostatic lock damage
- Oil leakage causing engine damage
- Mechanical breakdown of engine parts

GEOGRAPHICAL EXCLUSIONS:
- Claims arising from incidents outside India
- Damage in restricted/prohibited zones

THIRD-PARTY LIMITATIONS:
- Property damage to third party limited to ₹1 lakh per incident
- Own vehicle damage not covered under TP-only policy

USAGE-BASED EXCLUSIONS:
- Bike used as taxi or delivery vehicle without proper permit
- Damage during motor racing, speed testing, or reliability trials
- Deliberate damage by owner
    """, "exclusions"),

    ("bike", "Bike Insurance — FAQ", """
Q: Is bike insurance compulsory in India?
A: Yes. Third party insurance is mandatory under the Motor Vehicles Act 1988. New bikes must have 5-year TP policy. Driving without insurance: fine ₹2,000-₹4,000 + licence suspension risk.

Q: What is IDV in bike insurance?
A: Insured Declared Value — the current market value of your bike after depreciation. This is the maximum amount you will receive in case of total loss or theft. Higher IDV = higher premium but better protection.

Q: How is NCB calculated for bike insurance?
A: No Claim Bonus reduces your own damage premium:
   1 claim-free year: 20% discount
   2 claim-free years: 25% discount
   3 claim-free years: 35% discount
   4 claim-free years: 45% discount
   5+ claim-free years: 50% discount
   NCB applies only to OD premium, not TP premium.

Q: Can I transfer NCB if I sell my bike?
A: NCB belongs to the owner, not the bike. When you sell your bike, retain your NCB certificate and apply it on your next bike's insurance.

Q: What if I ride without a licence and meet with an accident?
A: Claim will be rejected outright. Riding without valid DL is a fundamental policy condition. Insurer can also deny third-party claims in some cases.

Q: Can I insure a bike older than 15 years?
A: Yes, but some insurers refuse or charge higher premium. IDV will be low (mutually agreed). Third-party insurance is always available regardless of age.

Q: What is the difference between comprehensive and third-party bike insurance?
A: Third-party covers only damage you cause to others. Comprehensive covers both third-party liability AND damage to your own bike from accidents, theft, fire, natural disasters.

Q: How do I insure accessories and modifications on my bike?
A: Declare all accessories and modifications at policy purchase. They are covered as additional IDV. Undeclared accessories are not covered.

Q: What happens if my bike is stolen?
A: File FIR immediately. Inform insurer within 24 hours. Police will investigate. After 90 days, police issue a non-traceable certificate. Submit this with all documents for total loss settlement.

Q: Is pillion passenger covered?
A: Owner-driver PA cover (₹15 lakh) is mandatory. Pillion passenger is NOT automatically covered — you need a paid pillion PA rider add-on.
    """, "faq"),

    # ══════════════════════ AUTO (CAR) INSURANCE ══════════════════════════════

    ("auto", "Car Insurance — Comprehensive Coverage Guide", """
MOTOR INSURANCE FOR CARS — COVERAGE:

THIRD PARTY LIABILITY (Mandatory):
- Bodily injury or death to third party: unlimited liability
- Third-party property damage: up to ₹7.5 lakh
- Personal Accident cover for owner-driver: ₹15 lakh (mandatory since 2019)

OWN DAMAGE COVER:
- Accidental damage: collision, overturning, impact
- Fire, explosion, self-ignition, lightning
- Theft of vehicle or parts
- Natural calamities: flood, cyclone, earthquake, hailstorm, landslide, rockslide
- Man-made calamities: riot, strike, malicious acts, terrorist activity
- Transit damage: by road, rail, inland waterway, air, lift

IDV (INSURED DECLARED VALUE):
- Current market value of the car (ex-showroom minus depreciation)
- IDV = Maximum claim amount for total loss or theft
- Higher IDV = higher premium but better coverage

DEPRECIATION ON PARTS:
- Rubber/nylon/plastic/fibreglass parts: 50%
- Glass parts: nil
- Other parts: based on vehicle age (0-25% to 40-50%)
- Zero-dep add-on removes depreciation deductions

PREMIUM FACTORS FOR CARS:
- Make and model (luxury cars cost more to insure)
- Engine capacity (CC)
- Fuel type (petrol, diesel, CNG, electric)
- Age of vehicle
- City of registration
- NCB accumulated
- IDV chosen
- Add-ons selected
    """, "coverage"),

    ("auto", "Car Insurance — Add-Ons and Riders", """
ESSENTIAL CAR INSURANCE ADD-ONS:

1. ZERO DEPRECIATION (most popular add-on):
   - No depreciation applied on parts during claim settlement
   - Claim full cost of part replacement
   - Available for cars up to 5 years old (some insurers up to 7)
   - Premium increase: 15-25% over base OD premium

2. ENGINE PROTECTION:
   - Covers engine damage from water ingression, oil leakage, hydrostatic lock
   - Standard policy excludes engine damage not directly from accident
   - Essential for cars in flood-prone areas

3. ROADSIDE ASSISTANCE:
   - 24x7 help for flat tyre, fuel, battery jump start, towing
   - Hotel stay if stranded overnight far from home
   - Key retrieval assistance

4. RETURN TO INVOICE:
   - Total loss or theft: paid original invoice price minus TP and registration
   - Covers the gap between IDV and purchase price
   - Available for cars up to 3 years old

5. NCB PROTECTION:
   - One claim per year will not reduce your NCB
   - Ideal when NCB has reached 35% or above

6. KEY AND LOCK REPLACEMENT:
   - Covers cost of replacing lost or stolen keys
   - Covers lockout assistance

7. TYRE PROTECT:
   - Covers tyre damage from cuts, bursts, bulges
   - Standard policy covers tyres only in accidents, not standalone damage

8. DAILY ALLOWANCE:
   - Cash benefit while car is in garage after a claim
   - Typically ₹500-₹1,500 per day for up to 10-15 days

9. CONSUMABLES COVER:
   - Engine oil, coolant, nuts, bolts, screws during repair
   - Typically costs ₹500-₹800 per year
    """, "riders"),

    ("auto", "Car Insurance — No Claim Bonus Guide", """
NO CLAIM BONUS (NCB) FOR CAR INSURANCE:

WHAT IS NCB:
- Reward for not making any own damage claim in a policy year
- Applied as discount on Own Damage premium at renewal
- Does not apply to Third Party premium

NCB SLAB:
1 claim-free year:  20% OD discount
2 claim-free years: 25% OD discount
3 claim-free years: 35% OD discount
4 claim-free years: 45% OD discount
5+ claim-free years: 50% OD discount (maximum)

SAVINGS EXAMPLE:
Base OD premium: ₹15,000
NCB at 50%: savings of ₹7,500
Effective OD premium after NCB: ₹7,500

NCB RULES:
- Any own damage claim resets NCB to 0% (without NCB protection add-on)
- Third party claims do NOT affect NCB
- Windshield-only claims (using cashless) may or may not affect NCB (insurer-specific)
- NCB is transferable when switching insurers (get NCB certificate)
- NCB is owner's property, not the vehicle's — takes NCB to new car

PROTECTING YOUR NCB:
- Small claims (under ₹5,000-₹10,000): consider paying out of pocket to protect NCB
- Calculate: NCB savings over 3-5 years vs small claim value
- Buy NCB protection rider if NCB is at 35% or higher
- Example: at 50% NCB, a ₹3,000 dent claim would cost ₹7,500+ in lost NCB savings

NCB CERTIFICATE:
- Issued by current insurer when you switch
- Valid for 90 days from policy expiry
- Submit to new insurer within 90 days to transfer NCB
    """, "premiums"),

    ("auto", "Car Insurance — Claims Process", """
CAR INSURANCE CLAIM PROCESS:

IMMEDIATELY AFTER ACCIDENT:
1. Ensure safety — move to safe spot, check for injuries
2. Call police (mandatory for third-party injuries, theft, major damage)
3. Do NOT admit fault or make payments at accident spot
4. Photograph — all vehicles, damage, licence plates, road conditions, FIR
5. Collect third-party details: name, phone, vehicle number, insurance details
6. Call insurer helpline (number on insurance certificate / app)
7. Do NOT repair vehicle before surveyor inspection

DOCUMENTS FOR CAR ACCIDENT CLAIM:
- Claim form (available on insurer portal)
- FIR copy (for third-party injury, theft, major collision)
- Driving licence (valid at time of accident)
- RC Book of vehicle
- Original estimate from garage
- Photographs of damage
- Policy copy

SURVEYOR PROCESS:
- Insurer deputes licensed surveyor within 24-48 hours
- Surveyor physically inspects vehicle and verifies documents
- Issues surveyor report to insurer
- Do NOT repair before surveyor visit (exception: emergency safety repair)

CASHLESS REPAIR:
- Drive (or tow) to insurer's network garage
- Garage raises job card and sends to insurer
- Repair done; insurer pays garage directly
- You pay deductible, depreciation (if no zero-dep), and non-admissible items

REIMBURSEMENT:
- Repair at any garage
- Pay full amount
- Submit bills with all documents
- Insurer reimburses within 15 working days
    """, "claims"),

    ("auto", "Car Insurance — FAQ", """
Q: What is the minimum car insurance required by law?
A: Third party insurance with ₹15 lakh personal accident cover for owner-driver is mandatory. Comprehensive is optional but recommended.

Q: How much does car insurance cost?
A: Depends on IDV, car age, city, NCB, and add-ons. Roughly:
   Small hatchback (₹5-7 lakh car): ₹8,000-₹15,000/year (comprehensive)
   Mid-size sedan (₹10-15 lakh): ₹12,000-₹22,000/year
   SUV (₹15-25 lakh): ₹18,000-₹35,000/year
   Luxury (₹25 lakh+): ₹30,000-₹80,000/year

Q: Can I insure a second-hand car?
A: Yes. Get inspection done. Insurer sets IDV based on current market value. Transfer ownership in RC within 14 days of purchase — insurance follows.

Q: What if I drive someone else's car and have an accident?
A: The car owner's insurance covers third-party liability. For own damage, the car owner's policy applies (not your personal policy).

Q: My car was damaged in a parking lot — is it covered?
A: Yes. Comprehensive covers parking lot damage (vandalism, hit-and-run). File police complaint for vandalism. Photograph damage for claim.

Q: Is CNG kit covered?
A: Only if declared to insurer at policy time. Add CNG kit value to IDV and pay additional premium. Undeclared CNG kits are not covered.

Q: What is a surveyor and can I refuse the inspection?
A: A licensed surveyor is appointed by insurer to assess damage. You cannot refuse — claim will not be processed without surveyor's report.
    """, "faq"),

    # ══════════════════════ LIFE INSURANCE ════════════════════════════════════

    ("life", "Life Insurance — Types of Plans Explained", """
TYPES OF LIFE INSURANCE IN INDIA:

1. TERM LIFE INSURANCE (Pure Protection):
   - Pure death benefit: sum assured paid to nominee on death
   - No maturity benefit (no money back if you survive)
   - Cheapest form of life insurance — maximum cover at minimum premium
   - Recommended for: primary earners, loan protection, income replacement
   - Example: ₹1 crore cover for 30-year-old male — ₹8,000-₹12,000/year

2. WHOLE LIFE INSURANCE:
   - Covers entire lifetime (up to age 99 or 100)
   - Builds cash value over time
   - Premium higher than term
   - Used for wealth transfer and estate planning

3. ENDOWMENT PLANS:
   - Insurance + savings combined
   - Death benefit + maturity benefit (if you survive the term)
   - Higher premium, lower returns than mutual funds
   - Suitable for risk-averse savers who want guaranteed returns

4. UNIT LINKED INSURANCE PLANS (ULIPs):
   - Insurance + market-linked investment
   - Premium split between life cover and equity/debt fund
   - 5-year lock-in period
   - Returns not guaranteed; market-linked
   - Suitable for long-term investors with insurance need

5. MONEY BACK PLANS:
   - Periodic payouts during policy term
   - Survival benefit at intervals + full sum assured on death at any time
   - Lower effective returns than pure investment

6. CHILD PLANS:
   - Ensures child's future financial needs (education, marriage)
   - Waiver of premium on parent's death: policy continues, benefits paid
   - Can be term or endowment structure

7. PENSION / ANNUITY PLANS:
   - Accumulation phase: pay premiums, corpus builds
   - Distribution phase: receive regular pension/annuity
   - 1/3 of corpus as lump sum; rest must be annuitized (as per regulations)
    """, "coverage"),

    ("life", "Life Insurance — How Much Cover Do You Need?", """
LIFE INSURANCE SUM ASSURED CALCULATION:

HUMAN LIFE VALUE (HLV) METHOD:
- Estimate future income minus expenses × remaining working years
- HLV = Annual income × (1 - tax rate) × Working years remaining
- Example: ₹10 lakh annual income, 30 years left, 20% tax rate
  HLV = ₹10 lakh × 0.8 × 30 = ₹2.4 crore

INCOME REPLACEMENT METHOD (most practical):
- Rule of thumb: 10-15 times your annual income
- Annual income ₹10 lakh → cover ₹1 crore to ₹1.5 crore
- Add outstanding loans (home loan, car loan, personal loan)
- Add children's education corpus requirement
- Subtract existing assets (investments, savings)

LOAN PROTECTION:
- Home loan: insurance equal to outstanding loan amount
- Decreasing term plan matches reducing loan balance
- Ensures family keeps the house even if earner dies

LIFE STAGE REQUIREMENTS:
Young and single (no dependents): minimum term insurance for loan liabilities
Married with young children: 15-20x annual income
Married with older children: 10-12x annual income
Near retirement, children independent: focus on health insurance

PREMIUM ESTIMATION:
₹1 crore term cover, age 25, 35-year term: ₹8,000-₹12,000/year
₹1 crore term cover, age 35, 25-year term: ₹12,000-₹18,000/year
₹1 crore term cover, age 45, 15-year term: ₹25,000-₹40,000/year
    """, "premiums"),

    ("life", "Life Insurance — Death Claim Process", """
LIFE INSURANCE DEATH CLAIM PROCESS:

WHO CAN FILE:
- Registered nominee (primary claimant)
- Legal heir if no nominee registered
- Assignee if policy was assigned

STEP 1 — INTIMATE THE INSURER:
- Notify as soon as possible (no specific deadline but early is better)
- Call helpline or visit nearest branch
- Intimate online via insurer portal if available
- Provide: policy number, name of life assured, date of death

STEP 2 — DOCUMENT SUBMISSION:
Standard documents (all claims):
  • Death certificate (original + attested copies)
  • Claimant's statement form (insurer provides)
  • Original policy bond / document
  • ID proof of claimant (Aadhaar, PAN, passport)
  • Address proof of claimant
  • Bank account details for NEFT settlement

Additional for accidental death:
  • FIR copy
  • Post-mortem report
  • Inquest panchanama
  • Hospital records (if hospitalized before death)

Additional for early claims (within 3 years of policy):
  • Medical records of deceased
  • Employer certificate with medical history
  • Attending physician's report

STEP 3 — INVESTIGATION (for early claims):
- Insurer may appoint investigator for claims within 3 years
- Investigation typically completed in 30-60 days
- Cooperate fully; provide all medical records

STEP 4 — SETTLEMENT:
- Claim settled within 30 days of receiving complete documents
- If investigation required: settled within 90 days
- Payment via NEFT to claimant's registered bank account
- TDS applies on bonus components if applicable

CLAIM REJECTION GROUNDS:
- Material misrepresentation or fraud in proposal form
- Suicide within first year (some policies cover after 1 year)
- Death due to excluded causes (war, adventure sports without rider)
- Policy lapsed at time of death
    """, "claims"),

    ("life", "Life Insurance — Riders and Underwriting", """
LIFE INSURANCE RIDERS:

1. ACCIDENTAL DEATH BENEFIT RIDER:
   - Additional sum assured paid if death is due to accident
   - Example: ₹1 crore base + ₹50 lakh ADB rider = ₹1.5 crore on accidental death
   - Most cost-effective rider

2. CRITICAL ILLNESS RIDER:
   - Lump sum on diagnosis of critical illness
   - 36 illnesses typically covered: cancer, heart attack, stroke, kidney failure, etc.
   - Benefit paid regardless of treatment cost
   - Policy may continue with reduced sum assured or terminate

3. WAIVER OF PREMIUM RIDER:
   - Future premiums waived if policyholder becomes totally and permanently disabled
   - Policy continues as if premiums are being paid
   - Essential for single-income households

4. INCOME BENEFIT RIDER:
   - Monthly income paid to family for 5-10 years after policyholder's death
   - Supplements lump sum death benefit
   - Helps family manage monthly expenses

5. TERM RIDER:
   - Additional term insurance at lower cost within existing policy
   - Useful to boost cover without a new policy

UNDERWRITING PROCESS:
- Insurer assesses risk before issuing policy
- Factors: age, health, occupation, lifestyle, family medical history, income
- Medical tests required above certain sum assured or age thresholds
- Typical thresholds:
  • No medical required: sum assured < ₹25 lakh, age < 35
  • ECG + blood test: sum assured ₹25-50 lakh, age 36-45
  • Complete medical: sum assured > ₹1 crore or age > 50

WHAT HAPPENS AFTER MEDICAL TESTS:
- Standard risk: policy issued at standard premium
- Sub-standard risk: policy issued with extra premium loading
- Postponed: policy deferred due to recent illness (3-6 months)
- Declined: high-risk conditions; try other insurers
    """, "underwriting"),

    ("life", "Life Insurance — Tax Benefits and Regulations", """
LIFE INSURANCE TAX BENEFITS:

PREMIUM PAID — SECTION 80C:
- Deduction up to ₹1.5 lakh per year
- Applies to self, spouse, and children's policies
- Premium must not exceed 10% of sum assured (for policies issued after April 2012)
- Included in the ₹1.5 lakh overall 80C limit with PPF, ELSS, etc.

MATURITY PROCEEDS — SECTION 10(10D):
- Maturity benefit fully tax-free if premium < 10% of sum assured
- Death benefit: always tax-free regardless of amount
- ULIPs: maturity tax-free only if premium < 10% of sum assured
- Policies with premium > 10% of sum assured: maturity taxable as income

PENSION PLANS — SECTION 80CCC:
- Premium deduction up to ₹1.5 lakh (within overall 80C limit)
- Annuity income from pension plans is taxable

IRDAI REGULATIONS FOR LIFE INSURANCE:
- Free look period: 15 days to return policy without penalty
- Grace period: 30 days for annual/semi-annual; 15 days for monthly
- Revival: lapsed policy can be revived within 5 years
- Claim settlement ratio (CSR): IRDAI mandates disclosure; choose insurers with CSR > 95%
- Nomination: mandatory to register nominee; update after marriage, death of nominee
- Assignment: policy can be assigned to bank as security for loan
    """, "regulations"),

    ("life", "Life Insurance — FAQ", """
Q: How much term insurance do I need?
A: At minimum, 10x your annual income. Add all outstanding loans (home, car, personal). A 30-year-old earning ₹10 lakh/year with ₹30 lakh home loan needs at least ₹1.3 crore cover.

Q: Is term insurance a waste if I survive?
A: No. Term insurance is pure risk protection, not investment. Think of it like car insurance — you don't expect an accident, but protection is essential. For investment, use PPF, mutual funds, NPS separately.

Q: What is claim settlement ratio (CSR)?
A: Percentage of claims settled vs claims received. Higher = better. Choose insurers with CSR above 95%. Published annually by IRDAI. Check insurer's IRDAI annual report.

Q: Can I buy term insurance online?
A: Yes. Online term plans are typically 20-30% cheaper than offline. Same coverage, same claim settlement. Medical tests at insurer's designated diagnostic centre.

Q: My nominee is a minor — is the claim paid directly?
A: No. For minor nominees, insurer pays the amount to appointed guardian. Appoint a guardian at time of policy purchase for smooth claim settlement.

Q: Can NRIs buy life insurance in India?
A: Yes. NRIs can buy life insurance in India. Premium paid from NRE account is eligible for 80C deduction. Maturity/death proceeds can be repatriated.

Q: What if I stop paying premium?
A: After paying premiums for 2-3 years, policy acquires paid-up value — reduced sum assured, policy continues without further premium. Or surrender for cash value. Best to continue; lapse is costly.

Q: Can I take a loan against life insurance policy?
A: Yes. Loan available against traditional endowment, whole life, and money-back policies. Typically 80-90% of surrender value. Not available on term plans (no cash value).
    """, "faq"),

    # ══════════════════════ HOME INSURANCE ════════════════════════════════════

    ("home", "Home Insurance — Complete Coverage Guide", """
HOME INSURANCE IN INDIA:

HOME INSURANCE IS NOT MANDATORY (unlike motor) but strongly recommended.

STRUCTURE / BUILDING COVER:
- Damage to the building itself (walls, roof, floors, fixed fittings)
- Covered perils: fire, lightning, explosion, aircraft impact
- Natural disasters: flood, storm, cyclone, earthquake, landslide
- Man-made: riot, strike, malicious damage, impact by vehicle
- Subsidence and landslip
- Does NOT cover: normal wear and tear, government demolition

CONTENTS COVER:
- Furniture and fixtures
- Electronics (TV, laptop, AC, refrigerator, washing machine)
- Jewellery (usually with sub-limit)
- Clothing, personal belongings
- Artworks and antiques (with specific declaration)
- Cash at home (limited, typically ₹10,000-₹25,000)

COMPREHENSIVE HOME INSURANCE COVERS:
Building + Contents + Liability + Rent Loss

PUBLIC / TENANT LIABILITY:
- Legal liability if guest or third party is injured on your property
- Covers legal costs and compensation

LOSS OF RENT:
- If home becomes uninhabitable due to insured peril, rent paid to you
- Covers rent for alternative accommodation while repairs are ongoing

BURGLARY AND HOUSEBREAKING:
- Theft following forcible entry
- Sneak theft (theft without force) may require separate add-on
- Jewellery claims require FIR and may have sub-limits

HOME INSURANCE PREMIUM:
- Typically 0.05% to 0.10% of property value per year
- ₹1 crore property: ₹5,000 to ₹10,000/year for comprehensive cover
- Very affordable compared to the asset value protected
    """, "coverage"),

    ("home", "Home Insurance — Exclusions and Claims", """
HOME INSURANCE EXCLUSIONS:
- Willful destruction or negligence by owner
- Gradual deterioration, wear and tear, mold
- Coastal erosion
- Electrical/mechanical breakdown (can be added as rider)
- War, nuclear risk, terrorism (unless terrorism cover added)
- Unoccupied property for more than 30 days (inform insurer)
- Consequential loss (financial loss from being unable to use property)
- Valuables not specifically listed (jewellery, artworks need separate declaration)

HOME INSURANCE CLAIM PROCESS:
Step 1: Secure the property; prevent further damage
Step 2: Document everything — photograph all damage immediately
Step 3: For theft/burglary: file FIR within 24 hours
Step 4: Inform insurer within 7 days of loss
Step 5: Submit claim form with:
        • Photographs of damage
        • Purchase receipts for damaged items
        • FIR copy (for theft)
        • Repair estimates
        • Policy document
Step 6: Surveyor inspects and assesses damage
Step 7: Settlement within 7-15 days for documented claims

TIPS TO MAXIMISE CLAIM:
- Keep all purchase receipts and invoices for valuables and electronics
- Take photographs of home contents annually (store on cloud)
- Maintain a home inventory list (item + purchase date + value)
- Ensure declared value is adequate (underinsurance leads to proportional settlement)
    """, "claims"),

    # ══════════════════════ TRAVEL INSURANCE ══════════════════════════════════

    ("travel", "Travel Insurance — Complete Guide", """
TRAVEL INSURANCE — WHAT IS COVERED:

MEDICAL EMERGENCY ABROAD:
- Hospitalization and treatment expenses
- Emergency evacuation to India or nearest hospital
- Repatriation of mortal remains
- 24x7 assistance helpline
- Cashless treatment at empanelled hospitals abroad
- Coverage up to $50,000 - $500,000 depending on plan

TRIP CANCELLATION AND INTERRUPTION:
- Non-refundable deposits if trip cancelled due to:
  • Illness or injury of traveller or close relative
  • Death in family
  • Natural disaster at destination
  • Airline insolvency
- Trip interruption: returns early due to emergency

BAGGAGE LOSS AND DELAY:
- Checked-in baggage lost by airline
- Baggage delayed: reimbursement for essential purchases
- Usually limited to ₹20,000 - ₹50,000

FLIGHT DELAY:
- Compensation for flight delays over 6-12 hours
- Covers meals, accommodation during delay

PASSPORT LOSS:
- Emergency travel document costs
- Hotel charges while obtaining replacement

ADVENTURE SPORTS COVER (add-on):
- Skiing, trekking, scuba diving, bungee jumping
- Standard travel insurance excludes adventure sports

WHAT IS NOT COVERED:
- Pre-existing medical conditions (unless disclosed and included)
- Self-inflicted injuries or mental health episodes
- Travel to countries under government travel advisories
- War zones
- Claims from intoxication or drug use

DOMESTIC TRAVEL INSURANCE:
- Covers within India
- Flight delays, cancellations, baggage loss
- Medical emergency during domestic travel
- Cheaper than international travel insurance
    """, "coverage"),

    # ══════════════════════ BUSINESS INSURANCE ════════════════════════════════

    ("business", "Business Insurance — Types and Coverage", """
BUSINESS INSURANCE IN INDIA:

1. COMMERCIAL GENERAL LIABILITY (CGL):
   - Third-party bodily injury or property damage on business premises
   - Products liability (injury caused by your product)
   - Completed operations liability
   - Personal and advertising injury

2. PROPERTY INSURANCE FOR BUSINESS:
   - Office building structure
   - Business contents: furniture, equipment, stock
   - Business interruption: loss of income while premises is damaged
   - Covers fire, flood, theft, vandalism

3. PROFESSIONAL INDEMNITY (PI):
   - Errors and omissions in professional services
   - Essential for: doctors, lawyers, architects, IT companies, consultants
   - Covers legal costs and compensation paid to clients
   - Also called Errors and Omissions (E&O) insurance

4. DIRECTORS AND OFFICERS (D&O):
   - Protects company directors and officers from personal liability
   - Covers wrongful acts, mismanagement, breach of duty allegations
   - Essential for publicly listed companies and startups with investors

5. MARINE CARGO INSURANCE:
   - Goods in transit (import/export)
   - Inland transit of goods
   - Covers damage, loss, theft during transportation

6. WORKERS COMPENSATION / EMPLOYEE INSURANCE:
   - Group health insurance for employees
   - Group personal accident insurance
   - Workmen's compensation for injury during employment
   - Statutory requirement for most businesses

7. CYBER INSURANCE:
   - Data breach costs
   - Ransomware and cyber extortion
   - Business interruption from cyber attack
   - Regulatory fines and penalties
   - Growing rapidly with digitization

8. FIRE INSURANCE:
   - Factory and warehouse fire, explosion, riots
   - Loss of stock due to fire
   - Business interruption cover
    """, "coverage"),

    # ══════════════════════ GENERAL INSURANCE COMPARISON ══════════════════════

    ("health", "Insurance Comparison — How to Choose the Right Plan", """
CHOOSING HEALTH INSURANCE — KEY FACTORS:

CLAIM SETTLEMENT RATIO (CSR):
- Higher is better; aim for > 95%
- Published annually by IRDAI for all insurers
- Check both volume and value settlement ratios

NETWORK HOSPITALS:
- Larger network = more cashless options
- Check if your preferred hospital is in the network
- 5,000+ network hospitals is a good benchmark for national plans

INCURRED CLAIM RATIO (ICR):
- Percentage of premium paid out as claims
- Very low ICR (< 50%): insurer may be underpaying claims
- Very high ICR (> 100%): insurer may be financially stressed
- Healthy range: 70-90%

ROOM RENT LIMITS:
- Without room rent waiver: limited to 1-2% of sum insured per day
- Proportionate deduction: all associated expenses reduced proportionally
- Always buy room rent waiver or choose unlimited room rent plans

CO-PAY:
- Avoid plans with mandatory co-pay for non-senior members
- Senior citizen plans often have 10-20% mandatory co-pay

RESTORATION BENEFIT:
- Sum insured restored after a claim (allows multiple claims per year)
- Important for families with multiple members
- Check if restoration is for same or different illness

COMPARING BIKE VS CAR INSURANCE:
- Bike TP premium: fixed by IRDAI (cheaper than car)
- Bike OD premium: lower than car due to lower IDV
- Bike has higher accident risk but lower theft recovery rate
- Recommended add-ons are similar; zero-dep and RSA most useful
    """, "faq"),

    ("health", "Insurance Underwriting — How Insurers Assess Risk", """
UNDERWRITING IN INSURANCE:

WHAT IS UNDERWRITING:
- Process of evaluating risk before issuing a policy
- Insurer decides: accept/reject, premium amount, exclusions, conditions

HEALTH INSURANCE UNDERWRITING FACTORS:
- Age (older = higher risk = higher premium)
- Body Mass Index (BMI > 30 = overweight loading)
- Pre-existing diseases: diabetes, hypertension, thyroid, heart disease
- Family history: hereditary conditions affect loading
- Occupation: hazardous jobs (mining, oil rig) attract loading
- Smoking/tobacco use: 10-50% loading
- Alcohol consumption: loading for heavy use

MEDICAL TESTS REQUIRED:
Sum insured < ₹10 lakh, age < 45: typically no tests
Sum insured ₹10-25 lakh, age < 55: basic tests (CBC, glucose, urine)
Sum insured > ₹25 lakh or age > 55: comprehensive tests (ECG, lipids, TMT)

UNDERWRITING OUTCOMES:
1. Standard: policy issued at normal premium
2. Sub-standard / Rated: policy issued with extra premium (loading)
3. Exclusion: specific condition excluded from coverage
4. Postponed: deferred for 3-6 months (recent illness/surgery)
5. Declined: very high risk; application rejected

LOADING EXAMPLES:
Controlled diabetes (HbA1c < 8): 25-50% loading
Uncontrolled diabetes (HbA1c > 8): may be declined
Hypertension (controlled): 25% loading
Heart attack history: 50-100% loading or declined
Obesity (BMI > 35): 30-50% loading

MORAL HAZARD AND ADVERSE SELECTION:
- Moral hazard: insured takes more risk because they are covered
- Adverse selection: sicker people are more likely to buy insurance
- Insurers manage both through underwriting, co-pays, and exclusions
    """, "underwriting"),
]


async def seed():
    conn = await asyncpg.connect(config.DATABASE_URL)

    print("Clearing all existing data (order matters for FK)...")
    await conn.execute("DELETE FROM agent_logs")
    await conn.execute("DELETE FROM conversation_history")
    await conn.execute("DELETE FROM insurance_claims")
    await conn.execute("DELETE FROM insurance_policies")
    await conn.execute("DELETE FROM policy_documents")

    # Reset auto-increment sequences so IDs start from 1
    await conn.execute("ALTER SEQUENCE insurance_policies_id_seq RESTART WITH 1")
    await conn.execute("ALTER SEQUENCE insurance_claims_id_seq RESTART WITH 1")
    await conn.execute("ALTER SEQUENCE policy_documents_id_seq RESTART WITH 1")

    print("Seeding policies...")
    for p in POLICIES:
        await conn.execute("""
            INSERT INTO insurance_policies
              (policy_number,policy_type,holder_name,holder_email,holder_phone,
               premium_amount,coverage_amount,deductible,start_date,end_date,status)
            VALUES ($1,$2,$3,$4,$5,$6,$7,$8,$9,$10,$11)
        """, *p)

    print("Seeding claims...")
    for c in CLAIMS:
        await conn.execute("""
            INSERT INTO insurance_claims
              (claim_number,policy_number,policy_id,claim_type,description,
               claim_amount,approved_amount,status,filed_date,settled_date,adjuster_notes)
            VALUES ($1,$2,$3,$4,$5,$6,$7,$8,$9,$10,$11)
        """, *c)

    print("Seeding policy documents...")
    for d in DOCS:
        await conn.execute("""
            INSERT INTO policy_documents (policy_type,document_title,content,category)
            VALUES ($1,$2,$3,$4)
        """, *d)

    await conn.close()
    print(f"✅ Done — {len(POLICIES)} policies, {len(CLAIMS)} claims, {len(DOCS)} documents")

if __name__ == "__main__":
    asyncio.run(seed())