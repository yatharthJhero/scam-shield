import type { InputType } from "@/lib/types";

export interface Sample {
  label: { en: string; hi: string };
  type: InputType;
  text: string;
}

/** Made-up messages. Links use the reserved .example ending, which can never be a real site. */
export const samples: Sample[] = [
  {
    label: { en: "“KYC expired” bank message", hi: "“KYC खत्म” वाला बैंक संदेश" },
    type: "message",
    text: "Dear customer, your KYC has expired. Your account will be blocked today. Update now: http://sbi-kyc-update.example/login",
  },
  {
    label: { en: "Buyer asking you to scan a QR", hi: "QR स्कैन करने को कहता खरीदार" },
    type: "message",
    text: "Sir I have sent Rs 5000 for the sofa to your QR. Please scan it and enter your UPI PIN to receive the money.",
  },
  {
    label: { en: "Internship with a fee", hi: "फ़ीस वाली इंटर्नशिप" },
    type: "message",
    text: "Congratulations! You are selected for a remote internship, no interview needed. Pay Rs 1499 refundable registration fee today to confirm your seat.",
  },
  {
    label: { en: "Electricity cut tonight (Hinglish)", hi: "आज रात बिजली कटेगी (हिंग्लिश)" },
    type: "message",
    text: "Priya grahak, aapka bijli connection aaj raat 9:30 baje kat jayega kyunki pichla bill update nahi hua. Turant is number par call karein.",
  },
  {
    label: { en: "A genuine bank OTP", hi: "बैंक का असली OTP" },
    type: "message",
    text: "482913 is the OTP for your transaction of Rs 1,250.00 at the grocery store. Valid for 10 minutes. Do not share it with anyone.",
  },
];
