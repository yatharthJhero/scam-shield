import type { Lang } from "@/lib/types";

/** Measured on the frozen test set. A test compares these with ml/reports/results.json. */
export const measured = {
  scams: 1388,
  scamsFlagged: 1017,
  genuine: 965,
  genuineFlagged: 23,
  bank: 167,
  bankFlagged: 1,
  hindi: 28,
  hindiFlagged: 6,
};

export interface AboutContent {
  title: string;
  intro: string;
  stepsTitle: string;
  steps: { title: string; text: string }[];
  privacyTitle: string;
  privacy: string[];
  accuracyTitle: string;
  accuracyIntro: string;
  accuracy: { value: string; text: string }[];
  accuracyNote: string;
  limitsTitle: string;
  limits: string[];
  whoTitle: string;
  who: string;
  code: string;
}

const m = measured;

const en: AboutContent = {
  title: "How Scam Shield works",
  intro: "It looks for the tricks scammers use and shows you where they are. It never tells you that a message is safe, because no tool can know that.",
  stepsTitle: "What happens when you press “Check now”",
  steps: [
    { title: "Tidy the text", text: "Hidden characters and look-alike letters are undone, so “O T P” and “ОТР” are both read as OTP." },
    { title: "Look for known tricks", text: "About 50 written rules in English, Hindi and Hinglish look for things like asking for a PIN, a fee before a job, or a threat of arrest. “Never share your OTP” is understood as advice." },
    { title: "Read links and payment codes", text: "We look at the address of a link but never open it. For a UPI code we show who would be paid. The small lock or “https” only means the connection is private. It says nothing about who runs the website." },
    { title: "Compare the wording", text: "A small trained model compares the wording with thousands of reported scams and genuine messages. It can raise a warning, but it can never say “High risk” alone." },
    { title: "Explain", text: "Everything that raised the risk is shown to you, with the exact words marked." },
  ],
  privacyTitle: "What happens to your message",
  privacy: [
    "It is checked in the server’s memory and then forgotten. It is not saved and not written to any log.",
    "Pictures never leave your device. QR codes and screenshots are read inside your browser.",
    "We keep only the result: the risk level, the type of scam, the language, which rules matched and the time.",
    "A message is saved only if you tick “share” when giving feedback. Phone numbers, emails and account numbers are removed first, and you see exactly what was saved.",
    "There are no advertisements, no trackers and no accounts.",
  ],
  accuracyTitle: "How often is it right?",
  accuracyIntro: `We tested it on ${(m.scams + m.genuine).toLocaleString("en-IN")} messages that were kept apart while the model was trained.`,
  accuracy: [
    { value: `${m.scamsFlagged} of ${m.scams}`, text: "reported scam messages were given a warning. The others were missed." },
    { value: `${m.genuineFlagged} of ${m.genuine}`, text: "genuine messages were given a warning by mistake." },
    { value: `${m.bankFlagged} of ${m.bank}`, text: "genuine Indian bank message formats were given a warning by mistake." },
    { value: `${m.hindiFlagged} of ${m.hindi}`, text: "genuine Hindi messages were given a warning by mistake. We have very little real Hindi data, so this part is the weakest." },
  ],
  accuracyNote: "Most of the test scams are English messages from many countries. We could not measure every Indian scam type, so real results may be different.",
  limitsTitle: "What it cannot do",
  limits: [
    "It cannot check who really sent a message, or whether a website is honest.",
    "It can miss new or carefully written scams. “No strong warning signs found” does not mean that a message is genuine.",
    "It can warn about a genuine message. Ask the bank or company through its official app if you are not sure.",
    "It does not name any person, phone number or UPI ID as a scammer.",
  ],
  whoTitle: "Who made this",
  who: "A final-year computer science student in India, as a learning project. The code, the tests and the full results are public.",
  code: "See the code and the full results",
};

const hi: AboutContent = {
  title: "Scam Shield कैसे काम करता है",
  intro: "यह ठगों के तरीके ढूँढता है और दिखाता है कि वे संदेश में कहाँ हैं। यह कभी नहीं कहता कि संदेश सुरक्षित है, क्योंकि यह कोई टूल नहीं जान सकता।",
  stepsTitle: "“जाँचें” दबाने पर क्या होता है",
  steps: [
    { title: "टेक्स्ट साफ़ करना", text: "छिपे हुए अक्षर और मिलते-जुलते अक्षर ठीक किए जाते हैं, ताकि “O T P” और “ОТР” दोनों OTP पढ़े जाएँ।" },
    { title: "जाने-पहचाने तरीके ढूँढना", text: "अंग्रेज़ी, हिंदी और हिंग्लिश के लगभग 50 नियम PIN माँगने, नौकरी से पहले फ़ीस या गिरफ़्तारी की धमकी जैसी बातें ढूँढते हैं। “अपना OTP किसी को न बताएँ” को सलाह ही समझा जाता है।" },
    { title: "लिंक और पेमेंट कोड पढ़ना", text: "हम लिंक का पता देखते हैं, उसे खोलते नहीं। UPI कोड में दिखाते हैं कि पैसा किसे जाएगा। ताले का निशान या “https” सिर्फ़ यह बताता है कि कनेक्शन निजी है। इससे यह पता नहीं चलता कि वेबसाइट किसकी है।" },
    { title: "भाषा की तुलना करना", text: "एक छोटा प्रशिक्षित मॉडल भाषा की तुलना ठगी के हज़ारों दर्ज संदेशों और असली संदेशों से करता है। वह चेतावनी दे सकता है, पर अकेले कभी “ज़्यादा खतरा” नहीं कह सकता।" },
    { title: "समझाना", text: "जिस भी बात से खतरा बढ़ा, वह आपको दिखाई जाती है और वही शब्द चिह्नित किए जाते हैं।" },
  ],
  privacyTitle: "आपके संदेश का क्या होता है",
  privacy: [
    "संदेश सर्वर की मेमोरी में जाँचा जाता है और फिर हटा दिया जाता है। इसे न सहेजा जाता है, न किसी लॉग में लिखा जाता है।",
    "तस्वीरें आपके फ़ोन या कंप्यूटर से बाहर नहीं जातीं। QR कोड और स्क्रीनशॉट आपके ब्राउज़र में ही पढ़े जाते हैं।",
    "हम सिर्फ़ नतीजा रखते हैं: खतरे का स्तर, ठगी का प्रकार, भाषा, कौन से नियम मिले और समय।",
    "संदेश तभी सहेजा जाता है जब आप राय देते समय “साझा करें” चुनें। पहले फ़ोन नंबर, ईमेल और खाता नंबर हटाए जाते हैं, और आपको दिखता है कि ठीक क्या सहेजा गया।",
    "यहाँ न विज्ञापन हैं, न ट्रैकर, न अकाउंट बनाना पड़ता है।",
  ],
  accuracyTitle: "यह कितनी बार सही होता है?",
  accuracyIntro: `हमने इसे ${(m.scams + m.genuine).toLocaleString("en-IN")} ऐसे संदेशों पर परखा जो मॉडल के प्रशिक्षण से अलग रखे गए थे।`,
  accuracy: [
    { value: `${m.scams} में से ${m.scamsFlagged}`, text: "ठगी वाले संदेशों पर चेतावनी मिली। बाकी छूट गए।" },
    { value: `${m.genuine} में से ${m.genuineFlagged}`, text: "असली संदेशों पर गलती से चेतावनी मिली।" },
    { value: `${m.bank} में से ${m.bankFlagged}`, text: "भारतीय बैंकों के असली ढंग वाले संदेश पर गलती से चेतावनी मिली।" },
    { value: `${m.hindi} में से ${m.hindiFlagged}`, text: "असली हिंदी संदेशों पर गलती से चेतावनी मिली। हमारे पास असली हिंदी डेटा बहुत कम है, इसलिए यह हिस्सा सबसे कमज़ोर है।" },
  ],
  accuracyNote: "परीक्षण के ज़्यादातर ठगी वाले संदेश अंग्रेज़ी में हैं और कई देशों से हैं। हर तरह की भारतीय ठगी को हम नहीं माप सके, इसलिए असल नतीजे अलग हो सकते हैं।",
  limitsTitle: "यह क्या नहीं कर सकता",
  limits: [
    "यह नहीं बता सकता कि संदेश सच में किसने भेजा या वेबसाइट ईमानदार है या नहीं।",
    "नई या बहुत सोच-समझकर लिखी ठगी इससे छूट सकती है। “कोई बड़ा संकेत नहीं मिला” का मतलब यह नहीं कि संदेश असली है।",
    "यह असली संदेश पर भी चेतावनी दे सकता है। शक हो तो बैंक या कंपनी के आधिकारिक ऐप से पूछें।",
    "यह किसी व्यक्ति, फ़ोन नंबर या UPI ID को ठग नहीं बताता।",
  ],
  whoTitle: "इसे किसने बनाया",
  who: "भारत के एक अंतिम वर्ष के कंप्यूटर साइंस छात्र ने सीखने के लिए बनाया है। कोड, टेस्ट और पूरे नतीजे सबके लिए खुले हैं।",
  code: "कोड और पूरे नतीजे देखें",
};

export const about: Record<Lang, AboutContent> = { en, hi };
