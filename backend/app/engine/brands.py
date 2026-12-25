"""Well-known names and the domains that really belong to them.

Being on this list only stops the "wrong website" warning. It never makes us call a link
safe. Sources and check dates: docs/SOURCES.md.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Brand:
    name: str
    # Words that point to this brand when seen in a web address.
    keywords: tuple[str, ...]
    domains: tuple[str, ...]


BRANDS: tuple[Brand, ...] = (
    Brand("State Bank of India", ("sbi", "onlinesbi", "sbiyono", "yonosbi", "statebankofindia", "sbicard"),
          ("sbi.co.in", "onlinesbi.sbi", "bank.sbi", "onlinesbi.com", "sbicard.com", "statebankofindia.com", "sbi")),
    Brand("HDFC Bank", ("hdfc", "hdfcbank"), ("hdfcbank.com", "hdfc.com", "hdfcbank.net", "hdfclife.com", "hdfcsec.com", "hdfcfund.com", "hdfcergo.com")),
    Brand("ICICI Bank", ("icici", "icicibank"), ("icicibank.com", "icicidirect.com", "iciciprulife.com", "icicilombard.com")),
    Brand("Axis Bank", ("axisbank",), ("axisbank.com", "axisbank.co.in")),
    Brand("Kotak Mahindra Bank", ("kotak", "kotakbank"), ("kotak.com", "kotak.in", "kotakbank.com", "kotaksecurities.com")),
    Brand("Punjab National Bank", ("pnb", "pnbindia", "pnbone"), ("pnbindia.in", "netpnb.com", "pnbhousing.com")),
    Brand("Bank of Baroda", ("bankofbaroda", "bobworld"), ("bankofbaroda.in", "bankofbaroda.com", "bobworld.com")),
    Brand("Canara Bank", ("canarabank",), ("canarabank.com", "canarabank.in")),
    Brand("IndusInd Bank", ("indusind",), ("indusind.com",)),
    Brand("Paytm", ("paytm",), ("paytm.com", "paytm.in", "paytmbank.com", "paytm.me", "paytmmoney.com")),
    Brand("PhonePe", ("phonepe",), ("phonepe.com", "phon.pe")),
    Brand("Google Pay", ("googlepay", "gpay"), ("google.com",)),
    Brand("BHIM / NPCI", ("npci", "bhimupi"), ("npci.org.in", "bhimupi.org.in")),
    Brand("Reserve Bank of India", ("rbi", "reservebank"), ("rbi.org.in",)),
    Brand("India Post", ("indiapost",), ("indiapost.gov.in", "ippbonline.com")),
    Brand("UIDAI Aadhaar", ("uidai", "aadhaar", "aadhar"), ("uidai.gov.in",)),
    Brand("Income Tax Department", ("incometax",), ("incometax.gov.in", "incometaxindia.gov.in", "incometaxindiaefiling.gov.in")),
    Brand("IRCTC", ("irctc",), ("irctc.co.in", "irctc.com", "irctctourism.com")),
    Brand("LIC", ("licindia",), ("licindia.in",)),
    Brand("Amazon", ("amazon",), ("amazon.in", "amazon.com", "amzn.in", "amzn.to", "amazonaws.com", "amazonpay.in", "aboutamazon.in", "amazon.jobs", "amazon.co.uk")),
    Brand("Flipkart", ("flipkart",), ("flipkart.com", "flipkartcareers.com")),
    Brand("Meesho", ("meesho",), ("meesho.com", "meesho.io")),
    Brand("Blue Dart", ("bluedart",), ("bluedart.com",)),
    Brand("Delhivery", ("delhivery",), ("delhivery.com",)),
    Brand("DTDC", ("dtdc",), ("dtdc.in", "dtdc.com")),
    Brand("FedEx", ("fedex",), ("fedex.com",)),
    Brand("DHL", ("dhl",), ("dhl.com", "dhl.de", "dhl.in")),
    Brand("Airtel", ("airtel",), ("airtel.in", "airtel.com", "airtelbank.com")),
    Brand("Jio", ("jio", "reliancejio", "myjio"), ("jio.com", "jiomart.com", "jiocinema.com", "jiosaavn.com")),
    Brand("WhatsApp", ("whatsapp",), ("whatsapp.com", "wa.me", "whatsapp.net")),
    Brand("Netflix", ("netflix",), ("netflix.com",)),
    Brand("PayPal", ("paypal",), ("paypal.com", "paypal.me")),
    Brand("Tata Consultancy Services", ("tcs",), ("tcs.com", "tcsion.com")),
    Brand("Infosys", ("infosys",), ("infosys.com", "infosysbpm.com")),
    Brand("Wipro", ("wipro",), ("wipro.com",)),
    Brand("LinkedIn", ("linkedin",), ("linkedin.com", "lnkd.in")),
    Brand("Naukri", ("naukri",), ("naukri.com",)),
)  # fmt: skip

# Registration under these endings is restricted, so a stranger cannot simply buy a name:
# .bank.in is run by IDRBT for RBI-regulated banks, .gov.in and .nic.in are government only.
RESTRICTED_SUFFIXES = (".bank.in", ".gov.in", ".nic.in")

SHORTENERS = frozenset(
    """bit.ly tinyurl.com t.co goo.gl is.gd ow.ly buff.ly cutt.ly rb.gy shorturl.at tiny.cc s.id v.gd t.ly
    bl.ink rebrand.ly short.io surl.li tinyurl.is urlz.fr qrco.de linktr.ee shorturl.asia clck.ru u.to
    bitly.com soo.gd x.gd gg.gg n9.cl t2m.io dub.sh l.ead.me lnkd.in amzn.to amzn.in g.co""".split()
)
