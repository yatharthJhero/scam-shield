"""Examples for every rule: {rule id: (texts that must trigger it, texts that must not)}."""

RULE_CASES: dict[str, tuple[list[str], list[str]]] = {
    "ask_secret": (
        ["Please share your OTP to continue", "Send me the 6 digit OTP you received", "Apna OTP bataiye sir jaldi",
         "कृपया अपना ओटीपी बताएं", "Do not worry, share your OTP with our officer", "Reply with your ATM PIN", "Share your O.T.P now",
         "Apna OTP batao, nahi to account band ho jayega", "अपना ओटीपी बताएं, नहीं तो खाता बंद हो जाएगा",
         "Your parcel could not be delivered, share your OTP to reschedule it"],
        ["Never share your OTP with anyone", "123456 is your OTP. Do not share it with anyone.", "OTP kisi ko mat batayein",
         "अपना ओटीपी किसी को न बताएं", "Bank never asks you to share your PIN", "Share OTP 4521 with the delivery agent to get your order",
         "Send me your address with pin code", "Share your OTP with nobody"],
    ),
    "call_forwarding_code": (
        ["Dial *401*9876543210# to activate your delivery", "Parcel ke liye *401*9876543210# dial karein",
         "अपने फ़ोन से *401*9876543210# डायल करें", "Your parcel could not be delivered, dial *21*9876543210# to reschedule",
         "*21*98765 43210# dial karo, nahi to parcel wapas jayega", "Reschedule delivery:\n**61*+919876543210#",
         "Please dial star 401 star and then the number of our delivery boy", "डिलीवरी के लिए *६७*९८७६५४३२१०# डायल करें, नहीं तो पार्सल लौट जाएगा",
         "To stop call forwarding dial *21*9876543210#", "Do not worry, dial *67*9876543210# and your SIM will work"],
        ["Never dial *401* codes that a caller gives you", "Dial *123# to check your balance", "*401* dial mat karein",
         "Do not dial *21*9876543210# if a caller asks", "*21*9876543210# कभी डायल न करें", "*21*9876543210# डायल मत करें",
         "We will never ask you to dial *401* followed by a number", "To forward your calls dial *21*<number>#. To stop, dial ##21#",
         "If you dialled it by mistake, dial ##002# to cancel", "Dial *99*21*1# for mobile banking", "Dial *21*100# for data offers",
         "Beware of callers who tell you to dial *21*9876543210#", "Your A/c **21 is credited with Rs 9876543210"],
    ),
    "pin_to_receive": (
        ["Scan it and enter your UPI PIN to receive the money.", "To receive Rs 5000 scan this QR code", "QR scan karo paise aa jayenge",
         "पैसे पाने के लिए अपना पिन डालें", "Accept the collect request to get your refund"],
        ["Scan the QR code to pay Rs 250 at the counter", "You never need to enter your PIN to receive money",
         "Scan the QR to view our menu", "Enter your PIN only when you pay, not to receive money"],
    ),
    "enter_secret_online": (
        ["Update your PAN card number on the link", "Please verify your bank account details here", "Apna aadhaar update karein"],
        ["Your PAN card has been dispatched", "Do not enter your card details on unknown sites", "Bring your Aadhaar to the exam centre"],
    ),
    "kyc_problem": (
        ["Dear customer your KYC has expired", "Complete your K.Y.C today", "Aapka KYC pending hai", "आपका केवाईसी समाप्त हो गया है"],
        ["Your KYC has been updated successfully", "Visit your home branch to complete your KYC", "KYC stands for know your customer"],
    ),
    "account_block_threat": (
        ["Your account will be blocked", "Your SIM card will be deactivated in 24 hours", "Aapka khata band ho jayega", "आपका खाता बंद हो जाएगा"],
        ["Your card has been blocked as per your request", "Your account is active", "My account manager will call you"],
    ),
    "arrest_threat": (
        ["You are under digital arrest", "An FIR has been registered against you", "Aapke khilaf legal action hoga", "आपके खिलाफ गिरफ्तारी वारंट है",
         "Your parcel contains drugs"],
        ["There is no digital arrest in Indian law", "The movie is about a bank robbery", "No legal action is needed from you", "Drugs awareness camp on Sunday"],
    ),
    "authority_claim": (
        ["This is CBI. Pay the fine now to avoid arrest", "RBI officer: transfer money for verification", "सीबीआई अधिकारी: जांच के लिए पैसे भेजें"],
        ["The policy document is attached", "I am at the customer meeting", "Bro send 200 for lunch"],
    ),
    "stay_on_call": (
        ["Stay on the video call until we finish", "Do not tell anyone about this case", "Keep this matter strictly confidential", "Kisi ko mat batana", "वीडियो कॉल पर बने रहें"],
        ["Do not tell anyone your OTP", "I will be on a call till 5", "Stay home, it is raining", "Never disclose your PIN to anyone", "Please don't tell this code to anyone",
         "Your verification code is 552018. Please keep it confidential."],
    ),
    "advance_fee": (
        ["Pay Rs 1499 refundable registration fee", "Processing fee of Rs 999 required for your loan", "Registration ke liye 500 rupaye jama karein",
         "लोन के लिए प्रोसेसिंग शुल्क जमा करें", "Deposit the security amount to confirm your seat"],
        ["No registration fee is charged", "We never ask candidates to pay any fee", "There is no processing fee on this card",
         "Pay your semester tuition fee before Friday"],
    ),
    "pay_to_verify": (
        ["Transfer money for verification", "Transfer your savings to the RBI account", "Verification ke liye paise transfer karo", "जांच के लिए पैसे भेजें",
         "Pay the penalty to close the matter"],
        ["Transfer the files for verification", "Pay your traffic e-challan penalty at the court", "Never transfer money for verification to anyone"],
    ),
    "wrong_transfer": (
        ["I sent you 2000 by mistake, please send it back", "Galti se 5000 aa gaye aapke account mein, wapas kar do", "गलती से पैसे चले गए, वापस कर दीजिए"],
        ["I took the wrong bus, will be back by 6", "Sent the report by mistake to the old email", "Galti se alarm band ho gaya"],
    ),
    "send_money": (
        ["Mummy this is my new number, send Rs 5000", "My phone is broken, this is my friend's number, need 8000", "Papa naya number hai, 3000 bhej do"],
        ["Bro send 200 for lunch", "Send me the photos", "Pay attention in class"],
    ),
    "relative_new_number": (
        ["Mummy my phone broke, this is my new number", "Hi dad, I am using a friend's phone", "Papa mera phone kho gaya, ye naya number hai",
         "मम्मी यह मेरा नया नंबर है", "Your son met with an accident"],
        ["Mum, dinner at 8?", "My phone battery is low", "Happy birthday bhai"],
    ),
    "disconnection_threat": (
        ["Your electricity will be disconnected tonight", "Power supply will be cut at 9:30 PM", "Aapki bijli aaj raat kat jayegi", "आज रात आपकी बिजली काट दी जाएगी"],
        ["Power will be cut from 10 to 12 for scheduled maintenance", "Your electricity bill of Rs 840 is generated", "Bijli ka bill bhar diya"],
    ),
    "urgency": (
        ["Your KYC has expired, act now", "Your account will be blocked within 2 hours", "Aapka KYC pending hai, turant karein", "आपका खाता बंद हो जाएगा, तुरंत कॉल करें"],
        ["Please call me urgently", "Submit the assignment today", "Bro send 200 for lunch"],
    ),
    "remote_or_apk": (
        ["Install AnyDesk and tell me the code", "Download the apk file to update", "AnyDesk download karo", "एनीडेस्क डाउनलोड करें", "Open SBI-Rewards.apk"],
        ["Never install AnyDesk when a caller asks", "Download our app from the Play Store", "The desk is ready for any visitor"],
    ),
    "guaranteed_returns": (
        ["Guaranteed returns on your money", "Double your investment in 10 days", "Get 5% profit daily", "Paisa double in 7 din", "रोज 3% मुनाफा, गारंटी के साथ रिटर्न"],
        ["Returns are not guaranteed and depend on the market", "Fixed deposit returns are 7% per annum", "The profit fell this quarter"],
    ),
    "pay_for_tasks": (
        ["Like YouTube videos and earn money", "Get paid for simple tasks", "Ghar baithe paise kamaye", "वीडियो लाइक करके पैसे कमाएं"],
        ["Please like and share my video", "Watch the lecture video before class", "The task is due on Friday"],
    ),
    "unrealistic_income": (
        ["Earn Rs 5000 daily", "Daily salary 3000-10000 Rs", "Roz 2000 kamaye", "रोजाना 3000 रुपये कमाएं"],
        ["Salary credited for March", "The internship stipend is Rs 15000 per month", "I walk daily for 5 km"],
    ),
    "off_platform": (
        ["Earn Rs 5000 daily, message me on Telegram", "No interview job, contact HR on WhatsApp", "Ghar baithe paise kamaye, whatsapp par judo"],
        ["See you at the club", "Telegram was invented long ago", "Happy new year to the whole group"],
    ),
    "call_this_number": (
        ["Your power will be disconnected, call 9876543210", "Aapki bijli kat jayegi, is number par call karein", "बिजली कट जाएगी, इस नंबर पर कॉल करें"],
        ["Call me when you reach", "Not you? Call the number on the back of your card.", "I will call tomorrow"],
    ),
    "no_interview_job": (
        ["Job offer without interview", "Direct joining, start tomorrow", "Bina interview naukri", "बिना इंटरव्यू नौकरी पाएं"],
        ["Your interview is on Monday", "The interview went well", "Please bring your resume to the interview"],
    ),
    "job_offer": (
        ["You are shortlisted, no interview needed", "Internship offer, pay registration fee Rs 999", "नौकरी के लिए रजिस्ट्रेशन शुल्क जमा करें"],
        ["Good job on the presentation", "Bro send 200 for lunch", "Lunch at 1?"],
    ),
    "free_email_company": (
        ["Send your resume to tcs.hr@gmail.com", "HR team Infosys: infosys.careers@outlook.com", "भर्ती के लिए jobs2026@gmail.com पर लिखें"],
        ["Mail me at ravi.k@gmail.com", "Write to careers@infosys.com", "My new email is on yahoo now"],
    ),
    "unexpected_prize": (
        ["You have won Rs 25 lakh in KBC lucky draw", "Claim your free gift now", "Aapne 5 lakh ka inaam jeeta hai", "आपकी लॉटरी लगी है",
         "Your mobile number has been awarded £1,900,000", "You took second place in our draw"],
        ["India won the match", "Who won the toss?", "Congratulations on your new job", "She took second place in the race"],
    ),
    "unexpected_refund": (
        ["Your refund is pending, click the link to claim", "Fill the form to receive your cashback", "रिफंड पाने के लिए लिंक पर क्लिक करें"],
        ["Your refund of Rs 499 has been credited to your card", "No refund on sale items", "The refund came yesterday"],
    ),
    "easy_loan": (
        ["Instant loan without documents", "Loan up to 5 lakh, no CIBIL check", "Bina document loan turant", "बिना दस्तावेज लोन पाएं"],
        ["Your loan EMI of Rs 4200 is due on 5 Jan", "I repaid the loan", "Education loan office is on the 2nd floor"],
    ),
    "loan_harassment": (
        ["We will send your photos to all your contacts", "Photo viral kar denge sab ko", "तुम्हारी फोटो वायरल कर देंगे"],
        ["Send me the photos of the trip", "Share the wedding photos with family", "Upload your photo for the ID card"],
    ),
    "parcel_problem": (
        ["Your parcel is on hold due to incomplete address, update here", "Delivery failed, pay Rs 25 to reschedule", "Aapka parcel ruka hai, link par click karein",
         "आपका पार्सल रुक गया है, शुल्क भुगतान करें"],
        ["Your parcel has been delivered", "Your order will arrive tomorrow by 9 PM", "Parcel aa gaya"],
    ),
    "support_number": (
        ["Paytm customer care 9876543210", "Main bank se bol raha hoon", "मैं बैंक से बोल रहा हूं"],
        ["Our customer care team thanks you", "Customer support is open 9 to 5", "Bank band hai aaj"],
    ),
    "click_link": (
        ["Your KYC has expired, click here", "Aapka KYC pending hai, link par click karein", "केवाईसी अपडेट के लिए लिंक पर क्लिक करें"],
        ["Click a photo of the board", "The missing link in evolution", "Open the window"],
    ),
    "url_brand_mismatch": (
        ["http://sbi-kyc-update.example/login", "https://paytm.rewards-claim.top", "hdfcbank.secure-login.xyz/verify"],
        ["https://www.onlinesbi.sbi", "https://hdfc.bank.in/login", "https://www.amazon.in/orders", "https://example.com", "https://jionews-today.example/a"],
    ),
    "url_lookalike": (
        ["http://paytrn.com", "https://amaz0n-offers.com", "http://flipkaart.com", "http://ѕbi.com"],
        ["https://www.paytm.com", "https://flipkart.com", "https://www.python.org"],
    ),
    "url_ip_address": (["http://192.168.4.20/bank", "http://3232235777/login"], ["https://example.com/1.2.3.4", "Version 1.2.3.4 is out"]),
    "url_punycode": (["http://xn--pytm-6na.com", "https://раураl.com/pay"], ["https://paypal.com", "https://example.com/xn--test"]),
    "url_at_trick": (["https://sbi.co.in@evil.example/login", "http://hdfcbank.com:443@1.2.3.4/"], ["https://medium.com/@writer/post", "write to me@example.com"]),
    "url_many_subdomains": (["http://secure.login.bank.account.example.com", "https://a.b.c.d.example.net"], ["https://www.example.com", "https://docs.example.co.in"]),
    "url_shortener": (["Your KYC has expired https://bit.ly/abc", "Claim your prize tinyurl.com/xyz"], ["Notes are here https://bit.ly/abc", "https://example.com/bit.ly"]),
    "url_apk": (["https://example.com/update.apk", "http://files.example.net/sbi.apk?x=1"], ["https://example.com/apkinfo", "https://play.google.com/store"]),
    "url_sensitive_words": (["https://my-verify-now.example/", "http://example.top/login"], ["https://sbi.co.in/login", "https://example.com/about"]),
    "upi_lure_note": (
        ["upi://pay?pa=abc@ybl&pn=Refund%20Dept&am=10", "upi://pay?pa=abc@ybl&pn=Ravi&tn=receive%20cashback"],
        ["upi://pay?pa=shop@okaxis&pn=Sharma%20Stores", "upi://pay?pa=shop@okaxis&pn=Tea&am=20&tn=chai"],
    ),
    "upi_malformed": (
        ["upi://pay?pn=NoAddress", "upi://pay?pa=a1@ybl&pa=b1@ybl", "upi://pay?pa=shop@ybl&am=abc"],
        ["upi://pay?pa=shop@okaxis&pn=Sharma", "upi://pay?pa=shop@okaxis&am=20.50&cu=INR"],
    ),
    "hidden_characters": (["Your ac\u2060count is \u2060ready", "He\u202ello wor\u2063ld friend"], ["Hello world friend", "👨‍👩‍👧 family photo"]),
    "combo_authority_pressure": (
        ["CBI officer: you will be arrested. Transfer money for verification.", "Police: FIR has been registered. Do not tell anyone."],
        ["Police station is near the school", "Transfer money for verification"],
    ),
    "combo_job_fee": (
        ["Internship selected. Pay registration fee Rs 999", "Job without interview. Pay Rs 2000 training fee"],
        ["Internship selected. No registration fee", "Pay registration fee Rs 999 for the marathon"],
    ),
    "combo_lure_fee": (
        ["You have won Rs 25 lakh lottery. Pay processing fee Rs 5000", "Instant loan without documents. Pay file charges Rs 999"],
        ["You have won Rs 25 lakh lottery", "Your loan EMI is due"],
    ),
    "combo_account_link": (
        ["Your account will be blocked. Click here https://bit.ly/x", "Aapki bijli kat jayegi, is number par call karein"],
        ["Your account will be blocked", "Click here for the notes"],
    ),
}  # fmt: skip
