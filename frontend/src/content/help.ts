import type { Lang } from "@/lib/types";

/** Facts and their official sources are listed in docs/SOURCES.md. */
export interface HelpContent {
  title: string;
  intro: string;
  callTitle: string;
  callText: string;
  callButton: string;
  steps: { title: string; text: string; link?: { href: string; label: string } }[];
  readyTitle: string;
  ready: string[];
  otherTitle: string;
  other: { title: string; steps: string[]; link?: { href: string; label: string } }[];
  rightsTitle: string;
  rights: string[];
  rightsLink: string;
  againTitle: string;
  again: string;
  blame: string;
}

const portal = "https://cybercrime.gov.in/";
const chakshu = "https://sancharsaathi.gov.in/sfc/";

const en: HelpContent = {
  title: "If you have lost money, act now",
  intro: "The sooner you report it, the better the chance that the money can be stopped on its way.",
  callTitle: "First, call 1930",
  callText: "This is the government’s free cyber crime helpline. Tell them how much was sent, when, and the transaction number.",
  callButton: "Call 1930",
  steps: [
    { title: "Tell your bank", text: "Call the number printed on your card or shown in the bank’s app. Ask them to block the card, UPI or net banking and to record your complaint. Write down the complaint number." },
    { title: "File a complaint online", text: "Use the national cyber crime portal. Choose financial fraud and upload your proof.", link: { href: portal, label: "Open cybercrime.gov.in" } },
    { title: "Keep the proof", text: "Do not delete the chat, call history or SMS. Take screenshots before the other person deletes them." },
    { title: "Stop all contact", text: "Do not send more money to “release” or “recover” the first payment. That is the next step of the same scam." },
  ],
  readyTitle: "Keep these ready before you call",
  ready: ["Transaction number (UTR or UPI reference)", "Date, time and amount", "The phone number, UPI ID or account the money went to", "Your bank’s name and the last 4 digits of your account"],
  otherTitle: "Something else happened?",
  other: [
    { title: "I shared an OTP, PIN or card number", steps: ["Change the PIN or password now, from the official app.", "Call the bank’s official number and ask them to block the card or UPI.", "Look at your recent transactions. If money is gone, call 1930."] },
    { title: "I installed an app they sent", steps: ["Switch on flight mode so the app cannot send anything out.", "Uninstall the app. If it will not go, restart the phone in safe mode or take it to a service centre.", "From another phone, change your bank and email passwords and tell your bank."] },
    { title: "I dialled a code they gave me", steps: ["Dial ##002# now. It cancels all call forwarding on your phone.", "Call your bank’s official number and tell them your calls may have gone to someone else.", "Look at your recent transactions and check that your WhatsApp still works. If money is gone, call 1930."] },
    { title: "I sent my Aadhaar, PAN or a photo", steps: ["Lock your Aadhaar biometrics in the official Aadhaar app or on uidai.gov.in.", "Watch for loans or SIM cards you did not ask for.", "Keep a note of when and to whom you sent them."] },
    { title: "They are threatening me", steps: ["End the call. No police force or agency arrests people or holds them on a video call.", "Do not pay. Paying usually brings more demands.", "Tell someone you trust today, and call 1930. If you feel in danger, call 112."] },
    { title: "I only got a suspicious message or call", steps: ["Do not reply and do not open the link.", "Report it on the government’s Sanchar Saathi website (Chakshu) within 30 days.", "Block the number."], link: { href: chakshu, label: "Report on Sanchar Saathi" } },
  ],
  rightsTitle: "What your bank must do",
  rights: [
    "Report to the bank on the same day if you can. Losses that happen after you report are the bank’s to bear.",
    "New RBI rules cover transactions made on or after 1 January 2027. If a third party was at fault and you tell the bank within 5 calendar days, you should not bear the loss.",
    "The same rules offer some small-value victims part of their money back, once in a lifetime, for losses up to ₹50,000. It needs a report to 1930 or the portal and to the bank within 5 calendar days. Ask your bank whether it applies to you.",
  ],
  rightsLink: "Read the RBI rules",
  againTitle: "Beware of “recovery agents”",
  again: "People who promise to get your money back for a fee are often the same group. The helpline and the portal are free.",
  blame: "These scams are planned by professionals and work on careful people too. Being cheated is not your fault.",
};

const hi: HelpContent = {
  title: "पैसे चले गए हैं तो अभी यह करें",
  intro: "जितनी जल्दी शिकायत करेंगे, पैसे को रास्ते में रोके जाने की संभावना उतनी ज़्यादा होगी।",
  callTitle: "सबसे पहले 1930 पर कॉल करें",
  callText: "यह सरकार की मुफ़्त साइबर क्राइम हेल्पलाइन है। बताएँ कि कितने पैसे गए, कब गए और ट्रांज़ैक्शन नंबर क्या है।",
  callButton: "1930 पर कॉल करें",
  steps: [
    { title: "अपने बैंक को बताएँ", text: "कार्ड पर छपे या बैंक के ऐप में दिए नंबर पर ही कॉल करें। कार्ड, UPI या नेट बैंकिंग बंद करने और शिकायत दर्ज करने को कहें। शिकायत नंबर लिख लें।" },
    { title: "ऑनलाइन शिकायत दर्ज करें", text: "राष्ट्रीय साइबर क्राइम पोर्टल पर जाएँ, वित्तीय धोखाधड़ी चुनें और सबूत अपलोड करें।", link: { href: portal, label: "cybercrime.gov.in खोलें" } },
    { title: "सबूत सँभालकर रखें", text: "चैट, कॉल की सूची या SMS न मिटाएँ। सामने वाला मिटा दे, उससे पहले स्क्रीनशॉट ले लें।" },
    { title: "उनसे बात बंद कर दें", text: "पहला पैसा “छुड़ाने” या “वापस पाने” के लिए और पैसे न भेजें। यह उसी ठगी का अगला कदम होता है।" },
  ],
  readyTitle: "कॉल करने से पहले ये चीज़ें पास रखें",
  ready: ["ट्रांज़ैक्शन नंबर (UTR या UPI रेफ़रेंस)", "तारीख, समय और रकम", "जिस फ़ोन नंबर, UPI ID या खाते में पैसा गया", "आपके बैंक का नाम और खाते के आखिरी 4 अंक"],
  otherTitle: "कुछ और हुआ है?",
  other: [
    { title: "मैंने OTP, PIN या कार्ड नंबर बता दिया", steps: ["आधिकारिक ऐप से अभी PIN या पासवर्ड बदलें।", "बैंक के आधिकारिक नंबर पर कॉल करके कार्ड या UPI बंद करवाएँ।", "हाल के लेन-देन देखें। पैसे कटे हों तो 1930 पर कॉल करें।"] },
    { title: "मैंने उनका भेजा ऐप इंस्टॉल कर लिया", steps: ["फ़्लाइट मोड चालू करें ताकि ऐप कुछ बाहर न भेज सके।", "ऐप हटा दें। न हटे तो फ़ोन को सेफ़ मोड में चालू करें या सर्विस सेंटर ले जाएँ।", "किसी दूसरे फ़ोन से बैंक और ईमेल के पासवर्ड बदलें और बैंक को बताएँ।"] },
    { title: "मैंने उनका बताया कोड डायल कर दिया", steps: ["अभी ##002# डायल करें। इससे फ़ोन की हर तरह की कॉल फ़ॉरवर्डिंग बंद हो जाती है।", "बैंक के आधिकारिक नंबर पर कॉल करके बताएँ कि आपकी कॉल किसी और के पास गई हो सकती हैं।", "हाल के लेन-देन देखें और जाँचें कि आपका WhatsApp चल रहा है। पैसे कटे हों तो 1930 पर कॉल करें।"] },
    { title: "मैंने आधार, PAN या फ़ोटो भेज दी", steps: ["आधार के आधिकारिक ऐप या uidai.gov.in पर अपना बायोमेट्रिक लॉक करें।", "ध्यान रखें कि आपके नाम पर कोई अनजान लोन या सिम न लिया जाए।", "लिखकर रखें कि कब और किसे भेजा था।"] },
    { title: "वे मुझे धमका रहे हैं", steps: ["कॉल काट दें। कोई पुलिस या एजेंसी वीडियो कॉल पर न गिरफ़्तार करती है, न रोककर रखती है।", "पैसे न दें। एक बार देने पर अक्सर और माँगे जाते हैं।", "आज ही किसी भरोसेमंद व्यक्ति को बताएँ और 1930 पर कॉल करें। खतरा लगे तो 112 पर कॉल करें।"] },
    { title: "मुझे सिर्फ़ संदिग्ध संदेश या कॉल आया है", steps: ["जवाब न दें और लिंक न खोलें।", "30 दिन के अंदर सरकार की संचार साथी वेबसाइट (चक्षु) पर इसकी सूचना दें।", "नंबर ब्लॉक कर दें।"], link: { href: chakshu, label: "संचार साथी पर सूचना दें" } },
  ],
  rightsTitle: "बैंक की ज़िम्मेदारी क्या है",
  rights: [
    "हो सके तो उसी दिन बैंक को बताएँ। आपके बताने के बाद होने वाला नुकसान बैंक को उठाना होता है।",
    "RBI के नए नियम 1 जनवरी 2027 या उसके बाद के लेन-देन पर लागू हैं। गलती किसी तीसरे पक्ष की हो और आप 5 कैलेंडर दिन के अंदर बैंक को बता दें, तो नुकसान आपको नहीं उठाना चाहिए।",
    "इन्हीं नियमों में ₹50,000 तक के नुकसान पर कुछ पीड़ितों को जीवन में एक बार पैसे का कुछ हिस्सा वापस मिल सकता है। इसके लिए 5 कैलेंडर दिन के अंदर 1930 या पोर्टल पर और बैंक में भी शिकायत ज़रूरी है। अपने बैंक से पूछें कि यह आप पर लागू है या नहीं।",
  ],
  rightsLink: "RBI के नियम पढ़ें (अंग्रेज़ी में)",
  againTitle: "“पैसे वापस दिलाने वालों” से सावधान",
  again: "जो लोग फ़ीस लेकर पैसे वापस दिलाने का वादा करते हैं, वे अक्सर उसी गिरोह के होते हैं। हेल्पलाइन और पोर्टल मुफ़्त हैं।",
  blame: "ऐसी ठगी पेशेवर लोग सोच-समझकर करते हैं और सावधान लोग भी इसमें फँस जाते हैं। इसमें आपकी गलती नहीं है।",
};

export const help: Record<Lang, HelpContent> = { en, hi };
export const RBI_RULES = "https://www.rbi.org.in/Scripts/NotificationUser.aspx?Id=13543";
