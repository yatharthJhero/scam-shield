import type { Lang } from "@/lib/types";

export interface Lesson {
  id: string; // the scam type used by the engine, so results can link here
  title: string;
  example: string;
  trick: string;
  signs: string[];
  instead: string;
}

export interface LearnContent {
  title: string;
  intro: string;
  habitsTitle: string;
  habits: { title: string; text: string }[];
  lessonsTitle: string;
  lessonsNote: string;
  exampleLabel: string;
  trickLabel: string;
  signsLabel: string;
  insteadLabel: string;
  lessons: Lesson[];
}

const en: LearnContent = {
  title: "Learn the signs",
  intro: "Scams change their story, but they use the same few tricks. Learn these and you will notice most of them without any tool.",
  habitsTitle: "Five habits that stop most scams",
  habits: [
    { title: "Receiving money never needs a PIN", text: "Entering a UPI PIN or scanning a QR code sends money out of your account." },
    { title: "Codes are for you alone", text: "No bank, company or officer needs your OTP, PIN, CVV or password." },
    { title: "Find the number yourself", text: "Use the number on your card, bill or official app, never the one in the message." },
    { title: "Hurry is a warning", text: "“In 2 hours” and “tonight” are there to stop you from thinking. Take ten minutes and ask someone." },
    { title: "Pay nothing to get something", text: "Real jobs, loans, prizes and refunds do not start with a fee." },
  ],
  lessonsTitle: "How each scam works",
  lessonsNote: "The examples are made up.",
  exampleLabel: "What it looks like",
  trickLabel: "The trick",
  signsLabel: "Signs to notice",
  insteadLabel: "What to do instead",
  lessons: [
    { id: "upi_payment", title: "“Scan this QR to receive money”", example: "Sir I have sent Rs 5000 to your QR. Please scan and enter your PIN to receive it.", trick: "The buyer pretends to pay you. The code or request actually takes money from you when you enter the PIN.", signs: ["A buyer who agrees to the price without seeing the item", "A PIN or a scan needed to “receive”", "“I sent too much by mistake, please return it”"], instead: "Give only your UPI ID or number. Check your own bank balance, not a screenshot, before you hand anything over." },
    { id: "bank_kyc", title: "“Your KYC has expired”", example: "Your KYC has expired. Account will be blocked today. Update: sbi-kyc-update.example", trick: "The link opens a copy of the bank’s page that collects your password, card number and OTP.", signs: ["A deadline of today or 24 hours", "A link that is not the bank’s own address", "A mobile number given as “customer care”"], instead: "Open the bank’s app yourself, or visit the branch. Many Indian banks now use addresses that end in .bank.in." },
    { id: "authority_threat", title: "“Digital arrest” and false police calls", example: "A parcel with drugs was sent on your Aadhaar. Stay on the video call and tell nobody.", trick: "People in uniform on a video call frighten you, keep you alone, and make you transfer money for “verification”.", signs: ["You are told to stay on the call or keep it secret", "Money must go to a “safe” or “RBI” account", "Letters with stamps sent on WhatsApp"], instead: "Hang up. There is no such thing as digital arrest in the law. Tell your family and call 1930." },
    { id: "job_internship", title: "Jobs and internships with a fee", example: "You are selected, no interview needed. Pay Rs 1499 refundable registration fee today.", trick: "The offer is false. The fee is the whole purpose, and after it comes another one.", signs: ["Selected without a proper interview", "A fee for registration, training, laptop or ID card", "A Gmail address instead of the company’s own"], instead: "Find the opening on the company’s own careers page. Ask your placement cell. Never pay to work." },
    { id: "task_earning", title: "Easy online tasks", example: "Like 3 videos and earn Rs 150. Then join our prepaid task: put 5,000, get 6,500.", trick: "The first small payments are real, to win your trust. Then you must “deposit” more and more to withdraw.", signs: ["Pay for likes, reviews or ratings", "Moved from WhatsApp to a Telegram group", "You must pay to take out your own earnings"], instead: "Leave as soon as they ask for money. The balance shown on their page is only a number." },
    { id: "courier", title: "Parcel on hold", example: "Your parcel is held due to an incomplete address. Pay Rs 25 within 12 hours: post-redelivery.example", trick: "The small fee is bait. The page takes your card details and then a much larger amount.", signs: ["You were not expecting a parcel", "A tiny fee and a short deadline", "A link that is not the courier’s website"], instead: "Type the courier’s address yourself and enter the tracking number there." },
    { id: "utility_bill", title: "Electricity will be cut tonight", example: "Your power will be disconnected at 9:30 pm. Call the electricity officer now: 90000 00000", trick: "The “officer” asks you to pay a small amount or install an app that lets them see your phone.", signs: ["Sent from an ordinary mobile number", "Disconnection at night, today", "An app to “update” the bill"], instead: "Check the bill in the electricity company’s own app or at its office." },
    { id: "family_emergency", title: "“Mummy, this is my new number”", example: "Papa my phone broke, this is a friend’s number. Please send 15,000, it is urgent.", trick: "They use your worry about someone you love so that you do not check who is writing. Voices can also be copied.", signs: ["A new number and an urgent payment together", "“Do not call, I cannot talk”", "The account is in a stranger’s name"], instead: "Call the old number. Ask something only that person would know." },
    { id: "investment", title: "Guaranteed profit", example: "Our expert group gave 340% last month. Only 12 places left. Start with 10,000.", trick: "The app shows a growing profit that does not exist. When you want to withdraw, they ask for “tax”.", signs: ["Guaranteed or very fast profit", "A WhatsApp or Telegram group full of happy members", "A fee or tax before you can withdraw"], instead: "Check the adviser’s registration on SEBI’s own website. Nobody can promise profit from shares." },
    { id: "loan_app", title: "Instant loans", example: "Loan of 3 lakh approved on your Aadhaar. Pay file charge 2,499 to receive it.", trick: "Either the loan never comes after the fee, or the app copies your contacts and photos to threaten you later.", signs: ["A fee before the loan", "No check of whether you can repay", "An app that wants your contacts and photos"], instead: "Borrow only from a bank or a company registered with the RBI. If you are being threatened, call 1930." },
    { id: "malicious_app", title: "APK files and screen sharing", example: "Your vehicle has a challan. Open RTO_challan.apk to see the photo.", trick: "The file is an app that reads your SMS and codes. Screen sharing apps show your phone to a stranger.", signs: ["A file ending in .apk on WhatsApp", "Wedding cards, challans or bills sent as an app", "A caller who needs a code from a remote support app"], instead: "Install apps only from the official store. Never share your screen while a bank app is open." },
    { id: "refund_support", title: "False customer care", example: "Your refund failed. Call our refund team on 90000 00000 and keep your card ready.", trick: "False helpline numbers are placed in search results, maps and comments. The person who answers is the scammer.", signs: ["A helpline number that is a mobile number", "Asked for an OTP or PIN to give you a refund", "Asked to install a support app"], instead: "Get help from inside the shop’s or airline’s own app. Refunds go back by themselves to the way you paid." },
    { id: "call_forwarding", title: "Codes that forward your calls", example: "Your parcel is on hold. To confirm delivery, dial *21*90000 00000# from your phone.", trick: "The code sends your calls to the scammer’s phone. They then receive calls from your bank and the codes that are read out in them.", signs: ["A code such as *21*, *61*, *67* or *401* with a mobile number after it", "A delivery or SIM problem that a code will “fix”", "The caller stays on the line until you dial"], instead: "Do not dial it. If you already did, dial ##002# to cancel all call forwarding, then tell your bank." },
  ],
};

const hi: LearnContent = {
  title: "ठगी के संकेत जानें",
  intro: "ठग कहानी बदलते रहते हैं, पर तरीके वही गिने-चुने हैं। इन्हें पहचान लें तो ज़्यादातर ठगी आप खुद ही पकड़ लेंगे।",
  habitsTitle: "पाँच आदतें जो ज़्यादातर ठगी रोक देती हैं",
  habits: [
    { title: "पैसे पाने के लिए PIN नहीं लगता", text: "UPI PIN डालने या QR स्कैन करने से पैसे आपके खाते से जाते हैं, आते नहीं।" },
    { title: "कोड सिर्फ़ आपके लिए है", text: "किसी बैंक, कंपनी या अधिकारी को आपके OTP, PIN, CVV या पासवर्ड की ज़रूरत नहीं होती।" },
    { title: "नंबर खुद ढूँढें", text: "कार्ड, बिल या आधिकारिक ऐप पर दिया नंबर इस्तेमाल करें, संदेश में दिया हुआ नहीं।" },
    { title: "जल्दबाज़ी खुद एक चेतावनी है", text: "“2 घंटे में” या “आज रात” इसलिए लिखा जाता है कि आप सोच न सकें। दस मिनट रुकें और किसी से पूछें।" },
    { title: "कुछ पाने के लिए पहले पैसे न दें", text: "असली नौकरी, लोन, इनाम या रिफंड फ़ीस से शुरू नहीं होते।" },
  ],
  lessonsTitle: "हर ठगी कैसे काम करती है",
  lessonsNote: "ये उदाहरण बनाए हुए हैं।",
  exampleLabel: "यह ऐसा दिखता है",
  trickLabel: "चाल क्या है",
  signsLabel: "इन संकेतों पर ध्यान दें",
  insteadLabel: "इसके बजाय यह करें",
  lessons: [
    { id: "upi_payment", title: "“पैसे पाने के लिए यह QR स्कैन करें”", example: "सर, मैंने 5000 रुपये भेज दिए हैं। पाने के लिए QR स्कैन करके PIN डालें।", trick: "खरीदार पैसे देने का नाटक करता है। PIN डालते ही पैसे आपके खाते से निकल जाते हैं।", signs: ["बिना सामान देखे दाम पर तुरंत राज़ी होना", "पैसे “पाने” के लिए PIN या स्कैन माँगना", "“गलती से ज़्यादा भेज दिए, वापस कर दीजिए”"], instead: "सिर्फ़ अपनी UPI ID या नंबर दें। सामान देने से पहले स्क्रीनशॉट नहीं, अपना बैंक बैलेंस देखें।" },
    { id: "bank_kyc", title: "“आपका KYC खत्म हो गया है”", example: "आपका KYC खत्म हो गया है। खाता आज बंद हो जाएगा। अपडेट करें: sbi-kyc-update.example", trick: "लिंक बैंक के पेज की नकल खोलता है जो आपका पासवर्ड, कार्ड नंबर और OTP ले लेता है।", signs: ["आज या 24 घंटे की समय सीमा", "ऐसा लिंक जो बैंक का अपना पता नहीं है", "“कस्टमर केयर” के नाम पर मोबाइल नंबर"], instead: "बैंक का ऐप खुद खोलें या शाखा जाएँ। अब कई भारतीय बैंकों के पते .bank.in पर खत्म होते हैं।" },
    { id: "authority_threat", title: "“डिजिटल अरेस्ट” और नकली पुलिस", example: "आपके आधार से ड्रग्स वाला पार्सल भेजा गया है। वीडियो कॉल पर बने रहें और किसी को न बताएँ।", trick: "वीडियो कॉल पर वर्दी पहने लोग डराते हैं, आपको अकेला रखते हैं और “जाँच” के नाम पर पैसे भिजवाते हैं।", signs: ["कॉल पर बने रहने या बात छिपाने को कहना", "“सुरक्षित” या “RBI” खाते में पैसे भेजने को कहना", "WhatsApp पर मुहर लगी चिट्ठियाँ"], instead: "कॉल काट दें। कानून में डिजिटल अरेस्ट जैसी कोई चीज़ नहीं है। परिवार को बताएँ और 1930 पर कॉल करें।" },
    { id: "job_internship", title: "फ़ीस वाली नौकरी या इंटर्नशिप", example: "आपका चयन हो गया है, इंटरव्यू नहीं होगा। आज ही 1499 रुपये रजिस्ट्रेशन फ़ीस भरें।", trick: "ऑफ़र झूठा है। असली मकसद फ़ीस है, और एक के बाद दूसरी फ़ीस माँगी जाती है।", signs: ["ठीक से इंटरव्यू के बिना चयन", "रजिस्ट्रेशन, ट्रेनिंग, लैपटॉप या ID कार्ड की फ़ीस", "कंपनी के बजाय Gmail का पता"], instead: "कंपनी की अपनी वेबसाइट पर वह नौकरी ढूँढें। प्लेसमेंट सेल से पूछें। काम पाने के लिए पैसे कभी न दें।" },
    { id: "task_earning", title: "आसान ऑनलाइन टास्क", example: "3 वीडियो लाइक करें और 150 रुपये पाएँ। फिर 5,000 लगाएँ और 6,500 लें।", trick: "शुरू में थोड़े पैसे सच में मिलते हैं ताकि भरोसा हो जाए। फिर निकालने के लिए और पैसे जमा करवाए जाते हैं।", signs: ["लाइक, रिव्यू या रेटिंग के पैसे", "WhatsApp से Telegram ग्रुप में ले जाना", "अपनी ही कमाई निकालने के लिए पैसे माँगना"], instead: "पैसे माँगते ही बात बंद कर दें। उनके पेज पर दिखने वाला बैलेंस सिर्फ़ एक अंक है।" },
    { id: "courier", title: "पार्सल रुका हुआ है", example: "पता अधूरा होने से आपका पार्सल रुका है। 12 घंटे में 25 रुपये दें: post-redelivery.example", trick: "छोटी फ़ीस सिर्फ़ चारा है। पेज आपके कार्ड की जानकारी लेकर बड़ी रकम काट लेता है।", signs: ["आप किसी पार्सल का इंतज़ार नहीं कर रहे थे", "बहुत छोटी फ़ीस और कम समय", "लिंक कूरियर कंपनी की वेबसाइट का नहीं है"], instead: "कूरियर कंपनी का पता खुद टाइप करें और वहीं ट्रैकिंग नंबर डालें।" },
    { id: "utility_bill", title: "आज रात बिजली कट जाएगी", example: "रात 9:30 बजे आपकी बिजली काट दी जाएगी। अधिकारी को अभी कॉल करें: 90000 00000", trick: "“अधिकारी” छोटी रकम भरवाता है या ऐसा ऐप डलवाता है जिससे वह आपका फ़ोन देख सके।", signs: ["साधारण मोबाइल नंबर से भेजा गया", "आज ही रात को कनेक्शन कटने की बात", "बिल “अपडेट” करने का ऐप"], instead: "बिजली कंपनी के अपने ऐप या दफ़्तर में बिल देखें।" },
    { id: "family_emergency", title: "“मम्मी, यह मेरा नया नंबर है”", example: "पापा, मेरा फ़ोन टूट गया, यह दोस्त का नंबर है। 15,000 भेज दीजिए, बहुत ज़रूरी है।", trick: "अपनों की चिंता का फ़ायदा उठाया जाता है ताकि आप जाँच न करें। आवाज़ की नकल भी की जा सकती है।", signs: ["नया नंबर और तुरंत पैसे की माँग एक साथ", "“कॉल मत करना, बात नहीं कर सकता”", "खाता किसी अनजान के नाम पर"], instead: "पुराने नंबर पर कॉल करें। ऐसी बात पूछें जो सिर्फ़ वही जानता हो।" },
    { id: "investment", title: "पक्का मुनाफ़ा", example: "हमारे ग्रुप ने पिछले महीने 340% दिया। सिर्फ़ 12 जगह बाकी। 10,000 से शुरू करें।", trick: "ऐप में बढ़ता मुनाफ़ा दिखता है जो होता ही नहीं। निकालने पर “टैक्स” माँगा जाता है।", signs: ["पक्का या बहुत तेज़ मुनाफ़ा", "खुश सदस्यों से भरा WhatsApp या Telegram ग्रुप", "पैसे निकालने से पहले फ़ीस या टैक्स"], instead: "SEBI की अपनी वेबसाइट पर सलाहकार का रजिस्ट्रेशन देखें। शेयर में मुनाफ़े का वादा कोई नहीं कर सकता।" },
    { id: "loan_app", title: "झटपट लोन", example: "आधार पर 3 लाख का लोन पास। पाने के लिए 2,499 फ़ाइल चार्ज दें।", trick: "या तो फ़ीस के बाद लोन मिलता ही नहीं, या ऐप आपके कॉन्टैक्ट और फ़ोटो लेकर बाद में धमकाता है।", signs: ["लोन से पहले फ़ीस", "आप चुका पाएँगे या नहीं, यह जाँचा ही नहीं", "कॉन्टैक्ट और फ़ोटो माँगने वाला ऐप"], instead: "सिर्फ़ बैंक या RBI में रजिस्टर्ड कंपनी से उधार लें। धमकी मिल रही हो तो 1930 पर कॉल करें।" },
    { id: "malicious_app", title: "APK फ़ाइल और स्क्रीन शेयरिंग", example: "आपकी गाड़ी का चालान कटा है। फ़ोटो देखने के लिए RTO_challan.apk खोलें।", trick: "यह फ़ाइल एक ऐप है जो आपके SMS और कोड पढ़ता है। स्क्रीन शेयरिंग से अनजान आदमी आपका फ़ोन देखता है।", signs: ["WhatsApp पर .apk वाली फ़ाइल", "शादी का कार्ड, चालान या बिल ऐप के रूप में", "रिमोट सपोर्ट ऐप का कोड माँगने वाला कॉलर"], instead: "ऐप सिर्फ़ आधिकारिक स्टोर से लें। बैंक का ऐप खुला हो तो स्क्रीन कभी शेयर न करें।" },
    { id: "refund_support", title: "नकली कस्टमर केयर", example: "आपका रिफंड रुक गया है। 90000 00000 पर कॉल करें और कार्ड पास रखें।", trick: "नकली हेल्पलाइन नंबर सर्च, मैप और कमेंट में डाले जाते हैं। फ़ोन उठाने वाला ही ठग होता है।", signs: ["हेल्पलाइन के नाम पर मोबाइल नंबर", "रिफंड देने के लिए OTP या PIN माँगना", "सपोर्ट ऐप इंस्टॉल करने को कहना"], instead: "दुकान या एयरलाइन के अपने ऐप के अंदर से मदद लें। रिफंड अपने आप उसी तरीके से लौटता है जिससे आपने पैसे दिए थे।" },
    { id: "call_forwarding", title: "कॉल फ़ॉरवर्ड करने वाले कोड", example: "आपका पार्सल रुका है। डिलीवरी पक्की करने के लिए *21*90000 00000# डायल करें।", trick: "इस कोड से आपकी कॉल ठग के फ़ोन पर जाने लगती हैं। फिर बैंक की कॉल और उनमें बताए गए कोड उसे मिलते हैं।", signs: ["*21*, *61*, *67* या *401* जैसा कोड और उसके बाद मोबाइल नंबर", "डिलीवरी या सिम की समस्या जो कोड से “ठीक” होगी", "जब तक आप डायल न करें, कॉलर फ़ोन नहीं रखता"], instead: "इसे डायल न करें। कर चुके हैं तो ##002# डायल करके हर तरह की कॉल फ़ॉरवर्डिंग बंद करें, फिर बैंक को बताएँ।" },
  ],
};

export const learn: Record<Lang, LearnContent> = { en, hi };
